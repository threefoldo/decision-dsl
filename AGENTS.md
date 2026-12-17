# Working on DecisionDSL

DecisionDSL turns a situation and a recorded choice into a set of possible explanations. Use reusable Lean 4 rules to test which reasons distinguish the choice from its alternatives. A consistent chain establishes what follows from its inputs. The person's actual motive can remain unknown.

## Skills and responsibilities

- Review each LLM skill before invoking it. Check its current instructions, referenced files, input format and expected output against the live caller. Historical copies and shared skills may describe retired workflows.
- You may create, update or retire project LLM skills as needed. Give each a specific job, defined inputs and outputs, and a way to check the result. Reuse an existing skill when it already covers the job.
- In the decision pipeline, use a frozen LLM only to translate source material into structured data. Start with [decision-translate](.claude/skills/decision-translate/SKILL.md). Skip the model when coded inputs already exist. Do not train model weights.
- Keep inferred motives, rankings, explanations and verdicts out of translator output. Lean generates and tests the candidate reasoning chains. Python handles data validation, execution and display.
- Put project skills in `.claude/skills/<name>/SKILL.md`. Update [the registry](library/index.v1.yaml) and [the catalog](library/catalog.v1.md) when skills change. Check callers and replay dependencies before removing a script. Historical notebooks, release archives and shared tools are separate from active project skills.

## Rules and evidence

- Add general principles to [DecisionPrinciples](lib/decision-principles/DecisionPrinciples/) and expose shared operations through `DecisionPrinciples.V1`. Express each scenario as data. Keep story names, case IDs and observed answers out of rule logic.
- For a new task, first try the [property evaluator](lib/decision-principles/DecisionPrinciples/V1/Properties.lean). Keep task settings separate from observed facts. Test a changed setting on the same options before adding another rule. The [property study](lib/decision-principles/studies/properties-v1/README.md) includes runnable examples.
- Separate source evidence, assumed alternatives and later outcomes. Preserve unknowns and ties. Apply the same criteria to every option. Supply the recorded choice separately for scoring and evidence credit.
- Use [CaseTrace.lean](pages/CaseTrace.lean) for case runs. Test changes with a rival option, missing evidence and a changed answer. A different recorded answer may change the score but must leave forward predictions unchanged. Avoid `sorry` and unproved assumptions in proofs.
- Verify the library in order. Show the source, present the exact program without the answer, run the existing rules, then compare the surviving options with the record. Distinguish a mismatch from opposing reasons, missing evidence and an unrecorded choice.
- For a mismatch, check the target and source coding first. Identify the disputed inference and test one change at a time. Reuse the rules to test a corrected input. Reuse the input to test a proposed domain or general rule. Keep corrections, lost matches and newly undecided cases separate. See the [verification study](lib/decision-principles/studies/verification-v1/README.md).
- Preserve frozen inputs, recorded results and release checksums. Put revised experiments in a new version. See [the library plan](design/knowledge-library-plan.md) for how to evaluate candidate rules across domains.

## Case pages

Make every case self-contained. At the top, show the source ID, question and a visible **Problem statement** with the situation and recorded decision. Show later outcomes separately when available. A question alone is insufficient. Keep the original source paraphrases in [problems.psv](pages/problems.psv) and the interaction additions in [new.psv](lib/decision-principles/studies/interaction/new.psv). The [donation pilot](lib/decision-principles/studies/persuasion-pilot/README.md) keeps its problem statements and evidence cutoffs in its own cases.psv. The [final donation study](lib/decision-principles/studies/persuasion-final/README.md) records 438 more cases in development.psv and reserve.psv. Use the frozen inputs, driver, study scripts and translator version for replay. The 79 reserved conversations have been used. Keep future tests separate. Keep all problem text outside the Lean input. Every run needs an option key and a link back to its problem.

The [donation reconstruction](lib/decision-principles/studies/persuasion-reconstruction/README.md) adds a separate Lean driver for 285 eligible cases. Preserve both the first chat position and the donation field. Keep each outside hypothesis generation. Distinguish earlier evidence, reasons at disclosure and context shown only for audit. Include the rival chains and missing premises.

