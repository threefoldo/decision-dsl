# Book chapter coverage of Decision DSL v0.2

Reviewed 2026-09-22. **The current DSL has useful semantic building blocks, but this review finds major gaps before the book-based target can be called covered.** All 47 chapters have [executable notebook probes](../notebooks/decision-dsl/theory-coverage/README.md). Each has a source account, fixed-version program, changed-input experiment, retained results, and a completed same-author semantic review. The [chapter matrix](../notebooks/decision-dsl/theory-coverage/CHAPTER-MATRIX.md) provides a compact comparison; the [framework trace](../notebooks/decision-dsl/theory-coverage/FRAMEWORK-TRACE.md) connects probes to all 26 candidate families.

The review freezes the implemented decision-v0.2 package, its concept accounts, fixed content library and runner. Exact source and runtime hashes are in the [baseline manifest](../notebooks/decision-dsl/theory-coverage/FROZEN-BASELINE.json). No language definitions or runtime modules were changed. This is a chapter-complete study with a **selective requirement inventory**, not exhaustive coverage of every chapter, every concept, or every problem. No book-level coverage percentage or independent case admission is claimed.

## What works in the probes

| Capability | Evidence | Boundary |
|---|---|---|
| Scoped beliefs, preferences, reasons, adoption and occurrences | [DQ 1](../notebooks/decision-dsl/theory-coverage/decision-quality/01_the_power_of_decisions.ipynb), [DQ 9](../notebooks/decision-dsl/theory-coverage/decision-quality/09_commitment_to_action.ipynb) | Storing a belief or returning a committed response does not assert its truth or execution |
| Interpreted quantities, scale identity and licensed operations | [Baron 13](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/13_utility_measurement.ipynb), [RWC 2](../notebooks/decision-dsl/theory-coverage/reasoning-with-concepts/02_conceptual_spaces_as_a_framework.ipynb) | An account supports only its declared operations; a number or unit label supplies no other meaning |
| Finite complete probability tables and lookup | [DQ 6](../notebooks/decision-dsl/theory-coverage/decision-quality/06_relevant_and_reliable_information.ipynb), [Baron 5](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/05_normative_theory_of_probability.ipynb) | Normalization works; event structure and conditionalization remain limited |
| Explicit ordered rules and unknown-stops behavior | [DQ 2](../notebooks/decision-dsl/theory-coverage/decision-quality/02_the_requirements_for_decision_quality.ipynb), [Baron 7](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/07_hypothesis_testing.ipynb) | A supplied rule executes; its appropriateness, discovery and justification are separate |
| Binary weighted arithmetic via affine interpolation | [DQ 8](../notebooks/decision-dsl/theory-coverage/decision-quality/08_sound_reasoning.ipynb), [Baron 10](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/10_normative_theory_of_choice_under_uncertainty.ipynb) | Compiling one weighted mean does not preserve a probability tree or implement general expected-utility choice |
| Exact finite regions and qualitative defaults | [RWC 3](../notebooks/decision-dsl/theory-coverage/reasoning-with-concepts/03_lexical_entailment_in_conceptual_spaces.ipynb), [RWC 5](../notebooks/decision-dsl/theory-coverage/reasoning-with-concepts/05_reasoning_based_on_expectations.ipynb) | Inclusion, specificity and observation precedence work; general induction and graded expectation learning do not follow |

## What is missing or only partially preserved

| Book | Main losses exposed | Consequence for the first milestone |
|---|---|---|
| Decision Quality | Structured frames and decision hierarchies; composed strategies; elicited tradeoffs; time/risk transforms; contingent decision trees; joint authority; dialogue, agendas and learning | The six labels and a final score do not preserve the framework's relationships and operations. Representing a scalar result is often easier than representing how it was obtained. |
| Thinking and Deciding | Search over possibilities/evidence/goals; event algebra and Bayes updating; elicitation and scale alignment; multiattribute dependencies; prospect-theory weighting; obligations, allocations and joint incentives; recurring temporal policies | Supplied comparisons and rules work, but several book problems lose their central meaning in current DSL fragments. External reference calculations are not counted as DSL coverage. |
| Reasoning with Concepts | Graded typicality/diagnosticity; full generic semantics and contrast classes; convex induction; general relations and analogy; covariance/PCA, coherence, essence beliefs and learning | Bounded spaces and defaults are useful foundations, but cannot stand in for the book's wider inference account. Some source formulas also retain unresolved review concerns. |

