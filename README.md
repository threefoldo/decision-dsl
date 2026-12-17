# Decision DSL

DecisionDSL extracts decision principles from data and expresses them in a reusable Lean library. Its goal is broad coverage of human choices across domains. For each choice, an explanation is an executable chain from evidence about the situation and the person's reasons, through one or more library rules, to the observed choice. A chain can be sound under its stated assumptions while the person's actual reasoning remains unknown.

The Lean decision library is at version **1.7.0** (`import DecisionPrinciples.V1`), alongside the experimental **DecisionDSL v2** universal NarrativeGraph library (`import DecisionPrinciples.V2`). [v2 Design Spec](design/narrative-graph-v2/DESIGN.md) · [v2.1 reconstruction study](lib/decision-principles/studies/narrative-graph-v2-1/README.md) · [Original 20-case experiment](lib/decision-principles/studies/narrative-graph-v2/README.md) · [Source extraction](data_processing/narrative_extraction/README.md) · [v1 Library guide](lib/decision-principles/README.md) · [Version 1 source archive](releases/decision-principles/decision-principles-1.7.0.tar.gz) · [Interaction study](lib/decision-principles/studies/interaction/README.md) · [Cross-dataset explanations](lib/decision-principles/studies/cross-dataset-v1/README.md) · [100-decision review](lib/decision-principles/studies/reconstruction-100/README.md) · [Deeper motives and competing priorities](lib/decision-principles/studies/motives-100/README.md) · [Gap discovery](lib/decision-principles/studies/gaps-100/README.md)

This workspace is organized as a **Ratchet 5.4** project (`name: decision-dsl`, `owner: Norman`) with project-specific Console pages built from workspace records and experiments.

The [proposed library design](design/context-and-process/README.md) separates an actor's context from reusable reasoning processes. [Follow a Decision Quality review](design/context-and-process/decision-quality.md), [try six comparisons](design/context-and-process/rooms.html) or [inspect the evidence](design/context-and-process/review.md).

## Follow an experiment

**NarrativeGraph** starts from a reviewed source record. [Extraction](data_processing/narrative_extraction/README.md) checks the actor, timing, option origins and source passages before [graph assembly](lib/decision-principles/studies/narrative-graph-v2-2/assemble.py). If a claim is wrong or missing, correct it in a new source version. A successful explanation cannot validate the extraction.

Run `python3 lib/decision-principles/studies/narrative-graph-v2-2/examples.py theater` to see one order of reasons explain accepting a weekend invitation and declining Wednesday. [Save and replay the program](lib/decision-principles/studies/narrative-graph-v2-2/README.md) · [Check a translation or knowledge change](design/narrative-graph-v2/CODING-AGENTS.md)

