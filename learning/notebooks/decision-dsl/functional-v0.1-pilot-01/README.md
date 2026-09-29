# functional-v0.1 pilot 01: can shared rules chain on new conversations?

Written 2026-09-28, before any conversation was sent to a subagent. No outcome is read at any point in this pilot.

## Question

The shared library `general-v1` (11 rules, no domain words) was written from three conversations. On 20
conversations it has never seen:
1. How often do the chains reach any option, and reproduce what the person said they would do (the target)?
2. Which rules fire, and which never do?
3. Which gaps and unknown needs recur? These are the input to library maintenance.

This is a pilot of the pipeline and the library. It has no pass mark, and prediction accuracy is not measured.

## Method

- **Conversations:** 20, drawn with `random.Random(20260928)` from process test 03's test set (PersuasionForGood;
  its outcomes have never been read). The draw excludes the 160 conversations generated in test 03 and the three
  used to write `general-v1`. Script: `choose_conversations.py`; list: `data/ids.json`.
- **Extraction:** Claude subagents, 3 batches (7, 7, 6), following `INSTRUCTIONS.md` (written by
  `instructions.py`). The instructions follow the skills `.claude/skills/decision-*`, and are fixed before
  generation. Steps 1–3 without the library, then step 4: person facts, hypotheses, targets and gaps, never rules.
- **Assembly and search:** `pipeline.py` checks each record (quotes are in the cited turn and speaker; predicates
  are declared, person-kind, with the right arity; each fact cites a function and an evidence item). It then
  assembles the program from the facts and the fixed options, runs functional-v0.1, and summarizes. Problems are
  recorded, never repaired.

## Expected before running

- `general-v1` has no rule for "with no reason to spend, spend nothing". A refusal whose only stated reason is a
  money need will rule out giving all of the pay, then reach no option. So many *give nothing* targets are expected
  to be unreproduced, and to show up as a rule gap.
- Chains toward donating need `(values person ...)` or a peer who takes an option. Warm talk that names no goal
  will leave `reason-from-a-valued-goal` blocked.
