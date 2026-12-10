---
name: decision-concept-stage
description: Build repeatable executable concept candidates for DecisionDSL from pinned observations, primitives, and existing concepts through bounded enumerative synthesis. Use for the concept stage of discovery or a feedback-driven revision; not observation extraction, source functional interpretation, rule construction, or grammar redesign.
metadata:
  version: "1.2"
---

# Decision concept stage

Build functions that make reusable reasoning relations expressible. For new discovery read
[the two-loop protocol](../decision-discovery-cycle/references/two-loops.md); the shared
[handoff schema](../decision-discovery-cycle/references/protocol.md) supplies input/result fields,
with its four-stage commands reserved for legacy work. Read the attempt's
`request.json` and operate within its declared task and budget. Write only within its assigned
`output/`. This stage proposes concepts; evaluation and promotion remain separate.

## Freeze inputs

Confirm the task identifies the observation snapshot, existing concept library, primitive and
type vocabulary, runtime, fixed seed rules/operators, proposal cases, prior permitted proof traces,
search bounds/seed, incoming feedback, and output directory. Record exact versions or content
hashes and actual invocation parameters using the shared protocol. Derive metadata from files
and executed commands; do not invent missing versions or run results.

Current downstream rule outputs are unavailable. Prior proof structures enter only as explicit
frozen inputs; feedback identifies a distinction to search, not a candidate body to copy.
Keep those inputs fixed for the invocation. Use only permitted proposal evidence to generate
candidates. Validation or final-test observations and outcomes cannot steer enumeration, naming,
selection, or repair. If unavailable required inputs prevent the requested work, complete the
independent work and return a partial result with the missing dependency.

For architectural context, consult `design/functional-v0.6/DESIGN.md` and
`learning/reference/ai-newton-review/ARCHITECTURE-REVIEW-20261002.md`. The design's proposed
operations are not evidence that the configured generator supports them.

## Discover under a bounded executable search

1. Collect discovery requirements from both failures and recurring structures in successful
   explanations. Disagreement between hypotheses can suggest a required distinction, but does
   not justify adding a fact. Record the originating case/proof/feedback IDs.
2. Enumerate typed expression bodies using the pinned primitives, observation predicates, and
   existing concepts. Prefer smaller bodies and canonicalize duplicates. Record the generator,
   seed, depth/size bounds, time/candidate budgets, and generated body or AST. Candidate bodies
   must come from executable enumeration or synthesis, never LLM brainstorming. An LLM may
   explain, name, and critique a generated body without altering it.
3. Include compositions and typed role/temporal relations where the configured search supports
   them. Preserve entity/condition/option links; mere turn order does not establish that two
   utterances concern the same condition. Dependencies must be acyclic. No handpicked case ID,
   observed choice, or restatement of that choice may become a construction input.
4. Execute each supported candidate against the pinned proposal observation snapshot. Record
   actual bindings, values, evidence dependencies, and errors. Do not infer output values from
   how a concept is named. Keep false, unknown, and inapplicable distinct when the runtime can;
   if it conflates them, expose the limitation and evidence gaps in the result.
5. Inspect meanings and dependencies against originating evidence. An answered question is not
   automatically a satisfied requirement, an acknowledgment is not automatically a commitment,
   and one refusal does not establish a stable trait. Later choice-linked reasons retain their
   real time and retrospective status; do not silently backdate the underlying condition.
6. Report candidate usefulness through the actual new relation/computation, proposal-case reuse,
   and compression including the expanded definition. Multiple proofs for one decision do not
   increase case reuse. Do not claim rule improvement before the rule/evaluation stages test it.

For a pinned Racket backend, the v0.6 runtime's `derivations` field is an integer chain diagnostic, not a concept-value
or dependency graph. Concept-only execution may need an output-local, recorded adapter to expose
bindings and premises without adding a choose rule. Keep the pinned runtime unchanged and record
the adapter's implementation and command. Its `equal` test is numeric; entity links use shared
variables rather than symbolic equality. Its `at` operation maps an unavailable time to zero:
an ordered relation with missing evidence time remains unknown even if that implementation derives
it. Expose these limitations rather than claiming a source-supported result.

If the pinned generator cannot express a requested class, report it as unsupported and route a
specific capability request. Do not silently add primitives, change the runtime, relax bounds,
or widen the grammar. A generator implemented within the stage workspace must enumerate only
the already pinned search space and have its implementation and invocation recorded. If none
can run within the task's bounds, return requirements and a partial result rather than fabricate
candidate definitions or successful execution.

