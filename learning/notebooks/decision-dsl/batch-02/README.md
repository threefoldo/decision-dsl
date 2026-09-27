# Verification batch 02: twelve samples, one notebook each

Twelve samples drawn by [design/validation/BATCH-02.md](../../../../design/validation/BATCH-02.md), written before any draw:
- the batch-01 families again, to test the changes made after batch 01;
- two donation decisions from PersuasionForGood, where the person stated in their own words what they would do.

Programs use [grammar v0.4](../../../../lib/representation/search-v0.4/GRAMMAR.md) and library `everyday-v4`.
They were first written in grammar v0.3. After Codex's review of v0.2, and before any outcome was read, the batch
was rebuilt under a pre-outcome amendment, recorded in BATCH-02.md. The first freeze and its programs are kept in
`programs-v0.3/`.

**Order of work.** Contexts were drawn, the programs written and run, and every program, context, library and
runner file hashed in `FROZEN-BEFORE-OUTCOMES.sha256`. The hashes were checked (all 32 intact) and only then were the
outcomes extracted to `data/outcomes.json`. Nothing was changed afterwards; the notebooks were built from the frozen
programs.

## Results

| # | Notebook | Prediction | Actual | Matched | Search reaches the actual |
|---|---|---|---|---|---|
| 01 | [Odd one out: snowman, ottoman, remote control](01_odd-one-out.ipynb) | remote control | snowman | 0 of 1 | 1 of 1, by the group only |
| 02 | [Odd one out: pinball, bok choy, fire](02_odd-one-out.ipynb) | bok choy | bok choy | 1 of 1 | 1 of 1 |
| 03 | [Odd one out: five unique triplets](03_odd-one-out.ipynb) | cord, strawberry, clove, strawberry, ship | cord, strawberry, clove, **drum**, ship | 4 of 5 | 4 of 5 |
| 04 | [Card decks, participant 225](04_card-decks.ipynb) | P P P P Y Y P P P S | P P P Y P P P P Y P | 5 of 10 | 8 of 10 |
| 05 | [Card decks, participant 35](05_card-decks.ipynb) | Q Q Q Q I I I I I I | Q Q Q I I I I I I I | 9 of 10 | 10 of 10 |
| 06 | [2020 vote](06_2020-vote.ipynb) | Biden | Biden | 1 of 1 | 1 of 1 |
| 07 | [2020 vote](07_2020-vote.ipynb) | Biden | Biden | 1 of 1 | 1 of 1 |
| 08 | [Financial satisfaction, R01 case P0036](08_financial-satisfaction.ipynb) | pretty well | pretty well | 1 of 1 | 1 of 1 |
| 09 | [Self-description, Australia](09_self-description.ipynb) | 2 4 1 1 1 | 5 1 1 1 1 | 3 of 5 | 3 of 5 |
| 10 | [Self-description, Canada](10_self-description.ipynb) | 2 4 2 4 1 | 2 3 3 4 1 | 3 of 5 | 3 of 5 |
| 11 | [Donation, stated $0.10](11_donation.ipynb) | donate as said | gave nothing | 0 of 1 | 0 of 1 (no path) |
| 12 | [Donation, stated $0.15](12_donation.ipynb) | donate as said | donated $0.15 | 1 of 1 | 1 of 1 |
| | **Total** | | | **29 of 42** | **34 of 42** |

Batch 01 matched 22 of 40. The totals are not comparable as accuracy: the samples differ, and several batch-02
samples were easy (see below).

**The comparisons fixed in BATCH-02.md:**
- **Odd one out:** `odd-on-a-salient-feature` matched 5 of 7 picks, `least-shared-features` 3 of 7. The group
  majority matched 2 of 2 where it existed; the salient-feature rule matched 1 of those 2 (it picked the remote
  control where 34 of 36 people picked the snowman).
- **Card decks:** the program 5 and 9 of 10; "repeat the previous choice" 6 and 9 of 10. The program is below the
  baseline for participant 225, as it was for batch-01 participant 84, and equal for participant 35. In 04 a replay
  tie between two rules went, by the order of `try`, to the one that did worse.
- **Vote:** no conflict was reported, and none could arise. In both samples the most detailed group gave no answer
  (a 50% split; 18 people, below 30), and the next groups agreed. The conflict policy was **not tested**.
- **Satisfaction:** all three rules agreed, so the order of rules did not matter. The batch-01 finding neither
  repeats nor is refuted.
- **IPIP:** both respondents passed the check, so the fallback was never used. The related statements matched 3 of
  5 each, the group 1 of 5 each. In 09 the misses were two pairs the respondent answered alike (agree to both, or
  disagree to both), 3 points off; in 10 they were neutral answers, 1 point off.
- **Donation:** `keep-a-stated-promise` matched 1 of 2, the same as the group majority. Sample 11's firm-coded
  promise ("I'm going to donate half .10") was followed by "I'm not doing half I'm doing a third", and nothing was
  given. No rule in the library reaches that choice.

**What batch 02 shows:**
- The rules written from batch-01 misses helped where they were aimed: the salient-feature rule on unique triplets
  (4 of 5, against 3 of 5 for counting features). They did not help on the cards: no rule set has beaten "repeat the
  previous choice" on any of the four participants.
- Several of the questions batch 02 was drawn to test did not arise: no vote conflict, no disagreement among the
  satisfaction rules, no failed IPIP check. Testing them needs samples chosen where they arise, not random draws.
- Two misses (01, 11) show a limit of a fixed rule order: in both, a rule written in advance answered first and
  confidently, and was wrong.

**Known issue found while reporting:** the interpreter's trace prints exact shares to one decimal (34 of 36 shows as
0.9). It does not affect any answer. The interpreter is frozen for this batch; the fix belongs in the next grammar
version.



## The programs' predictions (made without the outcomes)

| # | Sample | Prediction | Chosen by |
|---|---|---|---|
| 01 | Odd one out: snowman, ottoman, remote control (participant 6499) | remote control | `odd-on-a-salient-feature` (the only powered object). The group: 34 of 36 other people picked the snowman |
| 02 | Odd one out: pinball, bok choy, fire (participant 6206) | bok choy | `odd-on-a-salient-feature` (the only edible object) |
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


## Files

| File | Role |
|---|---|
| `prepare_batch.py` | Draws the samples and writes contexts; later extracts outcomes (shares helpers with batch 01) |
| `programs/concepts-everyday.dsl`, `programs/concepts-everyday-amendment.dsl` | Object features, each hashed in `FEATURES-FIXED-BEFORE-PICKS.sha256` before any pick of its objects was read |
| `write_programs.py` | Writes the twelve programs from the contexts, including the donation commitment codes and quotes |
| `programs/NN.dsl` | The frozen programs (grammar v0.4) |
| `programs-v0.3/` | The first freeze (grammar v0.3), superseded by the pre-outcome amendment |
| `data/NN-context.json` | What each program may see |
| `data/outcomes.json` | The recorded answers, extracted after the freeze was checked |
| `batch.py`, `make_notebooks.py`, `NN_*.ipynb` | Notebook helpers (batch 01's, pointed at this batch), the builder, and one notebook per sample |
