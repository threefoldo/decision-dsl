# functional-v0.1 pilot 03: general-v3 on conversations it was not built from

Written 2026-09-28, before any conversation was sent to a subagent. No outcome is read at any point.

## Why

`general-v3` was built from the gaps of pilot 01 (re-extraction) and pilot 02, and approved by Norman. Pilot 03 runs
it, unchanged, on 20 conversations nobody has read. This is the same kind of test pilot 02 was for general-v2.

## Method

The same as pilot 02:
- **Two-phase extraction.** `PHASE1.md` has no library; it is identical to pilot 02's. `PHASE2-general-v3.md` is a
  different subagent, with the library.
- **Pipeline:** `pipeline.py general-v3 phase2`, pilot 02's code.
- **Conversations:** 20, drawn with `random.Random(20260930)` from process test 03's test set, excluding everything
  read before (test 03's 160, general-v1's 3, pilot 01's 20, pilot 02's 20).
- **New since pilot 02:**
  - a target may be `donate`: a choice to give with no amount stated;
  - `doubts-effect` is also written when the person demands proof and has none.

## Measures, and what to compare with

| Measure | pilot 02 on v2 (unseen) |
|---|---|
| reach any option | 16 of 20 |
| reach an option with no hypothesis assumed | 8 of 20 |
| a single prediction | 6 of 20 |
| gaps per conversation | 3.05 |

## Expected before running

- F and J separate *all* from *a little* only when the person's words state that a small amount is enough, or that
  money is committed elsewhere. So ties between the two sizes will fall below pilot 02's 10 of 14, but will not
  disappear.
- G, H and I add reasons. More conversations should reach an option than pilot 02's 16.
- Gaps per conversation will stay near pilot 02's, because the rules were not written from these conversations.
