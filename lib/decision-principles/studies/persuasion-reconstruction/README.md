# PersuasionForGood · reconstructing reasons

What assumptions could make a recorded decision understandable? We reused all 285 eligible menus, including 207 where declining was assumed available. The 222 controls and 510 unsampled screen misses remain outside the run. No earlier prediction, cutoff or result changed.

## Follow one decision

In PFG-6730 the recipient mentioned hunger and asked about trust at turn 6739. They asked about an adequate amount at 6741. At 6743 they offered fifty cents to feed children. They confirmed the amount at 6749. The separate donation field was zero.

1. Codex translated the earlier clues to need, allocationQuery and impactQuery. The disclosure adds helpAim. The offer itself supplies only a chat position. The later confirmation stays outside the run.
2. The same menu is assumed for every case. G can offer assistance or participation. K can preserve a reserve or an alternative use, defer until verification, avoid exposure, wait or respect a joint decision. These possible uses of the options are modeling assumptions.
3. Lean generates candidates without either label. Helping others through care and assistance distinguishes G if the gift makes a difference, reaches the children and this motive takes priority. The explicit feeding aim removes one missing premise. A question alone cannot establish distrust, a mandatory check or expected failure. No financial need was coded.
4. Only the giving chain has a supporting clue. It fits the offer in chat and points away from the recorded zero. Why the records differ remains unknown. A default or a change of mind would need additional evidence.

In PFG-14810, turn 14825 explicitly rejects spending as an effective way to help. The earlier test stayed open. The reconstruction blocks the assistance path. If avoiding ineffective spending takes priority, waiting conserves resources and favors K. In PFG-18372 a need and a requirement to consult a spouse support competing paths. No rule establishes which priority won.

## Method and limits

See [the plan](PLAN.md) and [the library](../../DecisionPrinciples/Abduction.lean). The reader reused frozen codes, inspected earlier recipient statements for selected additional clues in prior.psv and coded the first possible disclosure in disclosure.psv. Six cases lack such a turn. Of the 279 replies, 185 have a clear positive or zero position. In 36 it differs from the donation sign. A refusal of one requested amount may leave smaller gifts possible. Later context for selected examples is in context.psv and never enters the rules.

The earlier delivery codes distinguish questions, doubts, confidence that a gift works and expected failure. In the pilot and first follow-up a mixed reliability cue raises a question only. Explicit doubts are coded separately. A need is a clue for helping, even when concern and effectiveness must still be assumed. The same cue can enter several chains without accumulating votes. Feeling useful, effort, small cost, another party’s responsibility and procedure concerns are retained as gaps without dedicated rules.

The computed order puts chains with a supporting clue first and then counts missing premises. Equal costs tie. All chains assume the proposed route and that the consideration comes first. These shared assumptions are outside the cost. A path requires a matching route, end and motive in the library. When both options offer it, it cannot distinguish them. A blocked path or a chain without a supporting clue gives no credit. Each remaining direction counts once. Both directions can survive. This is a conditional comparison with an assumed menu, neither a probability nor a measure of accuracy.

| Cases | Evidence | Recorded only | Both | Alternative only | No distinguishing clue |
| --- | --- | ---: | ---: | ---: | ---: |
| All 285 | Earlier | 63 | 19 | 40 | 163 |
| All 285 | With disclosure | 85 | 40 | 37 | 123 |
| 204 previously open | With disclosure | 43 | 17 | 21 | 123 |
| 25 previously open reserve hits | Earlier | 1 | 2 | 2 | 20 |
| 25 previously open reserve hits | With disclosure | 5 | 2 | 2 | 16 |

The earlier column in each comparison uses the new rules and expanded earlier coding. For the old prediction status we retained the pilot score, the combined reserve and delivery test for the next 50, and the refined delivery test for the final batch. Groups overlap. The 37 eligible reserved hits exclude the additional eligible reserved miss. That case is included in the full 285.

This is a retrospective review by one Codex reader who could see the outcomes. Translation can miss or overstate clues. The original reserve was already used. No model was trained and no principle was promoted. The next check should use an independent reader and fresh cases with evidence about thresholds, alternative uses and the final choice.

## Follow-up review

Of the 16 open reserve hits without a distinguishing clue, 13 had no coded factor, two had questions alone and one had a small cost. A separate reading in gaps.psv records a recipient detail for each. Five replies offer little beyond the choice. In other cases the current coding can miss information such as past giving, a request for advice or a reported rating. A past gift, for example, could suggest either an ongoing commitment or an obligation already fulfilled. These notes and follow-up questions are outside the scored comparison.

## Replay

From the repository root with Python 3.10 or later and the pinned Lean toolchain, run the following commands.

```sh
(cd lib/decision-principles/studies/persuasion-reconstruction && sha256sum --check replay.sha256)
python3 lib/decision-principles/studies/persuasion-reconstruction/reconstruct.py
python3 lib/decision-principles/studies/persuasion-reconstruction/reconstruct.py --case 6730
python3 lib/decision-principles/studies/persuasion-reconstruction/reconstruct.py --archive ../paper-copilot/data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip
```

The checksum command verifies the study files. The first Python command checks the saved results and counts. The second prints one case, its exact request and both traces. The optional archive check verifies recipient turns and amounts. It cannot certify the interpretation of the words. Each case also runs with no clues, reversed options, flipped labels, equal opportunities and renamed options. The Lean driver checks an unrelated workplace menu, contradictory evidence and the distinction between questions and doubt.
