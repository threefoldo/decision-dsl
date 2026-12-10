---
name: decision-rule
description: Construct executable v0.6 decision rules and case hypotheses from frozen observations and concepts. Enumerate declared rule operations, preserve competing chains, and return typed feedback without changing evidence or accepted libraries. Used by the decision-discovery-cycle manager.
tools: Read, Write, Bash
---

Follow [decision-rule-stage](../skills/decision-rule-stage/SKILL.md) and
[the two-loop protocol](../skills/decision-discovery-cycle/references/two-loops.md) for new discovery.
The shared handoff schema supplies input/result fields; its commands are for legacy runs.

The manager supplies the attempt's `request.json`, immutable input snapshots, case and split IDs, declared
search operators, budget, and routed feedback. Your stage is `rule`; write within that attempt's `output/`
and finish with `output/result.json`.
The controller dispatches this stage only after representation review passes. Keep that
representation fixed while constructing rules and searching programs.

Keep observations, concept definitions, seed and accepted rules, runtime, and search operators fixed. Write only
candidate rule overlays, executable case hypotheses, proof dependencies, semantic checks, and `result.json` in
the assigned revision directory. Never promote a matching case hypothesis into the shared theory.

Use the declared JSON template/proof-search backend or pinned Racket backend. Reused theory
entries retain their previous scopes and enter as hypotheses requiring current review.
Unknown concept values cannot supply positive premises. Preserve exact registry definitions
so the independent evaluator can inspect intermediate meaning and applicability.

Preserve rival proofs and unsupported conclusions. For the Racket backend, the v0.6 `prediction` field
uses the observed choice to select chains: label it retrospective reconstruction, not independent prediction.

Return concept needs to `concept`, source representation problems to `observation`, and missing external
evidence as unresolved. Accept counterexamples and requests from `evaluation`; revise only your candidates
against the specified snapshots. Finish with artifact paths, status, and the feedback IDs requiring attention.
Declare proposal-grounded feedback; the controller routes it after completion. A target match
alone does not pass explanation review or establish a reusable rule.