The source-to-requirement trace and reasons for each assessment are in [coverage.json](../notebooks/decision-dsl/theory-coverage/coverage.json) and beside each program. `represented` applies only to the specified requirement under the stated control/source boundary; `partially represented` identifies lost distinctions; `not represented` describes the attempted specimen and the audited contract gap; `source unresolved` reserves disputed or insufficient source support. An unsupported call alone is not an impossibility proof: equivalent compositions and simpler typed-data accounts are considered in the notebook reviews.

## Accepted programs that still lose important meaning

- [Baron 17](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/17_fairness_and_justice.ipynb): an allocation record can total eleven units when the task has ten, because records do not enforce allocation feasibility.
- [Baron 20](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/20_risk.ipynb): a ratio-valued probability accepts 1.20. A bounded measured account rejects that value but lacks the desired ratio/difference operations. A coherent operation-bearing probability account is still needed.
- [Baron 14](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/14_decision_analysis_and_values.ipynb): a changed raw price leaves the separately stored utility unchanged because the utility function is absent.
- [RWC 8](../notebooks/decision-dsl/theory-coverage/reasoning-with-concepts/08_analogies.ipynb): named part/whole fields accept a relation-breaking substitution because no part–whole semantics are enforced.
- [DQ 12](../notebooks/decision-dsl/theory-coverage/decision-quality/12_achieving_quality_in_strategic_decisions.ipynb): changing the adoption stage does not violate any modeled dialogue sequence, because stage names alone do not encode that sequence.

These are semantic-modeling gaps in the chosen accounts, not necessarily violations of their existing implementation contracts. Keeping them visible is more informative than counting accepted programs.

## Language features this review does not justify

This study does not establish a theory-backed need for every operator in the existing fixed library. Specialized vocabulary such as `smoke`, `visit` and `sibling-of`, and the detailed `autonomy`/institutional `validity` qualifications, are not substantively challenged here. They remain unreviewed extensions in this evidence set, not proven unnecessary or approved for removal. Likewise, this study does not exercise every geometric account or law. Coverage of the selected book requirements and justification of the entire language vocabulary are separate questions.

## Functional performance and evidence limits

47 chapter notebooks were executed in fresh SolveIt kernels, with 94 actual DSL invocations (original plus counterfactual). Median process time was 0.242 s; range 0.231–0.258 s. These runs used concurrent notebook workers and include Racket startup, so they are local replay observations, not algorithm throughput or a fair performance comparison.

Working examples include Michael's rounded 328 versus 334 comparison and its 338 sensitivity variant, Amoco's projected 60 and 56 values, a noncompensatory threshold, unchanged fictional treatment after a probability update, circular hue comparison, and default revision. Intentional query failures and rejected malformed variants are retained as results. Mathematical checks compare selected numerical outputs with independent calculations; these checks do not generate semantic verdicts.

No human choice prediction, calibration, sample-generalization experiment, cognitive-model comparison, or training effect was measured. Authored controls cannot establish natural-case fidelity. Complete book examples with omitted relationships are labeled fragments, including the elective, house, office, Robin, public-good, generic and analogy specimens. Source omissions are distinguished from information the book supplied but the DSL lost.

## Bounded design questions to resolve next

1. How should frames, composed courses of action, conditional outcomes, information boundaries and decision stages relate without becoming opaque labels?
2. What shared contracts connect measurements to elicited values, align utility scales, condition probabilities, and apply time/risk transformations while preserving their assumptions?
3. Which relation and learning objects are necessary for analogy, generic contrast classes, induction and covariance-based conceptual accounts?
4. How should group authority, allocations, joint consequences and recurrent decision processes be represented beyond person-scoped fixed actions?

These are proposals for semantic review, not implemented grammar changes. The [framework checklist](DSL-COVERAGE-CHECKLIST.md) remains the boundary. Its 26 families are linked to this evidence but are not declared fully reviewed or covered. Freeze a complete eligible concept/problem inventory and its admission criteria before claiming that “most” of any book is represented.