The [five-principle comparison](lib/decision-principles/studies/persuasion-principles/README.md) adds separate speaker and timing checks. Keep hypothetical changes to thresholds and peer behavior out of the scored directions. Preserve the frozen study inputs and results when testing later revisions.

The [cross-domain check](lib/decision-principles/studies/standards-transfer/README.md) runs CaseTrace and Standards separately. Keep the two source inventories, grouping rules, review queue, cases, choices and rejected records aligned. Protect reserved groups and distinguish alternatives named in a source from those added for comparison.

The [priority study](lib/decision-principles/studies/priority-transfer/README.md) compares distinguishing reasons across both tests. Record speaker and scope separately from answers. Preserve opposing paths, unranked results and hypothetical comparisons. Test changes to the routes independently of changes to priorities.

The [effectiveness study](lib/decision-principles/studies/effectiveness/README.md) tests one goal at a time and reviews the 11 conflicting cases in detail. Use one success criterion per goal across both actions. Distinguish the actor’s expectation from plan details, third-party views and later outcomes. Report hypothetical assumptions separately and keep unsupported effects unknown.

The [consequences study](lib/decision-principles/studies/consequences/README.md) extends one earlier goal per test. Keep proposed later outcomes distinct from the source. Let Lean derive each step. Compare a broken link with alternative ways to reach the same goal. Give intermediate stages no additional weight.

The [rival motives study](lib/decision-principles/studies/rival-motives/README.md) separates physical company, contact channel, rest and commitments. Specify the person and time window. Keep supported contrasts separate from behavioral matches and hypothetical tests. A tie can allow only a one-sided distinction. Never score an invented response.

The [follow-up study](lib/decision-principles/studies/follow-through/README.md) uses shared Lean rules on successive menus. Freeze each forecast without its answer. Track earlier clues separately from behavioral fit. Distinguish a renewed offer, a new initiative, a revision and unknown access. Keep empty results visible and score the next choice separately from the choice that selected a rule.

Show the situation factors, rules called, intermediate results, surviving options and final checks for each run. Derive these from the actual inputs and Lean output. Include replay commands and keep model commentary out of the results.

Edit sources under `pages/`. The generated site in `pages/own/site/` is ignored by Git.

## Verification

Run the relevant checks from the repository root. The page checks require the generated site, Python with PyYAML, and the pinned Lean toolchain with Lake.

```sh
(cd lib/decision-principles && lake build)
python3 pages/case_runs.py 78836 --factors | python3 pages/case_runs.py --observed A
python3 lib/decision-principles/studies/interaction/replay.py
python3 lib/decision-principles/studies/persuasion-pilot/replay.py
python3 lib/decision-principles/studies/persuasion-50/replay50.py
python3 lib/decision-principles/studies/persuasion-final/finish.py
python3 lib/decision-principles/studies/persuasion-reconstruction/reconstruct.py
python3 lib/decision-principles/studies/persuasion-principles/compare.py
python3 lib/decision-principles/studies/standards-transfer/transfer.py
(cd lib/decision-principles && lake env lean studies/priority-transfer/Check.lean)
python3 lib/decision-principles/studies/priority-transfer/priority.py
python3 lib/decision-principles/studies/effectiveness/replay.py
python3 lib/decision-principles/studies/consequences/chains.py
python3 lib/decision-principles/studies/rival-motives/replay.py
python3 lib/decision-principles/studies/follow-through/follow.py
(cd lib/decision-principles && lake build DecisionPrinciples.V1.Properties && lake env lean studies/properties-v1/Check.lean)
(cd lib/decision-principles && lake env lean --run studies/properties-v1/MenuCheck.lean)
python3 lib/decision-principles/studies/properties-v1/replay.py
python3 lib/decision-principles/studies/properties-v1/test_properties.py
python3 lib/decision-principles/studies/verification-v1/verify.py
python3 lib/decision-principles/studies/verification-v1/donations.py
python3 lib/decision-principles/studies/verification-v1/test_verification.py
/usr/bin/python3 pages/build_pages.py
/usr/bin/python3 pages/test_pages.py
git diff --cached --check
```

For changes to a study, run its documented replay in [studies](lib/decision-principles/studies/). Report any unavailable dataset or skipped check.
