# Second test of design process-v0.1: can an LLM's reading of the statements predict hidden answers?

Design: [design/process-v0.1/DESIGN.md](../../../../design/process-v0.1/DESIGN.md). This plan and its pass mark were
written on 2026-09-27, before any respondent's answers were loaded.

## The case

A respondent rated "I seldom feel blue" 5. How would they rate "I often feel blue"? A reader of the two sentences
would say they are opposites, so 1. The first test found that PersuasionForGood's chat words barely predict
donating. Here the words are the questionnaire statements themselves, and a person's other answers are on record.

## Plan

**Data.** IPIP Big-Five, 2018 online release.
- **Eligible:** one record per IP address (IPC = 1), all 50 statements answered 1–5, country recorded. The IPIP rows
  used in batches 01–02 are excluded.
- **Sample:** 300 respondents drawn with `random.Random(20260928)`.
- **Hidden items:** for each respondent, 10 of the 50 statements are hidden, 2 per trait, drawn with a seed derived
  from the row number. The other 40 answers are visible to the program.

**Reading step (LLM, claude-sonnet-5, two runs).** Input: the 50 statement texts only, with no respondent data. For
each statement, the model names the one other statement whose answer best predicts it. It then gives the relation,
`opposite-of` or `same-meaning-as`, and quotes the partner statement verbatim (checked automatically). This
replaces the hand-chosen partners of batches 01–02.

**Programs (grammar v0.4, library everyday-v5; no new rule).** One program per respondent predicts its 10 hidden
items.
- **H1:** `(try use-the-related-statement side-with-the-group)`, `first-rule-that-answers`. The partner's visible
  rating is mirrored for an opposite and copied for a same-meaning partner. If the partner is itself hidden, the rule
  is unknown, and the group answers. The number of such cases is reported.
- **G (baseline):** `(try side-with-the-group)`, the most common answer to that statement among respondents from the
  same country. The groups are counted only from eligible respondents who are **not** in the sample.

**Order.** Readings are made and frozen, then programs are written from the visible answers and frozen. Only then
are the hidden answers extracted.

**Pass mark.** Over the 3,000 hidden answers, H1 is supported if both hold:
1. its exact matches exceed G's;
2. the per-respondent difference (H1 exact matches minus G exact matches, out of 10) has a 95% interval, by t, that
   excludes 0.

Otherwise it is not supported. Also reported:
- matches within one scale step;
- agreement between the two reading runs;
- how often the LLM's relation agrees with the published IPIP scoring keys, where the partner is in the same trait.
  This is a check of the reading step. The keys are not used by any hypothesis.

## Result: supported

Everything above was written before the hidden answers were extracted. The programs were frozen and committed first
(eb936f3). `evaluate.py` confirmed all 12 freeze entries before reading any hidden answer.

| Program | Exact of 3,000 | Within one step |
|---|---|---|
| **H1: the related statement the LLM chose** | **1,275 (42.5%)** | 2,374 (79%) |
| G: most common answer in the respondent's country | 914 (30.5%) | 2,197 (73%) |

- **Per respondent:** H1 gets 1.2 more exact answers out of 10 than G. The 95% interval is 0.96 to 1.45, which
  excludes 0. **Pass mark met.**
- **Where the related statement itself answered** (2,668 items): H1 had 1,184 exact (44%), G 823 (31%) on the same
  items.
- **By relation** (descriptive, not part of the pass mark):
  - same-meaning partners: 814 of 1,723 exact (47%), 83% within one step;
  - opposite partners: 370 of 945 exact (39%), 74% within one step.

  People answer reversed statements less as mirror images than as copies, the pattern batch-02 sample 09 showed.
- **Partner hidden:** in 330 items the partner was also hidden, and the group answered. In 2 of them the country
  group had no single answer, so there was no prediction. Both are counted as misses.

**The reading step:**
- Both LLM runs produced all 50 readings, with every quote exact.
- The runs chose the same partner for 34 of 50 statements.
- In both runs, all 50 relations agree with the published IPIP keys, and every partner is in the same trait.
- The program used run 1.

## What the two tests show together

| | Test 01: donation chat | Test 02: questionnaire |
|---|---|---|
| What the LLM read | what persuadees said about donating | what the statements mean |
| Reading quality | two runs agree on 187 of 196 conversations | agrees with the published keys on 50 of 50 |
| The hypothesis on new people | not supported: 112 of 196, against a baseline of 111 | supported: 1,275 of 3,000, against 914 |

The same design gave a clear no and a clear yes. The difference was not the DSL or the reading quality. It was
whether the words read carry information about the choice. A promise in a chat did not predict donating. A
person's answer to a statement with the same or opposite meaning did predict their answer.

## Files

| File | Role |
|---|---|
| `read.py`, `data/statements.json`, `data/readings.jsonl` | the LLM reading of the 50 statements (two runs) |
| `keys.py` | published IPIP keys, used only to check the readings |
| `write_programs.py`, `data/sample.json`, `programs/H1`, `programs/G` | sample, hidden items, country groups, programs |
| `predict.py`, `data/predictions.json` | predictions, frozen before outcomes |
| `FROZEN-BEFORE-OUTCOMES.sha256` | the freeze |
| `evaluate.py`, `data/outcomes.json`, `data/results.json` | hidden answers, scores |
