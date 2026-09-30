# functional-v0.6: every event the words state, and the causes the person gives

2026-09-30. Norman, on 18704 in the v0.5 notebook: "At least one event missing in the program: 'cancelled the
monthly donation', 'because having a baby'."

## Where it was lost

Turn 8 of 18704: "I have that for monthly donation with them but I cancelled it at the moment since I just had a
baby and trying to save money for my baby."

| step | what it kept |
|---|---|
| evidence (step 2) | E8 and E9, with E9 described as "a monthly donation to this charity that was stopped" |
| functions (step 3) | F2 "past monthly donor", F3 "saving money for a new baby" |
| case knowledge (step 4) | `has-given-to` and `committed-elsewhere` only. The stopping and the baby became a **predicate gap**, because no predicate could state them |
| program | no stopped gift and no baby, and no link between them |

A gap never reaches the program, so the events were lost silently.

## What changed

- **Library `general-v12`:** adds the events `(stopped-giving person KIND)` and `(life-event person WHAT)`, for
  example `new-baby`, `income-loss` or `new-job`. No rule reads them yet: events are recorded whether or not a rule
  reads them. The domain and scenario layers are `giving-v5` and `pfg-donation-v5`.
- **Runtime `functional-v0.6`:** any item may carry `(because ATOM …)`, the cause the person gives in their own words.
  Each cause must itself be an item of the program. The output lists every link under `reasons`, and each chain
  shows the links on its facts. No rule reads a link yet. 40 tests pass; the new one is test 40.
- **Extraction (agent `decision-case-knowledge`, CASE.md):**
  - record every event the words state;
  - record the causes the person gives;
  - use every evidence item, or set it aside with a reason. The build checks this.

18704 now reads:

```racket
(events
  (event (has-given-to person helping-children-abroad) (words "I have that for monthly donation …") (evidence E8) (turn 8))
  (event (stopped-giving person helping-children-abroad) (words "…") (evidence E8) (turn 8)
         (because (life-event person new-baby) (committed-elsewhere person money)))
  (event (life-event person new-baby) (words "…") (evidence E8) (turn 8)))
(states
  (state (committed-elsewhere person money) (words "…") (evidence E8) (turn 8) (because (life-event person new-baby))))
```

## Step 4 redone for all 20 (`learning/notebooks/decision-dsl/functional-v0.6-case-rerun/`)

- Three `decision-case-knowledge` agents re-extracted step 4. One item was sent back: in 4405, "I would like to donate
  as well" is a want, not a statement.
- **Checks:** every record passes, and no evidence item is left unused or without a reason.
- **Counts:** 99 events (95 before) and 5 because-links.
- **New events:**
  - 18704: the gift stopped, and the new baby;
  - 14830: a loss of income, given as the cause of needing the pay for essentials;
  - 18083: a new job.
- Set-aside evidence is mostly the task setting, persuader turns whose answer is recorded elsewhere, and repeated
  words.

Notebook: `learning/notebooks/decision-dsl/functional-v0.6/01_current_implementation.ipynb`. Its §6 lists the six
changes that wait for Norman, each with the person's words, what the program does now, and the question.
