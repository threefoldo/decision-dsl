# DecisionDSL Artifact Requirements (Release r1)

Each domain artifact type in `releases/types.v1.yaml` specifies its requirements and how each requirement is decided (`form`, `script`, `record`, or `reader`).

## `source-case` (`SC-1`)

- **SC-1.1 (form):** Contains a unique `id`, source provenance, `evidence_class`, and raw evidence turns/fields.
- **SC-1.2 (form):** Separates `targets` (observed choices) from context premises so target-blind inference can be enforced.
- **SC-1.3 (record):** Frozen and content-hashed inside a run's `inputs/source/` snapshot before observation starts.

## `observation-store` (`OS-1`)

- **OS-1.1 (form):** Every observation carries an ID, source span locator, actor/entity bindings, semantic kind, modality, and timing fields.
- **OS-1.2 (script):** Preserves source fields without forging `concept` computational origin (`constructors.py` projection contract).
- **OS-1.3 (reader):** Independent representation review confirms `source_fidelity`, `semantic_coverage`, and `uncertainty` (absent facts kept as explicit unknowns rather than zeros or denials).

## `concept-synthesis` (`CS-1`)

- **CS-1.1 (script):** Generated exclusively by declared executable typed synthesis (`synthesis.py`), never hand-invented in prose by an LLM.
- **CS-1.2 (form):** Indexes aliases separately from compositions, pins primitive vocabulary and budget bounds, and reports unvisited ground sets and stop reason.
- **CS-1.3 (reader):** Independent representation review verifies each candidate's operational meaning against its execution bindings independently of its name.

## `representation-review` (`RV-1`)

- **RV-1.1 (form):** Reports `pass`, `fail`, or `unknown` for `source_fidelity`, `semantic_coverage`, `concept_meaning`, and `uncertainty`, each with hashed evidence references and locators.
- **RV-1.2 (record):** Invoked in a fresh review context without reading protected check splits; blocks transition to rule search unless all four required checks pass.

## `rule-search` (`RS-1`)

- **RS-1.1 (script):** Produced by declared executable search (`search.py` or pinned Racket runtime) over reviewed observations and concepts without reading targets during inference.
- **RS-1.2 (form):** Retains positive proof DAGs, rival scoped conclusions, assumptions, unsupported-operation reports, and post-inference target checks.

## `explanation-review` (`EV-1`)

- **EV-1.1 (form):** Reports `pass`, `fail`, or `unknown` for `intermediate_grounding`, `executable_validity`, `applicability`, `reconstruction`, and `counterexamples`, with hashed evidence references.
- **EV-1.2 (reader):** Confirms intermediate claims are source-grounded and that a matching choice alone never passes unsupported intermediate reasoning.
- **EV-1.3 (record):** Routes proposal-grounded defects to the earliest defective stage (`observation`, `concept`, or `rule`); protected-check findings remain dispositions.

## `theory-library` (`TL-1`)

- **TL-1.1 (form):** Each admitted entry records executable definition, dependency hashes, scope, supporting cases, counterexamples, and independent gate receipts.
- **TL-1.2 (script):** Exact duplicate definitions are deduplicated; pinned reuse preserves prior IDs and scopes and re-evaluates freshly against current evidence.

## `discovery-run` (`DR-1`)

- **DR-1.1 (record):** Immutable stage/review receipts, hashed input snapshots, attempt counts, worker cost metrics, and explicit terminal disposition (`complete`, `unresolved`, or `budget_exhausted`).
- **DR-1.2 (script):** Passes `cycle.py status` integrity checks with no out-of-order or stale-dependency transitions.

## `dsl-program` (`DP-1`)

- **DP-1.1 (script):** Executes forward cleanly under its declared Racket runtime (`lib/representation/`) returning both selection/disposition and trace.
- **DP-1.2 (reader):** Every rule and parameter traces to a declared library version or supplied preference packet without hidden constant-answer shortcuts.
