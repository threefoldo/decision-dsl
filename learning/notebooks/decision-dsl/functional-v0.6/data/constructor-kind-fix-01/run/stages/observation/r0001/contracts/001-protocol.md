# Decision discovery handoff protocol

Shared handoff schema / legacy protocol version 1.1. The four-stage order and `stages.py` commands below apply to legacy runs. **New discovery uses [the two-loop protocol](two-loops.md)**: observation → concept → representation review → rule/program search → explanation review. Its phase-specific visibility, gates, feedback, and controller commands take precedence over legacy scheduling here.

Each run has frozen external inputs and each attempt pins its contracts and upstream outputs. Changes create numbered attempts; old attempts remain audit artifacts. The orchestration tools enforce handoff structure and hashes, not semantic correctness or filesystem isolation.

## Fixed inputs and write scope

| Stage | External categories it may read | Upstream results it may read | Writes |
|---|---|---|---|
| observation | source, scenario, vocabulary | routed feedback | evidence and observations, vocabulary proposals, coverage and unknowns |
| concept | scenario, vocabulary, primitives, seeds, operators, runtime, optional concepts and proofs | observation | candidate executable concepts, aliases, generation and execution records |
| rule | scenario, vocabulary, primitives, seeds, operators, runtime, optional concepts and proofs | observation and concept | candidate rules and case programs, all chains and proof dependencies |
| evaluation | all configured inputs including checks | observation, concept, rule | evaluation records and feedback |

For new representation review, `checks` and protected case IDs are excluded and upstream contains only observation and concept. Explanation review uses the final evaluation inputs, including protected checks, without permitting those checks to steer same-run construction.

Agents write only within their assigned attempt's `output/`. They do not mutate frozen inputs, upstream outputs, accepted libraries, historical notebooks, or other stage contracts while performing a stage. Feedback requests are output artifacts. The manager owns input revisions, routing, and stage transitions. The runner copies snapshots but does not set operating-system access restrictions: withholding evaluation data requires the manager to pass the proper files and instructions.

`source` includes source words and stated choices needed for reconstruction. `checks` contains independent check evidence or final test records and must not be placed in construction-stage inputs. Only proposal-case sources enter an ordinary discovery run. Use a separate evaluation-only input category for validation/test records; the evaluator runs frozen candidates without sending final-test-derived changes into the same cycle. If results guide a later revision, mark those cases as development and reserve new final test cases. A prediction evaluation additionally needs an explicit target-masked input file; do not infer that the retrospective runtime has an answer-blind prediction mode.

For concept construction, optional `proofs` supplies prior permitted proof structures for abstraction; `seeds` supplies fixed prior rule hypotheses. Both remain unchanged. Enumeration may propose concept bodies; the language model may explain the bodies or requirements. Unsupported primitives remain a recorded gap. Rules may compose existing concepts and instantiate declared operators; they cannot redefine concepts in their own stage.

## Run configuration

Provide a JSON configuration, for example:

```json
{
  "mode": "reconstruction",
  "splits": {"propose": ["case-a"], "validate": ["case-b"], "test": ["case-c"]},
  "bounds": {"max_iterations": 3, "concept_size": 3},
  "inputs": {
    "source": ["/absolute/path/proposal-sources.jsonl"],
    "scenario": ["/absolute/path/scenario.md"],
    "vocabulary": ["/absolute/path/observations.dsl"],
    "primitives": ["/absolute/path/primitives.md"],
    "seeds": ["/absolute/path/seed-rules.dsl"],
    "operators": ["/absolute/path/operators.md"],
    "runtime": ["/absolute/path/run.rkt", "/absolute/path/search.rkt"],
    "checks": ["/absolute/path/evaluation-only.jsonl"]
  }
}
```

Paths can also be relative to the configuration's directory. Every input is a file; list all runtime modules and libraries needed for execution. Bounds are declared experiment settings, not defaults or psychological claims. Split identifiers must be disjoint; this structural check cannot establish that source contents obey the split. Record actual held-out access and contamination in evaluation.

Mode, splits, and search bounds are fixed for a run. Changing them starts a new run with the prior run recorded as context; `update-input` revises file content within the existing declared experiment, not its split or search contract. Record any actual random seed and generator settings within those declared bounds.

