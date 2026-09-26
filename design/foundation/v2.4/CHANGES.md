# Foundation v2.4: the main reasoning task is search, not estimation

2026-09-25 · supersedes [v2.3](../../../FOUNDATION-v2.3.md) · snapshot [v2.4](../../../FOUNDATION-v2.4.md)

## User-defined change

"The main reasoning task is searching under uncertainty, not estimation. What's the difference?
Searching means the program tries to find a combination which already exists in the problem space.
For example, 'a cheap car', instead of guessing its meaning directly, the program need to explore
the persona's information, the group/population information, find related facts and rules, then
come up with something which satisfies all the constraints. The searching is the reasoning here."

## Changes from v2.3

| Topic | v2.3 | v2.4 |
|---|---|---|
| Main reasoning task | Estimate values for vague terms (common sense first), correct them later | Search the problem space for a combination satisfying every constraint |
| Meaning of a vague term | Assigned up front by an estimate | The result of the search: whatever the found combination makes it |
| Population information | Source of a common-sense guess | A fact found during search, used by a library rule |
| Problem space | Stated facts, library rules, estimates | Person information, group and population information, library rules, options |
| Record of reasoning | Estimate sources and their corrections | The search trace: what was tried, in which order, and what rejected each combination |
| When nothing fits | The estimate is fitted to the choice and counted | "No path found", with the blocking constraint and the missing piece named |
| Quality | Facts used, estimate sources, rule fit, correctability | Specificity (person over group over general), coverage, rule fit, economy, correctability |
| Language work | Estimate form, reason weighing, revision | Problem-space representation, vague terms as constraints, a search operation with trace, reason weighing, rerun on new facts |

Kept: scope (the DSL for uncertainty, Racket for exact numbers); combinations only of existing
facts and library rules (v2.2); working backward from the choice (v2.0); a good answer as one
reasonable path, not the person's actual thought.

## Evidence

The worked example (a cheap car) is illustrative; its figures are not data. The DSL v0.2 run of
the phone sentence is in [v2.3](../v2.3/phone-v0.2.dsl). No new experiment was run.

## Alignment still needed

`EVALUATION.md` and `DESIGN.md` follow v2.2. No notebook, inventory, runtime, grammar, data or
experiment file was changed.
