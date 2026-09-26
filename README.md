# Decision DSL

**Current foundation: [v2.2](FOUNDATION-v2.2.md), adopted September 25, 2026.**
The theoretical source collection remains `local-literature-v1`; the implementation remains DSL v0.2.
The [version register](design/foundation/README.md) records the pivot and its amendments.
The [rule-source requirement and apartment example](design/foundation/v2.2/RULE-SOURCES.md)
make the search boundary concrete: select and compose existing rules and supplied preferences.

Given **context and a selection**, generate a DSL program that explains one plausible way to reach
that selection: which information and concepts are considered, which rules are used, and how the
steps produce the result. Execute the program forward to inspect and challenge the proposed process.

```text
Context + selection + frozen library + supplied preferences -> select and compose -> program
Context + admissible bindings and preferences -> execute program -> selection + trace
```

The generator may see the observed selection. The executor must derive its output from the context
and the candidate's concepts and rules. Reproducing the construction choice demonstrates fit;
it does not establish that the program is the person's actual or only reasoning process.

The hypothesis concerns which available rules were used and how they were composed. Rules,
concepts and personal preferences are not invented during reconstruction. Each has a versioned
library or supplied-preference source; unknown required bindings remain unresolved. Shared concepts
have operational meanings, so programs can be compared, modified and debugged. Compression remains a
goal when it preserves this inspectable explanatory structure.

Start with the [foundation](FOUNDATION.md), [design approach](DESIGN.md) and
[evaluation design](EVALUATION.md). The first milestone is a bounded set of executable process
hypotheses using a frozen library and supplied preferences. Following v2.1, measure correctness
on withheld repeated decisions from one task, against declared baselines. Rule provenance, context
compatibility and runtime dependencies remain required; plausibility and readable explanations
are diagnostics. Authored counterfactual outputs are not observed human behavior.

The [local literature collection](learning/reference/LOCAL-LITERATURE.md), including Decision
Quality, Thinking and Deciding, and Reasoning with Concepts, provides concepts, reasoning patterns
and cases. The [reference library](learning/reference/README.md) and
[inventories](learning/reference/inventory/CURRENT.md) remain resources. Universal representation
coverage is no longer a prerequisite for the first reconstruction milestone.

Existing evidence remains available under its original contracts:

- The [47 chapter notebooks](learning/notebooks/decision-dsl/theory-coverage/README.md) and
  [coverage report](learning/reference/CHAPTER-COVERAGE-REPORT.md) probe source representation.
- The [12-case pilot](design/evaluation-pilot/v0.1/PILOT-REPORT.md) records executed representation
  checks and language gaps. Its measurements do not establish performance under the current foundation.
- The [pilot teaching notebook](learning/notebooks/decision-dsl/evaluation-pilot/01_cases_and_expectations.ipynb)
  explains the ten v1.0 preparation cases with editable examples and worked feedback.
- [Foundation v1.0](FOUNDATION-v1.0.md) and its
  [perspectives review](PERSPECTIVES-REVIEW.md) document the earlier objective.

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
Its abstraction-discovery strategy is reviewed in [`RESEARCH-STRATEGY.md`](RESEARCH-STRATEGY.md).
Its answer-blind synthesis contract remains historical; v2.2 deliberately uses the observed
selection during construction.
The historical frozen descriptive grammar is
[choice-r10](lib/representation/decision-choice-r10-candidate/GRAMMAR.md), with native Racket
providing executable process behavior.

## Historical executable examples

The [R01 SATFIN samples](learning/notebooks/decision-dsl/r01-samples/README.md) contain one worked
executable policy hypothesis for P0001 and two earlier source-inspection notebooks. P0001 separates
the audited survey profile, hypothetical circumstances, and visible Racket decision procedure.
The recorded answer is held out for comparison; the execution trace describes the program's behavior.

## Research workflow

Freeze the context, build/check split, library, supplied preferences, program limits and parameter
choices. Select and compose available rules, execute without passing the target answer, and inspect
the trace. Freeze the resulting program before evaluating withheld selections against baselines.
Use perturbations and plausibility review to diagnose the program, without treating them as unseen
observations. The
[design](DESIGN.md) and [evaluation guidance](EVALUATION.md) describe the artifact boundaries.

The supporting omega-factory contracts in [`meta/`](meta/) and [`framework/`](framework/) apply
only to research rounds that adopt them. They do not override the project foundation or turn a
notebook run into proof of an actual human reasoning process.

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
