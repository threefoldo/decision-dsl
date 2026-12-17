# Beliefs about what actions can achieve

This study follows the [priority comparison](../priority-transfer/README.md). The [plan](PLAN.md) keeps the same 67 choices, their cues, alternatives, rules and priority statements. No new reserve data or model training was used.

## Two questions

**How fragile is the original result?** The reference interpretation treats an action as effective for a supported end if any listed route serves that end. Rebuild each earlier comparison. Toggle one action and end pair at a time, leaving other effects and the priority statements intact. These tests can contradict plan details. They measure dependence on a coding assumption.

**What does the account establish?** Review all 11 decisions with competing reasons before priorities. For each supported end, specify a common test of success for the two actions in effects.psv. Record an expectation only when the writer describes it for that action and situation. A plan detail fixes a result only when the success criterion follows directly from the action as described. Other speakers and later outcomes do not fix expectations. Missing information allows both outcomes. The stricter comparison leaves plan details unknown too. This changes the evidence for effectiveness only. Earlier goals, principles and valid priorities still apply.

## Lean reasoning

1. [Effectiveness.reference](../../DecisionPrinciples/Effectiveness.lean) uses the existing route dictionary. In the evidence review, fixed and completions determine the possible success or failure of each action for every goal. Both options face the same test.
2. In each combination, compareEffects applies the existing priority rules to the goals that distinguish actions and to conditional principles. Joint success and joint failure give neither option an advantage. If a reason ceases to distinguish the options, priority statements involving it no longer select an option.
3. A possible winner survives somewhere. A robust winner wins alone in every completion under every permitted priority order. Varying unknowns independently gives a conservative test. Nothing assigns probabilities to completions.
4. For every option, sufficient searches partial assignments to unknown effects in increasing order of size. An assignment must be compatible with at least one completion. All compatible completions must select that option alone. An empty assignment means no extra assumptions are needed. No assignment means that changes in effectiveness alone cannot force that answer.
5. Only the grader reads the recorded decision. The scored result uses the account plus plan details. Keeping only the writer’s reported expectations is a separate sensitivity check.

The driver limits enumeration to the observed maximum of three goals on a binary menu. Six unknown links permit 64 complete assignments and 729 partial assignments. Duplicate or missing links, malformed menus and inconsistent comparisons cannot earn a match.

## Findings

46 of the 67 cases supplied a goal. Lean tested all 130 action and goal pairs and reproduced the previous results and three shared-route checks. Of the 36 original single choices, five relied on conditional principles without any goal to vary. Among the remaining 31, seven survived every single change, 22 could become open without reversing and two could reverse. A reversal takes precedence when other changes also open the same decision.

The detailed review covered one HappyDB and ten Scruples accounts, 20 end criteria and 64 combinations with plan details. Ten decisions stayed open. In Sagdkvu reserving the usual call hours for work met the study time test across all four combinations of contact effectiveness. Only that case robustly selected the recorded action. Removing plan details left all 11 open.

In Sa7kj8e the writer expects immediate compliance with a stern instruction. Assuming a gentle request would fail suffices to explain the stern approach. The account does not establish that failure. To select a gentle request alone, it must also secure compliance, spare feelings and have an advantage in that respect. In Saiy2tk, Saw5k19 and Sb95acf no assignment of unknown effects can settle the competing reasons. The first case pits routine against fairness even after varying relief. The others have competing reasons fixed by the plans and earlier rules.

The reviewer could see the decisions. Protective time, actual performance and emotional relief are different tests. Alternative definitions of success may change the findings. Neither claims of causality nor general accuracy follow from these development cases.

## Replay from the project root

```sh
(cd lib/decision-principles && lake build)
python3 lib/decision-principles/studies/effectiveness/replay.py
python3 lib/decision-principles/studies/effectiveness/replay.py --case Sa7kj8e
python3 lib/decision-principles/studies/effectiveness/replay.py --corpus ../paper-copilot/data/decision-corpus
```

The final command also verifies both archives and the 11 original text digests. The replay runs CaseTrace, Standards, Priority, the checks in Check.lean and the new driver. It compares earlier traces with frozen results, changes the scored answer, reorders and renames options, equalizes capabilities and removes evidence. Results are saved in results.json and counts.json. The original accounts remain local.
