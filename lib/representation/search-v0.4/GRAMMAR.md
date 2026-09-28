# Decision search DSL · grammar v0.4

**2026-09-27 · under [Foundation v2.4](../../../FOUNDATION-v2.4.md).** v0.4 is
[grammar v0.3](../search-v0.3/GRAMMAR.md) revised after Codex's review of v0.2
([GRAMMAR-v0.2-REVIEW.md](../../../design/search-v2.4/GRAMMAR-v0.2-REVIEW.md)). The review found that the
interpreter let a program do things Foundation v2.4 forbids. The worst case: a program could write its own
meaning of a vague word, and so "explain" any choice. v0.1–v0.3 are kept unchanged, so that earlier results can
still be reproduced.

```sh
racket lib/representation/search-v0.4/run.rkt < program.dsl     # predict, or explain when the input ends with (explain ...)
python3 lib/representation/search-v0.4/tests/run_tests.py        # 14 conformance tests
```

## What the review found, and what v0.4 does instead

Each row is one of the review's probes. It is now a test in `tests/`, and all 14 tests pass.

| Review probe | v0.2 result | v0.4 result | Test |
|---|---|---|---|
| A program reads "cheap" as `(is o suv)` and observes the SUV | explained: 1 path | **rejected**: a program cannot write a reading | 01, 02 |
| Sample 08 without the median income | answered *more-or-less-satisfied* (the `otherwise` branch) | **unknown: needs the median-income of population**; explain: **unresolved** | 03 |
| Cheap car, with only the own-budget reading and no budget | no path | **unknown: needs the budget of person**; explain: **unresolved** | 04 |
| A misspelled operation in a branch that never runs | accepted | **rejected** before anything runs | 05, 06 |
| Mirror 20 on a 10/20/40 scale | 30, which is not an option | **20**: mirroring uses positions | 07 |
| A rule that computes a value outside the options | reported as an answer | **invalid: 30 is not an option** | 08 |
| Relation `nonsense` | treated as same-meaning | **rejected**: relation not declared in the library | 09 |
| Card events stored in reverse order | the trial-21 prediction changed | **same predictions**: events are sorted by `trial` | 10, 11 |
| Two events with the same trial number | not checked | **rejected** | 12 |
| Replay trials 21–30 while predicting 21–30 | accepted | **rejected**: replay must end before the first predicted trial | 13 |
| Checks declared `same-meaning-as` instead of `opposite-of` | same answer as before | the checks no longer count; the policy **falls back to the group** | 14 |

## Readings are selected, not written

In v0.3 a program wrote a reading as an expression:

```racket
(reads (cheap o) as (at-most (the price of o) (the typical-price of the-group)))
```

That let a program invent any meaning. In v0.4 the **library** lists the readings of each vague word, and each
reading has a name and a source:

```racket
(meaning (cheap o)
  (reading own-budget
    (source "Foundation v2.4, section 4: the person's own stated budget, the most specific level")
    (at-most (the price of o) (the budget of person)))
  (reading group-typical-price
    (source "Foundation v2.4, section 4: the typical price paid by the person's group")
    (at-most (the price of o) (the typical-price of the-group)))
  …)
```

A program only **selects** readings by name, most specific first:

```racket
(reads cheap as own-budget group-typical-price population-typical-price)
```

A reading may declare values the program chooses. The program supplies them as literal numbers or names, never as
expressions:

```racket
; library
(reading at-least-n-people-and-a-majority (given n share)
  (source "…")
  (both (at-least (the people of g) n) (more-than (largest share in g) share)))
; program
(reads most-people-like-me as (at-least-n-people-and-a-majority 30 0.5))
```

When a program selects nothing, the first reading listed in the library is used. A program has one `reads` clause
per word.

## Sources

Every `rule`, `reading` and `relation` in a library must have `(source "…")`; a library without one is rejected.
The source appears in the output next to each rule's result and each candidate's readings, so a reader can see
where each step of an explanation came from. Library **everyday-v4** has everyday-v3's rules unchanged. Its sources
state honestly that the entries are illustrative, and name the batch or the Foundation section each one was
written for. None is yet drawn from the three books.

## Missing evidence: `unknown`

Evidence the program needs but does not have is a value of its own, **unknown**. It carries the list of missing
facts, such as "the budget of person". It spreads through every operation:

- **Comparisons and arithmetic:** unknown in, unknown out.
- **`both`:** false if either side is false; otherwise unknown if either side is unknown.
- **`either`:** true if either side is true; otherwise unknown if either side is unknown.
- **`if`, `cond`:** an unknown condition makes the result unknown. No branch is taken, and `otherwise` is not
  reached.
- **Collections:** `those`, `count`, `total`, `average` are unknown if any element's test or value is unknown.
  `any` is true if some element passes; `none` is false if some element passes; otherwise unknown.