Start with the [original conversation in case 15830](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-15830.html). Inspect its program before following the Lean rules and comparing the result with the record. The [verification report](https://ratchet.reasonrig.com/projects/decision-dsl/p/verification.html) covers 406 development comparisons across six datasets. Each of the 39 mismatches links to a source check and a proposed test.

The [follow-up report](https://ratchet.reasonrig.com/projects/decision-dsl/p/repair.html) revisits all 39 mismatches and 243 undecided cases. One experimental policy recovered 85 choices and withdrew one previous match. Compare [what changed in case 15830](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-15830.html#attempts) or [replay the study](lib/decision-principles/studies/repair-v1/README.md). These results informed the policy design. Fresh cases are needed to evaluate it.

The [task properties report](https://ratchet.reasonrig.com/projects/decision-dsl/p/properties.html) keeps the situation fixed and changes which requirements, thresholds and priorities apply. The experimental `DecisionPrinciples.V1.Properties` module reproduces the 81 earlier comparisons on all 406 programs. [Try a new task in JSON](lib/decision-principles/studies/properties-v1/README.md) or [see three outcomes from the same conversation](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-15830.html#properties).

Open the [reader’s guide](https://ratchet.reasonrig.com/projects/decision-dsl/p/guide.html), [experiment guides](https://ratchet.reasonrig.com/projects/decision-dsl/p/experiments.html) or [case index](https://ratchet.reasonrig.com/projects/decision-dsl/p/cases.html). The [knowledge library plan](design/knowledge-library-plan.md) lays out the next steps and how to decide whether a rule is ready for reuse.

The [NarrativeGraph study](lib/decision-principles/studies/narrative-graph-v2-1/README.md) includes 139 episode pages. After building the offline reader, open `pages/own/site/run-narrativegraph.html` to inspect two possible reasons for declining a trip, a purchase with a stated safety goal and a purchase with no supporting detail.

For an offline copy, run `/usr/bin/python3 pages/build_pages.py` and open `pages/own/site/index.html`. Run `/usr/bin/python3 pages/test_pages.py` to check the generated pages. The reader uses the study files in the workspace and the explanations in `pages/studies.yaml`. Record the input, approach, executable Lean example, results, assumptions and replay instructions there when adding a new experiment.

The [source review](lib/decision-principles/studies/narrative-review/README.md) took 123 fresh development records from the three-source queue. Eleven of 20 reported choices had evidence for both actions. Neither Lean test uniquely matched a decision on those eleven. Asking the local reader to repeat shared line numbers left exact matches at 3 of 25. Excluding 21 unanimous negative readings would have lost two reported choices with both actions available. The [walkthrough](lib/decision-principles/studies/narrative-review/translation.ipynb) compares a line mismatch with a change of event. Independent source review remains open.

The [three-source pilot](lib/decision-principles/studies/narrative-pilot/README.md) reviewed 90 Stack Exchange, Reddit SHP and Amazon records. It retained 26 reported choices and 17 open questions. Seven choices had evidence that both actions were available. Neither test distinguished the actions in those seven. The [experimental engine snapshot](releases/decision-principles/experimental-20261214/README.md) freezes these comparisons separately from the 1.7.0 release.

The [completed PersuasionForGood study](lib/decision-principles/studies/persuasion-final/README.md) reconciles [all 1,017 records](https://ratchet.reasonrig.com/projects/decision-dsl/p/pfg-inventory.html). Open the [final test](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-persuasionfinal.html) to compare the rules. Replay the 438 new cases with `python3 lib/decision-principles/studies/persuasion-final/finish.py`.

The [retrospective reconstruction](lib/decision-principles/studies/persuasion-reconstruction/README.md) uses Codex to translate additional evidence and Lean to test rival explanations in [285 eligible cases](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-abduction.html). Follow [an open case with an explicit reason](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-14810.html#reconstruction) or [a disagreement between chat and recorded payment](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-6730.html#reconstruction). The original predictions are preserved.

The [five-principle comparison](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-standards.html) adds prior commitments, social influence, fairness, perceived cost and trust requirements. In [2894](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-2894.html#standards), remove either the request for advice or its reply to see why the conditional explanation depends on both. The [study record](lib/decision-principles/studies/persuasion-principles/README.md) includes the replay commands.

The [follow-up study](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-follow.html) tests rules against later choices in eight accounts and 183 timing sequences. Follow [two invitations](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-follow-Sak03jb.html) or [participant 100](https://ratchet.reasonrig.com/projects/decision-dsl/p/sequence-time-100.html) through each elimination. [Replay the study](lib/decision-principles/studies/follow-through/README.md).

The [rival motives study](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-rivals.html) compares 13 decisions and seven hypothetical choices. Follow the [holiday at home](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-rivals-H122244.html) and the [separate room](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-rivals-Saudzqv.html), or [replay locally](lib/decision-principles/studies/rival-motives/README.md).

The [consequences study](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-consequences.html) follows ten chains in eight decisions. See [study time and exam performance](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-priority-Sagdkvu.html#consequences) and the [local replay](lib/decision-principles/studies/consequences/README.md).

The [effectiveness study](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-effectiveness.html) tests 130 assumptions about what actions achieve. See the [warning at work](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-priority-Sa7kj8e.html#effectiveness) and the [local replay](lib/decision-principles/studies/effectiveness/README.md).

The [priority study](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-priority.html) found competing reasons in 11 of 67 decisions. Two accounts supplied a usable priority. See the [study and calls case](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-priority-Sagdkvu.html) and the [local replay](lib/decision-principles/studies/priority-transfer/README.md).

The [cross-domain test](https://ratchet.reasonrig.com/projects/decision-dsl/p/run-transfer.html) compares 57 HappyDB and Scruples decisions using the same five principles and a separate goal comparison. In the [friendship case](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-transfer-Saiy2tk.html), habit and fairness suggest opposite choices. The [local study](lib/decision-principles/studies/standards-transfer/README.md) covers selection, exclusions, replay and limits.

### Reproduce a case

For a two-option comparison, use the [verification workflow](lib/decision-principles/studies/verification-v1/README.md#try-a-new-binary-program) to freeze the prediction before opening the answer file. The checker accepts one program copied from a case page or a batch of programs. A revised rule must earn its place on the same inputs and pass checks on fresh cases.

The page builder needs Lean 4 and Lake. Each build runs [one shared driver](pages/CaseTrace.lean) over 100 original cases, two controls and 20 new accounts. The [PersuasionForGood pilot](lib/decision-principles/studies/persuasion-pilot/README.md) adds 19 separate cases using frozen results from the same Lean driver. Run `python3 lib/decision-principles/studies/persuasion-pilot/replay.py` to verify them. The [50 additional conversations](lib/decision-principles/studies/persuasion-50/README.md) compare the pilot with experimental rules about sufficient reserves and uncertain delivery. Run `python3 lib/decision-principles/studies/persuasion-50/replay50.py` to verify the comparison. The problem questions and action labels are for display. The case results use the library rules and exclude the original model critiques and suggested tests. The archived studies retain their original methods.

```sh
python3 pages/case_runs.py 78836 --factors > /tmp/factors.json
python3 pages/case_runs.py --observed A < /tmp/factors.json
```

The first command exports the existing coding. For a new case a frozen LLM can translate source details into this same JSON format. Use the `Cue`, `End` and `Route` codes in [Evidence.lean](lib/decision-principles/DecisionPrinciples/Evidence.lean) and `Signal` and `Basis` in [Motives.lean](lib/decision-principles/DecisionPrinciples/Motives.lean). Supply two options and optionally a third test. Mark missing routes, pressure values or signals with JSON `null`. Reserve `stated` for explicit purposes. The source references identify the evidence to audit. Lean checks types and computes consequences, while source fidelity and the feasibility of each alternative require review.

For a channel comparison, supply the optional [interaction](lib/decision-principles/DecisionPrinciples/Interaction.lean) data as in 78836. Record the same person or group and time window for each option. Leave unreported availability unknown. The interaction study checks whether a possible explanation still holds if a proposed alternative was feasible. Run `python3 lib/decision-principles/studies/interaction/replay.py` for the full comparison.

The second command supplies the recorded choice separately for scoring. The translator supplies no inferred motive, ranking, explanation or verdict. These runs reuse the existing reviewer coding, which was made with the choice visible. They test conditional explanations of a known decision.

### Replay a batch

[batch_runs.py](pages/batch_runs.py) reads one structured request per line. Use a local cache to resume completed chunks, including the original input order. A rejected line produces an error entry and exit code 2 after the remaining requests finish. Failed builds and unexpected process failures stop the run. [Modes, verification and benchmark](releases/decision-principles/experimental-20261214/README.md)

```sh
work="$(mktemp -d)"
python3 pages/case_runs.py --input > "$work/requests.jsonl"
python3 pages/batch_runs.py --cache "$work/checkpoints" < "$work/requests.jsonl" > "$work/results.jsonl"
```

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
python3 pages/test_batch_runs.py
python3 lib/decision-principles/studies/verification-v1/verify.py
python3 lib/decision-principles/studies/verification-v1/donations.py
python3 lib/decision-principles/studies/verification-v1/test_verification.py
python3 lib/decision-principles/studies/repair-v1/revisit.py
python3 lib/decision-principles/studies/repair-v1/sensitivity.py
python3 lib/decision-principles/studies/repair-v1/challenge.py
python3 lib/decision-principles/studies/repair-v1/test_repair.py
python3 lib/decision-principles/studies/narrative-pilot/pilot.py
python3 lib/decision-principles/studies/narrative-review/replay.py
python3 lib/decision-principles/studies/narrative-review/inspect_round.py
python3 lib/decision-principles/studies/narrative-review/agreement.py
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
