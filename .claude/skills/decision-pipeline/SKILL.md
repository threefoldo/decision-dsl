---
name: decision-pipeline
description: >-
  The seven-step pipeline that turns evidence about one human decision into facts and preferences for a
  functional-v0.1 program, which a shared rule library turns into chains, with provenance from every fact back to
  the evidence. Use when writing a decision program from a conversation,
  interview, transcript or record; when writing or reviewing instructions for subagents that generate programs;
  or when the user says "run the pipeline", "extract the decision", "write the program for this person".
---

# Decision pipeline: evidence → function → facts → chains

Design records: `design/process-v0.1/DISCUSSION.md` §5 (the pipeline) and `design/functional-v0.1/NOTE.md` (the
representation: condition–action rules that chain). Runtime: `lib/representation/functional-v0.1/`.

## The boundary

Claude extracts a decision from text. Claude produces:
- **functional evidence**: what happened, and what role each part played in the decision;
- **facts and preferences** in the shared library's predicates, each tracing back to that evidence.

**Extraction never writes a rule.** Rules are functional: each applies in many situations and names no domain,
person or situation. They live in one shared library, maintained separately, and every program uses them. The
runtime rejects a program that contains a rule. Where no shared rule can carry a function, extraction records a
**gap**. Gaps are the input to library maintenance, which is a separate process.

The runtime searches for **chains**: rules fire when their conditions match the facts, each adds a conclusion or
makes a choice, and a chain ends in a choice. The chains are the process. A program never lists steps.

| Step | Who | Skill |
|---|---|---|
| 1. Collect all available evidence | Claude | `decision-evidence-matrix` |
| 2. Extract the Function Evidence Matrix | Claude | `decision-evidence-matrix` |
| 3. Produce the Functional Specification | Claude, **without the library** | `decision-functional-spec` |
| 4. Express each function as facts and preferences; record gaps | Claude | `decision-computational-interpretation` |
| 5. Assemble the program: facts, options, targets | Claude or code | `decision-computational-interpretation` |
| 6. Search for chains | runtime | `racket lib/representation/functional-v0.1/run.rkt` |
| 7. Trace each chain back to the evidence | Claude or code | `decision-trace-compare` |

Do the steps in order, and write each step's output before starting the next. **Step 3 must be written by someone
who has not seen the library.** When subagents do the work, use two per batch: one for steps 1–3 with no library in
its instructions, and a different one for step 4 that receives the step-3 records and the library, and may not
change them. Pilot 01 put the library in the same file as steps 1–3, so there step 3 was not library-blind.

## Rules that hold at every step

1. **Outcome-blind.** Steps 1–5 never see what the person finally did.
2. **Exact words.** Every evidence item and every person fact quotes the source character for character.
3. **`unknown`, never invented.** A fact the source does not give is left out. The runtime then reports which
   rule needed it. An uncertain reading is marked `hypothesis`, with the other reading named.
4. **The person's statement of their choice is a target, never a fact.** Examples: "No thank you", "I will
   donate $1", a promise. No rule can read it. It **constrains** the chains: a chain whose choice contradicts the
   binding statement (the latest one) fails and is excluded (Norman, 2026-09-28). If no chain agrees, the decision
   is unexplained by the library, and that is reported, never patched.
5. **No rules in extraction.** Only facts, preferences, hypotheses, targets and gaps.

## The record (one per decision, JSON)

```json
{
  "id": "…",
  "evidence":  [{"id": "E6", "turn": 6, "speaker": "persuadee", "type": "verbal", "kind": "constraint",
                 "words": "Grinding it out to make all ends meet."}],
  "unknown":   ["cross-case"],
  "functions": [{"id": "F2", "name": "pay needed for essentials", "does": "…", "favours": "give-nothing",
                 "evidence": ["E6"], "status": "supported"}],
  "facts":     [{"atom": "(needed-for task-pay essentials)", "function": "F2", "evidence": "E6",
                 "hypothesis": null}],
  "targets":   [{"option": "give-nothing", "evidence": "E2"}],
  "gaps":      [{"function": "F3", "kind": "predicate", "note": "no predicate says …"}],
  "notes": "…"
}
```

The program is assembled from `facts` and `targets`, together with the task's fixed options. Step 7 adds the
chains and their labels.

## Reference implementation

- `learning/notebooks/decision-dsl/functional-v0.1-pilot-02/`: `PHASE1.md` (steps 1–3, no library) and `PHASE2.md`
  (step 4, with the library) specialize these skills to the PersuasionForGood donation decision. `pipeline.py`
  merges the phases, checks the records, assembles the programs, runs them and summarizes.
- `learning/notebooks/decision-dsl/functional-v0.1-pilot-01/`: the single-file version, in which the library was
  visible during step 3.
- `learning/notebooks/decision-dsl/process-test-03/` is the earlier version, for grammar v0.4. It was stopped: its
  one-rule paths left the search nothing to do.
