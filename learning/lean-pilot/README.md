# Lean and frozen-LLM pilot on expert ratings

The pilot compares three search procedures on real, participant-disjoint trials from the Hilbig product-quality task in Psych-101. Each trial supplies two products, four binary expert ratings per product, the experts' validity order, and the participant's recorded choice. Both strategies are declared hypotheses. Tally favors the product with more positive ratings. Priority follows the highest-validity expert who rates the products differently. A tie leaves that strategy unresolved. When the two strategies disagree, the runner retains both outcomes. The recorded response is available only for scoring and explanation review.

## Run or replay

From this directory, use Python 3.11+, the pinned Lean 4 toolchain, the [local Psych-101 snapshot](../../corpus/psych-101/README.md), and a local Ollama server with the model digest in [the protocol](run-01/protocol.json).

```bash
python pilot.py /tmp/new-ratings-pilot
python checks/replay.py run-01
```

The first command requires a new output directory. The second rechecks a completed run offline with Lean and the corpus. It verifies frozen inputs, reproduces the bounded generator's output, and replays successful protected proofs. Model prompts, raw replies, review decisions, intermediate witnesses, failed Lean attempts and exact proofs are preserved in the [compressed trace](run-01/trace.jsonl.gz).

## Experiment

| Condition | Search |
| --- | --- |
| Bounded generator | DecisionDSL's existing positive-rule search runs on the two pre-evaluated comparisons and enumerates their supported conditional conclusions. |
| Fixed Lean library + LLM | The same stimulus yields proposed comparisons. Lean checks each strict conclusion or tie against the original four ratings. The fast path tries assumption, reflexivity, decision and local proof search. For an open goal, retrieval selects compositions with the matching conclusion type. A frozen local Llama 3 ranks the two available compositions, and bounded search tries them in that order until Lean accepts a proof. |
| Expanded Lean library + LLM | Identical Wake procedure with development-derived helper lemmas available after the built-in fast path. The LLM is called only for goals that remain open. |

The narrow proof grammar permits one composition node with a criterion, a policy-to-criterion witness and a ground inequality proof. The search traces identify repeated nodes. Sleep abstracts their rating rows and comparison proof into arguments to a Lean lemma. This discovers reusable proof fragments within two supplied strategies. It does not invent behavioral strategies.

Sleep checks each helper and every affected development proof, then counts lexical tokens in the helper declaration and rewritten call sites. Promotion requires positive net compression, use by at least two participants with at least two distinct rating pairs, and a reduction in median tokens on paired promotion replay with identical conclusions and complete proof coverage. Each promoted helper has its own axiom audit. The [formal model](Ratings.lean) also checks asymmetry, ties, and binary-place scoring against direct first-difference comparison on the 16×16 possible rows.

The split assigns ten development participants, five for promotion, and fifteen for protected evaluation. Each contributes their first two trials. Participant 0 was inspected during design and assigned to development. The other participants are drawn by a fixed hash ordering of actual identifiers in the original 0–72 sampling frame. Participants may see repeated stimuli. The resulting test concerns transfer to additional participants in this task.

The comparison budgets 40 seconds and 2,048 tokens per search. The Lean arms enforce both limits. The generator uses its existing finite enumeration bounds, consumes zero search tokens, and records elapsed time. The local model uses temperature zero, a fixed seed and pinned weights. Independent review here means fresh, arm-blind inference contexts using the same model. Representation review precedes search. Explanation review checks the stimulus, conditional intermediate steps, rival outcomes and the observed response. Identical outputs receive one shared review, charged to each arm as a standalone cost. A match to either policy counts as coverage. It does not identify the participant's strategy or establish single-choice predictive accuracy.

The primary denominator includes search and review time, plus development and promotion time for the expanded arm. Search staging on protected Lean runs is charged. Shared corpus integrity checks, initial infrastructure setup and post-run audit are excluded. Token totals use the greater of the server's reported evaluation counts and returned context length. The trace flags incomplete server responses and charges them a conservative upper bound. Hardware, cache state and model serving affect elapsed time.

## Artifacts

- [Protocol, split, model digest and implementation hashes](run-01/protocol.json)
- [Frozen library and promotion decisions](run-01/freeze.json)
- [Promoted Lean definitions](run-01/Library.lean)
- [Per-trial outcomes and aggregate costs](run-01/results.json)
- [Measured results and interpretation](RESULTS.md)

## Executable choice from a stated reason

The current [donation and appointment reconstructions](../../lib/decision-principles/studies/requirements/Examples.lean) call the public rules directly. Historical entry points below remain replayable. Build the examples with `cd examples && lake build`. The [shared Lean rule](../../lib/decision-principles/DecisionPrinciples.lean) selects the sole option that satisfies a stated requirement when every rival is known to violate it. The [donation program](examples/Donation16208.lean) applies the speaker's plan to the amounts available from the task payment. The [appointment example](examples/Appointment.lean) applies the same rule to arrival times and demonstrates how an unknown time or a second qualifying service leaves the choice open. The appointment is an authored example. [Donation transcript, case 16208, turn 14](../notebooks/decision-dsl/functional-v0.6/data/heldout-2/inputs/batch-2.jsonl)
