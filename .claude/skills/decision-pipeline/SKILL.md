---
name: decision-pipeline
description: >-
  Replay or maintain the historical seven-step functional decision pipeline, from evidence matrix to
  fixed-library facts and traced chains. Use when this legacy pipeline or its pilot contract is explicitly
  selected; new concept/rule discovery uses decision-discovery-cycle and its two-loop stage skills.
metadata:
  version: "2.0"
---

# Decision pipeline: evidence → function → facts → chains

This preserves the historical seven-step extraction workflow. For new v0.6 discovery, including
an unqualified request to run the current discovery workflow, use
[decision-discovery-cycle](../decision-discovery-cycle/SKILL.md): observation → executable concept
synthesis → representation review → rule/program search → explanation review. The older functional
specification describes source roles; it is not executable concept synthesis.

The sections below apply only to the declared legacy experiment. Its outcome hiding, usable-only
facts, shared-library rules, choice filtering, and manager adjudication do not govern new discovery.
The two-loop workflow preserves unused relevant observations, separate targets, competing programs,
independent phase gates, automatic scoped feedback, and reviewed run-local theory accumulation.

Design records: `design/process-v0.1/DISCUSSION.md` §5 (the pipeline) and `design/functional-v0.1/NOTE.md` (the
representation: condition–action rules that chain). Runtime: `lib/representation/functional-v0.5/` (earlier versions stay as their pilots used them).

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
| 6. Search for chains | runtime | `racket lib/representation/functional-v0.5/run.rkt` |
| 7. Trace each chain back to the evidence | Claude or code | `decision-trace-compare` |

Do the steps in order, and write each step's output before starting the next. **Step 3 must be written by someone
who has not seen the library,** so that the functions come from the evidence rather than from the rules on offer.

## Agents and the manager (Norman, 2026-09-29)

"Create one agent for each task, then let Claude manage them and decide what to select when there is conflict or
ambiguity." One agent per step, defined in `.claude/agents/`:

| Step | Agent | Sees the library? |
|---|---|---|
| 1–2 evidence matrix | `decision-evidence` | no |
| 3 functional spec | `decision-function` | no |
| 4 case knowledge | `decision-case-knowledge` | yes |
| 6 search | the runtime | — |
| 7 chains against the words | `decision-trace-review` | yes |

Claude, in the main session, is the **manager**. It never writes the steps' records. It decides what the agents
report:
- **Ambiguity or disagreement between steps:** an evidence item a later step thinks is wrong, a sentence with two
  readings, two categories, or a misreading found in review. The manager decides. It either accepts the record, or
  sends the item back to that step's agent with the decision, for one revision.
- **Conflict between chains:** first the person's statement, so that chains contradicting it fail. Then the manager
  chooses among the chains that remain (different options, an open amount, a chain resting on words said after the
  choice), or declares that the case stays open.
- **Every decision** is one line in the pilot's `decisions.jsonl`: `{"id", "step", "question", "options", "chosen",
  "why"}`. The manager's decisions are case judgements. They are never written into the library. A kind of decision
  that recurs is a candidate for library maintenance.

## Historical v0.6 generator

The earlier `learning/notebooks/decision-dsl/functional-v0.6/discover.py` combined observation-vocabulary
updates, rule extension, concept generation, answer-based ranking, and writes to `discovered-v1`.
Its runs, generated `OBSERVE.md`, and Racket runtime remain historical artifacts. Do not run its
discovery entry point as the current workflow. Reuse a pure helper only through a declared pinned
adapter after checking its side effects. The current workflow is documented in
[stage operations](../../../design/functional-v0.6/STAGES.md) and the
[two-loop protocol](../decision-discovery-cycle/references/two-loops.md).

## Rules that hold at every step

1. **Outcome-blind.** Steps 1–5 never see what the person finally did.
2. **Exact words.** Every evidence item and every fact quotes the source character for character.
3. **`unknown`, never invented.** What the source does not say is left out; the runtime reports which rule needed
   it. A reading that the words leave open is marked `hypothesis`, and the other reading is named.
4. **Each sentence stands on its own.** A sentence is a fact about the decision's options only if it is about this
   choice. Do not join two sentences into one fact unless the words join them.
5. **Everything in the program is usable by the search, and everything the search can use is extracted** (Norman,
   2026-09-30: "Anything in the program should contribute to the reasoning/searching. May not be used by all chains, but should be useful to some rules. In other words, anything contribute to reasoning/searching should be extracted, anything in the program should be usable by chains.").
   - Every item of the program (fact of any kind, statement, because-link) must be readable by some rule, or constrain
     some chain: a choice binds, a judgment or claim rules out chains that contradict it, a reason is a point a chain
     must pass through. It need not be used by every chain.
   - Words that can bear on the reasoning are extracted even when no chain uses them in this case.
   - Words that no rule and no constraint can use stay in the evidence (set aside with the reason), not in the program.
     If they matter to the decision, the lack is a gap (a missing predicate or rule), for library maintenance.
   - This replaces the earlier rule "record facts whether or not a rule reads them".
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
  "states":    [{"atom": "(needed-for savings essentials)", "function": "F2", "evidence": "E6", "hypothesis": null}],
  "events": [], "beliefs": [], "preferences": [], "habits": [], "biases": [],
  "statements": {"choice": [{"option": "decline", "evidence": "E9"}], "approval": []},
  "gaps":      [{"function": "F3", "kind": "predicate", "note": "no predicate says …"}],
  "notes": "…"
}
```

Case knowledge is one list per kind (functional-v0.5), never a single list of "facts" with a category label.
`statements.choice` holds the statements of the choice. The program is assembled from these lists and the
statements, with one section per kind, together with the options and world facts the scenario library defines.
Step 7 adds the chains.

## Reference implementations

These specialize the skills to one task, the PersuasionForGood donation conversations. They are examples to copy
from, not part of the method.
- `learning/notebooks/decision-dsl/functional-v0.1-pilot-03/`:
  - `PHASE1.md` covers steps 1–3, with no library;
  - `PHASE2-*.md` covers step 4, with the library;
  - `pipeline.py` checks the records, assembles the programs, runs them and summarizes.
- `learning/notebooks/decision-dsl/functional-v0.1-pilot-01/` and `-02/` are earlier versions, and their READMEs
  say what each one got wrong.
