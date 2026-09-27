# Datasets for verifying DSL programs

2026-09-25 · under [Foundation v2.4](../../FOUNDATION-v2.4.md). The question here is only which real data make
a DSL program **easy to verify**, not what a program is worth.

## What makes decision data easy to verify

| Property | What it lets us check |
|---|---|
| **A. Context written before the choice** | Facts can be extracted with the choice hidden, so the answer cannot slip into the facts |
| **B. Alternatives listed, with their properties** | Whether the program could have failed: how many options it can reach |
| **C. The person's own words** | Each fact can point to a quoted phrase |
| **D. Group or population information** | Vague words can be read against real references |
| **E. Later facts or more choices by the same person** | Reruns with new facts, and many checks per person |

A numeric response does not exclude a dataset. What matters is whether the facts and rules behind it are verbal.

## Dataset 1 (adopted): Psych-101

Local: [`corpus/psych-101`](../../corpus/psych-101/README.md). 60,092 transcripts in 76 experiments.

| A | B | C | D | E |
|---|---|---|---|---|
| ✓ strongest: each response is marked `<< >>` and can be hidden | ✓ exact keys and their meaning | ✗ no stated reasons; facts come from instructions and feedback, which are verbal | ✓ other participants on the same task, often on the same item | ✓ dozens to hundreds of choices per person, with feedback after each |

First tasks:
- **`hebart2023things`** (11,122 transcripts, about 60 choices each): choose the odd one out among three
  objects, for example "prune, nail polish, diskette". The facts are concepts, the rule is conceptual
  similarity, and "least similar" is vague.
- **`steingroever2015data`** (410 transcripts, 100 choices each): four card decks with wins and penalties.
  The rules are verbal, such as "stay with a deck that paid" or "avoid big penalties", and every trial
  adds a fact.

Neighbouring tasks with the same shape:
- `kool2016when`: spaceships and planets, with rules about a changing world;
- `frey2017risk`: pumping a balloon, where the stopping rule is "before it gets risky";
- `levering2020revisiting`: categories over verbal dimensions, with typicality ratings.

**Verification.** For each participant and trial:
1. Hide the response.
2. Build or update the program from the instructions and the earlier trials only.
3. Run it, and compare its choice with the hidden response.

Group readings come from **other** participants.

**Caution.** The THINGS object dimensions were learned partly from these same odd-one-out choices. Concept
properties must come from the rule library, the concept literature, or held-out participants and items;
otherwise the check is circular.

## Candidates

### IPIP Big Five questionnaire (two local releases)

- **2018 release:** `../data/persona-questionnaire-v1/reference/surveys/ipip.zip`, 1,015,342 respondents. It adds
  per-item answer time, country, screen size and an IP-duplicate count.
- **2012 release:** `…/surveys/BIG5.zip`, 19,719 respondents, with age, gender, native language, handedness,
  country and race.

Both have the same 50 statements, such as "I am the life of the party." or "I seldom feel blue.", rated
1 = Disagree, 3 = Neutral, 5 = Agree. The points 2 and 4 have no label.

| A | B | C | D | E |
|---|---|---|---|---|
| ✓ any answer can be hidden; the page order and (2018) answer times are known | ✓ five points, but only three labelled | partial: no reasons, but the other 49 answers are the person's own self-descriptions | ✓ very large; country, age, gender | ✓ 50 answers per person; no feedback |

**What it verifies.** Rules between the meanings of statements. "I don't talk a lot" and "I am the life of
the party" should not both be Agree. "I seldom feel blue" is the opposite of "often feels blue". The
statements and the scale are both vague, so the check is easy: hide one answer and predict it from the
others, allowing a stated tolerance.

**Limits.**
- An answer is a self-description, not a decision. This data tests vague meaning and consistency rules
  more than choice reasoning.
- The five-factor keys and loadings were derived from data like this. Rules must be meaning-based
  (opposites, entailments) from the library, not fitted correlations.
- The survey-reversal experiments used 500 of the 2012 respondents with private targets. Keep those rows
  out, or treat them as already seen.

### General Social Survey 1972–2024

Local: `../data/persona-questionnaire-v1/reference/surveys/GSS_stata.zip`. The R01 set of 30 respondents from 2021,
with held-out answers, is in [`corpus/R01/round-01`](../../corpus/R01/round-01).

| A | B | C | D | E |
|---|---|---|---|---|
| ✓ answers can be held out (R01 already does this) | ✓ fixed categories with verbal labels ("pretty well satisfied", "more or less") | ✗ no stated reasons | ✓ best of all: tens of thousands of respondents, the same questions across decades | ✓ hundreds of questions per respondent |

**What it verifies.** GSS records **real reported choices**: presidential vote, marriage, work status,
religious attendance. For each, profile facts and group readings, for example people of the same income
bracket, region and decade, bear on the choice. It also records vague judgments such as financial
satisfaction.

**Limits.** No reasons are recorded. The persona pilot deliberately excluded GSS-derived personas to keep
GSS as a later benchmark; keep that separation.

### Persona collection (MatrAIx, 999,847 records)

Local: `../data/persona-questionnaire-v1/reference/personas/`. These are synthetic or derived descriptions,
for example "the reviewer purchased a brisket seasoning", with no recorded choice among known alternatives.
**Not usable for verifying programs.** At most it is a source of persona text for testing fact extraction.

### Advice requests with a later update (not yet collected)

A post that states needs and limits ("a cheap car for a family of four"), followed later by "update: I bought
X". This source is the only one with properties A and C together: reasons in the person's own words, written
before the choice. It gives only one choice per person, and needs collecting and filtering.

## First batch

Samples are drawn from several sources rather than one dataset: see [BATCH-01.md](BATCH-01.md).

## Order of use

1. **Psych-101**, adopted: local, hidden answers are trivial, group data built in, many choices per person.
2. **GSS**: real reported choices, the best population data, and the R01 held-out set already exists.
3. **IPIP**: very large and easy to check. It tests the meaning of vague statements more than decisions.
4. **Advice posts**: the only source of stated reasons, to be collected.
