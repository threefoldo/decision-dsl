# Decision DSL

DecisionDSL extracts decision principles from data and expresses them in a reusable Lean library. Its goal is broad coverage of human choices across domains. For each choice, an explanation is an executable chain from evidence about the situation and the person's reasons, through one or more library rules, to the observed choice. A chain can be sound under its stated assumptions while the person's actual reasoning remains unknown.

The Lean decision library is at version **1.6.0**. Use `import DecisionPrinciples.V1` for the full public API. [v2 Design Spec](design/narrative-graph-v2/DESIGN.md) · [Library guide](lib/decision-principles/README.md) · [Version 1 source archive](releases/decision-principles/decision-principles-1.6.0.tar.gz) · [Cross-dataset explanations](lib/decision-principles/studies/cross-dataset-v1/README.md) · [100-decision review](lib/decision-principles/studies/reconstruction-100/README.md) · [Deeper motives and competing priorities](lib/decision-principles/studies/motives-100/README.md) · [Gap discovery](lib/decision-principles/studies/gaps-100/README.md)

This workspace is organized as a **Ratchet 5.4** project (`name: decision-dsl`, `owner: Norman`) with project-specific Console pages built from workspace records and experiments.

## Follow an experiment

**NarrativeGraph** starts from a reviewed source record. [Extraction](data_processing/narrative_extraction/README.md) checks the actor, timing, option origins and source passages before [graph assembly](lib/decision-principles/studies/narrative-graph-v2-2/assemble.py). If a claim is wrong or missing, correct it in a new source version. A successful explanation cannot validate the extraction.

Run `python3 lib/decision-principles/studies/narrative-graph-v2-2/examples.py theater` to see one order of reasons explain accepting a weekend invitation and declining Wednesday. [Save and replay the program](lib/decision-principles/studies/narrative-graph-v2-2/README.md) · [Check a translation or knowledge change](design/narrative-graph-v2/CODING-AGENTS.md)

The [NarrativeGraph study](lib/decision-principles/studies/narrative-graph-v2-1/README.md) includes 139 episode pages. After building the offline reader, open `pages/own/site/run-narrativegraph.html` to inspect two possible reasons for declining a trip, a purchase with a stated safety goal and a purchase with no supporting detail.

Start with [one decision from source to result](https://ratchet.reasonrig.com/projects/decision-dsl/p/guide.html), then open the [experiment guides](https://ratchet.reasonrig.com/projects/decision-dsl/p/experiments.html) or [100-case index](https://ratchet.reasonrig.com/projects/decision-dsl/p/cases.html). The [knowledge library plan](design/knowledge-library-plan.md) lays out the next steps and how to decide whether a rule is ready for reuse.

For an offline copy, run `/usr/bin/python3 pages/build_pages.py` and open `pages/own/site/index.html`. Run `/usr/bin/python3 pages/test_pages.py` to check the generated pages. The reader uses the study files in the workspace and the explanations in `pages/studies.yaml`. Record the input, approach, executable Lean example, results, assumptions and replay instructions there when adding a new experiment.

### Reproduce a case

The page builder needs Lean 4 and Lake. Each build runs [one shared driver](pages/CaseTrace.lean) over the 100 coded cases. The problem questions and action labels are for display. The case results use the library rules and exclude the original model critiques and suggested tests. The archived studies retain their original methods.

```sh
python3 pages/case_runs.py 78836 --factors > /tmp/factors.json
python3 pages/case_runs.py --observed A < /tmp/factors.json
```

The first command exports the existing coding. For a new case a frozen LLM can translate source details into this same JSON format. Use the `Cue`, `End` and `Route` codes in [Evidence.lean](lib/decision-principles/DecisionPrinciples/Evidence.lean) and `Signal` and `Basis` in [Motives.lean](lib/decision-principles/DecisionPrinciples/Motives.lean). Supply two options and optionally a third test. Mark missing routes, pressure values or signals with JSON `null`. Reserve `stated` for explicit purposes. The source references identify the evidence to audit. Lean checks types and computes consequences, while source fidelity and the feasibility of each alternative require review.

The second command supplies the recorded choice separately for scoring. The translator supplies no inferred motive, ranking, explanation or verdict. These runs reuse the existing reviewer coding, which was made with the choice visible. They test conditional explanations of a known decision.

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
| `.claude/` | [Input translation](.claude/skills/decision-translate/SKILL.md) and the offline ratings pilot’s pinned search helper. |
| `design/` | Versioned design records including [functional-v0.6 DESIGN](design/functional-v0.6/DESIGN.md) and [STAGES](design/functional-v0.6/STAGES.md). |
| `lib/decision-principles/` | Importable Lean library of general decision principles. |
| `lib/representation/` | Executable Racket DSL runtimes (`functional-v0.6/`, `decision-v0.2/`, `concepts-v0.2/`, `search-v0.4/`, `run.rkt`). |
| `corpus/` | Versioned source datasets (`decision-v0.2/` survey profiles & controls, `psych-101/`, `R01/`). |
| `data_processing/` | Data preparation and historical notebook builder scripts. |
| `learning/` | Historical research notebooks (`learning/notebooks/decision-dsl/`) and literature/reference library (`learning/reference/`). |
| `docs/` | Archived foundation versions (`docs/foundation/FOUNDATION-v*.md`) and historical design reviews (`docs/history/`). |
| `archive/` | Legacy and auxiliary materials (`archive/decision_patterns/`, `archive/omega-factory/`, `archive/learning-try/`). |

## Active workflow and verification

The [project catalog](library/catalog.v1.md) lists the translation skill, the Lean driver and the scripts required for the case pages. New cases use [decision-translate](.claude/skills/decision-translate/SKILL.md) only when source material needs coding. A structured input can go directly to Lean.

```sh
/usr/bin/python3 pages/build_pages.py
/usr/bin/python3 pages/test_pages.py
```

## Historical work

The [functional-v0.6 process](library/processes/two-loop-discovery.v1.md), [stage records](design/functional-v0.6/STAGES.md), [foundation](FOUNDATION.md) and [Ratchet problem map](releases/r1/map.md) document the earlier Racket experiments. The old controller and its workers are available in Git at `0d5be88`. The [Lean ratings pilot](learning/lean-pilot/README.md) has a separate offline replay.

Historical Racket DSL v0.2 checks:

```bash
racket lib/representation/run.rkt < corpus/decision-v0.2/controls/satfin-hypothesis.dsl
raco test lib/representation/decision-v0.2/tests.rkt
raco test lib/representation/concepts-v0.2/tests.rkt lib/representation/concepts-v0.2/sample-tests.rkt
```
