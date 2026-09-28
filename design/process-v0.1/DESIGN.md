# An LLM reads, a DSL program hypothesizes · design v0.1

2026-09-27 · proposed after reviewing a summary of Anderson & Adolphs, *The Neuroscience of Emotion*, chapters 1–3.
It builds on [Foundation v2.4](../../FOUNDATION-v2.4.md) and [grammar search-v0.4](../../lib/representation/search-v0.4/GRAMMAR.md).
It replaces neither.

## The case that motivates it

Batch-02 sample 11 (PersuasionForGood, conversation 14454). The persuadee said:

1. "I'm going to donate half .10 - So i Can feed a child for a day"
2. "Its paying me .30"
3. "I'm not doing half I'm doing a third."

They gave nothing. Batch 02 coded the commitment as **firm** from message 1, and the program predicted *donate*.
The program was run exactly as written. The error was in the reading: message 3, a revised amount, was not coded at
all.

So the work has two parts that fail in different ways:
- **Reading:** turning a dialogue, profile or questionnaire into facts. This is open-ended language work. An LLM
  does it better than hand-written code, and it can be wrong.
- **Reasoning:** combining those facts with rules to reach a choice. This must be exact, runnable and searchable.
  The DSL does it.

## The split

```text
source text ──► LLM reading steps ──► recorded facts (each with a quote) ──┐
                                                                           ├──► DSL program(s) ──► prediction
library rules (each with a source, fixed before outcomes) ─────────────────┘         │
                                                                                     ▼
                                                      outcome (read last) ──► explain / test on many people
```

| | LLM reading | DSL hypothesis |
|---|---|---|
| Does | turns text into facts; may propose new rules for the library | combines facts with library rules; runs; is searched against the outcome |
| Checked by | every fact quotes its evidence, verbatim; runs are repeated and compared; outputs frozen before outcomes | every rule has a source; programs frozen before outcomes; execution is exact |
| May not | see the outcome; decide the answer | invent facts or rules (grammar v0.4 rejects this) |

The article's stages (observe → appraise → state → compute → act) can be the LLM's reading procedure. But any
**state** it infers, such as "budget concern" or "revised promise", must become a recorded fact with a quote. It must
not stay as prose inside the model. A recorded state is visible, can be counted, and can be wrong in a way that shows.

## Contracts

**1. A fact record.** Each fact the LLM produces is stored as:

```json
{"id": "14454", "field": "amount-revised", "value": "yes",
 "quote": "I'm not doing half I'm doing a third.", "step": "read-commitment",
 "model": "…", "prompt_sha256": "…", "run": 1}
```

- `quote` must occur verbatim in the input text. This is checked automatically, and a fact whose quote is not found
  is rejected.
- `value` must be one of the values the step declares, such as `firm | tentative | refused | none`.
- The facts become DSL clauses, such as `(person (commitment tentative) (amount-revised yes))`, by plain code with no
  judgment in it.

**2. Outcome blindness.** The LLM's input never contains the outcome or any field derived from it. The reading step is
run and its output hashed before any outcome is extracted, as in batches 01–02.

**3. Repeatability.** Every reading step is run twice on each input. The report gives agreement between the two runs
per field. The first run is the one used; disagreements are listed.

**4. Library first.** A rule the LLM or a person proposes goes into a new library version with a `(source …)`. It is
fixed before the outcomes it is tested on. A rule written after seeing a case is tested only on other cases.

**5. Tests on people, not on the program.** A hypothesis is tested by its predictions for people whose outcomes it
has not seen, against a stated baseline. Changing a variable inside the program and watching the program change is a
check of the program's construction. It is not evidence about people. The article's probes become tests only where
the data hold the matching observations:

| Probe | Needs, in the data | Where we have it |
|---|---|---|
| generalization | the same reading and rule applied to many people | PersuasionForGood (198 who stated an intention), IPIP |
| persistence | several choices by the same person over time | Psych-101 card decks |
| scalability | the same person or group at several stimulus levels | Psych-101 choice tasks with varied amounts |
| intervention | conditions assigned by the experimenter | Psych-101 between-subject experiments |

## First test: does a revised or hedged promise predict giving nothing?

**Data.** PersuasionForGood, persuadees whose recorded intended amount is above 0: 198 conversations. Conversations
14454 and 4794 (batch-02 samples 11 and 12) are excluded, because 14454 is the case the new rule was written from.
That leaves **196**.

**What is already known, and used only as the baseline:** 112 of the 198 donated (57%). "Everyone donates" is right
57% of the time.

**Reading step (LLM).** Input: the whole dialogue, with speakers labelled, and no outcome fields. Output, each with a
verbatim quote from the persuadee's turns:
- `commitment`: the persuadee's **last** stated stance on donating: `firm | tentative | refused | none`;
- `amount-revised`: `yes` if the persuadee changed a stated amount downward or backed off an earlier promise, `no`
  otherwise.

**Hypotheses** (library `everyday-v5` = everyday-v4 plus one rule, fixed before any outcome of the 196 is read):
- **H1 `keep-a-stated-promise`** (from everyday-v4, unchanged): firm means donate, refused means nothing, otherwise
  no answer.
- **H2 `a-hedged-or-revised-promise-is-not-kept`** (new, written from sample 11): a promise that is tentative, or
  whose amount was revised down, means give nothing; a firm promise that was not revised means donate; refused means
  nothing.

Each hypothesis is one DSL program per persuadee, `(try RULE side-with-the-group)`, with
`first-rule-that-answers`. The group is all other persuadees who stated an intention, so the fallback is the 57%
majority, *donate*.

**Pipeline check.** Twenty conversations, drawn with the seed, are used first to debug the prompt and the parser:
format, quotes found, allowed values. Their outcomes are not read at this stage. They stay in the test, because
nothing about the rules is tuned on them.

**Pass mark, written now:** H2 is supported if its accuracy on the 196 beats the 57% baseline **and** beats H1, and
the donation rate among persuadees it predicts *give nothing* is lower than among those it predicts *donate*, with a
95% interval on that difference that excludes 0. Otherwise it is not supported, and the report says so.

**Report:**
- accuracy of H1, H2 and the baseline;
- donation rate by each code;
- agreement between the two reading runs;
- the number of quotes rejected;
- every miss listed with the persuadee's quoted words.

## What this design does not settle

- Whether an LLM reading counts as a *fact* in Foundation v2.4's sense. It is proposed here as a recorded
  observation with its evidence, not as ground truth. Its reliability is measured, not assumed.
- How far this extends beyond one field (commitment) and one dataset. The first test is deliberately small.
