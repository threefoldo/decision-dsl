# Executable operational candidate

## Current update: 20 September 2026

The original color, fruit similarity, composition and bird samples now execute in
v0.2 alongside the five initial examples. All nine current notebooks use six cells:
short case context, one-line setup, concept representation, and operations/results.
The expanded lessons and automatic prompt cells have been replaced at the user's
request; their [source reviews](NOTEBOOK-REVIEWS.md) remain available separately.

Shared finite-region, geometry and taxonomy/default accounts live in `spaces.rkt`;
dimension contracts and dispatch live in `accounts.rkt`. The migrated comparison
geometry calls each quality's licensed gap operation. New measured coordinates
explicitly supply interval-scale meaning, while ordered coordinates cannot acquire
a metric merely from numeric storage. Product spaces reject conditional applicability
rules they cannot preserve. Exact union, projection loss, empty refinement, and
incomparable default conflicts are retained.

The original ten test groups plus six migration groups pass. Migration tests compare
24 original judgments and six numerical distances with the v0.1 specimens and check
new account boundaries. The current nine notebooks run offline with 27 code cells and
saved results. `%%concept_ops` is transport only: it combines the visible operations
with the visible representation and invokes the same Racket evaluator. No hidden
specimen is loaded. Dependency hashes and source references reside in metadata.

The following section records the initial 19 September prototype and its then-current
expanded notebook layout.

## Initial implementation: 19 September 2026

**19 September 2026.** The [semantic proposal](PROPOSAL.md) now has a separate,
bounded [DSL implementation](../../lib/representation/concepts-v0.2/GRAMMAR.md)
and [five executable notebooks](../../learning/notebooks/decision-dsl/concepts-v0.2/README.md).
The proposal and source-review files remain records of the preceding design stage.
This implementation is a prototype with same-author source comparisons, not an
independently admitted ontology or a migration into the frozen decision grammar.

The main change is operational meaning, not additional nouns. Each interpretation
owns a reusable account of operations and their contracts. The evaluator looks up
the first operand's contract and validates all operands against it. Successful
results carry dependency traces through composition; ambiguity or failure blocks
downstream use rather than selecting a default. Domain state construction enforces
joint applicability. Properties and concept associations expose their own operations.
Pending process operations may declare meaning without claiming an implementation.

| Proposal obligation | Implemented demonstration | Boundary kept explicit |
| --- | --- | --- |
| Hue and lawful transformation | Angular gap, rotation, shortest-arc midpoint, antipodal multiplicity; valid joint color states and selected views | Unknown differs from inapplicable; color mixing and a full color metric remain unavailable. |
| Temperature positions versus changes | Distinct roles, affine conversion, difference, shift and interpolation; operation/unit commutation | Position addition/ratios and thermal mixing are not supplied; structure does not identify a quality. |
| Volume conservation | A quantity-preserving process with explicit conditions and before/after prediction | Prediction is not observation or occurrence; height needs its separately declared, unimplemented geometry contract. |
| Green-apple expectations | A named qualitative association; observation-dependent expectation, confirmation or defeat | Category attribution persists; probability, causation, full expectation ranking and belief retraction are absent. |
| Adequate reserves | Explicit alignment of distinct duration meanings; a contextual property with assessment and evidence refinement | Context changes do not edit observations; no financial satisfaction or choice policy is inferred. |

The syntax uses ordinary typed records and associated functions as its baseline.
Shared account factories implement nominal distinctions, discrete/bounded order,
angular structure, affine quantities and a minimal ratio-quantity account. Laws
and warrants are inspectable obligations, not machine-checked proofs or learned
empirical knowledge. DSL authors may parameterize these accounts and declare
pending process contracts; adding an executable operation account requires a
reviewed library implementation. General multimethod resolution and arbitrary
user-supplied algorithms are outside this candidate.

Four effects are separated in executed examples: unit conversion changes an
encoding; evidence refinement restricts possibilities; projection/context
specialization changes a view or property; a process model predicts a world
transition conditionally. The last does not create a historical event. Repeated
property refinement retains an empty possibility set when the evidence conflicts;
it cannot recover consistency by forgetting the conflict.

Validation used `raco test lib/representation/concepts-v0.2/tests.rkt`: ten test
groups, including 96 angular parameter combinations, 48 affine combinations, and
nine contextual-property combinations. These finite probes test rotation and
unit invariance, midpoint alternatives, quality/role checks, refinement idempotence,
immutable observations and conditional predictions. They are not universal proofs.

All five notebooks execute in fresh SolveIt kernels with saved outputs: 43 code
cells, including 15 empty native question cells. Expected semantic failures are
retained as results. Runtime/grammar/source digests are verified in each notebook;
the prior version 0.1 notebook dependencies still match. The adapter's no-call
empty prompt, live preceding-text/output context and refusal without context were
checked with a mocked backend. Browser connection and live model replies remain
untested and are not needed for replay.

The notebooks include complete DSL models, editable counterfactuals, worked
answers, competing designs and final source-based comparisons. Their evidence
scope is authored theoretical controls grounded in selected book distinctions.
They do not establish empirical association strength, psychological integrality,
source-fidelity admission for a natural decision, calibrated color geometry or
generality across conceptual spaces. Those remain separate research obligations.
