# Two-loop execution protocol

Instruction protocol version 2.2, 2026-10-04; controller state remains version 2.0. Read this for `cycle.py`; the shared handoff schema and legacy `stages.py` protocol remain available. Start a new directory, never migrate a frozen historical run. The four agents remain observation, concept, rule and evaluation; evaluation has representation and explanation phases. `request.stage` selects the stage skill; `request.phase` distinguishes the two evaluator jobs.

## Configuration and dispatch

Use the legacy input/split configuration plus positive integer bounds `max_iterations`, `max_dispatches`, and `worker_timeout_seconds`. `max_iterations` limits attempts for each construction stage and representation review; partial work also consumes an attempt. Optional `workers` maps `observation`, `concept`, `rule`, `representation`, and `explanation` to nonempty argv lists. Each list must include `{request}`; `{stage}` and `{phase}` are optional placeholders. Commands execute without a shell, from the run directory. Prefer absolute executable/script paths. The request records the actual worker invocation and its frozen inputs. No credentials or API client are assumed.

```json
"bounds": {"max_iterations": 3, "max_dispatches": 24, "worker_timeout_seconds": 120},
"workers": {
  "observation": ["/path/to/agent-worker", "observation", "{request}"],
  "concept": ["/path/to/agent-worker", "concept", "{request}"],
  "rule": ["/path/to/agent-worker", "rule", "{request}"],
  "representation": ["/path/to/independent-reviewer", "representation", "{request}"],
  "explanation": ["/path/to/independent-reviewer", "explanation", "{request}"]
}
```

`init RUN --config CONFIG` pins inputs. `next RUN` returns the current request or creates the next one. `complete RUN` verifies and freezes the pending output, applies the gate, and routes feedback. `run RUN` dispatches configured workers until completion, unresolved evidence, invalid output, worker failure or budget exhaustion. `status RUN` reports progress and costs without dispatching work. Agent tools may implement the same `next`/`complete` interface without subprocess workers.

Use `next` → worker → `complete` repeatedly for agent-tool dispatch, or let `run` drive the configured workers. Do not call the legacy runner's `start`, `finish`, `feedback`, or `update-input` commands as this controller's public interface. Feedback lives in worker results and is routed automatically. A changed input set, mode, split, bound, or stage contract requires a fresh cycle with a recorded parent and rationale; preserve earlier receipts and runs. Contract changes intentionally make live reuse stale. Archived notebook implementations retain their original instructions and hashes.

An interrupted worker request remains pending. A completed receipt is never reopened. All outputs, input/contract hashes and prior attempts remain auditable. Unchanged completed stages are reused. A representation review is reused only when its complete dependency fingerprint remains identical. New source, concept or contract content invalidates its consumers; unrelated rule revisions do not re-extract observations.

Incomplete construction work may explicitly declare `payload.retryable: true` and nonempty `payload.remaining_work`. The controller starts a new bounded attempt. Missing evidence and unsupported required capabilities do not become retryable merely because the stage is partial. Worker failure or malformed output preserves the pending request; `run --retry` explicitly retries that request within the dispatch budget.

Reviews use a fresh context and original evidence. If independent review is unavailable, label self-review as such and omit independently justified theory admission. A reviewer string and gate structure do not verify actual independence. Harness fixtures may supply synthetic judgments only when reported as controls.

## Executable JSON constructor backend

`scripts/constructors.py REQUEST` supplies the concept and rule workers. It executes the typed synthesis/search helpers directly; extraction and independent reviews still use configured agent/backend workers. Vocabulary supplies one JSON `schema`. Observation output supplies `payload.semantic_store`, a relative JSON artifact containing `cases`, `observations`, `evidence_records` and separate `targets`, using the synthesis helper's documented format. Concept construction removes targets from synthesis input. Generated concepts have a registry definition and evidence-bearing evaluated bindings.

Raw observations use `semantic_kind` for source categories such as action, state or statement. Search facts use `kind` only for computational origin (`observation` or `concept`). Constructor `json-constructors-2` copies observed records into facts with `kind: observation`; legacy semantic `kind` values move to `semantic_kind`. Source atoms, IDs, evidence, qualifications and original records are unchanged. Conflicting explicit/legacy semantic labels or raw observations claiming concept origin fail rather than losing metadata or forging provenance.

Seeds supply JSON `templates` in the rule helper's format. Operator JSON may provide `concept_slots: {template_id: {slot_name: [argument_type, ...]}}` to fill an already declared template slot with generated composition IDs of that exact type signature. Type compatibility enumerates a hypothesis; independent review still determines whether its meaning justifies the head. Unknown concept values never become positive premises. Request bounds may include `synthesis` and `rule_search` objects for the helpers' declared settings. Default helper bounds are recorded with pinned implementation versions when omitted.

