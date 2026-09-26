# Foundation v2.0: direction change and document alignment

2026-09-25 · predecessor checkpoint `7c05eb551b8c7f04258387e810beafe3411bd218`

## User-defined change

Start with context and a selection and work backward to a plausible process: what concepts were
considered and what rules were used. Generate a DSL program that recreates the proposed process
through forward execution.

The [new foundation](../../../FOUNDATION-v2.0.md) records this as the primary task. The claim is
one plausible process compatible with the observation, not identification of the actual process.
The preceding commit preserves the earlier project state.

## Changes from v1.0

| Topic | v1.0 | v2.0 |
|---|---|---|
| Immediate objective | Preserve and execute meaning supplied by text | Construct an executable reasoning hypothesis from context and selection |
| Missing reasoning | Keep it absent from source representation | Keep it absent from evidence; propose it explicitly in the candidate |
| Selection during construction | Kept separate from deriving supplied reasoning; R01 withheld it from synthesis | Deliberately available as a construction constraint |
| Selection during execution | Follows represented reasoning | Follows hypothesized reasoning without the target answer as an input |
| Main evaluation | Source fidelity and representation coverage | Context compatibility, assumptions, execution, plausibility and distinguishing behavior |
| Literature | Complete representation coverage as the acceptance target | Existing theoretical boundary and resource for concepts, rules, cases and constraints |
| Initial milestone | Broad framework coverage before individual applications | A bounded set of provisional executable process hypotheses |
| Meaning review | Recover the source account | Recover the proposed process, then assess compatibility with the source |

Compression, operational concept meanings, shared semantics, traceability and debugging remain
central. The source collection remains `local-literature-v1`. This documentation release creates
no new data sample, grammar version or experimental result.

## Document alignment

`FOUNDATION.md` mirrors the immutable v2.0 snapshot. `README.md`, `DESIGN.md`, `EVALUATION.md`
and the version register now introduce reconstruction. The reference-library index explains the
new role of the literature inventory. Earlier perspectives, strategy and framework notes are
labeled as historical where their priority language would otherwise conflict with the pivot.
V1.0-specific anchor links point to the frozen foundation. The imported operating model remains
subordinate to the active foundation.

All existing notebooks, source files, inventories, runtime files, samples and versioned experiment
directories are preserved. R01's answer-blind synthesis rule is not relaxed retroactively. New
rounds explicitly declare their v2.0 construction boundary.

The old evaluation manifest pins root `EVALUATION.md`, whose current role changes with this release.
Its old contents remain in checkpoint `7c05eb5`. That checkpoint already records a changed
`EVALUATION-REVIEW.md`. Preserve those manifest hashes and audit results rather than rewriting
historical evidence to make the new workspace look like the old release.

## Open decisions

The candidate-process search space, detailed plausibility rubric, complexity preference, permitted
hypothetical context, initial case set and additional evidence are not yet frozen. Specify them in
a bounded round before claiming benchmark results. One candidate may be a first deliverable without
disguising the existence of other compatible explanations.

The [manifest](MANIFEST.json) pins the new foundation and active guidance. The
[verification record](VERIFICATION.json) checks consistency, local links and preservation. It does
not certify a generated process or report a DSL evaluation.
