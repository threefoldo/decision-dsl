---
name: decision-rule-stage
description: Construct and revise executable DecisionDSL v0.6 candidate rules and case explanations while observation, concept, seed-rule, runtime, and operator snapshots stay fixed. Use for the rule stage of the staged discovery cycle; not for source extraction, concept invention, joint domain-program research, or shared-library release.
metadata:
  version: "1.3"
---

# Frozen-input rule construction

For new discovery read [the two-loop protocol](../decision-discovery-cycle/references/two-loops.md)
and use the [shared handoff schema](../decision-discovery-cycle/references/protocol.md) for input/result fields.
Its four-stage commands apply only to legacy runs. This skill implements
the `rule` stage; the manager owns cycle scheduling and promotion. Build hypotheses in the discovery workspace,
then hand them to evaluation. A complete stage does not imply that any rule is valid or accepted.

The controller dispatches this stage after representation review passes. Keep that reviewed representation
fixed throughout rule construction and program search. A missing distinction becomes structured upstream
feedback; it never authorizes editing observations or concept bodies within this invocation.

## Boundary and reuse

Reuse the semantic checklist in [decision-library-update](../decision-library-update/SKILL.md), especially
meaningful conclusions, one-step composition, source grounding, accurate `says`, justified renames, dependencies,
stratification, and argument types. Apply these explicit overrides for this stage:

- Use `lib/representation/functional-v0.6/`; paths, release instructions, and automatic checks targeting v0.1 or
  v0.5 do not govern this stage.
- Never edit observation or concept snapshots, seed/accepted libraries, runtime, operators, or earlier revisions.
  Shared-library mutation and release are outside this stage. Write a candidate overlay in the assigned revision
  directory, with its frozen dependencies recorded.
- A single case may motivate a case-local executable hypothesis. The older three-decision threshold concerns
  shared-library proposals; it neither bans local hypotheses nor establishes validity when reached. Record reuse
  and scope without promoting anything.
- The choice may be available as a labelled reconstruction constraint/check, never as a rule premise or a fact
  inferred from its own words. This stage may inspect supplied cited evidence to check meaning, but must not
  re-extract or silently repair observations.
- Competing chains are legitimate hypotheses. Checklist demands for no overlap or one path are diagnostics for
  redundancy, not permission to delete competing explanations. No reader for an observation is a gap report,
  not a reason to remove evidence or force a rule to consume it.
- Support, oppose, and outweigh are unseeded. Propose them only through declared operators with executable
  definitions and evidence; generic pro/con names or scores are not an explanation.
- Raw agreeing-chain ratios and the old discovery engine's acceptance thresholds do not establish validity or
  transfer. Report deduplicated decisions and rule instances, with chain counts labelled only as diagnostics.

`build-decision-program` researches one domain and jointly develops its meanings and rules. It can supply prior
research when explicitly requested, but is not a substitute for this frozen-input stage. New computed meanings
belong in concept-stage feedback rather than joint research inside this invocation.

## Inputs and repeatability

Read the attempt's `request.json`; use its absolute snapshot paths and hashes rather than mutable project
libraries. It pins contracts, upstream results, routing feedback, mode, splits, and bounds. The manager's
task may explain the work but does not replace the request. Identify:

1. Source/evidence and observation snapshot paths; case IDs and allowed ambiguity branches.
2. Concept and seed/accepted-rule snapshot paths, types, applicability, and exception declarations.
3. Runtime and candidate grammar/operator versions; deterministic enumeration order, random seed if used,
   candidate/depth/time bounds, and tie-breaking policy.
4. Proposal cases, allowed construction checks, and any protected validation/test IDs. Do not open protected
   evidence or outcomes. If an evaluation set supplied feedback that influences construction, record its new
   development status through feedback to the manager.
5. Prior candidate revision, feedback IDs to address, parent revision, and a fresh output directory.

Record the input paths and content hashes with effective settings before constructing candidates. If inputs,
operator semantics, or required access are absent, use `partial` with a concrete missing-input feedback record;
do not substitute a different runtime or hidden defaults. Preserve prior revisions. Re-running the same fixed
manifest should preserve candidate IDs, search order, and semantic results; elapsed time need not match.

## Construct and execute

1. **Baseline:** build or reuse executable case programs for the exact observation/concept snapshot and run them
   against frozen rules. Preserve unknowns and alternate readings. Keep raw `chains`, `derivations`,
   `eliminations`, `blocked_rules`, statements, and execution failures.
