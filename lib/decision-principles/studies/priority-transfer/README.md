# Which reason takes priority?

A person might normally initiate a conversation and also want to stop being hurt. Which consideration came first? A reason can help explain a decision even when the account leaves its priority unknown.

## What was tested

The [plan](PLAN.md) covers 57 decisions from [standards-transfer](../standards-transfer/README.md) and a new search for comparisons, priority statements and exceptions to regular practice. The inventory is unchanged. From unused development groups, 10 HappyDB and 24 Scruples accounts entered the review. The search reached its caps in Scruples. HappyDB had fewer hits. The reserve stayed closed. See queue.psv for search hits, sample.psv for group and source digests, and review.psv for all 24 exclusions.

Codex translated ten decisions into cases.psv. Seven have explicit menus. The recorded roles are in choices.psv. The six reports of relative importance in claims.psv describe the speaker and scope independently of which action was taken. Two came from other speakers and one concerned dating rather than friendship. For the study group, both options could provide academic progress and contact. The other two comparisons distinguished the options. None of the three conflicting earlier accounts supplied a comparison between the relevant reasons.

One reader saw the outcomes. The sample targets relevant language. The additional cases are development examples. There was no second coding pass by an independent reader, no training, and no promotion of a behavioral rule.

## Follow a run

1. The existing CaseTrace driver tests each supported goal. Standards tests conditional principles on the same menu. For all 57 old decisions the replay checks the original inputs and both traces against frozen results.
2. [Priority.collect](../../DecisionPrinciples/Priority.lean) retains only paths that single out one option. Multiple paths under one reason carry no extra weight. Opposite interpretations of a reason remain possible together.
3. The actor’s explicit comparisons and stated priorities within scope constrain the order of distinguishing reasons. The binary menu makes the first distinguishing reason decisive. Remove all reasons with no predecessor repeatedly to check for cycles. In an acyclic order any initial leader can come first. Lean returns the union of the options those leaders support. An empty set of reasons leaves both open. A cycle invalidates scoring.
4. For each possible winner, Lean tests whether one of its exclusive leaders can outrank all opposing leaders. Each opposing leader needs at least one incoming edge to prevent it from going first. This gives sufficient sets of minimum size under these assumptions. The number of assumptions has no probabilistic interpretation.
5. Compare with no ordering, remove each comparison and reverse it. Separately test a stated end over an established routine and the opposite assumption. All these changes are hypothetical. Only the original run receives evidence credit. The outcome reaches the grader separately.
6. Replay after changing the answer, reversing the menu, exchanging keys, removing evidence and equalizing routes and participation. Check.lean also compares the algorithm with explicit enumeration of the six orders for all 64 directed graphs without self edges and eight assignments of three reasons to two options.

## Results

| Sample | Decisions | Conflicts before → after | No reason | Recorded only | Rival only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier | 57 | 3 → 3 | 21 | 28 | 5 |
| Additional | 10 | 8 → 6 | 1 | 3 | 0 |

In Saiy2tk either relief or fairness above the usual practice suffices to explain stopping. Continuing would require the practice to outrank both. The account gives neither order. Even putting the practice above relief leaves fairness in play.

Three route checks are in shared.psv. In Sagdkvu allowing short messages to maintain contact leaves study time decisive without using the stated priority. In Sa7kj8e allowing a gentle request to secure immediate compliance leaves consideration for feelings decisive and selects the rival. In Sabmdwi allowing study time during a friendship leaves relief and connection in conflict. These assumptions can change what an ordering explains. Test the effectiveness of each option independently before applying a general priority across settings.

## Replay from the repository root

```sh
(cd lib/decision-principles && lake build && lake env lean studies/priority-transfer/Check.lean)
python3 lib/decision-principles/studies/priority-transfer/priority.py
python3 lib/decision-principles/studies/priority-transfer/priority.py --case Saiy2tk
python3 lib/decision-principles/studies/priority-transfer/priority.py --corpus ../paper-copilot/data/decision-corpus
```

The last command also verifies the original source archives and reconstructs the new queue and sample. Raw text stays local. See results.json for the exact runs, counts.json for the aggregate and inputs.sha256 for the pinned inputs.
