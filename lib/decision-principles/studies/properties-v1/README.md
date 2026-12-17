# One set of comparisons for different tasks

[Compare task settings](https://ratchet.reasonrig.com/projects/decision-dsl/p/properties.html) · [Conversation 15830](https://ratchet.reasonrig.com/projects/decision-dsl/p/case-pfg-15830.html#properties) · [Plan](PLAN.md) · [Case register](cases.psv) · [Run totals](summary.json)

The experimental module `DecisionPrinciples.V1.Properties` applies a task description to a situation. A task can change which conditions apply, which options qualify and which reasons take priority. The same code also handles a new vocabulary supplied as data. The released 1.7.0 library, the V1 entry point and earlier experiments retain their original checksums.

## Follow one decision

The recipient in PFG-15830 wants to learn more about the charity at turn 15849. The development study coded this as a plan. Only the final reply makes research an explicit prerequisite and mentions the lack of time. The run excludes that reply. G gives a positive amount and K keeps the payment.

| How to treat the plan | Setting on a copy of the program | Lean keeps |
|---|---|---|
| Give a current investigation priority | Default | K |
| Consider the plan alongside care and reliability | `prioritizePlans=false` | G and K |
| Only an explicit prerequisite can delay this decision | `considerPlans=false` | G |

The recorded donation and the first clear chat position both give K. The first row reproduces the earlier study policy. The other two settings are unscored hypotheses. None of these runs establishes the person's actual motive.

From the repository root, save the input and forecast before supplying the answer.

```sh
study=lib/decision-principles/studies/properties-v1
work=$(mktemp -d)
python3 "$study/runner.py" --program PFG-15830 > "$work/input.json"
python3 "$study/runner.py" --forward < "$work/input.json" > "$work/forecast.json"
python3 "$study/runner.py" --inspect bounded < "$work/forecast.json"
python3 "$study/runner.py" --compare K < "$work/forecast.json"
python3 "$study/runner.py" --compare G < "$work/forecast.json"
python3 "$study/runner.py" --program PFG-15830 --set prioritizePlans=false > "$work/equal.json"
python3 "$study/runner.py" --forward < "$work/equal.json" | python3 "$study/runner.py" --inspect bounded
```

## Write a task in data

Start with [planning](examples/planning.json) or [service selection](examples/service.json). These share [one model](profiles/shared.json). The [room booking example](examples/rooms.json) defines a new model inside the program. It uses seat count, video, walking distance and quiet. No study adapter is required. The examples are synthetic and unscored.

```sh
study=lib/decision-principles/studies/properties-v1
python3 "$study/runner.py" --model shared
python3 "$study/runner.py" --forward < "$study/examples/service.json" | python3 "$study/runner.py" --inspect choice
python3 "$study/runner.py" --forward < "$study/examples/rooms.json" | python3 "$study/runner.py" --inspect room
```

For service selection, the default cost cap of 90 leaves basic and express eligible. Only express has the desired feature. At a cap of 60 only basic qualifies. At 59 no option qualifies. Raising the cap to 140 and requiring clearance leaves the comparison incomplete because custom's clearance is unknown. See the [settings](examples/tests.json) and [computed traces](examples.json).

### Input contract

* `profile` is `shared`, `comparison` or a model object. A task author specifies the model before reviewing answers. The comparison profile extends the shared vocabulary with [the historical study settings](profiles/comparison.json) and uses its own list of outputs. Use `--model comparison` to inspect the merged definitions.
* `parameters` overrides the declared boolean switches and nonnegative integer limits. Defaults belong to the task. Store observed properties on options and put hypothetical changes on separate copies. Use a consistent unit for each measure and its bound.
* `situation.evidence` contains earlier fact names or objects such as `{"fact":"recording","phase":"later"}`. Only `earlier` participates. `disclosure`, `later` and `hypothetical` are retained in the program for audit. Supply only earlier option properties. If a value was learned later, leave its earlier value unknown.
* `situation.options` contains at least two distinct keys, each with a `properties` object. A flag takes `true`, `false` or `null`. A measure takes a nonnegative integer or `null`. An omitted property is unknown. In the examples, `participates` describes whether a plan acts now and `feature` records whether it provides the stated benefit.
* Optional `claims` describe cited priority comparisons between reason names. The only applicable kinds are `actorComparison` and `primaryInScope`. Other speakers, different scopes and later claims receive no ordering effect. Both endpoints must be active. Cycles fail the run.
* Only the historical comparison uses `library`. The adapter carries seven sets of factors, earlier standards evidence and optional abduction inputs. No supplied predictions, goals, inferred motives, scores or observed key are accepted. The [CaseTrace](../../../../pages/CaseTrace.lean) calls use its binary forward interface. Use a standalone profile for a menu with more options.

### Model contract

1. Declare the input vocabulary in `facts`, `flags` and `measures`. Put defaults in `parameters`. A true switch contributes `@name` and cannot be supplied as evidence.
2. Use ordered `definitions` to derive conditions. In a gate all members of `all` must hold, every row of `any` needs at least one member, and a recorded exception in `unlessPresent` blocks the gate. A missing observation never establishes an opposite fact. Gate dependencies must already exist.
3. Put binding conditions in `requirements`. Active criteria apply to every option. A known failure excludes an option even if another property is unknown. If a surviving option has an unknown requirement, Lean suspends the recommendation. If no option qualifies, it reports `unavailable`. A sole eligible option is `required` and carries no evidence of preference.
4. Use `rules` for distinguishing reasons. Each has a name, a group, an optional gate and a conjunction of criteria. `families` reuse one gate and comparison for multiple fact, reason and group bindings. `present` and `absent` compare known booleans. `atLeast`, `atMost`, `above` and `below` compare a measure with a named bound. `highest` and `lowest` require complete values on the eligible menu. Unknown or equal comparisons do not give a direction. A tie at the best value can narrow a larger menu.
5. Compose groups in `steps`, using only earlier groups. `collect` pools distinct reasons. `first` stops at the first supported group even if it conflicts. `agree` requires every input to support the same single direction. `confirm` keeps the first direction only if the second group supports it. `extend` adds the second group if the first is empty or contains only revisable reasons. `only` and gated `drop` filters act on reason names. `ordered` applies admissible claims. Earlier losing reasons remain visible in the trace and only leaders pass to the next step. `outputs` names the steps to compare.
6. Keep the observed key out of the program. `--forward` records input and model digests, settings, derived conditions, eligibility, active comparisons and intermediate groups. `--compare` checks the forecast digest and passes only the menu, frozen results and answer to Lean. Digest checks detect changes to a saved run. They do not authenticate its author.

The [Lean evaluator](../../DecisionPrinciples/V1/Properties.lean) uses the existing requirement and priority operations. [PropertyTrace](../../../../pages/PropertyTrace.lean) connects the library projections and scores predictions in a separate mode. The [Python wrapper](runner.py) and [schema checks](profile_data.py) validate and transport data. Replays use the existing codes without a model call.

## What was verified

[inputs_map.py](inputs_map.py) reads the unlabelled [repair programs](../repair-v1/programs.jsonl.gz). It preserves the option roles and the separate proposed routes. As in the earlier study, a present or expected feature maps to true, absent to false, and possible or unknown to null. Original distinctions remain available in the source programs. Each forward replay runs CaseTrace, Standards, Abduction and Priority afresh. The old study-specific policy drivers are unnecessary for the new predictions.

* Across 406 programs and 81 policies, all 32,886 results agree on surviving keys, states, leading reasons, priority edges and distinct reason directions. The comparison also checks all seven CaseTrace readings and the original standards and abduction results. The general table uses 26 individual comparisons and eight families covering 61 bindings.
* In 51 trials across 41 cases the earlier run used both `event` and a qualified event name for the same evidence. The audit compares the distinct reasons after resolving that alias and records each merge in [parity.jsonl.gz](parity.jsonl.gz). The new trace counts the event once.
* With the earlier `bounded` policy there are 162 matches, 26 mismatches and 172 undecided predictions out of 360 recorded choices. Of the undecided results 163 have no direction and nine have opposing reasons. The 46 missing choices remain unscored. Among 161 first chat positions, the same forecasts give 43 matches, 18 mismatches and 100 undecided results.
* Each of [eleven changes](variations.json) alters one task parameter. At least one setting changes the default survivors for 63 of 406 programs across the six datasets. Count each case once. These variations have no score. [Changes](changes.jsonl.gz) distinguish changes in leading reasons from changes in surviving actions. The [full alternative traces](contrasts.jsonl.gz) preserve 101 separate interventions. In 69 the options changed. In the other 32 only the leading reasons changed.
* [Controls](controls.py) reverse menus, swap keys, mask source identities, remove evidence, equalize options or hide each side separately. Every policy is checked. The last four controls must return no reason. A changed recorded answer is scored against the very same forecast.
* These known development cases were used to design the comparison. They test implementation equivalence. They supply no independent accuracy estimate. The earlier assumption search and negative controls remain in the [original study](../repair-v1/README.md). A new rule or setting needs fresh evidence before promotion.

## Reproduce the saved run

Python 3.10 or later, Lake and the pinned Lean toolchain are required. Run from the repository root. This replay needs no local copy of the source corpus. See the [earlier study](../repair-v1/README.md) for the separate source audit.

```sh
study=lib/decision-principles/studies/properties-v1
(cd lib/decision-principles && lake build DecisionPrinciples.V1.Properties && lake env lean studies/properties-v1/Check.lean)
(cd "$study" && sha256sum --check --quiet replay.sha256)
python3 "$study/replay.py"
python3 "$study/test_properties.py"
```

The replay compares the regenerated [programs](programs.jsonl.gz) and [forecasts](forecasts.jsonl.gz) before reading prior trials and [scores](scores.jsonl.gz). For a separate experiment use a new version directory. Creation uses exclusive writes and refuses to replace earlier files.
