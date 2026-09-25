# Decision DSL

**Current foundation: [v1.0](FOUNDATION-v1.0.md)**, with source scope `local-literature-v1`.
The [version register](design/foundation/README.md) and
[documentation review](design/foundation/v1.0/DOCUMENT-ALIGNMENT.md) distinguish active guidance
from historical experiment contracts. The implementation remains DSL v0.2.

Decision DSL aims to provide a unified, constrained representation of decisions, especially vague
decisions extracted from incomplete evidence. It should compress textual decision descriptions by
removing irrelevant detail and redundancy, using clear keywords and shared semantics to preserve
the decision-relevant meaning. Explicit operation contracts should make AI interpretations
inspectable and their reasoning testable, while preserving what remains unknown.

Every decision account starts from text, and its extent follows what that text contains. An LLM
back-translation of the DSL must preserve the major concepts, relations, and reasoning rules.
Where the text supplies reasoning and a conclusion, executing the represented reasoning must
produce an output matching that conclusion.

Its second motivation is a unified representation for the project's decision-making research:
represent thinking processes as programs, execute them, inspect intermediate states, and debug or
compare their reasoning. Research-community adoption and external interchange are deferred while
the DSL is being developed. Observed behavior and models proposed to explain it remain distinct.

The boundary between LLM/Jev and DSL remains open, pending more evidence about execution visibility
and the ability to manipulate reasoning without retraining.

Start with the [project foundation](FOUNDATION.md): **why a decision DSL is necessary and how to
evaluate it**. **All literature currently stored locally for this project is the fixed boundary**,
recorded in the [local literature snapshot](learning/reference/LOCAL-LITERATURE.md). New literature
can explicitly expand a later scope version. The three foundation books are part of that collection.
The acceptance target is every in-scope concept and problem requirement in its complete inventories.
Improved AI reliability is a separate claim to test against prose and simpler structured representations.

The [current evaluation protocol](EVALUATION.md) adds source-first preparation, fixed obligation
and verdict categories, itemized meaning checks, leakage controls and an early prose/JSON/DSL
comparison. Inventory v0.6 is development evidence pending admission, not an acceptance denominator.

The [pilot teaching notebook](learning/notebooks/decision-dsl/evaluation-pilot/01_cases_and_expectations.ipynb)
explains all ten selected cases, what a faithful result should preserve, and how to test your
understanding through editable examples and worked feedback.

The [review of the project perspectives](PERSPECTIVES-REVIEW.md) connects compression, shared
semantics, process control, AI reliability, and the literature boundary,
with their tradeoffs and current evidence limits.

The first milestone is the **framework of meanings, relationships, and operations**, before detailed
algorithms or domain models. The [three-book coverage checklist](learning/reference/DSL-COVERAGE-CHECKLIST.md)
and [initial problem register](learning/reference/BOOK-PROBLEMS.md) organize a subset of the fixed
local boundary. The [chapter guides](learning/reference/README.md) supply the supporting
references; all numbered chapters of the three working editions are now available locally. This is a
coverage target, not a claim that the current DSL has met it.

The [47 chapter notebooks](learning/notebooks/decision-dsl/theory-coverage/README.md) now test the
fixed v0.2 language with editable programs, saved results, counterexamples, and source-based reviews.
Use the [chapter matrix](learning/notebooks/decision-dsl/theory-coverage/CHAPTER-MATRIX.md) to compare
what is preserved and missing, and the [coverage report](learning/reference/CHAPTER-COVERAGE-REPORT.md)
for the findings. These selective chapter probes expose substantial gaps; they do not establish
complete book coverage or improved AI reliability.

Person-specific executable decision programs and survey population simulation remain later
applications. Reproducing human answer statistics is a separate evaluation question, not the acceptance
test for the first framework milestone.

The current language is [Decision DSL v0.2](lib/representation/decision-v0.2/GRAMMAR.md).
Concepts, interpreted observations, decision content and explicit policies now run through one
Racket entry point. Qualities and domains determine their operations; answer options carry typed
meanings; resolution returns a trace without asserting adoption or occurrence.

Learn the grammar with the [section-by-section notebook course](learning/notebooks/decision-dsl/grammar-v0.2/README.md),
starting with [a model, a value, an operation](learning/notebooks/decision-dsl/grammar-v0.2/01_model_and_calls.ipynb).

For worked cases, use the [compact current notebooks](learning/notebooks/decision-dsl/decision-v0.2/README.md),
especially [survey data](learning/notebooks/decision-dsl/decision-v0.2/10_survey_profile.ipynb) and
the [SATFIN policy](learning/notebooks/decision-dsl/decision-v0.2/11_satfin_policy.ipynb).
The [migrated samples](corpus/decision-v0.2/README.md) include all 30 survey profiles, all nine
concept examples and four authored decision controls. All 600 survey fields retain their source
coding and missingness. The source-only decisions remain unresolved because their reasoning was
not recorded; the existing P0001 hypothesis remains explicitly hypothetical. The answer holdout
was not read for this migration.

