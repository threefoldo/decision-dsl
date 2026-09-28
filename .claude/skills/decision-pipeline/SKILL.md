---
name: decision-pipeline
description: >-
  The seven-step pipeline that turns evidence about one human decision into an executable DecisionDSL program,
  with provenance from every fact back to the evidence. Use when writing a decision program from a conversation,
  interview, transcript or record; when writing or reviewing instructions for subagents that generate programs;
  or when the user says "run the pipeline", "extract the decision", "write the program for this person".
---

# Decision pipeline: evidence → function → computation → DSL

Design record: `design/process-v0.1/DISCUSSION.md` §5 (Norman, 2026-09-28).

## The boundary

Claude extracts a decision from text and turns it into a DSL program. Claude produces two things on the way:
- **functional evidence**: what happened, and what role each part played in the decision;
- a **computational interpretation**: which facts and library rules carry out each role.

The DSL describes one decision, and the runtime executes it. Hypotheses, what-ifs, comparisons and revisions are
Claude's job, outside the grammar. The **process is the runtime's search path**, from facts through library rules
to an option. A program never lists process steps.

| Step | Who | Skill |
|---|---|---|
| 1. Collect all available evidence | Claude | `decision-evidence-matrix` |
| 2. Extract the Function Evidence Matrix | Claude | `decision-evidence-matrix` |
| 3. Produce the Functional Specification | Claude | `decision-functional-spec` |
| 4. Map every function to computational operations | Claude | `decision-computational-interpretation` |
| 5. Generate the DecisionDSL program | Claude | `decision-computational-interpretation` |
| 6. Execute | runtime | `racket lib/representation/search-v0.4/run.rkt` |
| 7. Compare the execution trace with the original evidence | Claude | `decision-trace-compare` |

Do the steps in order and write each step's output before starting the next. Step 3 must not look at the library,
so that the functions come from the evidence and not from the rules that happen to be available.

## Rules that hold at every step

1. **Outcome-blind.** Steps 1–5 never see what the person finally did. Step 7 compares with the *evidence*. It
   compares with the outcome only after the programs are frozen.
2. **Exact words.** Every evidence item quotes the source character for character.
3. **`unknown`, never invented.** An evidence type with nothing in the source is written `unknown`. A function
   with no evidence is not written. A function resting on ambiguous evidence is marked `hypothesis`.
4. **Words are evidence about a function, not the computation.** "I will donate" is evidence for a commitment,
   not proof that the commitment decided the outcome.
5. **Grammar v0.4 is fixed.** A program only combines library entries and fills in facts. When nothing fits,
   record a gap (see `decision-computational-interpretation`). Never work around a gap with a fact value that
   does not match the evidence.
6. **Provenance is kept outside the program**, in the record. The program itself stays plain v0.4.

## The record (one per decision, JSON)

```json
{
  "id": "…",
  "evidence":  [{"id": "E1", "turn": 4, "type": "verbal", "kind": "constraint", "words": "as I have bills to pay"}],
  "unknown":   ["cross-case", "exception"],
  "functions": [{"id": "F2", "name": "money constraint", "does": "needing the pay for bills limits giving",
                 "favours": "give-nothing", "evidence": ["E2"], "status": "supported"}],
  "interpretation": [{"function": "F2",
                      "facts": [{"field": "money-worry", "value": "expressed", "evidence": "E2"}],
                      "rules": ["financial-strain-blocks-giving"],
                      "gaps":  []}],
  "unassigned_facts": [{"field": "prior-giving", "value": "unmentioned", "evidence": null}],
  "whatifs": [{"function": "F2", "field": "money-worry", "value": "absent", "expect": "donate"}],
  "program": "(decision …)",
  "notes": "…"
}
```

Field meanings are defined in the step skills. Step 7 adds `paths` and `provenance` (see `decision-trace-compare`).

## Reference implementation

`learning/notebooks/decision-dsl/process-test-03/`: `data/claude/INSTRUCTIONS.md` specializes these skills to the
PersuasionForGood donation decision. `collect.py` checks the record mechanically, and `execute.py` runs the
programs and what-ifs.
