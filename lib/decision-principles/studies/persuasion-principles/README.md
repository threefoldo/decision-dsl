# Five principles in a second reconstruction

The first reconstruction left 123 of 285 eligible cases without a distinguishing clue. We revisited the same cases after seeing the answers. The original scores and the first reconstruction remain frozen. This comparison measures changes in candidate explanations. It cannot establish prediction accuracy or actual motives.

## From dialogue to input

A local screen located 430 recipient turns in 209 conversations for review. Codex inspected selected passages and relevant adjacent replies from fundraisers. The 68 observations in observations.psv cover 40 conversations. This is a targeted reading and may miss relevant facts. Search hits have no direct influence on scoring. R marks a recipient, P a fundraiser. Both roles have turn references. No raw transcripts are distributed.

Each case inherits its first reconstruction request. Only facts within the original window and separately marked reasons from the disclosure can enter. Neither the chosen amount nor a declaration to match another person supplies a standard. For example, the recipient in 3794 proposed splitting the payment equally. The split is part of the decision. There is no independent statement about fairness.

## Rules and controls

The library module DecisionPrinciples/Standards.lean treats each option as participation, nonparticipation or unknown relative to a particular proposal. For this study G takes part and K declines. Each rule assumes its own proposed reason takes priority. The shared chooseByRequirement function will select a single option only when it meets the criterion and all rivals fail it.

- Prior commitments. With a previous contribution alone, continuing a practice and having done enough are separate hypotheses. Both count as conditional paths. A habitual action or explicit limit can distinguish them. An “only if” condition alone does not suffice.
- Social influence. Test requested advice and a requested peer example separately. Each needs an inquiry and a corresponding response within the window. Assume the actor uses the example to decide whether to participate. It might instead affect only the amount.
- Fairness. A question about matching creates no obligation. Shared burdens require information about comparable peers. When that information is missing, show both hypothetical outcomes and exclude them from totals.
- Perceived cost. A tolerable expense needs a valued goal. Recognizing a need is a weak clue. Treating it as a personal priority and expecting the action to help are assumptions.
- Trust. A mandatory check that remains unmet can support deferral. A positive rating alone does not require action. In two sensitivity checks we assume that program spending is an adequate proxy for direct assistance and turn a preference for more than 90 percent into a requirement. Neither assumption is established.

The full comparison is the union of the first reconstruction’s directions and the new conditional directions. It can add an alternative or a first path. It cannot remove an earlier explanation. Coverage can only rise under this design. Multiple paths for the same option count once. The evidence tests remove each distinct signal from the new rules in turn. The original comparison stays fixed. Percentages remain in the separate threshold test.

## Results

| Cases | Recorded only | Both | Alternative only | Neither |
| --- | ---: | ---: | ---: | ---: |
| First reconstruction, 285 | 85 | 40 | 37 | 123 |
| Expanded rules, earlier evidence only | 66 | 26 | 39 | 154 |
| Expanded rules, with disclosure | 86 | 46 | 37 | 116 |
| Previously unsupported reserve subset, 16 | 2 | 2 | 0 | 12 |

At least one new test ran in 52 cases. Seven gained a first path. Four of these supported the recorded action alone, two supported both sides and one supported only the alternative. Four other cases gained a rival. Among the 16 previously unsupported reserve cases, 2894 and 4794 gained paths for giving. Prior contributions in 15205 and 6504 support competing interpretations. The cases in that subset had already informed rule design.

In 2894 the recipient requested a suggested amount at turn 2903. The fundraiser suggested a dollar at 2904. If the recipient follows this advice on whether to take part, G fits. Removing either signal removes this path. The small cost, good reputation and concern about direct delivery do not suffice independently. The recorded sign is positive. The exact amount was never a target.

The rules remain experimental. The next independent check should look for a comparable peer with a documented choice, an explicit repeat obligation and a budget or trust condition stated before the decision. Retain counterexamples and evaluate each rule separately.

## Replay

From the repository root, run the following with Python 3.10 or later and the pinned Lean toolchain.

```sh
python3 lib/decision-principles/studies/persuasion-principles/compare.py
python3 lib/decision-principles/studies/persuasion-principles/compare.py --case 2894
python3 lib/decision-principles/studies/persuasion-principles/compare.py --archive ../paper-copilot/data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip
```

The last command optionally rechecks speakers and source references. Each run verifies the prior checksums, reruns the first reconstruction directions in Lean and checks the stored results. The controls change the answers, rename and reverse options, make opportunities equal and remove evidence. The driver's team shift examples exercise the same library on another menu. No training or live model calls are needed.