The design approach is in [`DESIGN.md`](DESIGN.md), guided by [FOUNDATION.md](FOUNDATION.md).
The original conceptual foundation is in
[`CONCEPT-MODEL.md`](CONCEPT-MODEL.md): dimensions, integral domains, property regions, object
concepts, and partial instance descriptions give explicit meanings to the information used by
decision programs. The [integration review](design/decision-v0.2/REVIEW.md) records the implemented
changes, compatibility boundaries and remaining evidence gaps. The frozen R01 round is preserved.
The executable [conceptual foundation notebook](learning/notebooks/decision-dsl/02_conceptual_foundation.ipynb)
demonstrates the proposal through editable color, fruit, and financial-coverage examples.
The [design proposal, 0.2](design/concepts-v0.2/PROPOSAL.md), responds to the candidate's
limitations by defining conceptual meanings together with their operations, laws, and
conditions of use. It includes a targeted book rereading and individual semantic reviews.
The earlier [concept-only notebooks](learning/notebooks/decision-dsl/concepts-v0.2/README.md)
applied the [0.2 concept candidate](lib/representation/concepts-v0.2/GRAMMAR.md) to the original color,
fruit similarity, concept composition and bird samples, alongside hue, temperature, volume,
apple and reserve examples. All nine notebooks contain only a short case description,
concept representation, and operations with their results. The
[0.1 notebooks](learning/notebooks/decision-dsl/concepts-v0.1/README.md) remain historical snapshots.
Interpretations supply shared operation contracts; composition preserves dependencies,
ambiguity, and the distinctions between evidence, context, and process predictions.

The historical named survey execution plan is
[`R01 · Concrete Program Abstraction Discovery`](R01-concrete-program-abstraction-discovery-20260916.md).
Its abstraction-discovery strategy is reviewed in [`RESEARCH-STRATEGY.md`](RESEARCH-STRATEGY.md);
the active first milestone is now the framework grounded in local literature above.
The historical frozen descriptive grammar is
[choice-r10](lib/representation/decision-choice-r10-candidate/GRAMMAR.md), with native Racket
providing executable process behavior.

## Historical executable examples

The [R01 SATFIN samples](learning/notebooks/decision-dsl/r01-samples/README.md) contain one worked
executable policy hypothesis for P0001 and two earlier source-inspection notebooks. P0001 separates
the audited survey profile, hypothetical circumstances, and visible Racket decision procedure.
The recorded answer is held out for comparison; the execution trace describes the program's behavior.

## Research workflow

First establish the theory-backed meanings and operation contracts, then evaluate representation
coverage against the local literature's actual problems using fixed language/library versions. A concept or problem
is not covered merely because its prose can be stored in a field. Domain implementations and the
survey workflow below follow as separately evaluated applications.

For the survey application, source cases are acquired and audited first. Conceptual interpretations specify the qualities,
domains, category structure, and relationships relevant to a question. Person-specific descriptions
preserve attribution, missing information, and the difference between observations and expectations.
Decision programs are reviewed against their source accounts for invented facts and leakage.
R01 retains its frozen grammar. The current v0.2 package integrates the reviewed conceptual
operations and decision resolution in a separate versioned sample set.
Only after individual representations are reviewable do we run population execution and fit shared
parameters against distribution and correlation statistics. Fitting may change shared factor or policy
weights, with a proximity penalty; it may not assign answers independently or collapse everyone to
one label.

The supporting omega-factory contracts remain in [`meta/`](meta/) and [`framework/`](framework/):
round and loop discipline, evidence schemas, validity gates, and reproducible verification. They
are measurement infrastructure for rounds that adopt them; they do not govern project scope,
replace source-fidelity review, or invalidate recorded notebook executions because of their location.

## Local checks

```bash
racket lib/representation/run.rkt < corpus/decision-v0.2/controls/satfin-hypothesis.dsl
raco test lib/representation/decision-v0.2/tests.rkt
raco test lib/representation/concepts-v0.2/tests.rkt lib/representation/concepts-v0.2/sample-tests.rkt
racket data_processing/samples/apply_decision_v02.rkt
```

Rebuild and execute the 13 compact notebooks with the installed SolveIt environment:

```bash
/home/norman/anaconda3/envs/cc/bin/python data_processing/notebooks/build_decision_operations.py --execute
```

Historical infrastructure checks:

```bash
python3 scripts/verify_demo.py
python3 framework/orchestrator/gate_eval.py --selftest
```

The checks establish reproducible execution and gate behavior. They do not by themselves establish
that a DSL program faithfully represents a person's reasoning or that a population simulation
generalizes beyond the audited sample.