Required categories are source, scenario, vocabulary, primitives, seeds, operators, runtime. Each category contains one or more files. Optional `concepts` supplies existing concept definitions and optional `proofs` supplies previously constructed proposal-case explanations for abstraction; these are read-only, versioned inputs. `checks` is optional; absence means independent checks are unavailable. Accepted modes are reconstruction and prediction. Inputs are copied to a run's `inputs/` in versioned folders. An attempt's `request.json` lists absolute snapshot paths, hashes, contract snapshots, upstream snapshots, routing feedback, mode, splits, and bounds. Use those paths rather than the mutable project libraries. Reassemble executable layouts in `output/` when necessary and preserve the mapping; never edit the snapshots to repair imports.

## Stage result

Each agent writes `output/result.json`:

```json
{
  "stage": "observation",
  "status": "complete",
  "summary": "Bounded source accounted for; one relationship remains unknown.",
  "payload": {},
  "feedback": []
}
```

`complete` means the requested bounded work is accounted for, including explicit unresolved or unexecuted dispositions. `partial` means required work was not performed and dependent stages must wait. `payload` contains that stage's records or relative paths to its output artifacts. Records and referenced artifact paths must be interpretable without unstated mutable files. Keep models, tools, commands, and settings truthful; absence of execution cannot be reported as passing execution.

Observation payload includes stable case and evidence IDs, source spans, typed observations, competing readings, actual utterance times, choice/reason links, vocabulary proposals, coverage, and gaps. Retain relevant observations no current rule reads. Concepts payload includes definitions, types, dependencies, scope, aliases, enumerator/operator version and bounds, evaluated values and unknowns, and diagnostic cases. Rule payload includes generated candidates, unchanged parent seeds, explicit applicability and exceptions, case programs, proof dependencies, rival conclusions, and unexecuted gaps. Evaluation payload distinguishes source fidelity, concept usefulness, rule validity, reconstruction, and prediction, plus unique-case metrics, derivation diagnostics, split access, and limitations.

## Feedback

Use structured items, for example:

```json
{
  "id": "F1",
  "from_stage": "rule",
  "to_stage": "concept",
  "kind": "concept-gap",
  "affected_ids": ["case-a", "rule-r1"],
  "problem": "The rule cannot distinguish an answered condition from an unanswered one.",
  "evidence": ["case-a:E4", "case-a:E7"],
  "requested_change": "Search for a linked condition-satisfaction relation using the recorded evidence."
}
```

All fields are required; evidence is a list of stable source or artifact references, not invented observations. `kind` is a descriptive label rather than a closed ontology. An item can request an observation correction, vocabulary reconciliation, concept abstraction, rule repair, scope revision, or tool repair. Route missing source facts to observation; route a missing computed relation to concept; route an unsupported inference to rule. `to_stage: manager` records absent evidence or runtime/operator/scope boundaries without invalidating any stage or automatically dispatching a retry. Source-absent evidence is an unresolved disposition; never request fabrication. Never request "make this case choose X" as the semantic specification of a repair.

Feedback is copied into a revision record and the destination stage's next request. Routing invalidates the destination and its downstream stages. It does not rewrite their artifacts. A source update additionally needs `update-input`; re-extraction of unchanged source may instead use `start --rerun`. Repeated feedback is detected by its content; the manager must resolve or defer it rather than resubmit it indefinitely.

## Legacy commands and revision behavior

From the repository root:

```bash
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py init /path/to/run --config /path/to/config.json
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py start /path/to/run observation
# The observation agent writes the returned output directory.
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py finish /path/to/run observation
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py status /path/to/run
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py feedback /path/to/run --file /path/to/result.json --id F1
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py update-input /path/to/run --name vocabulary --files /path/to/revised-vocabulary.dsl --reason "Reconciled equivalent predicates"
python3 .claude/skills/decision-discovery-cycle/scripts/stages.py start /path/to/run concept --rerun
```

Finish each stage before starting the next. Downstream requests include all required prior outputs. Completed output trees, fixed inputs, and pinned contract copies are hash-checked before reuse; changed files invalidate dependent reuse. Old result receipts remain unchanged. Contracts include each stage agent and skill, the protocol, the manager skill, and runner. Editing one stage contract invalidates that stage and all later ones; editing shared contracts invalidates every stage.

The legacy tool creates and verifies handoffs; it does not execute LLMs, synthesize concepts, enforce scientific admission, or automatically promote candidates. The two-loop `cycle.py` wraps these handoffs with bounded worker dispatch, automatic feedback, two gates, and optional scoped workspace theory registration. Use its own `next`/`complete` or `run` interface rather than mixing the command sets.