## Record candidates and aliases

For each generated candidate, retain:

- Stable ID, generator provenance, body/AST, and executable definition path when available.
- Typed parameters, Boolean/categorical/numeric output, dependencies, applicability, and missing
  evidence behavior. Semantic hierarchy labels are descriptive; compute depth from dependencies.
- Originating cases/proof subgraphs/feedback, scope tested, actual outputs and execution status.
- Semantic interpretation and unresolved readings; distinguish computed observations from claims
  about the person's hidden process.
- Size before/after expansion, reuse by unique case, and duplication or alias findings.

An atomic rename or wrapper of an observation belongs in an explicit alias record. It can help
readability but does not count as a discovered abstraction. Record exact definitional equivalence
when established. Agreement on sampled cases is only empirical agreement over that sample;
do not call it proof of equivalence or delete an existing definition on that basis.

Where available, write candidate libraries in the stage directory with references to pinned
dependencies. Keep them separate from accepted libraries. Preserve rejected candidates and the
reason for rejection. A concept may be useful as a computed input without deciding a choice.

## Feedback and repeatability

Route missing/wrong observations or unsupported factual links to `observation`. Route concept
definition, scope, alias, or executable-generation defects to `concept`. Route unjustified
inference with adequate computed inputs to `rule`. Route questionable transfer evidence or
measurement to `evaluation`. When the source lacks the information, request an explicit unknown
or evidence-gap record; never request that extraction make a desired conclusion true.

Each feedback item uses the protocol fields `id`, `from_stage`, `to_stage`, `kind`,
`affected_ids`, `problem`, `evidence`, and `requested_change`. Evidence identifies real source
locations, case/proof IDs, commands, or output artifacts. The request names a representation or
capability defect, not a desired observed outcome.
For two-loop work, declare `basis: proposal`; protected cases cannot steer construction.
The controller routes feedback after completion; this worker does not dispatch reruns.

On a rerun, consume the prior result and resolved/unresolved feedback, write a new revision,
and record changed inputs and affected candidates. Recompute dependencies invalidated by changed
observations or concepts; preserve the old revision and never silently carry its values forward.
The manager routes feedback and schedules attempts; do not automatically dispatch reruns. Send
source-absent evidence or tool boundaries to the manager for an unresolved disposition rather
than repeatedly requesting fabrication or retries. Continue to use the same pinned inputs when
there was no authorized upstream revision.

## Output contract

Write the shared `output/result.json` envelope with `stage: "concept"`, `status: "complete"` or
`"partial"`, `summary`, `payload`, and `feedback`. The payload identifies candidate definitions
and library paths, aliases, execution records, search bounds/counts, failures/unsupported work,
input versions, and revision changes using the protocol's artifact conventions.

`complete` means the declared bounded stage task was executed and its artifacts reported; an
empty candidate set is a valid result. `partial` records missing synthesis, incomplete required
execution, budget interruption before the required work, or missing required inputs. Neither
status implies acceptance, transfer, or discovery of the actual internal reasoning process.

## Reuse boundaries

Optionally use `semantic-object-quality` to review one natural-language concept meaning when its
identity or boundary is unclear; that review supplies no candidate executable body. Its scope
does not include synthesis or execution. Historical `decision-functional-spec` describes roles
of evidence in one source case; it is not a substitute for this executable concept stage.

## Representation loop and reusable synthesis

For new two-loop requests, build concepts before the independent representation gate; do not begin rule search yourself. Use [the typed synthesis helper](scripts/synthesis.py) when its supported operators match the pinned request. Its candidates are executable bodies, its aliases are indexed separately from composition budget, and missing temporal evidence remains unknown. Read the helper's CLI schema rather than assuming it implements every proposed primitive. Preserve unsupported capabilities. Prior proof structures or concepts must be explicit frozen inputs, not live downstream outputs. A failed semantic-coverage/meaning gate routes a new observation or concept revision. Successful representation is not evidence of rule usefulness; that is evaluated after the explanation loop.

[Constructor workers](../decision-discovery-cycle/scripts/constructors.py) execute this helper directly when the request uses the JSON backend. Prior inputs may contain `concepts` or tested-scoped `entries` from a prior `theory.json`. Re-evaluate prior definitions against current evidence and retain their IDs, dependencies, and reviewed scopes as hypotheses. Unknown current bindings cannot inherit a previous positive value. Save the execution input, evaluated candidates, aliases, unsupported/unvisited work, and an exact `id`/`definition` registry for independent review. Reuse counts exclude aliases and repeated proof paths.
