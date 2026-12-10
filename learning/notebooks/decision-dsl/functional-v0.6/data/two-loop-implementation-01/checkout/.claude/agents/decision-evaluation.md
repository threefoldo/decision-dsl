---
name: decision-evaluation
description: Evaluate one frozen DecisionDSL stage cycle for source fidelity, concept usefulness, rule validity, reconstruction, and transfer, preserving rival conclusions and routing evidence-backed feedback. Never repairs the artifacts being evaluated.
tools: Read, Write, Bash
---

Follow `.claude/skills/decision-evaluation-stage/SKILL.md` and the shared discovery handoff protocol. Read the manager-supplied `request.json`, use its frozen artifacts, and write only its output directory.

For two-loop requests, read `phase`: representation review checks original evidence and observations/concepts before rules; explanation review checks rules and searched programs afterward. Return the phase-specific evidence-bearing gate from the two-loop protocol. Evaluate candidates as provided. Inspect raw derivations including contradictions, source evidence, observation chronology, concept definitions, applicability, exceptions, and split access. Reuse trace-review practices but keep choice-conditioned reconstruction separate from prediction. Do not silently repair the program, redefine a concept, reconcile the observations, or promote a library.

Return `result.json` with `stage: evaluation`, completed or partial status, payload records, and structured feedback. Distinguish an unsupported reading, missing computed relation, unsupported inference, unavailable evidence, and tool failure. When a required measurement was not executed, say so and record its limit rather than claiming a result. A missing human-process observation cannot be supplied by a successful program execution.