- **Choosing:** `(the option with the most …)` is unknown if any option's score is unknown.

The average of nothing (for example, a deck never drawn from) is **nothing**, a different value. It is not
missing evidence, and `the option with the most …` skips options scored nothing, as v0.3 did.

A rule's status is then one of:

| Status | Meaning |
|---|---|
| `answers` | one option |
| `tie between …` | several options score the same |
| `no answer` | the rule applies and decides nothing, e.g. a group that does not count as people like me |
| `not applicable` | a `needs` clause is false or empty, e.g. no earlier trial |
| `unknown: needs …` | evidence is missing, named |
| `invalid: X is not an option` | the rule computed something outside the options |

The library's `needs` clauses now list everything a rule uses. For example, `compare-income-with-the-middle`
needs the person's income, the median income and the list of brackets.

## Search verdicts

`explain` reports one of three outcomes for each decision:

| Outcome | When |
|---|---|
| **explained** | at least one candidate reaches the observed choice |
| **unresolved** | no evaluated candidate reaches it, and at least one candidate could not be evaluated (missing evidence, named) |
| **no path** | every candidate was evaluated, and none reaches it |

Each candidate is labelled either **the prediction's rule** or **alternative hypothesis**. A path found only by an
alternative hypothesis shows that the library and the evidence *can* produce the choice. It does not show that
the program predicted it.

v0.2's claim that "a space where every option is reachable explains nothing" is withdrawn. Reaching every option
means the search space does not tell the options apart. Whether the space is useful then depends on which
candidates reach which option, and on their sources.

## Other changes

- **Events** are sorted by the `ordered-by` field. An event without that field, or two events with the same
  value, reject the program. `(latest …)` and `(earliest …)` therefore mean latest and earliest in that order, not
  in file order.
- **Replay** (`the-rule-that-best-replays trials A to B`) must end before the first predicted trial.
- **Scales:** `(mirror X on the-scale)` returns the option at the mirrored *position*. `answered-as-opposites`
  compares positions, and holds only for a check declared `opposite-of`.
- **Relations** used in `thing` and `check` clauses must be declared in the library with `(relation NAME (source …))`.
  everyday-v4 declares `opposite-of` and `same-meaning-as`. `use-the-related-statement` gives no answer for any other
  relation.
- **Static checks:** every expression in the library (rule answers and `needs`, readings, measures) and in an `if`
  policy is checked before anything runs, branches that never run included: every operation must exist, and every
  measure and meaning must get the right number of values.
- **Traces:** each rule result and each candidate lists `uses`, every fact it looked up and its value (for
  example, `the typical-price of the-group = 14000`). It also lists the rule's `source` and every reading
  involved, including words read only one way, with their sources.
- **Groups in search:** a candidate varies the group only when the rule, under that candidate's readings, uses the
  group. In the cheap-car example the own-budget and population readings are no longer labelled with a group.
- **`first-rule-that-answers`** still moves past a rule whose result is unknown, as it moves past one with no
  answer. Its note now names each rule skipped for missing evidence, and what was missing.
- **`(uses \"path/to/library.dsl\")`:** a library may be named by a file path. The tests use this for two small
  test libraries.

## Checks run

- **Tests:** 14 of 14 pass (`tests/run_tests.py`).
- **Batch 01, programs-v0.4:** v0.4 gives the same answer as v0.2 on all 100 rule answers and on every program
  answer. The migration changed only `(uses everyday-v4)` and the two `reads` clauses, now selections by name.
  Search reaches the observed choice in the same 27 of 40 decisions, with the same candidate counts. The 13 others
  are all **no path**: every candidate was evaluated. None is unresolved.
- **Cheap car** (`examples/cheap-car.dsl`):
  - The compact is **explained**: 2 of 3 candidates reach it, the group reading first.
  - The SUV is **unresolved**, because the own-budget reading needs a budget Maya never stated. v0.2 said "no
    path".
  - With `(budget 10000)` added, the own-budget reading answers first.

## Not in v0.4

- The library is still illustrative. Its sources say where each entry came from; none cites the three books.
- A candidate still uses one rule. Rule combinations are written inside library rules.

## Known issues (found after batch 02; fix in the next version)

v0.4's interpreter is part of batch 02's frozen record, so it is not patched in place.

- **Display:** traces print exact shares to one decimal. 34 of 36 (0.944) shows as `0.9`. Answers are not affected.
- **Replay range:** `the-rule-that-best-replays trials A to B` does not reject a range with A greater than B. Such a
  range replays nothing, every rule scores 0, and the order of `try` decides.

A tutorial for this grammar is in
[learning/notebooks/decision-dsl/search-v0.4](../../../learning/notebooks/decision-dsl/search-v0.4/README.md).
