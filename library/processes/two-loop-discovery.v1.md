# Process Model: Two-Loop Discovery (`process-two-loop-discovery`, v1)

> Historical workflow. Paths and commands below refer to Git revision `0d5be88`. See the [current Lean workflow](../../library/catalog.v1.md).

Governing design: `design/functional-v0.6/DESIGN.md` and `design/functional-v0.6/STAGES.md`.

## Purpose

Discover executable concepts and plausible reasoning rules from frozen decision evidence through two closed, independently gated loops so representation defects are repaired before rule search and ungrounded target-matching rules are rejected.

## Steps

1. **Initialize frozen run** (`cycle-controller`, `cycle.py init`)
   - **Reads:** `source-case`, vocabulary, primitive/rule config, optional prior `theory-library`.
   - **Writes:** Immutable run directory with hashed `inputs/` snapshots.
2. **Extract observations** (`decision-observation-stage`)
   - **Reads:** Frozen `source-case` snapshot and observation vocabulary.
   - **Writes:** `observation-store` (observations, evidence spans, unknowns, separated targets).
   - **Wait / Gate:** Must finish without dropping stated constraints or leaking targets into premises.
3. **Synthesize executable concepts** (`decision-concept-stage` + `concept-synthesis` / `typed-constructors`)
   - **Reads:** `observation-store`, pinned primitives, search bounds, optional pinned `theory-library`.
   - **Writes:** `concept-synthesis` (connected compositions, aliases, evaluations, unvisited space).
4. **Representation review gate** (`decision-evaluation-stage`, phase=`representation`)
   - **Reads:** Frozen `source-case`, `observation-store`, `concept-synthesis` (proposal split only; protected checks excluded).
   - **Writes:** `representation-review`.
   - **Routing:**
     - `source_fidelity` / `uncertainty` defect -> return to Step 2 (`decision-observation-stage`).
     - `semantic_coverage` / `concept_meaning` defect -> return to Step 3 (`decision-concept-stage`).
     - All 4 checks `pass` -> advance to Step 5.
     - Source-absent information or unsupported operator -> terminal `unresolved` disposition (manager).
5. **Construct rules & search reasoning programs** (`decision-rule-stage` + `rule-search` / `typed-constructors`)
   - **Reads:** Fixed reviewed `observation-store`, `concept-synthesis`, declared rule templates, optional prior `theory-library` rules as hypotheses.
   - **Writes:** `rule-search` (proof DAGs, rival conclusions, post-inference target checks).
6. **Explanation review gate** (`decision-evaluation-stage`, phase=`explanation`)
   - **Reads:** Frozen `source-case`, reviewed representation, `rule-search`, and protected checks (disposition-only).
   - **Writes:** `explanation-review`, optional scoped `theory-library` admissions, and terminal `discovery-run` summary.
   - **Routing:**
     - Rule/composition defect (proposal basis) -> return to Step 5 (reusing unchanged representation).
     - Missing distinction (proposal basis) -> return to Step 3 (invalidates representation and rules).
     - Source defect (proposal basis) -> return to Step 2.
     - All 5 checks `pass` -> admit qualifying scoped entries to `theory-library` and conclude run.
     - No source-supported revision or budget exhausted -> conclude cleanly as `unresolved` or `budget_exhausted`.

## Verification

- Structural & handoff invariants verified by `check-stages` (10), `check-cycle` (29), `check-constructors` (12), `check-synthesis` (17), and `check-search` (14) — 82 automated checks total.
- Semantic adequacy and explanatory plausibility judged by fresh independent review contexts; receipt hashes verify identity only, not semantic truth.
