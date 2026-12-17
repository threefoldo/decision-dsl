# Does a reason carry over to the next decision?

A rule can select the recorded action for the wrong reason. Ask what the same rule would predict on a later choice by the same person. [Plan](PLAN.md) · [Lean rule](../../DecisionPrinciples/FollowThrough.lean) · [Driver](Run.lean) · [Checks](Check.lean) · [Totals](counts.json)

## Two invitations

In Scruples account Sak03jb, a group invited the writer out. A separate friend also offered to go out. Some earlier group outings had left the writer feeling low. The writer declined both offers. About an hour later the writer contacted the separate friend and went out with them.

| Fixed priority | First menu | Later menu | Check |
| --- | --- | --- | --- |
| Stay in | Decline both | Stay in | Contradicted |
| Skip the social activity | Decline both | Stay in | Contradicted |
| Avoid the original group | Decline both or accept the separate invitation | Either action | Fits both, but leaves the first choice open |

The earlier negative experience is a contextual clue for avoidance. Declining an invitation leaves physical solitude unknown. The data do not tell us why the writer waited an hour.

## What counts as a test

1. Compare options on the same features without reading the answers. The social study uses eight earlier [motives](../../DecisionPrinciples/RivalMotives.lean) and two simple comparisons of participation and leaving home. Missing attributes admit either value. Each rule gets its own forecast. The earlier CaseTrace comparison runs separately for each pair of options.
2. Use the first answer to nominate rules that picked this action alone. Report which of these have an independent earlier clue. Keep a separate run admitting ties. In later rounds a tie that includes the answer keeps a rule alive.
3. Report when two remaining rules predict disjoint sets. Eliminate a rule when its set excludes the later answer. Lean proves that retained rules were already active. Preserve an empty set. A scope failure keeps the original rules for evidence purposes and labels the conditional calculation separately.
4. Test the first later choice with exactly one surviving policy before seeing that answer. A sole survivor at the end of a sequence would have no such test. Continue through the remaining choices. A lasting fit still leaves the person's intention uncertain.

## Social choices

The [audit](audit.psv) covers the three earlier overlapping cases, a two-decision boundary case and three further exclusions. The earlier accounts have no suitable second offer and answer. We searched unused development groups in the local HappyDB and Scruples inventory for changes of plan, refusals, renewed invitations and changes of company. Selection was exploratory. One reviewer saw the narratives including the answers. The [manifest](sources.psv) identifies the 15 documented reviews and their source digests. No reserved groups were opened for selection.

The [situations](cases.psv), [action features](options.psv), [first evidence and decisions](initial.psv), [comparison status](scope.psv) and [later answers](outcomes.psv) are separate. The predictor gets structured option attributes and the coded clue alone. Codex translated the accounts. Lean evaluated the rules. No model training or inference calls are needed for replay.

Of eight pairs, six had a later choice with usable alternatives. Four eliminated every strict initial candidate and two retained several. As a sensitivity check, restrict this to the five accounts with a renewed offer or request. Three then lose all candidates and two keep several. Sak03jb involved a new call initiated by the writer after declining two offers. Sa6pu2x simply reversed a reply to the same open invitation. None gave disjoint predictions among strict survivors. In Sa5f5qa the earlier resolution to suspend meetings fits both refusals, including a ten-minute visit. In Sad7s15 a stated need to rest fits both refusals. Other rules also fit those actions without the same evidence. Sad9bpa lacks verified access to an alternative and Sa6pu2x revises a single invitation. Neither receives elimination credit. [Full traces](social.json)

## Timing decisions

Use every parsed choice in the earlier Ruggeri check split in Psych-101. The original parser skips some wording, so the next parsed trial can have a gap in numbering. [Frozen study](../foundations/README.md) · [Predictor](../foundations/Predict.lean) · [Sequences](timing.json.gz)

The four fixed policies compare signed amounts, with payments negative. One uses face value. The other three use exponential discounting with retention 0.9, hyperbolic discounting with rate 1/9 and present bias with an extra factor of 0.8 for future amounts on top of exponential discounting. Higher wins. Masked predictions must match the original scores exactly.

Participant 100 chose 500 now over 550 in one year. Three discounting rules fit. For 500 now versus 600 in one year, exponential and hyperbolic each value the later amount at 540. Present bias values it at 432. Choosing 500 leaves only present bias. On the next trial it values 750 in one year at 540 and correctly predicts the later receipt. At trial 10 it favors 750 in two years over 500 in one year. The participant chose 500. No rule survives.

| Check | Result |
| --- | --- |
| First response | 54 people left one rule, 129 left several |
| First separating menu for the 129 | 106 left one rule, 23 left two |
| Next choice for the 106 | 27 matches |
| Next choice for all 160 with one remaining rule | 45 matches against 115 for always choosing left |
| Later contradicted a sole survivor | 156 people |
| All 2,028 decisions in 183 sequences | 177 left no rule, four left one, two left two |

The left baseline comes from 659 of 1,015 development choices. On the 160 selected tests the remaining rule always picked right. This comparison depends on the offer order. A descriptive check added after replay found that 57 of 170 participants with repeated ordered amount and delay pairs chose different sides at least once. Printed response keys could change. A deterministic preference using only those features cannot uniquely match both answers. These results concern four specific parameter settings and previously examined data. They do not establish a motive or validate the social features.

## Reproduce

From the repository root with the pinned Lean toolchain and Python 3.10 or later, run

```sh
(cd lib/decision-principles && lake build)
python3 lib/decision-principles/studies/follow-through/follow.py
python3 lib/decision-principles/studies/follow-through/follow.py --case Sak03jb
python3 lib/decision-principles/studies/follow-through/follow.py --person 100
```

The [replay](follow.py) checks [input hashes](inputs.sha256), development groups, guards, renamed and reordered actions, withheld clues, changed final answers, frozen timing scores, every trace and totals. To verify the original sources with Python 3.11 or later add `--corpus /path/to/decision-corpus`. This also reads `corpus/psych-101/raw/train/prompts_training.jsonl` in the repository. The release archive and previous study records remain unchanged.
