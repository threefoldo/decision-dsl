# First verification batch

2026-09-25 · under [Foundation v2.4](../../FOUNDATION-v2.4.md) · sources rated in [DATASETS.md](DATASETS.md).

The first batch mixes samples from several sources. Its purpose is to exercise **every verification check at
least once**, so the procedure itself is tested before any accuracy claim is made. It is small on purpose: 10
samples and about 50 hidden answers.

## How the samples were drawn

- Eligibility rules were fixed first. Then every draw used `random.Random(20260925)` over a sorted list of
  eligible items.
- No response, vote or rating was read to choose a sample. Transcripts were viewed with every `<< >>` response
  masked, and survey rows with only profile fields visible.
- Answers stay in their source files until the programs are frozen. They are then extracted once, by a script,
  into a held-out file.

## The batch

| # | Source | Sample | What is hidden and predicted | Group reading from | Checks it exercises |
|---|---|---|---|---|---|
| 1 | Psych-101 odd-one-out | Triplet *calculator, mulch, squirrel*, shown to 62 people; one of them drawn as the target | That person's pick | The other 61 people's picks | Vague "least similar"; concept facts; group consensus |
| 2 | Psych-101 odd-one-out | Triplet *possum, stamp, sweeper*, shown to 68 people | as above | The other 67 | as above |
| 3 | Psych-101 odd-one-out | Participant 4276, first 5 of their 40 triplets (each seen once) | 5 picks | None for these triplets; object-level properties only | Concept facts with no consensus to lean on |
| 4 | Psych-101 card decks | Participant 84, trials 21–30 | 10 deck choices | Other participants' deck shares at the same trial | Rules plus feedback; a new fact after every trial |
| 5 | Psych-101 card decks | Participant 362, trials 21–30 | 10 deck choices | as above | as above |
| 6 | GSS vote | 2024 respondent 473: 36, male, high school, divorced, 1 child, full-time, \$60–75k, South, Protestant | 2020 presidential vote | Same year, region and income bracket, excluding this respondent | A real reported choice; group readings from a population |
| 7 | GSS vote | 2022 respondent 1529: 50, female, high school, never married, 1 child, full-time, \$50–60k, South, Protestant | as above | as above | as above |
| 8 | GSS financial satisfaction | R01 case P0010 (answer already held out) | "Pretty well / more or less / not at all satisfied" | Same year and income bracket | A vague judgment scale, read against a group |
| 9 | IPIP 2018 | Row 183589: Singapore, 104 s on the page | 5 hidden items, one per trait, from the other 45 answers | Same-country respondents | Opposite and same-meaning statements; vague scale |
| 10 | IPIP 2018 | Row 489223: US, 775 s on the page | as above | as above | as above |

**Correction, after the [grammar-v0.2 review](../search-v2.4/GRAMMAR-v0.2-REVIEW.md).** Rows 1 and 2 count
responses, not people. Most people saw each triplet twice.
- Triplet 1: the 61 other responses come from 38 other people. The target, participant 6026, answered twice.
- Triplet 2: the 67 other responses come from 42 other people. The target, participant 7039, answered twice.

Each person's first response is shown alongside the response counts in the notebooks. The frozen programs still
use the response counts. Batch 02 counts people.

**Eligibility rules used:**
- **Odd-one-out consensus triplets:** seen by at least 20 people. There are 1,006 such triplets out of 2,535,606
  distinct triplets; most triplets are seen once.
- **GSS vote:** 2021–2024 respondents with the 2020 vote item recorded (4,524).
- **IPIP:** rows whose IP-duplicate count is 1 (696,845 of 1,015,342), as its codebook recommends.
- **R01:** any of the 30 cases.

## Rules that keep the checks honest

1. **Only earlier information.** A program predicting trial *t* sees the instructions and trials before *t*,
   including their feedback, and nothing from *t* onward. Feedback reveals the choice just made, such as which
   deck paid or which planet was reached.
2. **Group readings exclude the target.** The consensus for samples 1 and 2 leaves out the target person. The
   GSS and IPIP group figures leave out the sampled respondent.
3. **No circular concept properties.** The THINGS object dimensions were learned partly from these same
   odd-one-out choices, so they are not used. Properties come from the rule library or the concept literature.
4. **The GSS vote sample is conditional.** The 2020 vote item was asked only of respondents who said they voted.
   The decision studied is therefore *whom to vote for, among voters*, not whether to vote.
5. **IPIP rules come from meanings, not from fitted correlations.** "I don't talk a lot" against "I am the life
   of the party" is a meaning relation. A factor loading is not, since loadings were fitted to data like this.
6. **The library is frozen before any hidden answer is extracted.**

## What is left for batch 2

- **Spaceships** (`kool2016when`): rules about a changing two-step world.
- **Balloon** (`frey2017risk`): a stopping rule, "before it gets risky".
- **Advice posts with a later update:** the only source of reasons in the person's own words; still to be
  collected.
- **More GSS choices:** marriage, work status, religious attendance.
