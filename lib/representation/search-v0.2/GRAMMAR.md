# Decision search DSL · grammar v0.2

**2026-09-27 · under [Foundation v2.4](../../../FOUNDATION-v2.4.md).** v0.2 adds **search** to
[grammar v0.1](../search-v0.1/GRAMMAR.md). A program still states a decision, but it now also declares a
**search space**:
- the rules it may try;
- the groups whose information it may use;
- alternative readings of its vague words, most specific first.

`(explain NAME (observed …))` then runs every candidate in that space and reports which ones reach the choice
that was actually made, which options any candidate could reach, and "no path" when none reaches it. The
interpreter (`search.rkt`) contains no rule. v0.1 and DSL v0.2 are unchanged.

```sh
racket lib/representation/search-v0.2/run.rkt < program.dsl
# stdin: one (decision ...) to predict; or (decision ...) followed by (explain NAME (observed ...)) to search
```

## Search in one example

Maya: *"I need a cheap car to get to work. We have two kids."* She bought the compact. (Illustrative figures, from
the [search-v2.4 notebooks](../../../learning/notebooks/decision-dsl/search-v2.4/README.md); the full program is
`examples/cheap-car.dsl`.)

```racket
(decision cheap-car
  (uses everyday-v2)
  (options suv minivan compact sedan)
  (person (household-size 4) (commute daily) (income-bracket "50-60k"))
  (thing compact (price 9000) (seats 5) (running-cost low))
  …
  (group "households earning 50-60k who bought a car last year" (by income-bracket) (typical-price 14000))
  (population (typical-price 20000))
  (reads (cheap o) as (at-most (the price of o) (the budget of person)))            ; her own words: most specific
  (reads (cheap o) as (at-most (the price of o) (the typical-price of the-group)))  ; her group
  (reads (cheap o) as (at-most (the price of o) (the typical-price of population))) ; everyone
  (try meet-the-needs-then-lowest-running-cost)
  (answer-with (first-candidate-that-answers))
  (predict once))

(explain cheap-car (observed compact))
```

| Candidate: reading of "cheap" | Result |
|---|---|
| her budget | **unavailable: needs the budget of person**. She named none. |
| her group's typical price, \$14k | compact: cheap cars that seat four are the minivan and the compact; the compact runs cheapest |
| the population's typical price, \$20k | compact |

- **Explaining the compact:** 2 of 3 candidates reach it, the group reading first. A prediction made without
  seeing the choice (`first-candidate-that-answers`) also gives the compact, by the group reading.
- **The SUV and the minivan:** no path; every candidate gives the compact.
- **After a new fact** (`(budget 10000)`): the person-level reading answers first.

These are the same results the Python sketch in the search-v2.4 notebooks produced.

## What is new in v0.2

| Addition | Form | Meaning |
|---|---|---|
| Alternative readings | several `(reads (WORD ARGS) as E)` for one word | Each is a candidate reading, **tried in the order written**: most specific first |
| Facts about a group | any `(FIELD VALUE)` in a `group` clause, such as `(typical-price 14000)` | Read with `(the FIELD of the-group)` |
| Written lists | `(list low medium high)` | A literal list of names, e.g. for `position-of` |
| Search | `(explain NAME (observed ANSWER …))` | Runs every candidate of the program named NAME and compares each with the observed answer. There is one answer per predicted decision. |
| Answer policy | `(first-candidate-that-answers)` | Predicts with the first candidate, in search order, that gives a single answer |
| Candidate status | `answers` · `tie between …` · `no answer` · `not applicable` · **`unavailable: needs …`** | A reading that needs data the program does not have is reported with the missing fact, not treated as a failure |

## Candidates and search order

A **candidate** combines:
- one rule from `try`;
- one group, when the rule (or a reading it uses) refers to `the-group` and there are several groups;
- one reading of each vague word the rule applies that the program reads in more than one way.

The interpreter finds what a rule depends on by reading its text, the meanings and measures it uses, and the
program's own readings.

**Search order is most specific first:**
1. groups defined by more fields before broader ones;
2. readings in the order written;
3. then the order of `try`.

This is Foundation v2.4's order: the person's information, then the group's, then the population's.

For each predicted decision, `explain` reports:
- **every candidate**, with its answer, status and trace: the scores compared and the values named;
- **the paths:** the candidates that reach the observed answer, in search order;
- **the reachable options:** those any candidate reaches. An option no candidate reaches cannot be explained in this
  space. A space where every option is reachable explains nothing.
- **the verdict:** `explained: K of N candidates reach X; first in search order: …`, or
  `no path: none of the N candidates reaches X; they give …`.

`explain` sees the observed answer and uses it only to compare. It never feeds the answer into a candidate. A
prediction is made with a separate `(decision …)` run, before the outcome is known.

## Everything from v0.1

The program clauses, operations, answer policies, library forms and checks are those of grammar v0.1:
- **Program clauses:** `uses`, `asks`, `options`, `person`, `thing`, `group`, `population`, `check`, `events`,
  `reads`, `try`, `answer-with`, `predict`.
- **Operations:** read, compare and calculate, collections, choose, scales and relations, conditions, composition.
- **Answer policies:** `first-rule-that-answers`, `agreeing-rules`, `the-rule-that-best-replays trials A to B`,
  `most-detailed-group-first reporting conflicts`, `if`.
- **Library forms:** `measure`, `meaning`, `rule` with `says`, `needs`, `answer`.
- **Checks:** every clause, operation, rule, policy and vague word is checked; anything unknown rejects the program.
  v0.2 also rejects an observed answer that is not an option, and an `explain` naming no known program.

## Checks run

- **Same predictions as v0.1.** On the ten batch-01 programs, v0.2 gives the same answer as v0.1 for all 100
  rule answers and for every program answer.
- **Search on batch 01.** `explain` runs on all ten samples. Examples:
  - sample 07: 1 of 4 candidates reaches Trump, the Southern-Protestant group;
  - sample 03: the croissant has no path, because the only candidate gives the railing;
  - card decks: each trial reports which of the three rules reaches the deck actually drawn.
- **Levels.** The cheap-car example reproduces the Python sketch: person reading unavailable, group reading first,
  no path for the SUV or the minivan, and the person reading first once a budget is stated.
- **Rejection.** A misspelled clause, an unknown policy, an observed answer that is not an option, and an `explain`
  of an unknown program are all rejected by name.

## Not in v0.2

- **Rule combinations.** A candidate uses one rule. Composing several rules (a requirement, then a preference, then
  a weighing rule) is done inside a library rule, not searched.
- **Hard and soft limits, and reasons for and against,** as first-class forms.
- **Sourced library entries.** `everyday-v2` is illustrative and not yet taken from the three books.
- **Revision.** A later fact replacing an earlier one is expressed by editing the program and running it again.
