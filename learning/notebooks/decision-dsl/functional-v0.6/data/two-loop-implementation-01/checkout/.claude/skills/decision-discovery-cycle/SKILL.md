---
name: decision-discovery-cycle
description: Coordinate repeatable observation, executable concept building, rule construction, and evaluation stages for DecisionDSL, with frozen handoffs and routed revisions. Use for the staged discovery workflow, not the historical seven-step extraction pipeline or general grammar redesign.
metadata:
  version: "2.0"
---

# Coordinate decision discovery stages

Read [the two-loop protocol](references/two-loops.md) for new automated cycles and [the handoff protocol](references/protocol.md) for legacy four-stage runs. This skill implements the staged workflow approved for functional-v0.6. It leaves historical pilot workflows available under their original contracts.

Use one persistent agent definition per stage in this repository:

| Stage | Agent | Skill |
|---|---|---|
| observation | `.claude/agents/decision-observation.md` | `decision-observation-stage` |
| concept | `.claude/agents/decision-concept.md` | `decision-concept-stage` |
| rule | `.claude/agents/decision-rule.md` | `decision-rule-stage` |
| evaluation | `.claude/agents/decision-evaluation.md` | `decision-evaluation-stage` |

Resolve the repository from the user's workspace, not from an assumed current directory. Each agent reads its definition and skill. When delegation is available, dispatch the stages sequentially with only their declared inputs and output path; use the evaluation agent as a fresh evaluator. If delegation is unavailable, execute the same contracts sequentially and label evaluation as self-review. These Markdown definitions are reusable task contracts, not a claim that an agent runtime has been installed.

## Run or resume

1. Fix the bounded source set, scenario, vocabulary, primitive and rule operator versions, runtime, mode, splits, and budgets. Reuse supplied choices as labelled reconstruction targets; no target atoms become rule premises. Do not open final test data for candidate construction.
2. For new two-loop work use `scripts/cycle.py init RUN --config CONFIG`, then `next RUN` and `complete RUN` around agent dispatch, or `run RUN` with configured argv workers. The controller runs representation review after concepts and explanation review after rule/program search. Legacy `stages.py` remains available. Each worker reads its frozen request and writes only its output directory.
3. Review the result for source fidelity, task completion, and declared limitations, then use `finish RUN STAGE`. This freezes a receipt; it does not admit a concept or publish a library. Preserve candidate DSL, generation logs, traces, and unexecuted gaps as applicable.
4. Use `status RUN` before resuming. A changed contract or altered completed artifact is stale. A `partial` handoff blocks downstream starts until a completed attempt exists. An unresolved evidence gap can be a completed bounded extraction; do not fabricate data to turn it into a complete explanation.
5. Route feedback through `feedback RUN --file RESULT --id FEEDBACK_ID`. Observation corrections invalidate all dependent stages; concept revisions invalidate rule construction and evaluation; rule revisions invalidate evaluation. `update-input` pins a new external input revision; `start --rerun` explicitly revises a stage while preserving earlier attempts.

Repair the earliest demonstrated defect. Do not re-extract a correct observation to make a rule work, silently broaden primitives, or replace semantic feedback with an outcome request. Successful structures and competing hypotheses also supply feedback. If evidence is absent or a runtime operation is unavailable, record that disposition and complete independent work; repeated identical feedback with unchanged inputs should end as unresolved rather than cycling indefinitely.

## Update and finish

Update the narrow skill or agent responsible for a demonstrated recurring error. Increment its metadata version, retain the evidence motivating the update, and rerun from that stage. The runner pins contract hashes so edits do not silently reuse old results. A change to the shared protocol or runner invalidates every stage in a resumed cycle.

Stop at the declared budget or when the requested bounded cycle has completed and no evidence-backed revision remains. Report source revisions, candidate theories, evaluation outcomes, unresolved items, and the earliest rerun stage. Passing both loops may register independently reviewed, useful candidates as tested scoped entries in the run-local theory registry. Accepted DSL library release remains separate. This workflow does not silently revise runtime/grammar or install model backends. Record material findings in a new focused notebook when a research cycle actually runs, preserving prior notebooks.

## Automatic review and bounded revision

Stage completion is distinct from semantic acceptance. Review results include the phase-specific gate and hashed evidence required by the two-loop protocol. Route only proposal-grounded feedback into construction. Failed/unknown gates with no supported repair stop unresolved. Repeated feedback and declared iteration, dispatch or timeout limits stop the controller without fabricating passes. Reuse unchanged dependencies and report calls/time/cache hits separately from discovery usefulness. The controller validates hashes and structure; independent agents remain responsible for semantic judgments.
