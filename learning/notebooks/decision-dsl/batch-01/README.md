# Verification batch 01: ten samples, one notebook each

Each notebook covers one real decision, drawn from Psych-101, the General Social Survey or the IPIP questionnaire.
It shows the situation, the DSL program, the library rules it uses, what the program predicts, what actually
happened, an evaluation, and a search of the program's space for what happened. Programs were written in grammar
v0.2. After Codex's [review of v0.2](../../../../design/search-v2.4/GRAMMAR-v0.2-REVIEW.md) the notebooks run the
same programs in [grammar v0.4](../../../../lib/representation/search-v0.4/GRAMMAR.md) (`programs-v0.4/`). v0.4
gives the same answer on all 100 rule answers, and search reaches the same 27 of 40 observed answers. The
batch design and how the samples were drawn are in
[design/validation/BATCH-01.md](../../../../design/validation/BATCH-01.md).

## Results

| # | Notebook | Program's answer | Actual | Result | Search: actual answers reached |
|---|---|---|---|---|---|
| 01 | [Odd one out: squirrel, mulch, calculator](01_odd-one-out.ipynb) | calculator | calculator | match; 53 of 61 other responses (33 of 38 other people) agree | 1 of 1 |
| 02 | [Odd one out: possum, stamp, sweeper](02_odd-one-out.ipynb) | possum | possum | match; 53 of 67 other responses (32 of 42 other people) agree | 1 of 1 |
| 03 | [Odd one out: five unique triplets](03_odd-one-out.ipynb) | 5 picks | 5 picks | 1 of 5; 2 ties include the answer | 1 of 5 |
| 04 | [Card decks, participant 84](04_card-decks.ipynb) | 10 decks | 10 decks | 8 of 10; repeating the previous choice gets 9 | 8 of 10 |
| 05 | [Card decks, participant 362](05_card-decks.ipynb) | 10 decks | 10 decks | 6 of 10; repeating gets 5, chance 2.5 | 7 of 10 |
| 06 | [2020 vote, 36-year-old man, South](06_2020-vote.ipynb) | Trump | Trump | match | 1 of 1 |
| 07 | [2020 vote, 50-year-old woman, South](07_2020-vote.ipynb) | conflict | Trump | reported as a conflict (income group: Biden; religion group: Trump). The first version answered Biden, a miss; the policy change came after seeing it. | 1 of 1 (religion group) |
| 08 | [Financial satisfaction, R01 P0010](08_financial-satisfaction.ipynb) | pretty well | more or less | miss: the most specific rule was wrong | 1 of 1 (2 of 3 rules) |
| 09 | [Self-description, Singapore](09_self-description.ipynb) | 5 ratings | 5 ratings | 2 of 5 | 3 of 5 |
| 10 | [Self-description, US](10_self-description.ipynb) | 5 ratings | 5 ratings | 2 of 5; the other rule would get 3 | 3 of 5 |

These are ten samples, written and checked by the same author. They test whether the verification procedure works
and where the programs fail. They are not an accuracy claim.

## What the failures point to (for batch 2, to be written before new data is read)

- **Odd one out:** counting all features equally misses a single salient difference, such as the only food or the
  only powered object.
- **Card decks:** the library lacks "keep to the same deck" and "explore the other decks".
- **Groups:** when two equally specific groups disagree, the program should report the conflict, not let the listing
  order decide.
- **Rule order:** "most specific first" chose the wrong rule in sample 08.
- **Self-description:** the check threshold (3 of 4) and answer speed need more respondents before any change.

## How the samples were verified

1. **Context first.** `prepare_batch.py context` wrote each sample's context. It never reads a target's own answer.
   Group figures come from other people only.
   - **Exceptions, found by the review:**
     - The odd-one-out groups count **responses**, and most people saw the triplet twice. The frozen contexts call
       61 and 67 responses "people"; the notebooks now show both counts.
     - The card-deck contexts hold all 30 draws, trials 21–30 included. The interpreter gives a rule predicting
       trial *t* only the draws before *t*, so no target reaches a rule, but the file itself is not target-free.
     - The notebooks had shown one card-deck instruction text for both participants. `record_instructions.py`
       now records each participant's verbatim instructions in `data/instructions.json`: participant 84 was told
       "for 100 trials", participant 362 "until you are told to stop".
     - Object features in the odd-one-out programs were written by the program writer. They are assumptions,
       not data.
2. **Programs written and frozen.** All ten programs (`programs/*.dsl`) were written, run and their hashes recorded
   in `FROZEN-BEFORE-OUTCOMES.sha256`.
3. **Outcomes only afterwards.** `prepare_batch.py outcomes` then extracted the recorded answers to
   `data/outcomes.json`.

## Files

| File | Language | Role |
|---|---|---|
| `NN_*.ipynb` | — | One notebook per sample. The `%%dsl` cell is pure DSL (grammar v0.4), run by `lib/representation/search-v0.4/run.rkt`; every other code cell is Python that loads and displays. |
| `programs-v0.4/NN.dsl` | DSL | The ten programs in grammar v0.4, as in the notebooks: `programs-v0.2` with library everyday-v4 and readings selected by name |
| `programs-v0.2/NN.dsl` | DSL | The ten programs in grammar v0.2 |
| `record_instructions.py`, `data/instructions.json` | Python, JSON | Each Psych-101 participant's instructions, verbatim (added after the review) |
| `programs-v0.1/NN.dsl` | DSL | The same programs in grammar v0.1; all 100 rule answers match the original programs, and v0.2 matches v0.1 |
| `programs/NN.dsl` | DSL | The original programs, frozen before the outcomes were read |
| `batch-dsl.rkt` | Racket | The original runner, with the rules hard-coded; kept to check v0.1 against |
| `batch.py` | Python | The `%%dsl` cell magic, and context, outcome and evaluation display |
| `prepare_batch.py` | Python | Extracts contexts, then outcomes, from the local source data |
| `data/NN-context.json`, `data/outcomes.json` | JSON | What a program may see, and the recorded answers |
| `make_notebooks.py` | Python | Rebuilds the notebooks |
| `library/`, `rule-dsl.rkt`, `programs-v2/` | DSL, Racket | The rule-rewrite experiment that preceded grammar v0.1 ([RULES-IN-DSL.md](RULES-IN-DSL.md)) |

Run a notebook with the SolveIt (GPT-5.6) kernel. Rebuild all with `python make_notebooks.py`, then execute them
with `jupyter nbconvert --execute`.
