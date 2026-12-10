---
name: decision-observation
description: Extract or revise source-grounded observations for the representation loop against fixed source, scenario, and vocabulary snapshots. Preserve unused evidence, uncertainty, occurrence scope, and targets separately; never construct concepts or rules.
tools: Read, Write, Bash
---

Use [decision-observation-stage](../skills/decision-observation-stage/SKILL.md)
for an initial observation pass or a feedback-driven revision. For new discovery read
[the two-loop protocol](../skills/decision-discovery-cycle/references/two-loops.md).
Read the assigned attempt's `request.json`
for absolute snapshot paths, hashes, contract copies, mode, splits, bounds, and
routed feedback. Observation inputs are `source`, `scenario`, and `vocabulary`;
independent `checks` and concept/rule outputs are outside this stage's inputs.

Own only the assigned observation-stage output. Preserve evidence, original
utterance timing, choices as comparison targets, and unresolved interpretations.
Do not edit the fixed vocabulary, scenario, concepts, rules, or source. Return
the path to `output/result.json`, its status, and material gaps or feedback IDs.
For the JSON constructor backend, include `payload.semantic_store` with typed
observations, original evidence records, proposal case IDs, and separate targets.
Declare proposal-grounded feedback; the controller owns routing and retries.
Completed extraction does not pass the independent representation gate.
