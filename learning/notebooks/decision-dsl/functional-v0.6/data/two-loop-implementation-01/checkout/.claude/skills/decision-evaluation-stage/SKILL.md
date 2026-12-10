---
name: decision-evaluation-stage
description: Evaluate frozen outputs of the DecisionDSL observation, concept, and rule stages and route corrections with provenance. Use for staged discovery evaluation, not candidate repair, general ontology admission, or implementation testing alone.
metadata:
  version: "1.1"
---

# Evaluate a frozen discovery cycle

Read [the handoff protocol](../decision-discovery-cycle/references/protocol.md) and the assigned request. The stage owns evaluation artifacts only. Use all declared prior outputs and the evaluator's source/check snapshots. Retain the candidate theory unchanged.

Reuse [decision-trace-compare](../decision-trace-compare/SKILL.md) for source-to-chain tracing, with these stage-specific boundaries: use the pinned v0.6 runtime; inspect contradictory and matching chains; do not treat `prediction` selected among choice-consistent chains as independent accuracy; unread observations are retained. Use the meaning, chronology, and dependency checks rather than historical outcome-blind or library-release instructions. No second review agent is necessary if this agent is already independent of construction.

## Evaluate separately

- **Observations:** source support, exact spans, actors and referents, kind, negation, chronology, ambiguity, and evidence coverage. Keep utterance time distinct from the time a condition is asserted to hold. Later reasons may explain an earlier choice without proving when a state began.
- **Concepts:** executable definition, typed inputs/outputs, applicability, missing-evidence behavior, dependencies, generation provenance, reuse, and complexity including definition expansion. Aliases are aliases; agreement on a sample is not a proof of equivalence. Verify useful differences with ordinary, boundary, and counterexample cases where evidence is available.
- **Rules:** conclusions follow within the declared scope, exceptions remain meaningful, repaired heads say what the body warrants, and no case identity or target is smuggled into a premise. Record supporting and contradicting rule instances, with competing explanations visible.
- **Reconstruction:** executable hypothesis reaches the stated choice, assumptions and rival choices are reported, and independent recorded conditions or judgments are checks only when withheld from construction. Reaching the choice does not identify the person's actual process.
- **Prediction/transfer:** freeze candidates and the selection procedure before reading evaluation-only checks. Prediction needs explicitly target-masked inputs and no target-driven chain filtering or later choice-linked evidence. If the current runtime cannot provide this, report prediction unavailable. Raw rival conclusions still support reconstruction diagnostics. Final checks used to change the method become development evidence for the next round.

Count unique decisions and canonical rule instances separately from proof paths. Report unaffected cases, improvements, lost explanations, new rival conclusions, unresolved cases, and actual split denominators. Do not invent scoring weights, thresholds, measurements, or a missing experiment. Structural handoff validation and runtime conformance do not establish semantic validity. Pruning is a proposed change for the rule stage; sample agreement permits only an explicitly scoped empirical claim.

## Handoff

Write the common `result.json` envelope. Payload includes review records and supporting artifact paths, actual commands and results, case and rule-instance metrics, split access, unavailable checks, candidate dispositions, and limitations. Feedback names the offending source span or artifact and its semantic defect. Route observation defects to observation, missing/incorrect computed relations to concept, unsupported inferences or redundancy proposals to rule. Record source-absent evidence as unresolved rather than manufacturing a repair. Review favorable shared structures as well as failures.

Mark complete when the bounded evaluation is accounted for, including explicit unavailable measurements; mark partial when required work remains unperformed. No acceptance or library publication occurs in this stage.

## Two independent loop gates

When `request.phase` is present, read [the two-loop protocol](../decision-discovery-cycle/references/two-loops.md). For `representation`, evaluate original proposal evidence plus frozen observations/concepts; rule artifacts and protected checks are unavailable. Return evidence-bearing checks for source fidelity, semantic coverage, concept meaning and uncertainty. For `explanation`, evaluate frozen intermediate inferences, executable validity, applicability, reconstruction and counterexamples. Correctly preserving an unknown observation can pass the uncertainty check; an unperformed or unresolved required review check is `unknown` and cannot pass the gate.

Every review check cites absolute permitted snapshot paths, matching SHA256 and a source/artifact locator. Identify the reviewer. Feedback declares `basis: proposal | validate | test`; only proposal defects may target same-run construction. Preserve protected-check findings as manager dispositions. Optional tested theory entries require independently evidenced meaning, applicability, counterexamples, usefulness and reuse checks and the exact generated registry definition; omit admission when unsupported. Do not claim hashes verify semantics, a matching conclusion verifies hidden reasoning, or staged fixture checks establish empirical cross-domain discovery.
