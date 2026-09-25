# Chapter-by-chapter DSL coverage

These 47 notebooks evaluate **decision-v0.2** against selected requirements from every numbered chapter of the three foundation books. Each shows the source idea, a complete editable DSL probe, actual outputs, a changed-input experiment, worked explanations, and Codex's source-based review.

Start with [DQ 8: a calculation that works but loses the tree](decision-quality/08_sound_reasoning.ipynb), [Baron 14: attributes are not interchangeable utilities](thinking-and-deciding/14_decision_analysis_and_values.ipynb), and [RWC 2: domains govern operations](reasoning-with-concepts/02_conceptual_spaces_as_a_framework.ipynb). For a major missing capability, try [RWC 8: analogy](reasoning-with-concepts/08_analogies.ipynb).

Read the source account and predict the result before executing. Select **SolveIt (GPT-5.6)** and Restart & Run All to replay offline. Edit the visible DSL or counterfactual replacement, rerun, and compare with the worked explanation. `%prompt` supports optional live questions; empty question cells make no model calls. All teaching cells and outputs remain visible.

**Coverage means preserving a stated requirement, not obtaining an `ok` status.** A row may be represented while another essential row is missing. Many programs are explicitly inadequate book-case fragments. Authored controls test stipulated meanings and do not count as natural case evidence. Missing-operation calls are diagnostic failed attempts, not added keywords. The grammar stays unchanged.

The [coverage report](../../../reference/CHAPTER-COVERAGE-REPORT.md) separates working semantics, missing semantics, source uncertainties, and functional performance. [coverage.json](coverage.json) records the authored source-to-requirement assessments; [execution-results.json](execution-results.json) retains actual program results and timings; [FROZEN-BASELINE.json](FROZEN-BASELINE.json) pins contracts and sources. These files are evidence companions, not required reading for an individual notebook.

For comparison without opening all notebooks, use the [chapter matrix](CHAPTER-MATRIX.md) and [trace to the 26 framework families](FRAMEWORK-TRACE.md). The [requirement CSV](coverage.csv) is available for filtering; it contains assessments, not automatically generated pass scores.

The review is same-author and selective: all chapters are represented in the study, but not every claim, concept, exercise, or book problem has been inventoried. It does not establish “most concepts/problems covered,” universal expressiveness, or human prediction accuracy.

## Decision Quality (2016)

| Chapter | Executable question |
|---|---|
| [1. The Power of Decisions](decision-quality/01_the_power_of_decisions.ipynb) | Can a favorable belief, an adopted choice, and an actual outcome remain distinct? |
| [2. The Requirements for Decision Quality](decision-quality/02_the_requirements_for_decision_quality.ipynb) | Can a weak requirement stop closure even when the others are sufficient? |
| [3. Getting to Decision Quality](decision-quality/03_getting_to_decision_quality.ipynb) | Can the effort chosen for a decision depend on an explicit diagnosis? |
| [4. The Appropriate Frame](decision-quality/04_the_appropriate_frame.ipynb) | Can expanding the frame expose alternatives excluded by the first question? |
| [5. Creative Alternatives](decision-quality/05_creative_alternatives.ipynb) | Can a strategy table become a composed alternative instead of a suggestive label? |
| [6. Relevant and Reliable Information](decision-quality/06_relevant_and_reliable_information.ipynb) | Can a forecast remain attributed uncertainty rather than an observed fact? |
| [7. Clear Values and Tradeoffs](decision-quality/07_clear_values_and_tradeoffs.ipynb) | Can cash, preference-equivalent income, time discounting, and risk treatment be distinguished? |
| [8. Sound Reasoning](decision-quality/08_sound_reasoning.ipynb) | Can the runtime reproduce a weighted comparison without claiming a general decision-tree solver? |
| [9. Commitment to Action](decision-quality/09_commitment_to_action.ipynb) | Can commitment prescribe action without fabricating that the action occurred? |
| [10. Biases and Traps in Decision Making](decision-quality/10_biases_and_traps_in_decision_making.ipynb) | Can a belief and its supporting reason be inspected without endorsing them? |
| [11. Megabiases that Undermine DQ](decision-quality/11_megabiases_that_undermine_dq.ipynb) | Can agreement be preserved without turning it into evidence of decision quality? |
| [12. Achieving Quality in Strategic Decisions](decision-quality/12_achieving_quality_in_strategic_decisions.ipynb) | Can analysis, intermediate authorization, and implementation remain distinct? |
| [13. Achieving Quality in Significant Decisions](decision-quality/13_achieving_quality_in_significant_decisions.ipynb) | Can revised probabilities change a comparison while preserving later choices? |
| [14. The Amoco Unleaded Gasoline Decision](decision-quality/14_the_amoco_unleaded_gasoline_decision.ipynb) | Can an information-gathering strategy be distinguished from immediate full deployment? |
| [15. Building Organizational Decision Quality](decision-quality/15_building_organizational_decision_quality.ipynb) | Can a decision record establish an organization’s decision capability? |
| [16. Embarking on the DQ Journey](decision-quality/16_embarking_on_the_dq_journey.ipynb) | Can a practice commitment be represented without claiming that skill improved? |

## Thinking and Deciding (fourth edition, copyright 2008)