Prior concepts may be supplied as JSON `concepts`, and prior rules as JSON `templates`. Alternatively, pin a previous run's `theory.json` as a `concepts` or `seeds` input. The constructor accepts its `tested-scoped` entries of the corresponding kind, preserves their original IDs and reviewed scopes, and re-evaluates prior concepts against the current observations. Prior rules enter the current search as hypotheses. Previous scopes and reviews do not satisfy either current gate; unreviewed registry entries are rejected.

This backend supports Boolean connected compositions, explicit linked temporal evidence in concept evaluation, prior concept dependencies, declared positive rule templates and bounded proof DAG search. It rejects unsupported operations rather than guessing. It is a separate executable JSON adapter; existing DSL libraries require an explicit constructor backend/translation and the Racket runtime is not silently changed.

## Representation review

After observation and concept complete, `next` creates a fresh evaluation request with `phase: representation`, proposal source inputs and frozen observation/concept outputs. It excludes `checks`, rule outputs and protected check sources. The independent evaluator returns the usual result envelope with `stage: evaluation` and this additional payload:

```json
"gate": {
  "phase": "representation",
  "reviewer": "fresh-evaluation-worker",
  "checks": {
    "source_fidelity": {"status": "pass", "evidence": [{"path": "/frozen/source.jsonl", "sha256": "...", "locator": "case-a turn 3"}]},
    "semantic_coverage": {"status": "pass", "evidence": ["..."]},
    "concept_meaning": {"status": "pass", "evidence": ["..."]},
    "uncertainty": {"status": "pass", "evidence": ["..."]}
  }
}
```

Each evidence element is an object with an absolute frozen `path`, matching SHA256 and nonempty `locator`; the illustrative `"..."` strings must be replaced with objects. Gate citations may name pinned external inputs or frozen upstream output files only. Readable contract snapshots and the reviewer's own generated audit files are not admissible gate evidence. Every check has status `pass`, `fail` or `unknown`. Source fidelity must cite original source evidence. A complete stage status alone never opens a loop gate. Passing requires all required checks pass. Failed or unknown checks need grounded feedback or end unresolved.

## Explanation review

Only a passed representation review permits rule construction. The final ordinary evaluation request has `phase: explanation`. Its gate requires `intermediate_grounding`, `executable_validity`, `applicability`, `reconstruction`, and `counterexamples` with the same evidence/status format. Intermediate grounding must cite original source evidence. Competing explanations and unknowns remain available. Prediction needs explicitly masked inputs; retrospective target matching cannot be labelled independent prediction.

## Feedback and bounded revision

Feedback `evidence` is a list of string paths/locators, unlike the hashed objects required in gate checks. Review feedback follows the shared feedback schema and adds `basis: proposal | validate | test`. Only proposal feedback can revise construction in the current run. Representation review may target observation, concept or manager; it cannot repair a nonexistent rule. Explanation feedback may target observation, concept, rule or manager. Feedback to manager is preserved as a disposition. All actionable items are recorded, and invalidation starts at the earliest affected stage.

Construction workers should also label feedback `basis: proposal`; protected case IDs are disallowed for same-run repairs even if mislabeled. A rule revision keeps observation, concept, and a representation review whose full dependency fingerprint is unchanged. Observation or concept revisions require a fresh representation review before any new rule work.

Feedback derived from protected checks cannot steer construction in this run. A repeated identical feedback content under unchanged relevant inputs terminates unresolved. Budget exhaustion preserves partial results and explains the bounded stop. Missing evidence or an unsupported primitive is a manager gap, not a request to invent a premise.

## Optional tested theory entries

Explanation review can provide `payload.theory_candidates`. Each entry has `id`, `kind: concept | rule`, `definition`, `artifact` (hashed evidence reference to the corresponding frozen candidate JSON/JSONL registry), `scope: {domain, cases}`, `dependencies` (hashed references), and evidence-bearing `checks` for `meaning`, `applicability`, `counterexamples`, `usefulness`, and `reuse`. The registry record's `id` or `candidate_id` and `definition` must match the entry. All checks must pass. Cases must belong to the declared splits, and usefulness/reuse cannot be inferred from a matching final answer alone.

Accepted entries go into RUN/theory.json as tested scoped workspace entries with review provenance. Exact identical definitions may share an entry; sampled value equality is never a merge criterion. Failed/unknown candidates remain dispositions. No accepted DSL library is rewritten. Supply these records as pinned `concepts`/`seeds` inputs in a later run to accumulate theory.

## Execution and semantic guarantees

The controller checks artifact identity, permitted evidence references, gate structure, budgets, feedback provenance and dependency freshness. It cannot prove a reviewer's semantic judgments. Worker histories should be independent; the evaluator must inspect the original evidence. The generic synthesis helper supplies deterministic typed candidate bodies and evidence-bearing evaluations; it does not replace independent semantic review or automatically recover hidden human reasoning.