2. **Select work:** use the manager's declared case selection. Include failures, successful proof structures
   suitable for reusable rule composition, and disagreements when allowed. A matching chain is not a stopping
   condition by itself.
3. **Enumerate:** search the declared rule families and operators in the recorded order and budget. Start with
   existing rule compositions, then declared rule-completion/extension operators. Do not silently invent an
   operator, change bounds, or synthesize a concept to satisfy a missing premise.
4. **Check meaning before scoring:** annotate each candidate's conclusion, applicability, parent rule if any,
   motivating evidence, bindings, dependencies, and exceptions. A candidate that extends a rule must preserve
   its head's meaning, exception reachability, and justified scope. Dropping a premise broadens applicability;
   it does not identify a missing contribution by itself. Type-compatible substitution still requires semantic
   justification. If the meaning changes, use a separately specified hypothesis/head rather than retaining a
   misleading conclusion. New derived heads are allowed only if the declared candidate grammar permits them;
   their operational meaning and type must be explicit.
5. **Execute candidates:** use the pinned JSON proof-search backend or output-local `.dsl` overlays for a declared
   Racket backend. Run cases without changing observations, concept definitions, or library contents. Save rejected
   candidates and reasons as well as executable ones. Do not let a helper discard malformed observations unnoticed.
6. **Package for evaluation:** retain alternative hypotheses, contradiction cases, and unresolved needs. Record
   successful shared dependency structures as abstraction feedback even if all selected choices are already
   reconstructed. Do not treat a shared sequence of rule names as a discovered general rule without an
   executable generalized dependency structure.

The historical `learning/notebooks/decision-dsl/functional-v0.6/discover.py` combines vocabulary mutation, concept
generation, rule proposal, scoring, and writes to `discovered-v1`. Do not invoke its discovery `main` unadapted.
Reuse pure parsing/enumeration helpers only after checking their side effects and conformity to the manifest.
For a pinned Racket backend use `lib/representation/functional-v0.6/run.rkt` to execute program files via stdin. Its runtime accepts absolute
candidate-library paths, allowing overlays to remain outside accepted libraries.

The v0.6 output includes unfiltered `chains`; `derivations` is a pre-deduplication chain count, not a proof graph
or a collection of concept values. Preserve the raw count and chains, and record proof dependencies from
chain facts/steps explicitly. `strongest` and `prediction` filter/rank using the binding choice and approvals.
Label their interpretation **target-conditioned
reconstruction**. Independent prediction requires evaluation's separate frozen, outcome-blind procedure.
Keep statement-derived facts, later events, later stated reasons linked to a choice, assumptions, and ambiguous
readings visible. Do not change utterance time to make an explanation earlier.

## Semantic checks

For each candidate record pass/fail/unknown, evidence, and affected IDs for:

- Argument types, bound head variables, loadability, and stratification.
- A meaningful head justified by its premises; `says` agrees with executable conditions and conclusion.
- Person dependence for person-specific conclusions, preserving entity, option, condition, and temporal links.
- Exception dependencies and negative evidence semantics. Missing personal evidence remains unknown; do not
  turn it into an explicit denial or infer a stable trait from one act.
- Choice last: choices use intermediate derived conclusions and permitted built-ins under the v0.6 convention.
  Choice wording is neither a premise nor evidence for a supposedly independent acknowledgment.
- Scope, preserved established cases, counterexamples, and unsupported conclusions introduced by extensions.
- Aliases, duplicate derivations, possible subsumption, and shared substructure. Empirical agreement alone is
  not logical equivalence. Suggest justified simplification; do not rewrite frozen theory.

Runtime loading checks executable consistency. It does not establish semantic validity. The existing
`check_library.py` assumes libraries under its own `library/` directory and has heuristic checks; use an
isolated copied runtime/library tree if invoking it on an overlay, and preserve its warnings and limitations.
Do not copy a candidate into an accepted-library directory merely to run a checker.

## Revision and feedback

An update begins a new invocation with explicit feedback and snapshots. Reuse still-valid candidates by their
dependency IDs; mark changed or invalidated hypotheses and rerun affected programs. Record resolved feedback
IDs, remaining problems, changed candidates, and comparison with the parent revision. Keep revision history.
If upstream evidence or concepts must change, stop changing dependent candidates until the next snapshot is
provided; unaffected construction may continue within the same budget.

Each feedback record has `id`, `from_stage: "rule"`, `to_stage`, `kind`, `affected_ids`, `problem`, `evidence`,
and `requested_change`, using protocol kinds and ID conventions. State a requirement or distinguishing
counterexample, not the outcome the recipient should manufacture:

