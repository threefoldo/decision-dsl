# Review: A foundation model to predict and capture human cognition

Reviewed 21 September 2026. Marcel Binz and colleagues, *Nature* 644, 1002–1009
(2025), [doi:10.1038/s41586-025-09215-4](https://doi.org/10.1038/s41586-025-09215-4).
The primary source is the supplied [22-page PDF](<../A foundation model to predict and capture human cognition.pdf>).
Page numbers below refer to that PDF; printed article pages are 1002–1009.

**My assessment: a substantial contribution to behavioral prediction and model discovery,
with a much narrower explanatory achievement than “capturing human cognition” can suggest.**
Its strongest contributions are a common format for many behavioral experiments, a broadly
useful predictor trained on their response histories, and a concrete way to use prediction
errors to improve explicit models. The experiments do not identify a unified human cognitive
mechanism or establish the reasoning process of a particular person.

For Decision DSL, the most useful reading is methodological: a powerful behavioral predictor
can challenge an explicit model and expose where it misses predictable behavior. Our task of
representing meanings, operations, evidence and reasoning remains distinct. The paper gives
no direct evidence for or against our particular dimension/domain grammar.

**What the model actually learns.** Psych-101 contains 160 experiments, 60,092 participants
and 10,681,650 choices, transcribed into about 253.6 million text tokens. Each prompt contains
instructions and the trial-by-trial history of a participant's session. The authors manually
transcribed the studies, preserving instructions where possible, making some simplifications,
and limiting prompts to approximately 32,768 tokens. Selection required accessible trial-level
data and the ability to express the experiment in text without substantial information loss.
(PDF pp. 1–2, 9.)

Centaur starts from Llama 3.1 70B. The base weights are frozen and quantized; rank-8 low-rank
adapters are trained for one epoch. Only human-response tokens contribute to the training
loss. Its central prediction is therefore:

```text
instructions + stimuli + earlier human choices and feedback
    → probability assigned to the next human response
```

This predicts what a participant does, including systematic mistakes, rather than simply
solving the task optimally. Most evaluation conditions on the person's actual earlier
behavior. In three additional simulations, the model receives its own previous responses,
testing whether human-like behavioral patterns survive when those human histories are no
longer supplied. Those two evaluation regimes answer different questions. (PDF pp. 2–4, 9.)

**What the results support.** The main split reserves 10% of participants within each
experiment. This tests new people in known experimental settings. Separate evaluations test
new cover stories, changed task structures and domains absent from behavioral fine-tuning.
The latter does not mean those domains were absent from Llama's original pretraining.

| Evaluation | Reported result | What it establishes, and its boundary |
|---|---|---|
| New participants in Psych-101 | Mean negative log-likelihood (NLL) 0.44 for Centaur versus 0.58 for Llama; approximately 992,867 evaluated responses. The cognitive-model comparison reports a 0.13 improvement and cognitive-model NLL 0.56. | Strong improvement in conditional response prediction. NLL measures probability assigned to observed responses, not percentage accuracy. Baseline coverage and aggregation differ, so these rounded figures should not be treated as one uniformly matched three-way statistic. PDF p. 3. |
| Two-step task with a new cover story | NLL 0.51 versus 0.63 for Llama and 0.61 for the cognitive model; 9,702 responses. | Transfer across a narrative change within a related task family. PDF p. 4. |
| Three-option bandit task | NLL 0.42 versus 0.62 and 0.98; 510,154 responses. | Transfer to a structural change. Fine-tuning included two-option and more-than-three-option bandits, so this is not transfer from no experience of multi-option decisions. PDF pp. 4–5. |
| Logical reasoning | NLL 1.65 versus 1.92 for Llama; 99,204 responses. No cognitive-model comparator. | Transfer beyond the logical-reasoning studies excluded from Psych-101. PDF pp. 4–5. |
| Simulated trajectories | Human-like exploration and a distribution of model-free/model-based behavior in selected tasks. | More demanding than one-step prediction with actual human history, but demonstrated in three paradigms rather than across the whole collection. PDF pp. 3–4. |
| Response times | Mixed-effects models using Centaur-derived response entropy report conditional R² 0.87, versus 0.75 and 0.77. | Useful association with response-time variation. Conditional R² includes random effects; it is not evidence that Centaur alone predicts 87% of unseen individuals' response-time variance. PDF p. 5. |
| Neural activity | Better held-out fMRI prediction in a two-step task with 94 participants. Sentence-reading improvement pooled across layers: 0.007 correlation units, 95% CI [0.0002, 0.013], p = 0.045. | Representations carry useful information for a trained neural decoder. In the five-person sentence dataset, no individual layer showed a significant benefit. PDF pp. 5–6, 9. |

The paper also reports six further out-of-distribution settings. This is useful breadth, but
the deep sequential decision task does not show a significant improvement over Llama
(p = 0.144). The claim that all these settings improve should therefore be distinguished from
a claim of significant gains in every setting. (Extended Data Fig. 4, PDF p. 14.)

**The most relevant example: using a predictor to improve an explicit rule.** Participants
choose between products described by four experts' binary ratings. The experts have different
stated validities. DeepSeek-R1 proposes counting positive ratings and consulting the most
valid expert to break ties. The authors formalize that suggestion, compare it with Centaur,
and inspect ten responses with the largest likelihood discrepancies. Those examples suggest
that high-validity ratings sometimes outweigh a majority even without a tie. The authors
replace the strict switch with a weighted combination of equal-weight and take-the-best
scores. AIC falls from 181.7 for the first discovered model to 71.7 for the revised model,
close to Centaur's reported 72.5; lower is better. (PDF pp. 6–7, 9–10.)

The useful research sequence is concrete:

```text
observed choices → candidate explicit rule → disagreements with a predictor
                → inspect the difficult cases → revise the rule → evaluate again
```

Centaur supplies a reference prediction; DeepSeek proposes a description; researchers
formalize, inspect and revise the model. This division of labor matters. An LLM-generated
explanation is a hypothesis to check, not a recovered account of the participant's thoughts.

For a worked example from the displayed rating patterns, let A = (1,0,0,1) and B = (0,1,1,1).
Equal weighting favors B, three positives versus two. The paper's take-the-best score uses
weights (1, 1/2, 1/4, 1/8), yielding 1.125 for A and 0.875 for B. Its revised score weights the
latter strategy by σ and equal weighting by 1−σ. The score difference is:

```text
A minus B = σ(1.125 − 0.875) + (1−σ)(2 − 3)
          = 5σ/4 − 1
```

For positive choice sensitivity, the model favors A when σ > 4/5; at σ = 9/10 the difference
is 1/8. Thus the revised account can predict choosing the minority-supported product without
requiring a tie. These are calculations from the published formula, not fitted estimates of
any participant's σ. They are reproduced in [review_checks.py](review_checks.py).

**Where I would qualify the claims.**

1. **History is a major part of the predictive advantage.** The baseline cognitive models
   are fitted with one shared parameter set per training experiment, whereas Centaur can
   condition on the held-out person's earlier responses. Some cognitive baselines also
   maintain task states; the point is not that all baselines lack history. However, Extended
   Data Fig. 3 shows that removing response history in two choice paradigms reduces Centaur
   to roughly cognitive-model performance. The authors explain that its above-noise-ceiling
   performance with history reflects information absent from the context-independent ceiling.
   This is a useful capability, but it motivates matched-history and adaptive or hierarchical
   baselines before attributing the whole advantage to superior psychological mechanisms.
   (PDF pp. 9, 13.)

2. **The discovered model does not uniquely identify a two-heuristic process.** This is my
   algebraic observation about the printed model. Before softmax, its score is
   `σ w_TTB·x + (1−σ) w_EW·x`, exactly the same as `w*·x`, where
   `w* = σ w_TTB + (1−σ) w_EW`. It is a constrained weighted-additive score. The study can favor
   this family over the particular fixed-validity WADD baseline it tested. Choice likelihood
   alone cannot distinguish the mixture interpretation from the equivalent single score, nor
   show that the participant executes a sequential search procedure. The formula mixes
   scores; it is not a latent trial-by-trial selection of one heuristic. The check script
   verifies score equivalence over all pairs of four-bit ratings and eleven σ values, in
   addition to the algebraic identity. (PDF p. 10, visually checked.)

3. **The discovery example needs a fresh confirmation set.** Participants are held out from
   Centaur's fine-tuning, but their behavior is subsequently used to propose, fit and revise
   the explicit models. That protects the original predictor comparison; it does not make
   those same responses untouched tests of the final discovered rule. AIC penalizes fitted
   parameters, but does not by itself account for this adaptive search over structures. The
   main paper describes no second, untouched confirmation set for the final discovery.
   The available [figure code](code/camera_ready__fig5.py) also treats Centaur as a fixed
   external predictor with AIC equal to twice its NLL, while adding local parameter penalties
   for the fitted cognitive models. This is not a measurement of the total complexity of
   a 70B-parameter model versus a two-parameter theory. (PDF pp. 9–10; author repository
   snapshot recorded in [sources.json](sources.json).)

4. **Neural decodability does not establish mechanism identity.** Cross-validated regression
   from internal representations to fMRI is meaningful evidence of predictive information.
   It does not establish the same causal computations, memory constraints or conceptual
   geometry in model and brain. The authors themselves note that the strongest two-step
   alignment is in left motor cortex and may reflect successful choice prediction. The
   sentence-reading gain is small and significant only when pooled across layers. Those
   qualifications should travel with the neural-alignment headline. (PDF pp. 5–6, 9, 16.)

5. **Generalization is bounded by the data and interface.** The authors acknowledge a strong
   Western/educated/industrialized/rich/democratic population bias, an emphasis on learning
   and decision-making, limited individual-difference information, and selection against
   experiments difficult to express in language. A full text history is also not itself a
   model of a person's limited memory or perception. Logical reasoning was new to behavioral
   fine-tuning, not necessarily to pretraining. Their LogProber check finds no contamination
   signal under its criterion; that does not establish complete absence of prior task
   knowledge. These are boundaries on scope, not evidence that the observed gains are absent.
   (PDF pp. 7, 9, 11.)

6. **Some quantitative reporting deserves reconciliation.** Main-text significance tests
   operate over very large response counts although observations are grouped within people
   and tasks. I would ask for participant/task-clustered uncertainty and task-balanced
   summaries before interpreting tiny p-values as the strength of cross-domain generality.
   There is also a specific internal discrepancy: Extended Data Table 1 contains at least
   two grouped rows favoring the cognitive baseline—Horizon task (0.4032 versus 0.3595 NLL)
   and Grammar judgement (1.4355 versus 1.4127)—whereas the main text says all but one
   experiment. I visually checked these numbers. I would not repeat that exact universal
   comparison without resolving its aggregation/version boundary. Neither issue by itself
   overturns the broad pattern of prediction improvements. (PDF pp. 3, 9, 18.)

**Implications for this project.** These are my proposals, not findings established by the paper.

| Project concern | What this paper contributes | What remains our responsibility |
|---|---|---|
| Concepts, dimensions and domains | A behavior-trained model may encode regularities useful for predicting judgments. | Explicit quality identity, applicable operations, domain constraints and evidence for a proposed conceptual representation. Neural fit does not admit our ontology. |
| Individual decisions | Sequential observations let prediction adapt to behavior within a session. | Separate what was shown, what was chosen, what feedback arrived, what the person could know, and which internal state is hypothesized. |
| Mechanism discovery | A strong predictor helps locate failures of a simpler rule. | Preserve candidate status; compare competing formulations; test new people, items and conditions after discovery. |
| Executable DSL | The paper supplies concrete examples requiring aggregation, stochastic response, learning and history. | Our current ordered first-match policy is a bounded account. Any new operations need explicit shared semantics and versioned examples; a fit does not authorize invented person-level rules. |
| Validation | Compare next-choice prediction and full simulated trajectories, plus held-out task changes. | Test source fidelity, information boundaries, behavior and process identification separately. A runnable program need not be the person's actual procedure. |

The most useful next study would start with one trial-level decision paradigm, such as this
multi-attribute task, instead of immediately increasing grammar breadth. Preserve instructions,
visible ratings, available history and observed choices. Formalize the fixed weighting rule,
tie-breaking rule and revised score family as explicit hypotheses. Split discovery from
confirmation by participant and item/condition, and give all predictors comparable information.
Evaluate held-out probabilities and deliberately conflicting cue patterns. If the goal is to
identify search or stopping processes, obtain additional process or intervention evidence;
choice-equivalent formulas cannot be separated by more of the same choice observations alone.

This follows the project's existing distinction between
[observed behavior and hypothesized processes](../../../RESEARCH-STRATEGY.md).
Centaur is a plausible reference predictor for that work. Its outputs should not be used as
ground-truth explanations or as a reason to fill the unknown policies in our survey profiles.
No DSL, sample data or notebook was changed as part of this review.

**Reading and verification scope.** I read the supplied main article, Methods and extended-data
captions; inspected rendered equations, noise-ceiling and transfer figures, the metrics table,
and the appended reporting summary; and inspected two small author-repository scripts without
executing them or downloading their datasets. The separate supplementary-information document
was located but could not be retrieved: the institutional endpoint returned HTTP 403 and the
publisher CDN hostname did not resolve. Its full prompts and detailed baseline specifications
therefore remain unverified in this review. I did not rerun Centaur, refit models, reproduce
fMRI analyses or review the later debate as a literature survey.

The publisher's [Crossmark record](https://crossmark.crossref.org/dialog/?doi=10.1038%2Fs41586-025-09215-4)
reported the document current when checked. That is a publication-status check, not independent
validation. Source versions, access failures and exclusions are recorded in
[sources.json](sources.json) and [research-log.md](research-log.md).
