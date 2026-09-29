---
name: decision-pipeline
description: >-
  The seven-step pipeline that turns evidence about one human decision (a conversation, interview, transcript,
  diary or record) into facts and preferences for a functional-v0.1 program, which a shared rule library turns into
  chains, with provenance from every fact back to the evidence. Use when writing a decision program from any
  source, when writing or reviewing instructions for subagents that generate programs, or when the user says "run
  the pipeline", "extract the decision", "write the program for this person".
---

# Decision pipeline: evidence → function → facts → chains

Design records: `design/process-v0.1/DISCUSSION.md` §5 (the pipeline) and `design/functional-v0.1/NOTE.md` (the
representation: condition–action rules that chain). Runtime: `lib/representation/functional-v0.2/` (v0.1 stays as Milestone 1 used it).

## The boundary

Claude reads the source and produces two things:
- **functional evidence**: what happened, and what role each part played in the decision;
- **facts and preferences** in the shared library's predicates, each tracing back to that evidence.

**Extraction never writes a rule.** Rules are functional: each holds in many situations and names no domain,
person or situation. They live in one shared library, maintained separately (`decision-library-update`), and every
program uses them. The runtime rejects a program that contains a rule.

The runtime searches for **chains**. A rule fires when its conditions match what is known, and it adds a conclusion
or makes a choice. A chain ends in a choice. The chains are the process; a program never lists steps.

| Step | Who | Skill |
|---|---|---|
| 1. Collect the evidence | Claude | `decision-evidence-matrix` |
| 2. Extract the evidence matrix | Claude | `decision-evidence-matrix` |
| 3. Write the functional specification | Claude, **without the library** | `decision-functional-spec` |
| 4. State the situation as facts and preferences; record statements of the choice and gaps | Claude | `decision-computational-interpretation` |
| 5. Assemble the program | Claude or code | `decision-computational-interpretation` |
| 6. Search for chains | runtime | `racket lib/representation/functional-v0.2/run.rkt` |
| 7. Trace each chain back to the evidence | Claude or code | `decision-trace-compare` |

Do the steps in order, and write each step's output before starting the next. **Step 3 must be written by someone
who has not seen the library,** so that the functions come from the evidence rather than from the rules on offer.
When subagents do the work, use two per batch:
- one does steps 1–3 with no library anywhere in its instructions;
- a different one does step 4, receiving the step-3 records and the library, and may not change the step-3
  records.

## Rules that hold at every step

1. **Outcome-blind.** Steps 1–5 never see what the person finally did.
2. **Exact words.** Every evidence item and every fact quotes the source character for character.
3. **`unknown`, never invented.** What the source does not say is left out; the runtime reports which rule needed
   it. A reading that the words leave open is marked `hypothesis`, and the other reading is named.
4. **Each sentence stands on its own.** A sentence is a fact about the decision's options only if it is about this
   choice. Do not join two sentences into one fact unless the words join them.
5. **Facts and preferences are recorded whether or not any rule reads them.** How the person would pay, what they
   asked about, what they are considering: these are facts about the person. A rule that reads them may come
   later.
6. **Universal knowledge is layered; case knowledge has categories** (functional-v0.2). Rules, domain knowledge and
   the scenario's options and world facts are universal at their level (global, domain, scenario): none is unique to
   one person or one time. Case knowledge is split into event (fixed), state, belief, preference (including wants
   and feelings), habit and bias. See `decision-computational-interpretation`.
7. **Statements are hard constraints, and are never facts.** They are the choice and approval. A statement of the choice is a
   committed declaration of what the person does about it: "I'll take the job", "No, thank you", "I will give
   $10". No rule reads it. A chain whose choice contradicts the binding statement (the latest one) fails and is
   excluded. If no chain agrees with it, the decision is unexplained by the library. That is reported, never
   patched. Questions ("Is $10 enough?"), interest ("I'd be interested"), and conditions ("if you match it") are
   **not** statements. They are facts or preferences.
8. **No rules in extraction.** Only facts, preferences, hypotheses, statements of the choice, and gaps.

## The record (one per decision, JSON)

```json
{
  "id": "…",
  "evidence":  [{"id": "E6", "turn": 6, "speaker": "decision-maker", "type": "verbal", "kind": "constraint",
                 "words": "I need that money for rent."}],
  "unknown":   ["cross-case"],
  "functions": [{"id": "F2", "name": "money needed for rent", "does": "…", "favours": "decline",
                 "evidence": ["E6"], "status": "supported"}],
  "facts":     [{"atom": "(needed-for savings essentials)", "function": "F2", "evidence": "E6", "hypothesis": null}],
  "targets":   [{"option": "decline", "evidence": "E9"}],
  "gaps":      [{"function": "F3", "kind": "predicate", "note": "no predicate says …"}],
  "notes": "…"
}
```

`targets` holds the statements of the choice. The program is assembled from `facts` and `targets`, together with
the decision's fixed options and world facts, which the task defines. Step 7 adds the chains.

## Reference implementations

These specialize the skills to one task, the PersuasionForGood donation conversations. They are examples to copy
from, not part of the method.
- `learning/notebooks/decision-dsl/functional-v0.1-pilot-03/`:
  - `PHASE1.md` covers steps 1–3, with no library;
  - `PHASE2-*.md` covers step 4, with the library;
  - `pipeline.py` checks the records, assembles the programs, runs them and summarizes.
- `learning/notebooks/decision-dsl/functional-v0.1-pilot-01/` and `-02/` are earlier versions, and their READMEs
  say what each one got wrong.
