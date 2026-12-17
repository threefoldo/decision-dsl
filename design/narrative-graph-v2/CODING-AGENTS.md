# Coding agents for NarrativeGraph

[Design](DESIGN.md) · [Source preparation](../../data_processing/narrative_extraction/README.md) · [Programs and tests](../../lib/decision-principles/studies/narrative-graph-v2-2/README.md)

**Use an agent to improve a reusable artifact between runs.** Do not give an agent a failed decision and ask it to make the answer come out right. A patch that wins by changing the facts, relaxing the evidence check or giving one action a special rule would defeat the experiment.

The following division of work is a proposed pilot. The roles are interchangeable. No external coding agent is part of the evaluator. The only model permitted in the source pipeline is a frozen reader for uncoded text. All commands below use local, already coded material.

## Assign one change per job

| Job | Suggested owner | Inputs | Deliverable | Keep out |
|---|---|---|---|---|
| Source extraction maintenance | Codex | A reader discrepancy, source references, the frame and field contract | A failing fixture and a patch to the reader instructions, parser or source checks | Lean results, knowledge changes, scoring and edits to released facts |
| Independent challenge | Claude Code | The contract, authorized evidence and the proposed patch in a separate checkout | A counterexample or a test that distinguishes a real fix from a shortcut | Choosing a reading by model agreement or decision fit, changing the acceptance criteria |
| Knowledge maintenance | agy | Earlier deidentified conditions, option features and available cost categories | One proposed data entry, its scope, its basis and an exception | Raw text, decisions, outcomes, inferred motives, personal priorities and program edits |

For independence, export a small packet and give each agent a separate work area containing only the allowed sources, tests and schema. The packet generator runs locally in the full repository. The generated packet alone does not restrict what an agent can read if given the entire checkout. The reviewer can run the protected checks in a clean checkout. Keep private text local unless its use elsewhere has been authorized.

## 1. Repair a source reader

From the repository root, inspect the earlier comparison and export a single discrepancy.

```sh
src=data_processing/narrative_extraction
work=$(mktemp -d)
python3 "$src/review.py" --queue
python3 "$src/review.py" --source-job H30008.1 > "$work/source-review.json"
python3 "$src/test_review.py"
```

In the [saved checklist comparison](../../lib/decision-principles/studies/narrative-graph-v2-1/reading_checks.json), 42 of 196 readings failed validation. Of the 154 valid readings, 116 differed from the event inventory. The remaining 38 differed on other comparable facts. **128 valid readings added an access claim** relative to the reference. This overlaps the other categories. A disagreement identifies material to check against the source. The reference can itself be wrong.

For the phone purchase, one reading added an initial plan and availability for both options. Another added expense and action categories. The [source record](../../data_processing/narrative_extraction/v1/records/H30008.1.json) supports the purchase. The caller proposed delaying it. Neither the purchase nor a proposed comparison proves what alternatives were available.

**Codex task**

> Reproduce an unsupported availability claim in a fixture. Check that a purchase alone leaves availability unknown and that a separate explicit statement of access is preserved. Preserve all other fields and the original failure. Propose a change to the extractor or its checks. Do not infer a replacement claim, modify the release register or call the reasoning engine.

**Claude Code challenge**

> Try a source with two speakers, a different actor at the next decision, a later disclosure, a reordered menu and an extra assertion attached to a valid passage. Check which errors a structural test can detect. Keep questions of textual meaning for an independent source reviewer. Report omissions as well as additions.

A fresh extraction gets only its source, frame and the approved schema. Keep the discrepancy packet for maintainers. Never insert a missing event from the expected inventory. If a record fails, recreate it from the source and review a new version. If it passes but says too little, the graph must preserve that limit.

## 2. Check the handoff

```sh
study=lib/decision-principles/studies/narrative-graph-v2-2
python3 "$study/test_assemble.py"
```

The public [assembler](../../lib/decision-principles/studies/narrative-graph-v2-2/assemble.py) checks the independent release reference before emitting any graph. Reversing the menu, removing a goal, changing a reporter or deleting the choice invalidates the handoff. A replacement scenario cannot amend an observation. The raw source, translator output and review commentary stay outside Lean.

If a correct reviewed claim cannot be represented, supply two typed situations that should yield different traces and currently do not. That is a language issue. If an expressible program breaks a phase, symmetry or replay invariant, file an execution defect. Handle either in a separate change with fixed inputs.

## 3. Propose reusable knowledge

```sh
study=lib/decision-principles/studies/narrative-graph-v2-2
work=$(mktemp -d)
python3 "$study/knowledge.py" --knowledge-job > "$work/schedule.json"
python3 "$study/knowledge.py" --check-default "$study/defaults.json"
```

**agy task**

> Use the earlier circumstances and option features in the packet. Propose one conditional mapping to an existing cost property. Specify when it should fail, what would defeat it and what evidence would justify reuse. Return a separate JSON candidate and a scope note. Leave observations, option keys, priorities and the evaluator unchanged. Report insufficient evidence if the default would depend on one person's behavior.

**Independent challenge**

> Construct a case in another context with different option names. Split the required properties across options. Remove each condition, try a relevant exception on the wrong option, then put it on the affected option. Check that a direct observation takes precedence. Report any change outside the declared scope.

The [example entry](../../lib/decision-principles/studies/narrative-graph-v2-2/defaults.json) passed eight controlled schedule tests and changed no derived steps or decisions on 162 earlier inputs. A proposal that omits the exception or requires an incidental heavy workload fails. These are logical and regression checks. The premise still requires domain review and new source groups before general adoption.

## 4. Decide which change to keep

Record the reader, prompt, schema, source release, program and knowledge versions for each run. Preserve rejected attempts. Keep the evaluation cases unavailable to patch authors until the change is frozen.

| Comparison | Hold fixed | Report |
|---|---|---|
| Reader before and after | Raw sources, supplied frames, independent source review | Invalid records, missed and spurious events, wrong speaker or phase, unsupported assumptions, lost correct claims |
| Corrected source release | Program, settings and knowledge | Exact claim differences, changed paths, new gaps and lost matches. Credit these to source correction. |
| Proposed knowledge entry | Reviewed source release, program and scenarios | Which premises fired, which exceptions blocked them, new and lost links, new conflicts and effects outside scope |
| Program change | Reviewed source release and knowledge | Counterexamples under identical typed inputs, Lean proofs, fixed-policy replay and regressions |

Only after separate reviews should a combined run be evaluated on new groups. Keep all episodes of one account together. A single successful explanation can demonstrate feasibility. Reuse needs a separate case on which the same knowledge can be tested without seeing its decision.
