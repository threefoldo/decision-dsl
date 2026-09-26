# Foundation v2.1: checking a reconstructed program by its results

2026-09-25 · amends [v2.0](../../../FOUNDATION-v2.0.md) · snapshot [v2.1](../../../FOUNDATION-v2.1.md)

## User-defined change

"Forget the representation because it's hard to evaluate, let's reverse-engineer the reasoning
process using the DSL program directly, then just check the result to know if the program is
correct or not. The DSL program can use any facts, preferences or existing rules, only need to find
one combination from the context to the decision." — then: "write a new version first".

## Why v2.0 needed an amendment

v2.0 already adopted the reverse-engineering task. It treats a match on the case used to build the
program as fit only, and leaves the search space, the simplicity preference and the extra evidence
as open decisions. So it has no rule under which checking the result establishes correctness.

The evaluation pilot (2026-09-24) and a follow-up count supply that rule:

| Measurement | Result |
|---|---|
| TD-P195: programs of the pilot's one-comparison policy shape that choose the book's answer | 60 of 120 |
| … still right after 1 / 5 / 10 further cases with computed answers | 8 / 2 / 0 |
| TD-P195: program reaching the right answer through a coincidental premise | 1 (pilot probe w1) |
| TD-P08: book values reproduced but surviving deletion of their premise | 2 of 2 values |

The follow-up count enumerates that policy shape in Python rather than through the DSL interpreter.
The varied cases draw each rate uniformly from 1/20 to 19/20 (seed 1). The correct test is the one
with higher expected accuracy when choosing the more likely disease after the result.

## Changes from v2.0

| Topic | v2.0 | v2.1 |
|---|---|---|
| What establishes correctness | Not defined; several separate assessments | Reproducing selections in a check set never seen during construction |
| Match on the build case | Reconstruction fit | Unchanged: fit only |
| Search freedom | Open | Any combination of context facts, preferences, library or hypothesized rules, within a declared program family |
| Trivial matches | Excluded in principle | Four rules: declared inputs only, declared family with fit count, prefer simpler, beat two baselines |
| Plausibility, perturbation, readability, back-translation | Assessments of progress | Diagnostics; used to choose between programs that tie on the check set |
| Single decisions with no further decisions | Direct reconstruction targets | Fit and hypothesis only; used for library and language testing |
| First milestone | Bounded set of process hypotheses | One Psych-101 task: build on early trials, check on later trials, per participant |

## Kept from v2.0

The four element statuses, forward execution without the answer as input, the trace, the rule that
a program is a hypothesis rather than the actor's actual process, operational concept meanings,
the literature's role as a library, the source scope, the DSL version, and the independence of
earlier work and its verdicts.

## Alignment still needed

`EVALUATION.md` and `DESIGN.md` were aligned to v2.0 by another session on the same day. They still
describe v2.0's assessment list, and should be updated to v2.1's order: check-set results first,
then execution with premise deletion, context compatibility and stated hypotheses. This release
does not edit them. No notebook, inventory, runtime, grammar, data or experiment file was changed.
