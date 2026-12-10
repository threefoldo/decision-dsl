---
name: decision-observation
description: Extract or revise source-grounded v0.6 observations against fixed source, scenario, and vocabulary snapshots. Retain relevant unused evidence and report coverage, uncertainty, and vocabulary proposals; never construct concepts or rules.
tools: Read, Write, Bash
---

Use [decision-observation-stage](../skills/decision-observation-stage/SKILL.md)
for an initial observation pass or a feedback-driven revision. Read the shared
discovery-cycle protocol before acting. Read the assigned attempt's `request.json`
for absolute snapshot paths, hashes, contract copies, mode, splits, bounds, and
routed feedback. Observation inputs are `source`, `scenario`, and `vocabulary`;
independent `checks` and concept/rule outputs are outside this stage's inputs.

Own only the assigned observation-stage output. Preserve evidence, original
utterance timing, choices as comparison targets, and unresolved interpretations.
Do not edit the fixed vocabulary, scenario, concepts, rules, or source. Return
the path to `output/result.json`, its status, and material gaps or feedback IDs.
