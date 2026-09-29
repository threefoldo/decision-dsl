# functional-v0.1 · Milestone 1: the pipeline and shared library hold up on unseen conversations

Written 2026-09-28, when Norman said "continue optimizing without asking or stopping, until reach a major
milestone". It fixes the stopping point before the work, so the target cannot move with the results. No outcome is
read at any point.

## The milestone

On **two consecutive fresh pilots** (20 conversations each, none read before, two-phase extraction, the library
frozen before each run):

| # | Criterion | Why |
|---|---|---|
| 1 | every record passes every check (quotes, predicates, provenance, phase boundary) | extraction is mechanical enough to trust |
| 2 | ≥ 90% of the conversations with a statement of the choice are **explained**: some chain agrees with the statement | the shared rules can account for what people say they do |
| 3 | ≥ 75% of explained conversations have an agreeing chain that **assumes no hypothesis** | explanations rest on what the words state, not on open readings |
| 4 | no gap raised in ≥ 3 conversations of the pooled records is left without a candidate (adopted or rejected with a reason) | library maintenance keeps up with what extraction finds |
| 5 | gaps per conversation do not rise from one pilot to the next | the library is converging, not just growing |

When both pilots meet all five criteria, the milestone is reached. The work then stops for Norman's review, with a
notebook that shows the library, one conversation end to end, and the numbers.

## How the work proceeds until then

- **Libraries.** New versions follow `decision-library-update` (recurrence ≥ 3, general, `elsewhere`, traces,
  checks, a review document, a changelog). Under Norman's standing instruction, versions are released without
  waiting for his approval. Each changelog entry says "released under standing instruction; review pending", so
  every one can be reviewed and reverted later.
- **Extraction** follows the skills as they stand. A change to them is recorded in the pilot's README before the
  pilot runs.
- **No outcome is read,** and no statement of the choice is used as a fact.
