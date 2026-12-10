# Staged discovery 01: completed bounded reconstruction run

On 2026-10-02, four separate agents completed observation, executable concept enumeration, rule construction, and independent evaluation twice. Each pass pinned its inputs, instructions and upstream artifacts; all eight completed attempts have immutable hash receipts. One source defect was routed back to observation, fixed there, and followed by fresh downstream execution. The cycle used its declared two-iteration budget.

## Results

- **Observation:** 20 proposal conversations, 412 turns, 678 records (349 typed, 329 plain), 491 distinct evidence spans, 47 separate chronological choice targets, and ten inactive vocabulary proposals.
- **Concept:** 100 bodies (67 aliases and 33 compositions), each evaluated on all 20 cases. The same-topic question/answer join and its ordered variant have bindings in nine distinct cases. These are evidence relations, not satisfaction, motivation, or accepted shared concepts. Search reached its cap and only built depth-one observation compositions; proof-subgraph mining and hierarchical/aggregate discovery were not implemented.
- **Rule:** 60 candidates, 14 rejected before scoring, and 46 seed-relative diagnostics. Scoped target-conditioned reconstruction stays **9/17**. No candidate adds reachable options or reconstruction coverage; **no new rule was admitted**. Three proposal cases have no usable native current-task target. Raw rivals and absence defaults remain visible.
- **Feedback:** evaluation found that “around $1 to $2” in other-speaker turn 19 of case 18083 had been narrowed to `(claims-amount other 1)`. Observation r0002 replaces it with a plain approximate-range observation. Both endpoints, approximation, speaker and hypothetical modality survive; the observation skill is now 1.1. The other 677 records and all 47 targets are unchanged. This qualified scalar was already excluded from execution, so stable runtime output is expected.
- **Independent replay:** the evaluator confirmed all 2,000 concept/case binding values and found canonical equality across 9,400 freshly replayed result artifacts between the two passes. Shared runtime and all five live libraries match the pre-run hashes.

## Historical encoding diagnostics

These two check sets were already used in v0.6 development. The names `validate` and `test` identify runner splits, not unseen validation. “Matching chains” is a retrospective diagnostic among executable cases with a scoped native target. It does not establish source-valid accuracy, actual reasoning, completed donations, or independent prediction.

| Split | Encoding | Executable / declared | Matching chains / native target cases |
|---|---|---:|---:|
| Proposal | Current observation snapshot | 20/20 | 9/17 |
| Historical validate | Original legacy | 13/20 | 7/9 |
| Historical validate | Documented packaging transport | 19/20 | 10/13 |
| Historical test | Original legacy | 14/20 | 10/10 |
| Historical test | Documented packaging transport | 20/20 | 14/14 |

The original 13 baseline encoding rejections are preserved. Packaging transport expands generic positive donation into native alternatives only where source scope supports it; it does not repair legacy semantics. Case 17634's uncertain event remains unavailable. Transport counts must not be credited as learned rule gains. Independent prediction is unavailable because target-masked evidence and an answer-blind selection procedure were not supplied.

## Architectural consequence

The feedback loop repaired source meaning without adjusting concepts or rules to manufacture a result. Separate immutable attempts made the downstream invariance testable. The experiment also exposed limits in the frozen seeds and runtime: cancelled monthly giving is not a blanket refusal of the current gift, a feeling is not a commitment, missing time is not turn zero, and absence defaults are not personal affordability evidence. These findings stay unresolved manager dispositions. Changing those boundaries requires a new pinned run; nothing is promoted from this run.

See the [executable learning notebook](../../07_staged_discovery.ipynb), [machine-readable report](run-report.json), [feedback dispositions](feedback-dispositions.json), and [final independent evaluation](stages/evaluation/r0002/output/README.md). Each stage's numbered output includes its generator, commands, provenance, candidates, raw results and `result.json`; reruns create new attempts rather than overwrite prior artifacts.
