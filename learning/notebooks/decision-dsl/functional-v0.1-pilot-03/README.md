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

## Results (2026-09-28; no outcome read)

`pipeline.py general-v3 phase2` → `data/general-v3/`. All 20 records pass every check, including the phase
boundary.

| Measure | pilot 02 on v2 (unseen) | **pilot 03 on v3 (unseen)** |
|---|---|---|
| reach any option | 16 of 20 | **20 of 20** |
| reach an option with no hypothesis assumed | 8 of 20 | **15 of 20** |
| a single prediction | 6 | **11** (5 give nothing, 4 donate a little, 2 donate all) |
| single predictions agreeing with the person's statement of choice | — | **9 of 10** (16932 has no statement) |
| statements reproduced by some chain | 20 of 22 | 27 of 29, including 5 of 5 "donate, amount not stated" |
| gaps per conversation | 3.05 | 3.10 |

**Against the expectations:**
- More conversations reach an option (20 against 16): as expected.
- Gaps per conversation stay the same: as expected, since the rules were not written from these conversations.
- Ties between *all* and *a little*: 7 of the 9 unpredicted conversations (5278, 6567, 6730, 11156, 16506, 18143,
  19821, 20670, 13822), so they did not fall as far as expected. `larger-not-needed` (F) fired once and
  `partly-committed` (J) never. Few people here state that a small amount is enough, or that money is committed
  elsewhere.

**The one disagreement, 17221, comes from the prediction policy.**
- "Is $2 ok?" is a statement of *donate all*, but the prediction is donate a little.
- "I will use a money order this time" is a hypothesis `moves-action-later`, which could rule out donate-all. So
  every chain to donate-all *assumes it is false*, while donate-a-little assumes nothing.
- The policy prefers chains that assume nothing, so an uncertain fact aimed at one option quietly penalizes that
  option.

**Rules:**
- `already-covered` and `no-reason-to-pay` now fire (8 eliminations each), through `says-covered`.
  `doubted-options-are-ruled-out` has 8 eliminations.
- Used nowhere in this pilot: B's four rules (`withheld`), `partly-committed` (J), `large-part-is-not-free`.

**Recurring new gaps:**
- a request larger than the whole payment (11156: $5 a month; 19821, 20670: amounts of $25–30);
- discounting a source ("this is a joke", 16506; unchecked or biased claims, 4019, 4345);
- deferring the choice until more is known (5278);
- a persuader's own gift as an example, without "same situation" (8820, and before: 8880, 19330, 20630);
- local giving first: `puts-first` is written, and no rule reads it (5886, 13822).

Three conversations barely test the library: in 13822 the pair agreed on a different charity, and in 19821 and
20670 the roles seem reversed.

## Corrections from Norman, and phase 2 redone on general-v4 (set up 2026-09-28, before generation)

1. **Statements constrain chains.** A chain that contradicts the binding statement (the latest one) fails and is
   excluded. Rerun on the unchanged v3 records: 16 of the 16 statements are explained, and 23 chains are excluded.
2. **Each sentence stands on its own** (r2, `PHASE2-general-v3-r2.md` → `data/general-v3-phase2-r2/`). The
   money-order sentence of 17221 stopped being a postponement. It became a gap, which was still wrong: see 3.
3. **What counts as a statement:** only a committed declaration. "Is $2 OK?" means the person is considering $2,
   perhaps afraid it is too little. "I will use a money order" is how to pay. Both are facts and preferences,
   related to neither rules nor choices. The r2 records still counted "Is $2 ok?" as a statement.
4. `general-v4` adds five person predicates (`considers`, `worries-too-little`, `interested-in`, `asks-about`,
   `pays-by`), with no rules, so that such facts can be recorded.

Phase 2 is redone with `PHASE2-general-v4.md`, which carries every correction, as the skills now do. Phase 1 is
reused. Run: `pipeline.py general-v4 phase2-general-v4`. The check now counts a function that *is* a statement as
carried by it.