| Chapter | Executable question |
|---|---|
| [1. What is thinking?](thinking-and-deciding/01_what_is_thinking.ipynb) | Can searching for a course preserve newly discovered evidence and an unfinished choice? |
| [2. The study of thinking](thinking-and-deciding/02_the_study_of_thinking.ipynb) | Can equal probabilities coexist with a reported judgment that favors a more typical sequence? |
| [3. Rationality](thinking-and-deciding/03_rationality.ipynb) | Can the cost of further thinking matter to a stopping rule? |
| [4. Logic](thinking-and-deciding/04_logic.ipynb) | Can a counterexample to “vowel implies even” be separated from its converse? |
| [5. Normative theory of probability](thinking-and-deciding/05_normative_theory_of_probability.ipynb) | Can a stored joint distribution produce a posterior without an external conditioning calculation? |
| [6. Descriptive theory of probability judgment](thinking-and-deciding/06_descriptive_theory_of_probability_judgment.ipynb) | Can a judgment be compared with a normative value without diagnosing its psychological cause? |
| [7. Hypothesis testing](thinking-and-deciding/07_hypothesis_testing.ipynb) | Can information change a probability while leaving the treatment decision unchanged? |
| [8. Judgment of correlation and contingency](thinking-and-deciding/08_judgment_of_correlation_and_contingency.ipynb) | Can paired measurements support association without becoming a causal claim? |
| [9. Actively open-minded thinking](thinking-and-deciding/09_actively_open_minded_thinking.ipynb) | Can contrary evidence and an unchanged belief both remain visible? |
| [10. Normative theory of choice under uncertainty](thinking-and-deciding/10_normative_theory_of_choice_under_uncertainty.ipynb) | Can equal expected money differ from expected utility? |
| [11. Descriptive theory of choice under uncertainty](thinking-and-deciding/11_descriptive_theory_of_choice_under_uncertainty.ipynb) | Can the certainty-effect preference pattern be retained without repairing it? |
| [12. Choice under certainty](thinking-and-deciding/12_choice_under_certainty.ipynb) | Can a noncompensatory threshold be represented without turning it into a weighted sum? |
| [13. Utility measurement](thinking-and-deciding/13_utility_measurement.ipynb) | Can two ratings of 80 remain incomparable when their anchors differ? |
| [14. Decision analysis and values](thinking-and-deciding/14_decision_analysis_and_values.ipynb) | Can a computer’s raw attributes be distinguished from their utilities and tradeoff weights? |
| [15. Quantitative judgment](thinking-and-deciding/15_quantitative_judgment.ipynb) | Can a quantitative prediction remain separate from a hiring decision? |
| [16. Moral judgment and choice](thinking-and-deciding/16_moral_judgment_and_choice.ipynb) | Can competing moral evaluations be represented without installing one as the language default? |
| [17. Fairness and justice](thinking-and-deciding/17_fairness_and_justice.ipynb) | Can equal allocation and need-based allocation remain different policies? |
| [18. Social dilemmas: Cooperation versus defection](thinking-and-deciding/18_social_dilemmas_cooperation_versus_defection.ipynb) | Can individual and collective incentives be distinguished in a joint-action problem? |
| [19. Decisions about the future](thinking-and-deciding/19_decisions_about_the_future.ipynb) | Can a future plan remain separate from execution and time preference? |
| [20. Risk](thinking-and-deciding/20_risk.ipynb) | Can equal absolute risk reductions be separated from relative reduction and elimination? |

## Reasoning with Concepts (2026)

| Chapter | Executable question |
|---|---|
| [1. Introduction](reasoning-with-concepts/01_introduction.ipynb) | Can similarity, category attribution, and inference be kept distinct? |
| [2. Conceptual Spaces as a Framework](reasoning-with-concepts/02_conceptual_spaces_as_a_framework.ipynb) | Can a domain govern operations and joint applicability rather than merely group fields? |
| [3. Lexical Entailment in Conceptual Spaces](reasoning-with-concepts/03_lexical_entailment_in_conceptual_spaces.ipynb) | Can a necessary region inclusion be distinguished from a defeasible expectation? |
| [4. Induction as Knowledge-What](reasoning-with-concepts/04_induction_as_knowledge_what.ipynb) | Does using a supplied association demonstrate that the DSL learned knowledge-what? |
| [5. Reasoning Based on Expectations](reasoning-with-concepts/05_reasoning_based_on_expectations.ipynb) | Can a more specific category defeat a default while preserving the earlier knowledge state? |
| [6. Generics](reasoning-with-concepts/06_generics.ipynb) | Can a generic survive exceptions without becoming a universal or a probability? |
| [7. Category-Based Induction](reasoning-with-concepts/07_category_based_induction.ipynb) | Can exact region union substitute for the convex generalization used in induction? |
| [8. Analogies](reasoning-with-concepts/08_analogies.ipynb) | Can a part–whole analogy be computed from typed names alone? |
| [9. Coherence](reasoning-with-concepts/09_coherence.ipynb) | Can correlated properties become a coherence model merely by sharing a domain? |
| [10. Essences](reasoning-with-concepts/10_essences.ipynb) | Can a category persist through surface variation without asserting a hidden essence as fact? |
| [11. Conclusion](reasoning-with-concepts/11_conclusion.ipynb) | Does reusing one representation across operations demonstrate a unified reasoning system? |

## Reproduction

Normal use needs no regeneration. To rebuild and replay all notebooks from the authored review records, run from the repository root:

```bash
python data_processing/notebooks/build_theory_coverage.py --execute --workers 3
python data_processing/notebooks/validate_theory_coverage.py
```

Regeneration overwrites notebook edits. Runtime hashes are checked before execution; a changed DSL requires a new review rather than silent replay of old verdicts. Missing source files leave the embedded account readable but prevent direct source re-review. Python reference calculations are labeled separately and never credited as DSL implementation.
