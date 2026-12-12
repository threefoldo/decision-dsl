# From decision principles to observed choices

## A choice with a checkable reason

In the Peterson data, participant 103 faced two gambles in block 2. P paid 39 points with probability 0.1 and 13 otherwise. C paid either 4 or 31 points, with both probabilities unspecified. The participant pressed C on the first choice in this block. [Source experiment](https://cocosci.princeton.edu/papers/peterson2021-science.pdf) · [Corpus](https://huggingface.co/datasets/marcelbinz/Psych-101)

The known gamble is worth 0.1 × 39 + 0.9 × 13 = 15.6 expected points. Suppose the chooser values points linearly and gives the two unspecified outcomes equal weight. Then C is worth (4 + 31)/2 = 17.5. That supplies a reason to choose C. Change only the treatment of ambiguity to the least favorable feasible distribution and C falls to 4, while P stays at 15.6. This reason favors P. Lean checks both conclusions. The keypress is observed. The transcript does not tell us which probabilities or motives this participant actually used. [Executable explanation with evidence and assumptions](Example.lean)

## Growth from a data gap

The development replay covered 356 gambling decisions. The expected-value rule lacked a valid distribution for 97. In 84 cases the text explicitly withheld probabilities. The other 13 contained printed masses inconsistent with a complete distribution. The added rule holds known probabilities fixed and allocates the residual mass among outcomes of unspecified probability. One policy takes the minimum expected utility over those allocations. The comparator gives the unknown outcomes equal mass. Both reduce to ordinary expectation when the distribution is fully known. Both decline inconsistent inputs. No parameters were fitted. [Initial results](initial-development.json) · [Extended development results](development/summary.json) · [Lean definitions](../../DecisionPrinciples/Foundations/Choice.lean) · [Maxmin expected utility](https://doi.org/10.1016/0304-4068(89)90018-9)

In the participant-disjoint gambling check, 147 choices became scorable under both policies and 37 remained unscorable. Equal mass matched 81 of the 147, worst case matched 70. They both matched 32 choices, only equal mass matched 49, only worst case matched 38, and neither matched 28. This supports keeping two explicit candidate explanations. Picking whichever matched after observing the choice would inflate apparent coverage. [Check summary](check/summary.json) · [Paired scores, inputs and outcomes](check/trials.jsonl.gz)

## Check results

Each row uses the same eligible trials for all its rival rules. Counts below are **unique correct choices / all eligible choices**, so abstaining cannot raise the score. A position-only baseline always chooses the more frequent side in the development split of the same experiment. Position can proxy offer ordering. These are repeated observations within participants and often reuse the same tasks across participants.

| Task | Check participants / trials | Lean predictions that matched | Development-majority side |
|---|---:|---|---:|
| Gamble, first response in each of the first four blocks | 179 / 716 | Expected points 286, linear loss aversion 297, cumulative prospect 298, maximin 356, maximax 374, equal residual mass 367, least favorable residual mass 356 | Right, 369 |
| Dated gains or payments, explicit wording | 183 / 2,028 | Undiscounted 917, exponential 796, hyperbolic 773, present-biased 931 | Left, 1,306 |
| Exploration, first free choice in each of the first twelve games | 17 / 204 | Sample mean 171, most recent reward 165, horizon-dependent exploration bonus 173 | Right, 105 |

The discounting specifications performed poorly against the position baseline. The exploration bonus added two correct choices over sample mean. On gambling, the cumulative specification gave a strict prediction on 524 trials, tied on 8 and lacked usable probabilities on 184. It matched 298 of the 524. These are results for the specified parameters and representations. They cannot establish or refute a whole theory. [All correct, wrong, tied and missing counts](check/summary.json) · [Gambling](https://cocosci.princeton.edu/papers/peterson2021-science.pdf) · [Time preference](https://www.nature.com/articles/s41562-022-01392-w) · [Exploration](https://pubmed.ncbi.nlm.nih.gov/25347535/)

### Big Five in negotiation

CaSiNo supplies measured trait scores. We used an explicit exploratory hypothesis. If the negotiators have opposite high and low priorities and share the same middle-priority issue, an above-midpoint agreeableness score predicts a proposer will offer the partner the larger share of that issue. Below the midpoint predicts keeping it. A midpoint score leaves the choice open. This uses the released score on its 1–7 scale. The BFI-2 item-scoring example in the library is separate from the instrument used by CaSiNo.

On 116 eligible first proposals from the existing check dialogues, 16 had midpoint scores. The trait hypothesis matched 42 of the 100 decisive proposals. Always keeping the larger share, the more frequent development action (12 of 21), matched 56 of the same 100. This particular bridge from trait to choice stays in the study. The evidence supports representing the five measured dimensions separately and asking for independent support for each proposed link to action. This check reuses previously examined dialogues and is split by dialogue ID. [Hypothesis in Lean](TraitBridge.lean) · [Counts](trait-results.json) · [CaSiNo](https://aclanthology.org/2021.naacl-main.254/) · [BFI-2](https://escholarship.org/uc/item/16x6n05t)

### What was fixed before the Psych-101 check

The baseline was replayed on development before adding the ambiguity policies. Predictors, corpus adapter and Lean toolchain were hashed before applying the extended models to the check participants. Lean received only pre-choice premises. Option keys and the actual response were joined for scoring afterward. The risk and time experiments use available IDs below 100 for development and 100–299 for checking. Exploration uses available IDs below 6 and 6–26 respectively. IDs are local to experiments. Participant 97, used in an earlier example, is in development. The source is the repository's existing Psych-101 training corpus. This is a within-corpus evaluation with no new data collection. No model training or inference service was required. [Freeze](freeze.json) · [Corpus adapter](study.py) · [All Lean comparison functions and parameters](Predict.lean)

Risk models use points, a zero reference, an illustrative loss multiplier of two and explicit rank weights. Known probabilities must sum to exactly one. For time choice we used annual retention 0.9, hyperbolic rate 1/9 and present-bias factor 0.8. We interpreted explicitly labeled payments as negative amounts. Unrecognized time wording excluded 85 development and 169 check trials. The long-horizon exploration model adds 4 divided by the number of observations for that option, a deliberately simple uncertainty proxy. The trait analysis was a separate exploratory test. Corpora contain many further experiments and dialogue types that this replay does not evaluate.

### Reproduce

Run in `lib/decision-principles`. The output directory supplied to each Psych-101 replay must be new. For the last command, supply the local CaSiNo release file.

```sh
lake build
lake env lean studies/foundations/Checks.lean
lake env lean studies/foundations/Example.lean
python studies/foundations/study.py development /tmp/ddsl-foundations-development
python studies/foundations/study.py check /tmp/ddsl-foundations-check
python studies/foundations/trait_study.py /path/to/casino.json
```

The saved per-trial files contain input frames, experiment-local participant and trial numbers, source line, option keys, predicted scores, directions and observed response. Psych-101 data are adapted from Binz et al. under Apache 2.0. The CaSiNo aggregate counts are derived from Chawla et al., CC BY 4.0. [Psych-101 release and license](https://huggingface.co/datasets/marcelbinz/Psych-101) · [CaSiNo release and license](https://github.com/kushalchawla/CaSiNo)
