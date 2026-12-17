# How an action could lead to a later outcome

The [plan](PLAN.md) defines this follow-up to the [effectiveness study](../effectiveness/README.md). We keep the 11 development cases where considerations conflicted before applying priorities. No additional model calls, training or reserve data are needed for replay.

## Selection and interpretation

Of 20 immediate tests, ten had an outcome established by the plan or an expectation reported by the actor for at least one option. Both success and failure qualify. These ten tests involve eight decisions. Three cases lack an established starting point. Their earlier uncertainty stays visible. The alternatives, claims, signals and answer remain frozen.

[tests.psv](tests.psv) proposes a new success criterion for each eligible goal. A row supplies the starting stage and the target stage only. No row supplies a chain, preference or predicted winner. A single reviewer who had seen the decisions proposed these tests. They are hypothetical interpretations of the goals. For each test we hold the other goals fixed at their original level and assume earlier priorities remain applicable.

## Lean rules and controls

[Consequences.lean](../../DecisionPrinciples/Consequences.lean) works backward from the target with predecessor and derive. Each library step requires a separate condition. The conditions are hypotheses shared by both actions in a comparison. The current library gives one explicit mechanism per target. Dependencies run in one direction. The search rejects disconnected endpoints and allows at most four steps.

For each assignment of unknowns, propagate starts with the frozen effectiveness readings. The proposed route succeeds if the starting effect is present and all its conditions hold. The full test also allows each action to succeed by other means, independently. Only the terminal outcome replaces the tested goal. Intermediate stages never add votes. Effectiveness.compareEffects runs the same conditional principles and priorities on the revised effects. A failed path is compatible with another way of reaching the goal.

Lean checks three comparisons.

1. Enable all steps and exclude other means. The possible and robust winners must match run 4. Turn off each condition separately.
2. Allow each step to hold or fail, excluding other means. For each action find the smallest sets of assumptions that force it to win alone with the tested goal favoring it.
3. Allow other means too. Find the smallest sets that force a sole winner for any reason. Only this comparison is graded against the answer. Each set must work under every remaining assignment. Unspecified alternatives are possibilities with no evidence credit.

The library bounds exhaustive search at ten unresolved premises. Each count is a count of logical assignments. Assignments need not be equally plausible and some may be implausible together.

## What changed

| Measure | Result |
| --- | ---: |
| Later tests | 10 |
| Rule applications across chains | 21 |
| Complete assignments across tests | 752 |
| Robust answers with all steps enabled and no alternative means | 1 |
| Robust answers with uncertain steps and no alternative means | 0 |
| Robust answers allowing other means | 0 |

In the restricted test, two chains could favor the recorded choice and force it to win alone, four could do this for the rival and four could do it for neither. These are conditional explanations. A matching action can have other reasons. All ten full comparisons stayed open.

In Sagdkvu the student protected study hours. To conclude that the study plan supports assessment performance through those hours, Lean requires productive use, sufficient practice and preparation transferring to the test. Removing any step loses the earlier unique result. A further opportunity would require that the result qualifies the student for it. Check.lean exercises that fourth link separately without attributing this aim to the student.

In Saw5k19, keeping a calculator supports immediate access for study and lending it supports immediate access for someone else. Extending one goal at a time leaves the other consideration intact. Neither chain can select its own action alone under the existing priorities. In the earlier friendship decision Saiy2tk the desired relief was never established for either option. No new starting fact is invented.

## Reproduce from the project root

```sh
(cd lib/decision-principles && lake build)
python3 lib/decision-principles/studies/consequences/chains.py
python3 lib/decision-principles/studies/consequences/chains.py --case Sagdkvu
python3 lib/decision-principles/studies/consequences/chains.py --corpus ../paper-copilot/data/decision-corpus
```

The last command verifies the original source hashes and the 11 text digests. All replays run the earlier comparison and check frozen traces. The controls change the recorded action, rename and reverse the menu, remove evidence and equalize effects. Check.lean independently enumerates partial assignments on a three-step example to check the shortest sets returned by the search. See inputs.sha256, results.json and counts.json for the saved run.
