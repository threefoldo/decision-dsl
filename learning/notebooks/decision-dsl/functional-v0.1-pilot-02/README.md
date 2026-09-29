# functional-v0.1 pilot 02: general-v2 on conversations it was not built from

Written 2026-09-28, before any conversation was sent to a subagent. No outcome is read at any point.

## Why

`general-v2` was built from pilot 01's gaps and approved by Norman. On pilot 01's own conversations it reached an
option in 20 of 20, with 9 single predictions. That is not a fair test of rules written from those same
conversations. Pilot 02 runs the released `general-v2`, unchanged, on 20 conversations that nobody has read. It also
fixes the two measurement problems pilot 01 found.

## Changes from pilot 01

1. **Step 3 is done without the library, enforced.** Each batch uses two subagents. Phase 1 gets only
   `PHASE1.md` and the conversations, and writes the evidence and functions. Phase 2 is a different subagent. It gets
   `PHASE2.md` (which includes the library), the conversations and the phase-1 records, and writes the facts,
   targets and gaps. It may not change the evidence or functions, and `pipeline.py` checks this. `PHASE1.md`
   contains no rule or predicate.
2. **Rules that rule an option out are counted.** The runtime now reports `eliminations`: how each ruled-out
   option was ruled out. The summary lists rules found in chains to a choice and rules found in eliminations
   separately, and reports "rules used nowhere" only when a rule appears in neither.

## Method

- **Conversations:** 20, drawn with `random.Random(20260929)` from process test 03's test set, excluding every
  conversation read before (test 03's 160, general-v1's 3, pilot 01's 20). Script: `choose_conversations.py`; list:
  `data/ids.json`.
- **Library:** `general-v2`, as released; nothing is changed during the pilot.
- `pipeline.py general-v2` merges the phases, checks the records (pilot 01's checks, plus the phase boundary),
  assembles the programs, runs them and summarizes them.

## Measures, and what pilot 01 on v2 gives for comparison

| Measure | pilot 01 on v2 (built from those conversations) |
|---|---|
| reach any option | 20 of 20 |
| a single prediction | 9 of 20 |
| statements of the choice reproduced | 19 of 22 |
| gaps per conversation | 1.55 |

## Expected before running

- Fewer conversations reach an option, and more gaps appear per conversation, than on pilot 01, because the rules
  were not written from these conversations.
- "A small amount is enough" will again leave *all* and *a little* tied, where a reason exists and no limit is
  stated.
