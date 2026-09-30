# functional-v0.5: case knowledge by kind, in the program and in the extraction

2026-09-30. Norman, on the v0.4 notebook:

> The display of conversations is not easy to read. The extraction still contains only category, "fact", that make
> further operations difficult.

## What changed

**Before (v0.4):** every item was a `fact`, and its kind was a label.

```racket
(facts
  (fact (moves-action-later person donate-a-little) (words "Maybe, not right now.") (evidence E12) (turn 10))
  (fact (has-given-to person helping-children-abroad) (words "I have that for monthly donation …") (evidence E8) (turn 8)))
(targets (target donate-a-little (words "okay lets do $1.") (evidence E14) (turn 12)))
```

**Now (v0.5):** one section per kind, and each item is written as its kind.

```racket
(events
  (event (has-given-to person helping-children-abroad) (words "I have that for monthly donation …") (evidence E8) (turn 8)))
(preferences
  (preference (moves-action-later person donate-a-little) (words "Maybe, not right now.") (evidence E12) (turn 10)))
(statements
  (choice donate-a-little (words "okay lets do $1.") (evidence E14) (turn 12)))
```

- The kinds are **events, states, beliefs, preferences, habits, biases**. The runtime rejects an item written as
  the wrong kind, and rejects the v0.4 `(facts …)` and `(targets …)`.
- **Statements** are `(choice …)` and `(approval …)`, together in `(statements …)`.
- **World facts** particular to one decision go in `(world …)`.
- **The extraction record** (agent `decision-case-knowledge`) has one list per kind, the same as the program:
  `events`, `states`, `beliefs`, `preferences`, `habits`, `biases`, plus
  `statements: {choice, approval}`. There is no single `facts` list with a category label.
- **The display** shows a conversation as a table with one row per turn: the persuader's words in one column, and
  the persuadee's in the other.

What the kinds are for: an operation can select or change one kind without reading labels. For example, it can keep
every event fixed and change a preference, or list what the person believes.

The rules, the libraries (`general-v11`, `giving-v4`, `pfg-donation-v4`) and the search are unchanged.

## Checks

- **Conformance:** 39 tests pass. They are v0.4's 38 in the new syntax, plus test 39: an item written as the wrong
  kind is rejected, and so is `(facts …)`.
- **The agents pilot's 20 records,** converted mechanically to the new format
  (`learning/notebooks/decision-dsl/functional-v0.5/build.py`). They give the **same chains in 20 of 20** as under
  v0.4.
- **Notebook:** `learning/notebooks/decision-dsl/functional-v0.5/01_current_implementation.ipynb`.
