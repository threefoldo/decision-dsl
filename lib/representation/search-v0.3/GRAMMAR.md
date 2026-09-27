# Decision search DSL · grammar v0.3

**2026-09-27 · under [Foundation v2.4](../../../FOUNDATION-v2.4.md).** v0.3 is
[grammar v0.2](../search-v0.2/GRAMMAR.md) with one added operation, prepared for verification batch 02:

| Operation | Meaning |
|---|---|
| `(earliest LIST)` | The first element of a list, or no answer if the list is empty. It is the counterpart of `(latest LIST)`. |

Everything else (program clauses, search, `explain`, answer policies, library forms, checks) is v0.2 unchanged,
with one clarification. When two rules replay earlier trials equally well, `the-rule-that-best-replays` takes the
one listed first in `try`, as v0.2 already did. The program's note now names the tied rules, so the tie is not
hidden.
On the ten batch-01 programs, v0.3 gives the same answers as v0.2 for all 100 rule answers and every program
answer.

## Library everyday-v3

`library/everyday-v3.dsl` is everyday-v2 plus rules and meanings written from batch 01's misses. They were fixed
on 2026-09-27, before any batch-02 sample was drawn:

| Addition | From which batch-01 miss |
|---|---|
| `odd-on-a-salient-feature`, with meanings `salient-features` (edible, living, powered, in that order) and `alone-on` | Sample 03: the pick was the one object that differed on a single salient feature, such as the only food |
| `keep-to-the-same-deck` | Sample 04: the participant stayed with one deck even after a large loss |
| `try-the-least-tried-deck` | Sample 05: the participant switched decks after gains |
| `keep-a-stated-promise` | Batch 01 had no stated reasons; batch 02 adds donation decisions with the person's own words |

These rules were shaped by batch 01's outcomes, so any success on batch 01 counts for nothing. Batch 02 tests
them.
