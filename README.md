# Decision DSL

DecisionDSL discovers executable concepts and reasoning rules from real decision evidence across domains — separating observation/concept adequacy from rule/program plausibility through two closed loops with independent gates and scoped theory reuse.

This workspace is organized as a **Ratchet 5.4** project (`name: decision-dsl`, `owner: Norman`) with project-specific Console pages built from workspace records and experiments.

## Workspace layout

| Path | Role |
|---|---|
| `pages/` | Ratchet project configuration (`pages/project.yaml`) and Console project pages builder (`pages/build_pages.py`, `pages/style.css`, output in `pages/own/site/`). |
| `log/` | Append-only Ratchet event journal (`log/events.jsonl`). |
| `inbox/` | Owner answers and instructions delivered by `ratchetd`. |
| `library/` | Ratchet Skill Library index (`library/index.v1.yaml`), process/skill catalog (`library/catalog.v1.md`), and Process Models (`library/processes/`). |
| `releases/` | Ratchet Artifact Graph types (`releases/types.v1.yaml`), problem map (`releases/r1/map.md`), and artifact requirement specs (`releases/r1/*.md`). |
| `nbs/` | Active Ratchet Console notebook directory (`/notebooks`, `.rnb.json` working copies). |
| `runs/` | Active Ratchet execution runs and long-run logs. |
| `.claude/` | Active DecisionDSL agent skills (`decision-observation-stage`, `decision-concept-stage`, `decision-rule-stage`, `decision-evaluation-stage`, `decision-discovery-cycle`) and stage agent contracts. |
| `design/` | Versioned design records, governed by [functional-v0.6 DESIGN](design/functional-v0.6/DESIGN.md) and [STAGES](design/functional-v0.6/STAGES.md). |
| `lib/representation/` | Executable Racket DSL runtimes (`functional-v0.6/`, `decision-v0.2/`, `concepts-v0.2/`, `search-v0.4/`, `run.rkt`). |
| `corpus/` | Versioned source datasets (`decision-v0.2/` survey profiles & controls, `psych-101/`, `R01/`). |
| `data_processing/` | Data preparation and historical notebook builder scripts. |
| `learning/` | Historical research notebooks (`learning/notebooks/decision-dsl/`) and literature/reference library (`learning/reference/`). |
| `docs/` | Archived foundation versions (`docs/foundation/FOUNDATION-v*.md`) and historical design reviews (`docs/history/`). |
| `archive/` | Legacy and auxiliary materials (`archive/decision_patterns/`, `archive/omega-factory/`, `archive/learning-try/`). |

## Governing documents

- **Discovery workflow:** [functional-v0.6 design](design/functional-v0.6/DESIGN.md) and [stage operations](design/functional-v0.6/STAGES.md) (October 3, 2026)
- **Foundation:** [FOUNDATION.md](FOUNDATION.md) (v2.4, search under uncertainty; prior snapshots in `docs/foundation/`)
- **Design & evaluation:** [DESIGN.md](DESIGN.md) and [EVALUATION.md](EVALUATION.md)
- **Ratchet problem map & process model:** [releases/r1/map.md](releases/r1/map.md) and [library/processes/two-loop-discovery.v1.md](library/processes/two-loop-discovery.v1.md)

## Two-loop discovery workflow

```text
Original evidence -> Observation -> Concept synthesis -> Representation review
                                                            | (pass)
                                                            v
                     Explanation review <- Rule/Program search <- Rules
```

1. **Representation loop:** Extract observations, synthesize typed executable concepts, and independently review source fidelity, semantic coverage, concept meaning, and uncertainty preservation.
2. **Explanation loop:** Hold the reviewed representation fixed, construct rules and search executable reasoning programs, and independently evaluate intermediate grounding, executable validity, applicability, reconstruction, and counterexamples. Missing distinctions route back to the representation loop.

Controller CLI:

```bash
python3 .claude/skills/decision-discovery-cycle/scripts/cycle.py init /path/to/run --config /path/to/config.json
python3 .claude/skills/decision-discovery-cycle/scripts/cycle.py next /path/to/run
python3 .claude/skills/decision-discovery-cycle/scripts/cycle.py complete /path/to/run
python3 .claude/skills/decision-discovery-cycle/scripts/cycle.py status /path/to/run
```

## Verification checks

Run the 5 active `functional-v0.6` behavioral test suites (82 checks):

```bash
python3 .claude/skills/decision-discovery-cycle/scripts/test_stages.py
python3 .claude/skills/decision-discovery-cycle/scripts/test_cycle.py
python3 .claude/skills/decision-discovery-cycle/scripts/test_constructors.py
python3 .claude/skills/decision-concept-stage/scripts/test_synthesis.py
python3 .claude/skills/decision-rule-stage/scripts/test_search.py
```

Rebuild Console project pages locally:

```bash
python3 pages/build_pages.py
```

Historical Racket DSL v0.2 checks:

```bash
racket lib/representation/run.rkt < corpus/decision-v0.2/controls/satfin-hypothesis.dsl
raco test lib/representation/decision-v0.2/tests.rkt
raco test lib/representation/concepts-v0.2/tests.rkt lib/representation/concepts-v0.2/sample-tests.rkt
```