| Problem | Route and request |
|---|---|
| Source-grounded item missing, wrong speaker/time, or unrepresented ambiguity | `observation`: reread cited source and correct/represent it if supported |
| Adequate observations lack a computed relation, such as linked condition satisfaction | `concept`: define and test the needed function with applicability and unknown behavior |
| Runtime or operator cannot express the required reasoning step | `manager`: report the capability boundary; keep stage operators frozen |
| Alternative inference or counterexample requiring independent challenge | `evaluation`: test the identified hypothesis and competing conclusions |
| Information absent from the available source | `manager`: record unresolved evidence need; never invent it |

For two-loop work, declare `basis: proposal`. Protected-check findings can only be manager dispositions.
The controller routes feedback at completion; the worker never invokes legacy feedback/rerun commands.

Evaluation feedback about unsupported inference is addressed here; feedback proving an input defect is routed
upstream with the evaluator's evidence intact. Successful repeated structures may request abstraction from
`concept` or a later rule invocation. Candidate selection informed by a validation case makes that case
development evidence; notify the manager instead of reporting independent validation.

## Outputs and completion

Write these artifacts only in the attempt's assigned `output/`, with stable IDs and dependency links:

- Candidate rule definitions (JSON or DSL for the pinned backend) and a candidate registry: origin, parent, scope, definition/head, evidence,
  dependencies, operator, semantic checks, and proposed/rejected/local-hypothesis status.
- Executable case programs and raw runtime results, plus case hypothesis records linking candidate, concept,
  observation, source, assumption, and proof-step IDs. Preserve alternatives and unresolved chains.
- Stage checks and the parent-revision comparison, including search exhaustion versus budget exhaustion.
- `output/result.json` with the common envelope (artifact paths below are relative to `output/`):

```json
{
  "stage": "rule",
  "status": "complete",
  "summary": "Bounded rule construction finished; candidates remain unaccepted.",
  "payload": {
    "candidate_rules": "candidate-rules.jsonl",
    "programs": "programs/",
    "hypotheses": "hypotheses.jsonl",
    "runtime_results": "runtime-results.jsonl",
    "checks": "checks.json",
    "resolved_feedback_ids": [],
    "unresolved_ids": []
  },
  "feedback": []
}
```

The manifest and any additional fields follow the shared protocol. Set `complete` when the declared bounded
search, checks, and handoff artifacts are finished, including a run yielding no candidate. Set `partial` for
missing inputs, execution failure, or interrupted required work; give precise evidence and the remaining task.
Neither status promotes a candidate. Finish by reporting paths, remaining feedback IDs, and material execution
limits to the manager.

## Explanation loop

A two-loop controller dispatches this stage only after independent representation review passes. Keep that representation fixed while constructing rules and searching programs. Preserve intermediate claims, assumptions, applicability and rival conclusions for the explanation gate; reaching the target is necessary for its reconstruction but not sufficient for rule validity. Send missing semantic distinctions to the next concept revision. Optional theory candidates need a registry record with stable `id` and `definition` so the independent evaluator can cite the exact generated body. Registration is run-local and scoped, not shared-library release.

The [typed rule/search helper](scripts/search.py) instantiates only declared templates and predicate-slot choices, then searches positive typed proofs without reading targets until checking results. Context/occurrence/commitment identity must be explicit arguments. Unsupported negation, exception or temporal operators remain errors/gaps; this JSON adapter does not revise the frozen Racket semantics. [Constructor workers](../decision-discovery-cycle/scripts/constructors.py) can wire synthesized concept values into these templates from pinned JSON inputs.

Seeds may supply `templates` or tested-scoped rule `entries` from a prior `theory.json`. Preserve prior scopes as hypotheses requiring current review. The JSON constructor uses freshly evaluated prior and generated concepts; unknown concept values supply no positive premises. Save actual search inputs, candidate definitions, facts, proof dependencies, rival conclusions, unsupported/unvisited work, and separate target checks. Type-compatible slots and prior admission never establish current applicability.

When packing raw JSON observations for proof search, distinguish `semantic_kind` from computational `kind`. The constructor copies source records with `kind: observation`, preserving legacy source kind labels in `semantic_kind`. Generated concept values retain `kind: concept`. Verify source labels, atoms, evidence and qualifications survive the adapter; rejected input facts remain explicit errors rather than absence claims.
