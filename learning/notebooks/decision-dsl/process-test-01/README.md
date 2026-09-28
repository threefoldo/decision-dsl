# First test of design process-v0.1: does a hedged or revised promise predict giving nothing?

Design and pass mark: [design/process-v0.1/DESIGN.md](../../../../design/process-v0.1/DESIGN.md), written before the
test was built.

## Result: not supported

196 PersuasionForGood persuadees who stated an intention to donate; 111 donated (57%).

| Prediction | Correct of 196 |
|---|---|
| everyone donates (baseline) | 111 |
| H1 `keep-a-stated-promise` | 110 |
| **H2 `a-hedged-or-revised-promise-is-not-kept`** | **112** |
| H2 using the second LLM reading run | 110 |

- **H2 split the persuadees:** it predicted *give nothing* for 43 of them, and 21 of those donated (49%). It
  predicted *donate* for the other 153, and 90 of those donated (59%).
- **Size of the gap:** 10 percentage points, with a 95% interval from −7 to +27. The interval includes 0.
- **Pass mark:** H2 had to beat the baseline, beat H1, and have that interval exclude 0. It beat both by one or two
  people, and the interval includes 0. **Not supported.**

**Donation rate by what the LLM read** (run 1):

| Reading | Donated |
|---|---|
| commitment firm | 92 of 160 (58%) |
| commitment tentative | 17 of 33 (52%) |
| amount revised down | 5 of 12 (42%) |
| firm and not revised | 89 of 151 (59%) |
| refused / none | 1 of 1 / 1 of 2 |

What people said in the chat barely separates who donated. A firm promise was kept 58% of the time, the same as the
base rate. Misses in the persuadees' own words:
- "I will happily donate my whole payment for this task. :)": firm, **gave nothing**.
- "I really can't do much, but I'd be glad to put down a dollar": firm, **gave nothing**.
- "I'm not sure yet, maybe 5 cents": tentative, **donated**.
- "Right now, I think I can spare a penny. :)": tentative, **donated**.

Sample 11, the case H2 was written from, was not typical. Its revised amount was real, but revisions like it (12
people) are rare and only weakly linked to giving nothing (5 of 12 donated).

## What the process part showed

- **The reading step worked mechanically.**
  - Every fact has a verbatim quote from the persuadee, checked automatically; no quote was rejected in the final
    readings.
  - The two runs agree on commitment for 187 of 196 conversations and on revision for 192 of 196.
  - Using the second run changes H2's score by 2 (112 → 110).
- **The DSL part worked as specified.** 392 programs, each built only from the recorded facts and library rules.
  Each prediction traces to a rule, its source, and the quoted words it used.
- **The hypothesis failed on data.** That is the outcome this design is meant to make possible: a program that
  reproduces sample 11 perfectly was tested on 196 other people and did not hold up.

## Order of work, and every deviation

1. `prepare.py`: inputs with no outcome fields; 196 conversations (14454 and 4794 excluded).
2. `read.py check`, on 20 seeded conversations, with outcomes unread. This check found two problems:
   - **Parser:** the reply begins with a thinking block, so the text was read from the wrong block. Fixed.
   - **Coding drift:** hedged statements were coded *firm*, contrary to the scheme's examples: "likely donate $5", "I
     could probably do $5", "I am thinking of 50 cents". The prompt was changed once to state that any hedge word
     makes a statement tentative. **This change was made after reading 20 of the test conversations**, without their
     outcomes. It is recorded here because it was a change to the reading step.
3. `read.py full`: two runs of all 196. Six replies were cut off by the 400-token limit (the model's thinking used
   it). `read.py retry` re-requested only those six, with the same prompt and a 2,000-token limit. Each record keeps
   `retry_of`.
4. `write_programs.py`: 392 programs from the run-1 facts. The group fallback is the disclosed baseline (57%). It is
   not computed from this test's outcomes.
5. Frozen in `FROZEN-BEFORE-OUTCOMES.sha256` and committed (72213b5) before any outcome was read.
6. `evaluate.py` checks the freeze, then extracts outcomes. Its first run stopped with "freeze broken: programs"
   before reading any outcome: `sh` sorted the program list differently from the bash that made the freeze. It was
   switched to bash; the programs were unchanged (git clean). The second run confirmed all 12 entries and scored.

## Files

| File | Role |
|---|---|
| `prepare.py`, `data/inputs.jsonl`, `data/pipeline-check-ids.json` | outcome-free inputs |
| `read.py`, `data/readings-check.jsonl`, `data/readings.jsonl` | LLM reading step, with prompt hash, model and quotes |
| `write_programs.py`, `programs/H1`, `programs/H2`, `data/predictions.json` | DSL programs and their predictions |
| `FROZEN-BEFORE-OUTCOMES.sha256` | the freeze |
| `evaluate.py`, `data/outcomes.json`, `data/results.json` | outcomes, scores, every H2 miss with its quotes |
