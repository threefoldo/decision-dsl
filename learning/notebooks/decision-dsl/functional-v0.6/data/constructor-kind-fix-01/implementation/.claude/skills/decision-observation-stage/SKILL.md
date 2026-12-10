---
name: decision-observation-stage
description: Extract or update source-grounded semantic observations for one bounded DecisionDSL discovery-cycle stage, preserving evidence, chronology, unused observations, and vocabulary gaps. Use for initial observation passes or observation-directed feedback; not concept discovery or reasoning-rule construction.
metadata:
  version: "1.4"
---

# Observation stage

Read [the two-loop protocol](../decision-discovery-cycle/references/two-loops.md)
for new discovery and the [shared handoff schema](../decision-discovery-cycle/references/protocol.md)
for input/result fields. The legacy four-stage commands do not schedule new two-loop runs. This skill
owns observation extraction only; the cycle runner owns scheduling and promotion.

Reuse the provenance, exact-evidence, distinction, and missingness practices in
[decision-evidence-matrix](../decision-evidence-matrix/SKILL.md), using the pinned
contract copy. The historical [OBSERVE.md](../../../learning/notebooks/decision-dsl/functional-v0.6/OBSERVE.md)
informed these instructions; it is not a stage input and need not be opened.
This stage contract supersedes historical
outcome hiding, evidence deduplication, unused-observation exclusion, and any
backdating of later explanations. Do not import embedded rule libraries as
extraction criteria.

The observation kinds distinguish an event (reported occurrence), state
(present condition or feeling), belief (attributed view), preference (want or
ranking), habit (reported regular action), bias (explicitly supported evaluation
tendency), goal (aim), relation (link between entities), action (conversation
behavior), and statement (choice, reason, judgment, or claim). Preserve source
attribution and modality in every kind; these labels do not authorize inferring
a trait or a reasoning operation. The fixed vocabulary supplies predicate
meanings and types.

## Fixed inputs and ownership

Read the assigned attempt's `request.json`; use its absolute snapshot paths,
hashes, contract snapshots, routed feedback, mode, splits, and bounds. Read only
the observation-stage external categories `source`, `scenario`, and `vocabulary`,
plus routed feedback. Sources contain proposal-case words and stated choices;
independent `checks` and downstream concept/rule results are not observation
inputs. Do not inspect them. Record the input snapshot identifiers in the result.
Keep those inputs fixed throughout the pass. Read the source itself and reconcile
requested changes against that evidence. Write only within this attempt's
`output/`; do not change snapshots, live vocabulary, or downstream artifacts.

## Extract and check

- Preserve stable case, person, entity, evidence, and observation IDs. Distinguish
  the decision-maker, other speakers, and narrated actors. Each observation has
  its semantic kind, proposition or typed atom, arguments, exact supporting
  words and locator, source version, speaker, and actual utterance turn/time.
- Retain all source-supported observations relevant to the bounded decision,
  including those no current concept or rule reads. Keep repeated statements,
  reversals, negation, conditional scope, and competing readings with their own
  evidence. Never remove an observation because it makes a rule fail.
- Separate feelings, wants/preferences, beliefs, stated constraints, questions,
  answers, commitments, events, actions, and attributed explanations. Encode
  only source-supported relations; distinguish a reported reason from an
  established causal explanation. A sequence recognized by computation belongs
  to concept building, not extraction.
- Retain stated choices as checks/targets in a distinct field. Their content is
  never a rule premise. Record a later stated reason at its actual utterance
  time and link it to the earlier choice only when supported. If the source
  also reports an earlier event time, record it separately; never replace the
  utterance time or assert earlier availability.
- Use fixed vocabulary predicates only when their meanings and argument types
  fit. For unsupported meanings, keep a plain-language grounded observation
  and a vocabulary proposal with name, arity, kind, argument types, meaning,
  supporting evidence, and overlap with existing predicates. Mark proposals
  provisional; they do not silently join the fixed vocabulary.
- Preserve numerical ranges, approximation, and units. Never encode an interval
  as one endpoint or convert ambiguous cents into certain dollars. When the
  fixed predicate accepts only a scalar and cannot carry the source's
  qualification, retain a grounded plain observation and an explicit gap;
  a modality label does not make a narrowed executable atom faithful. Version
  1.1 adds this check after feedback `E-OBS-RANGE-01`: `18083:O19-02` represented
  the source's "around $1 to $2" as `(claims-amount other 1)`.
- Record uncertainty and inaccessible or absent evidence explicitly. Do not
  infer latent concepts, enduring traits, missing facts, or a reasoning chain.
  An absent assertion is unknown, not false. A downstream request cannot make
  unsupported information appear in the source.

Read each record back against its source, including every link and argument.
Account for relevant passages as observations or explicit gaps; explain passages
set aside because they do not bear on the bounded task. Coverage is checked
against source content, not the predicates needed to reach the known choice.

## Repeatable output and revision

Write `output/result.json` relative to the assigned attempt using the protocol envelope:
`stage: "observation"`, `status: "complete" | "partial"`, `summary`, `payload`,
and `feedback`. Its payload contains snapshot references, observation records,
choice targets, vocabulary proposals, coverage/gaps, and a revision log. Sidecar
files are allowed when linked from the payload; all records remain inspectable.

On revision, retain unchanged IDs, identify added/replaced/withdrawn records,
and explain each substantive change with source evidence and the feedback ID.
Preserve previous attempts; write the new attempt's output. Account for every assigned
feedback item as addressed, unresolved, or outside this stage's ownership.
Do not invent a correction merely to satisfy feedback.

Use feedback entries with `id`, `from_stage`, `to_stage`, `kind`, `affected_ids`,
`problem`, `evidence`, and `requested_change` as defined by the protocol. A
request describes a missing distinction or counterexample, never asks upstream
to manufacture an observation that produces a desired choice.
For two-loop work, declare `basis: proposal`; protected cases cannot steer extraction.
The controller routes these records automatically after completion. Do not invoke
legacy feedback commands or schedule another stage from inside this worker.

Route source-absent evidence, unavailable runtime/operators, or requests outside
stage authority to `manager` as unresolved feedback. This records a boundary,
not an automatic rerun request. The manager owns input updates and routing.

`complete` means the bounded source/task and assigned feedback have been
accounted for, including explicit unknowns. Use `partial` when required source
inspection or work remains incomplete. Completion does not imply complete
knowledge of the person's reasoning. Return the result path and material limits;
let the runner determine the next stage.

## Representation-loop feedback

New two-loop cycles independently review observation/concept representation before rule construction. Correct only source-grounded defects routed in the request. Preserve decision-relevant distinctions, uncertainty, ranges, modality and occurrence/commitment scope without attempting a concept for every sentence. A completed extraction is not a passed semantic gate. The evaluator owns the gate; evidence gaps may end unresolved rather than require human invention.

For the optional JSON constructor backend, supply `payload.semantic_store` naming a relative JSON artifact with `cases`, typed `observations`, original `evidence_records`, and separate `targets`. Read its pinned JSON vocabulary and the synthesis helper's input schema. Asserted/certain are evidence dispositions, not a license to upgrade beliefs or approximate quantities into established facts. Other modalities remain qualified/unknown for executable use. An existing DSL observation format requires an explicit adapter; do not silently relabel it.

For JSON observation records, prefer `semantic_kind` for the source classification (event, state, belief, action, statement, etc.). Computational `kind` is reserved for `observation` or `concept` in proof-search facts; extraction never assigns concept provenance. Existing semantic `kind` labels remain supported through the constructor adapter. Preserve all source qualifications; field translation does not upgrade evidence into certain positive facts.
