# Verification batch 02: prepared, outcomes not yet read

Twelve samples drawn by [design/validation/BATCH-02.md](../../../../design/validation/BATCH-02.md), written before any draw:
- the batch-01 families again, to test the changes made after batch 01;
- two donation decisions from PersuasionForGood, where the person stated in their own words what they would do.

Programs use [grammar v0.3](../../../../lib/representation/search-v0.3/GRAMMAR.md) and library `everyday-v3`.

**Status: frozen before outcomes.** Contexts are drawn, the programs are written and run, and every program,
context, library and runner file is hashed in `FROZEN-BEFORE-OUTCOMES.sha256`. No outcome has been extracted:
`data/outcomes.json` does not exist yet.

## The programs' predictions (made without the outcomes)

| # | Sample | Prediction | Chosen by |
|---|---|---|---|
| 01 | Odd one out: ostrich, vase, robe (participant 6019) | ostrich | `odd-on-a-salient-feature` |
| 02 | Odd one out: bok choy, pinball, fire (participant 6419) | bok choy | `odd-on-a-salient-feature` |
| 03 | Odd one out: five unique triplets (participant 2827) | cord, strawberry, clove, strawberry, ship | `odd-on-a-salient-feature` |
| 04 | Card decks, participant 225, trials 21–30 | P P P P Y Y P P P S | `stay-after-a-gain-switch-after-a-loss`, tied at 6 of 10 on replay with `keep-to-the-same-deck`; the order of `try` decides |
| 05 | Card decks, participant 35, trials 21–30 | Q Q Q Q I I I I I I | `keep-to-the-same-deck` (10 of 10 on replay) |
| 06 | 2020 vote | Biden | most detailed groups agree |
| 07 | 2020 vote | Biden | most detailed groups agree |
| 08 | Financial satisfaction (R01 case) | pretty well satisfied | `compare-with-own-past` |
| 09 | Self-description | 2, 4, 1, 1, 1 | `use-the-related-statement` (the check threshold was met) |
| 10 | Self-description | 2, 4, 2, 4, 1 | `use-the-related-statement` (the check threshold was met) |
| 11 | Donation, stated $0.10, commitment coded firm | donate as said | `keep-a-stated-promise` |
| 12 | Donation, stated $0.15, commitment coded firm | donate as said | `keep-a-stated-promise` |

## Next steps

1. `python prepare_batch.py outcomes` extracts the recorded answers.
2. Build one notebook per sample, as in batch 01, with the prediction, the outcome, the evaluation and the search.
3. Report against the comparisons fixed in BATCH-02.md.

## Files

| File | Role |
|---|---|
| `prepare_batch.py` | Draws the samples and writes contexts; later extracts outcomes (shares helpers with batch 01) |
| `programs/concepts-everyday.dsl` | Object features, hashed in `FEATURES-FIXED-BEFORE-PICKS.sha256` before any pick was read |
| `write_programs.py` | Writes the twelve programs from the contexts, including the donation commitment codes and quotes |
| `programs/NN.dsl` | The frozen programs |
| `data/NN-context.json` | What each program may see |
