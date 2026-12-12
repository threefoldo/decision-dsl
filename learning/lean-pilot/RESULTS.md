# A reusable proof reduced search cost on new participants

All three conditions produced the same conditional explanations on all 30 protected trials. One development-derived Lean helper cut search calls from 31 to 1. The existing bounded generator had the lowest total cost. This run demonstrates transfer of a proof shortcut within a decision family. It supplies no evidence of improved explanation quality or discovery of a new human strategy.

| Protected result | Existing generator | Fixed Lean + LLM | Expanded Lean + LLM |
| --- | ---: | ---: | ---: |
| Trials with at least one matching hypothesis | 28/30 | 28/30 | 28/30 |
| Trials with both products supported by rival hypotheses | 13/30 | 13/30 | 13/30 |
| Explanations passing all review checks and the mechanical match check | 4/30 | 4/30 | 4/30 |
| Model calls for search | 0 | 31 | 1 |
| Model tokens for search | 0 | 4,030 | 130 |
| Lean obligations proved | — | 60/60 | 60/60 |
| Obligations closed before calling the LLM | — | 29/60 | 59/60 |
| Protected search time, including Lean library staging | 0.01 s | 29.43 s | 19.52 s |
| Total charged tokens, including review and applicable Sleep cost | 22,116 | 26,146 | 36,888 |
| Total charged time | 37.96 s | 67.38 s | 107.96 s |
| Review-accepted trials per 100 charged seconds | 10.54 | 5.94 | 3.71 |

**What transferred.** The priority proof fragment occurred in 20 development trials across ten participants and 13 distinct ordered rating pairs. Abstracting over the two rating rows and their strict comparison saved 103 lexical tokens across the development proofs, including the new definition. On ten separate promotion trials, the median search cost fell from 130 tokens to zero with identical conclusions. The tally fragment occurred once and failed the compression gate. The promoted priority lemma was used on all 30 protected trials. Nine of those trials had an ordered rating pair absent from development and promotion. The learned lemma depends on no axioms. [Promotion record](run-01/freeze.json) · [Lean definition](run-01/Library.lean)

**What it cost.** Development search used 2,730 tokens, development and promotion representation reviews used 10,352, and paired promotion searches used 1,560. The expanded arm was charged all 14,642 tokens and 50.49 seconds, including consideration of the rejected helper. Protected reviews used 22,116 tokens per condition under standalone accounting. Identical outputs were reviewed once in an arm-blind context. The reported totals exclude common initial setup, exploratory smoke tests and the offline audit. [Trial data and totals](run-01/results.json)

**How to interpret the reviews.** All 30 representations passed review. On 13 trials, the two hypotheses supported opposite products, making either observed response compatible with one hypothesis. On two trials, neither hypothesis matched. The frozen reviewer omitted required verdict fields on eight trials and gave an explicit reconstruction verdict inconsistent with the mechanical match on three more. For example, in trial 63/1 tally favored the observed product T while priority favored Q. The reviewer marked reconstruction false, although this trial meets the declared at-least-one-match criterion. Two false-positive reconstruction judgments were blocked by the independent mechanical check. The registered all-checks-pass count of four is too sensitive to reviewer behavior to estimate explanation quality. The corpus records choices and evidence, while the actor's strategy remains unknown. [Search and review trace](run-01/trace.jsonl.gz)

**Verification.** The offline audit rebuilds the frozen environments, re-executes the existing generator, and rechecks each successful protected Lean proof. An additional fixed-order diagnostic tries the two supplied proof compositions without model ranking. It closed all 60 fixed-library obligations. The ranking model was dispensable for proof coverage on this two-action search space. The audit replayed 120 protected proofs across the two Lean arms, reproduced 30 generator outputs, and rejected a deliberately reversed comparison. [Offline audit](run-01/replay.json) The runner and reviewer are local frozen Llama 3 inference. No model weights were trained.

**Scope.** This is a standalone pilot with two supplied behavioral hypotheses, two retrieved proof compositions, and one Wake–Sleep cycle. It measures source-grounded conditional choice coverage and proof reuse. It does not establish open-ended concept discovery, independent human acceptance, novel-domain transfer, or single-choice prediction. The repository's shared theory library and production discovery controller were not modified.

**Run history.** During development, the local inference server intermittently ended its JSON stream without a completion receipt. A flat JSON stop delimiter resolved the transport issue before evaluation. A further attempt stopped before protected inference because source identifiers had gaps. The completed run froze its split from actual participant metadata, replacing the nonexistent identifier 26 with 41. No protected verdict was used to change the completed run. [Reproduction instructions](README.md) · [Frozen protocol](run-01/protocol.json)
