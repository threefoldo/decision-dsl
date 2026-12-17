---
name: decision-translate
description: Translate a supplied DecisionDSL case and its option list into the structured factors accepted by pages/case_runs.py. Use only for input preparation. Lean computes the explanation and scores the choice.
metadata:
  version: "1.0"
---

# Translate a case to Lean inputs

Return one JSON object containing only factors. Keep the recorded choice with the caller. Exclude prose, inferred motives, preferences, rankings, conclusions and Lean code.

Use the field names from `python3 pages/case_runs.py 78836 --factors` at the project root. The command shows an example shape. Use the supplied case’s own values and references. The input types are in [CaseTrace.lean](../../../pages/CaseTrace.lean).

- Preserve `source` and the supplied option keys and order. The first two options form the pair. A third is an optional test. Never invent an alternative or change the order to put the chosen action first. If the task lacks a meaningful comparison, report that missing input before translation.
- Use [Evidence.lean](../../../lib/decision-principles/DecisionPrinciples/Evidence.lean) for `cues`, `stated` and each option’s `routes`. Record pre-choice circumstances and only explicitly stated purposes. Use empty lists for absent cues or purposes. Apply the same route criteria to every option. Unknown routes are `null`. An empty route list means the option has no listed route.
- Use [Motives.lean](../../../lib/decision-principles/DecisionPrinciples/Motives.lean) for `signal` and `basis`. Mark independent evidence as `additional`, repeated evidence as `shared` and later reactions as `later`. Use `signal: null` with `basis: "assumed"` when there is no signal. Do not select one to fit the outcome.
- Set each option’s `pressure` to `true`, `false` or `null` for the same supplied competing consideration. Leave all values unknown when none is supplied.
- Copy verifiable source locators into `evidenceRef`, `signalRef` and `pressureRef`. Keep a supplied test assumption distinct from source evidence. Use an empty string for an unused reference.

The caller supplies the observation separately to `python3 pages/case_runs.py --observed KEY` with the JSON object on standard input.

For a narrative, use [narrative-extract](../narrative-extract/SKILL.md) to prepare a source record. NarrativeGraph accepts reviewed records in a separate build step. Reuse coded inputs whenever available.
