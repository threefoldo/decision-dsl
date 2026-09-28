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
