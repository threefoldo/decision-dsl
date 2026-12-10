---
name: decision-discovery-cycle
description: Run or revise DecisionDSL discovery through two closed loops, reviewing observation/concept adequacy before rule/program search and explanation plausibility afterward. Use for automated staged discovery with frozen inputs, bounded feedback, and tested theory reuse; not historical pipeline replay or grammar redesign.
metadata:
  version: "2.2"
---

# Coordinate two-loop decision discovery

For new discovery, read [the two-loop protocol](references/two-loops.md). The [handoff protocol](references/protocol.md) supplies shared input/result schemas; its four-stage order and `stages.py` commands apply only to legacy runs. The governing design is [functional-v0.6](../../../design/functional-v0.6/DESIGN.md).

The objective is efficient, reliable discovery of reusable concepts and rules across domains. A matching conclusion alone does not establish discovery. Execute observation → concept → representation review → rule/program search → explanation review. Hold inputs fixed within each invocation; revise the earliest demonstrated defect between invocations.

Use one persistent agent definition per stage in this repository:

| Stage | Agent | Skill |
|---|---|---|
| observation | `.claude/agents/decision-observation.md` | `decision-observation-stage` |
| concept | `.claude/agents/decision-concept.md` | `decision-concept-stage` |
| rule | `.claude/agents/decision-rule.md` | `decision-rule-stage` |
| evaluation | `.claude/agents/decision-evaluation.md` | `decision-evaluation-stage` |

Resolve the repository from the user's workspace. Dispatch the four contracts sequentially using available agent tools or configured argv workers. Evaluation uses a fresh reviewer at each phase, with original evidence and permitted frozen artifacts. If only self-review is available, label it explicitly; do not report independent acceptance or theory admission. Markdown definitions do not install an agent runtime or model backend.

## Run, revise, and resume

1. Pin the source set, scenario, vocabulary, primitives, seed rules, operators, runtime, mode, splits, and budgets. Declare positive `max_iterations`, `max_dispatches`, and `worker_timeout_seconds`. Keep protected evidence in evaluation-only `checks`. Stated selections are labelled targets, never premises. Prediction additionally requires target-masked inputs and a frozen outcome-blind selection procedure.
2. Initialize a fresh directory with `scripts/cycle.py init RUN --config CONFIG`. For automated execution configure workers by phase and use `run RUN`. Otherwise use `next RUN`, dispatch the returned request, and call `complete RUN`. The request's `stage` selects the skill; `phase` selects the evaluator's gate. Workers write only their assigned `output/` and read pinned paths and contracts.
3. Return feedback in each worker's `result.json`; `complete` validates, freezes, and routes it automatically. Observation feedback invalidates observation and its consumers; concept feedback invalidates concept and its consumers; rule feedback preserves observation, concept, and unchanged representation review. Only proposal-grounded feedback may revise same-run construction. Protected-check findings go to manager dispositions.
4. Use `status RUN` before resuming. `run RUN` reuses a valid already-written result after interruption. Use `run RUN --retry` after a reported worker failure or invalid output when a corrected worker can complete the pending request within budget. Incomplete construction may request a bounded new attempt with `payload.retryable: true` and nonempty `remaining_work`; source-absent evidence is not automatically retryable.
5. Treat changed contracts or tampered completed artifacts as stale; never rewrite receipts or migrate a historical run. Start a new run for changed inputs, search contract, protected/development scope, or stage instructions. Preserve the parent run and revision rationale. Do not use legacy `start`, `finish`, `feedback`, or `update-input` commands as the public two-loop interface.

Missing source information or unsupported operations go to unresolved manager dispositions. Successful structures and rival explanations can motivate abstraction. Do not re-extract correct evidence to rescue a rule, broaden frozen operators, or request an upstream desired outcome. Repeated identical feedback with unchanged relevant inputs ends unresolved.

## Constructors and theory reuse

For the implemented JSON backend, configure concept/rule workers as `python3 /absolute/path/to/scripts/constructors.py {request}` using an argv list. Observation supplies a typed `payload.semantic_store`; vocabulary, templates, and operators must use the pinned helper schemas. The constructors execute bounded synthesis and proof search. Extraction and independent semantic reviews still require configured workers. Existing DSL inputs need an explicit adapter; unsupported operations remain visible.

Keep source classification in `semantic_kind` and computational fact origin in `kind`. The rule constructor assigns raw observed facts `kind: observation`, preserving legacy semantic `kind` labels in `semantic_kind` without changing evidence, modality, uncertainty, or source snapshots. Conflicting labels and raw observations claiming concept provenance fail explicitly.

Pin a prior run's `theory.json` as `concepts` and/or `seeds` to accumulate tested hypotheses. Re-evaluate prior concepts against current observations, retain previous scopes, and review applicability in the current run. Previous admission never satisfies the current gates. Only a passing final review with separately evidenced meaning, applicability, counterexamples, usefulness, and reuse can register exact candidate definitions as tested scoped workspace entries. Shared-library release is separate.

## Review and completion

Representation review checks source fidelity, semantic coverage, executable concept meaning, and uncertainty. Explanation review checks intermediate grounding, executable validity, applicability, reconstruction, and counterexamples. Each required check needs `pass | fail | unknown` and permitted hashed evidence. A completed stage alone opens neither gate; failed/unknown checks without a supported repair stop unresolved. Hashes verify identity, not semantic truth.

Stop when both gates pass with no actionable revision, evidence remains unresolved, a worker fails, or the declared budget ends. Report source revisions, generated and admitted candidates, rival conclusions, tested scope, unresolved items, and actual worker calls/time/cache reuse. Separate aliases from discovered abstractions, unique-case reuse from proof counts, and harness checks from natural-domain discovery performance. Record material research findings in a new focused notebook; preserve historical notebooks and runtime/grammar versions.
