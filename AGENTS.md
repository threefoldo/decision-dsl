# Working on DecisionDSL

DecisionDSL turns a situation and a recorded choice into a set of possible explanations. Use reusable Lean 4 rules to test which reasons distinguish the choice from its alternatives. A consistent chain establishes what follows from its inputs. The person's actual motive can remain unknown.

## Skills and responsibilities

- You may create, update or retire project LLM skills as needed. Give each a specific job, defined inputs and outputs, and a way to check the result. Reuse an existing skill when it already covers the job.
- In the decision pipeline, use a frozen LLM only to translate source material into structured data. Start with [decision-translate](.claude/skills/decision-translate/SKILL.md). Skip the model when coded inputs already exist. Do not train model weights.
- Keep inferred motives, rankings, explanations and verdicts out of translator output. Lean generates and tests the candidate reasoning chains. Python handles data validation, execution and display.
- Put project skills in `.claude/skills/<name>/SKILL.md`. Update [the registry](library/index.v1.yaml) and [the catalog](library/catalog.v1.md) when skills change. Check callers and replay dependencies before removing a script. Historical notebooks, release archives and shared tools are separate from active project skills.

## Rules and evidence

- Add general principles to [DecisionPrinciples](lib/decision-principles/DecisionPrinciples/) and expose shared operations through `DecisionPrinciples.V1`. Express each scenario as data. Keep story names, case IDs and observed answers out of rule logic.
- Separate source evidence, assumed alternatives and later outcomes. Preserve unknowns and ties. Apply the same criteria to every option. Supply the recorded choice separately for scoring and evidence credit.
- Use [CaseTrace.lean](pages/CaseTrace.lean) for case runs. Test changes with a rival option, missing evidence and a changed answer. A different recorded answer may change the score but must leave forward predictions unchanged. Avoid `sorry` and unproved assumptions in proofs.
- Preserve frozen inputs, recorded results and release checksums. Put revised experiments in a new version. See [the library plan](design/knowledge-library-plan.md) for how to evaluate candidate rules across domains.

## Case pages

Keep the **problem** question and source ID at the top of each case. The questions live in [problems.psv](pages/problems.psv). Show the situation factors, rules called, intermediate results, surviving options and final checks for each run. Derive these from the actual inputs and Lean output. Include replay commands and keep model commentary out of the results.

Edit sources under `pages/`. The generated site in `pages/own/site/` is ignored by Git.

## Verification

Run the relevant checks from the repository root. The page checks require the generated site, Python with PyYAML, and the pinned Lean toolchain with Lake.

```sh
(cd lib/decision-principles && lake build)
python3 pages/case_runs.py 78836 --factors | python3 pages/case_runs.py --observed A
/usr/bin/python3 pages/build_pages.py
/usr/bin/python3 pages/test_pages.py
git diff --cached --check
```

For changes to a study, run its documented replay in [studies](lib/decision-principles/studies/). Report any unavailable dataset or skipped check.
