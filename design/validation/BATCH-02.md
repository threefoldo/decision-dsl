# Second verification batch

2026-09-27 · under [Foundation v2.4](../../FOUNDATION-v2.4.md) ·
[grammar v0.3](../../lib/representation/search-v0.3/GRAMMAR.md) · library `everyday-v3`.
Written before any batch-02 sample was drawn.

Batch 02 tests, on samples nobody has looked at:
- **the changes made after batch 01:** the conflict policy, and four rules written from batch 01's misses;
- **one kind of evidence batch 01 lacked:** a decision taken after the person stated, in their own words, what
  they would do.

It keeps batch 01's procedure. Eligibility is fixed first, draws are seeded, the programs are written and hashed
before any outcome is extracted, and nothing is tuned afterwards.

## Composition: 12 samples

| # | Source | Sample | Predicted | What it tests |
|---|---|---|---|---|
| 01–02 | Psych-101 odd-one-out | Two triplets shown to at least 20 people; one viewer drawn as the target | That person's pick | `odd-on-a-salient-feature` against `least-shared-features`, where a group answer exists |
| 03 | Psych-101 odd-one-out | One participant's first 5 triplets, each seen once | 5 picks | The same rules with no group answer |
| 04–05 | Psych-101 card decks | Two participants, trials 21–30 | 10 decks each | Five rules, the rule picked by replaying trials 11–20; baseline: repeat the previous choice |
| 06–07 | GSS 2020 vote | Two 2021–2024 respondents with the vote item recorded | Their vote | The conflict policy adopted after batch-01 sample 07 |
| 08 | GSS financial satisfaction | One R01 case | The answer | Whether "most specific rule first" misses again (batch-01 sample 08) |
| 09–10 | IPIP 2018 | Two respondents, one record per IP address | 5 hidden statements each | Whether the 3-of-4 check threshold again picks the weaker rule (batch-01 sample 10) |
| 11–12 | PersuasionForGood | Two persuadees who stated an intention to donate | Donated as stated, or gave nothing | A stated promise, in the person's own words, against what they did |

## Eligibility and exclusions (fixed before drawing)

- **All sources:** no person, triplet or row used in batch 01. The batch-01 exclusions are participants 6026,
  7039, 4276, 84 and 362; GSS respondents 2024-473 and 2022-1529; R01 case P0010; IPIP rows 183589 and 489223.
- **Odd-one-out consensus triplets:** shown to at least 20 people, and not the two batch-01 triplets.
- **Odd-one-out unique triplets:** a participant with at least 5 triplets, none of them repeated elsewhere.
- **Card decks:** participants with at least 30 trials.
- **GSS vote:** 2021–2024 respondents with the 2020 vote item recorded. That item was asked only of voters.
- **R01:** any of the 29 remaining cases.
- **IPIP:** rows with an IP-duplicate count of 1 and no missing answer on the 13 statements the program uses.
- **PersuasionForGood:** conversations whose recorded intended amount is above 0, meaning a stated intention to
  donate. 998 of 1,017 qualify. The option set is *donate-as-said* against *give-nothing*.
- **Seed:** `random.Random(20260927)` over each sorted eligible list.

## Reading a stated commitment (PersuasionForGood)

The persuadee's own messages are read, without the donation field, and coded as one of:

| Code | Reading | Example wording |
|---|---|---|
| `firm` | A definite statement that they will give, with or without an amount | "I will donate $0.50", "Yes, I'll give" |
| `tentative` | A hedged or conditional statement | "maybe", "I think I could give a little", "I'll consider it" |
| `refused` | A statement that they will not give | "I won't donate", "not this time" |

The coding quotes the message it rests on. The recorded intended amount is kept as a separate fact. This coding
scheme was fixed here, before any conversation was read.

## Honest comparisons, fixed now

- **Odd one out:** the number of picks matched by `odd-on-a-salient-feature`, by `least-shared-features`, and, for
  01–02, by the group majority.
- **Card decks:** the program's matches against "repeat the previous choice". Batch 01 fell below this baseline for
  participant 84.
- **Vote:** whether the conflict policy reports conflicts only when the most detailed groups disagree, and what
  those conflicts contain.
- **Satisfaction and IPIP:** whether the batch-01 pattern repeats (the most specific rule wrong; the fallback weaker).
  One sample each can show a repeat. It cannot establish one.
- **Donation:** matches of `keep-a-stated-promise` against the group rate: 542 of 1,017 persuadees donated, and
  54% of those who stated an intention.

Batch 02 is small. It can show whether batch 01's changes survive new samples. It cannot establish accuracy.
