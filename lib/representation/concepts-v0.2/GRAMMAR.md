# Concept operations candidate 0.2

**Updated 20 September 2026.** Executable, bounded realization of the
[semantic proposal](../../../design/concepts-v0.2/PROPOSAL.md), including the original
color, fruit, composition and bird samples. Its compact
[notebooks](../../../learning/notebooks/decision-dsl/concepts-v0.2/README.md) are
theoretical controls, not independently admitted natural decision cases.

The design starts with an interpreted quality and the operations its meaning
supports. An operation account contains requirements, laws, effect, preservation
claims, warrant, and an implementation. A dimension instantiates an account;
a domain controls joint state construction and its views; a relation creates
contextual properties; a concept supplies defeasible associations. Operations
are not selected by a number's storage type or a case's name.

## Runtime and composition

```
racket lib/representation/concepts-v0.2/run.rkt < path/to/example.concept
raco test lib/representation/concepts-v0.2/tests.rkt lib/representation/concepts-v0.2/sample-tests.rkt
```

The reader accepts exactly one S-expression, disables reader extensions, and never
evaluates source as Racket code. The interpreter owns a registry of named
interpretations and immutable bindings. No network or evidence retrieval occurs.

`(call operation first-operand other-operands ...)` looks up the operation in the
first interpreted operand's account. That contract validates every remaining
operand, including quality identity, role, unit, and contextual alignment.
This is explicit receiver dispatch, not general multimethod resolution. A new
account requires a reviewed Racket factory; a model cannot inject callbacks.

Results contain `status`, `value`, `trace`, and `reason`. Every executed operation
adds its instantiated contract and operand provenance to its dependencies' traces.
Successful bindings compose automatically. Ambiguous or failed answers block
downstream use; the evaluator never selects the first of multiple answers.
Traces retain dependencies even when a scalar result has no provenance field.

| Status | Meaning |
| --- | --- |
| `ok` | Contract completed; inspect its value, which may itself be an unresolved property judgment. |
| `unsupported` | This interpretation supplies no contract for the requested operation. |
| `unimplemented` | Contract exists but no implementation is registered. |
| `invalid` | Supplied operand, role, unit, arity, or joint state violates the contract. |
| `unknown` | Required applicable information is missing. |
| `inapplicable` | A dimension does not apply or a process prerequisite is false. |
| `inconsistent` | Required information conflicts or its possible set is empty. |
| `ambiguous` | Several answers are retained without choosing one. |
| `blocked` | A composed operand did not yield a usable single result. |

Malformed declarations reject the model. Invalid expressions in `bind`/`query`
become inspectable answers so failure specimens can coexist with working cases.
Declaration references must precede use; identifiers cannot be rebound. Query
identifiers are separate and unique. JSON turns symbols into strings and exact
noninteger rationals into floating point numbers; arithmetic inside Racket remains
exact when given exact inputs. Model status `ok` means the model ran, not that every
query succeeded or that its interpretation is faithful to a source.

## Surface forms

```scheme
(concept-model model-id
  (version "concepts-v0.2")
  declaration ...)

(dimension id "quality meaning" account)
(domain id (dimensions dimension-id ...) (basis "integrality or bounded-model basis")
  (requires target-dimension (condition-dimension label)) ...)
(relation id (at-least subject-domain subject-dimension reference-domain reference-dimension)
  (warrant "why the base quantities denote aligned durations"))
(concept id (dimensions nominal-dimension-id ...) (basis "category attribution boundary")
  (expectation rule-id (when dimension label) (then dimension label)
    (warrant "source or explicitly hypothetical association")) ...)
(process id (conserves ratio-dimension-id) (requires condition-name ...)
  (warrant "conditional process model")
  (unimplemented operation-name (requires "semantic prerequisites")
    (laws law-name ...) (effect effect-name) (preserves preserved-meaning ...)
    (warrant "basis for the operation's meaning")) ...)
(bind id expression)
(query id expression)

expression = reference | number | (label symbol) | (text "attribution")
           | (value dimension-id value [unit])
           | (difference dimension-id number [unit])
           | (state domain-id (source "attribution") (dimension value [unit]) ...)
           | (instance concept-id (source "category and observation attribution")
               (dimension nominal-value) ...)
           | (conditions (condition-name yes|no|?) ...)
           | (call operation expression ...)
value = scalar | ? | na | empty | (interval lower upper)
```

Literal symbols need `(label ...)` when used as call arguments; a bare symbol is
a reference. `?` means unknown but applicable, `na` means inapplicable, and `empty`
is conflicting information, not a missing value. Intervals are finite, closed,
ordered bounds for affine or ratio quantities. Unknown is never zero.
These constructors define authored values; `source` and observation operations
add attributions, not independent verification. There is no raw-data arithmetic
fallback. Raw evidence can remain outside the candidate until interpreted.

## Reusable dimension accounts

| Declaration | Licensed operations | Roles and constraints |
| --- | --- | --- |
| `(nominal label ...)` | `equal` | Distinct nonempty labels; equality only. |
| `(ordinal low middle high)` | `compare` | Listed order, no metric or average. |
| `(ordered lower upper unit)` | `compare` | Bounded numeric coordinates with order only; optional matching unit. |
| `(measured lower upper unit)` | `compare`, `gap` | Explicit bounded interval-scale account; gap is absolute coordinate difference, with no automatic interpolation or mixing. |
| `(angular period unit)` | `gap`, `rotate`, `midpoint` | Positions normalize modulo period; signed differences do not. |
| `(affine (unit scale offset) ...)` | `convert`, `difference`, `compare`, `shift`, `interpolate` | Positions and differences have distinct roles. |
| `(ratio (unit scale 0) ...)` | `convert`, `difference`, `compare`, `ratio` | Nonnegative quantities; signed differences. This supplies a minimal operation set. |

`base-position = scale × coordinate + offset`; differences omit the offset.
Units have positive scales. Affine/ratio values require a unit. Two different
quality declarations remain incompatible even when unit tables are identical.
There is no implicit capability inheritance. In particular, ordered coordinates
do not acquire arithmetic because they are stored as numbers.

`gap(a,b)` returns an angular difference in `[0, period/2]`; `rotate(point,difference)`
returns a point; `midpoint` follows a shortest arc, retaining two antipodal answers.
`difference(a,b)` subtracts positions/quantities in that order and returns a difference.
`shift(point,difference)` returns a position. `interpolate(a,b,w)` returns
`(1-w)a + wb` in affine coordinates, requiring `0 <= w <= 1`. Neither interpolation
nor angular midpoint predicts physical mixing. `convert` currently requires a scalar:
interval conversion is meaningful but this implementation returns `invalid` for a
nonscalar operand rather than silently converting only one endpoint.

## Domain, property, concept and process operations

**Joint states.** A state supplies every domain dimension, including explicit `?`
where applicable. Each `requires` states an exact applicability condition:
the target must be `na` when the condition is false and must not be `na` when true.
An unknown condition produces `unknown`; conditional unions of states are not
implemented. Unconditional dimensions cannot use `na`. Construction enforces
dimension bounds and applicability. `valid(state)` confirms constructed validity.
`view(state, dimension)` returns the retained interpreted coordinate, recording the
discarded dimensions and analytical scope in provenance. It does not assert a new
integral domain. An achromatic hue view is inapplicable; a missing chromatic hue is
a usable unknown value whose numeric operations remain unknown.

**Relational properties.** `specialize(relation, reference)` fixes the right operand
of the explicitly aligned duration relation `subject >= reference`. Each named
quality must belong to its declared domain. The resulting property's identity,
boundary, relation, and reference remain inspectable. Its `assess(property, subject)`
returns `included` when all possibilities satisfy the inequality, `excluded` when
none do, and `unresolved` otherwise. An empty subject yields `inconsistent`.
Nonnegative unknown subject values imply inclusion only at a zero boundary.
`refine(property, subject, attribution)` intersects a finite interval or point with
the property's constraint and appends the accepted evidence. It preserves the
original binding; an empty intersection remains explicit. Unbounded unknown
refinement is outside this candidate. A new reference generates a different
contextual property without changing observed subject values. These are one-domain
slices of a cross-domain relation, not product boxes or satisfaction policies.

**Concept associations.** An instance attributes category membership and nominal
observations, using `?` explicitly. `expect(instance, rule-name)` tests the declared
trigger and produces `inactive`, `expected`, `confirmed`, or `defeated`. It includes
the association's warrant and trigger evidence, keeps probability unavailable,
and makes no causal claim. A confirmed expectation is not independent evidence for
the association. `observe(instance, dimension, value, source)` produces another
knowledge state and preserves attribution. It does not change the physical object,
infer membership, or overwrite incompatible observations; conflicts require a
belief-revision policy not provided here. Competing rules can be inspected separately;
global ranking and conflict resolution are not implemented.

**Processes.** `predict(process, quantity, conditions)` yields a conditional
before/after prediction only when every named condition is `yes`. Missing or `?`
conditions yield `unknown`, and any `no` yields `inapplicable`. Conditions outside
the declared set are invalid. The result explicitly says `occurred=false` and
`new-observation=false`. It is a prediction record, not a quantity that can be
consumed as an observation by numeric operations. Optional `unimplemented` declarations
attach explicit semantic contracts without pretending to supply an algorithm; they
cannot override `predict` or execute arbitrary code. In the volume specimen,
`height(process, ...)` has such a geometry-dependent contract. The process library
does not assume every conserved quantity has a height operation. This contrasts with
a mixing request for which the supplied accounts have no contract at all.

## Applying 0.2 to the original samples (20 September 2026)

The color, fruit, composition and bird samples now use shared accounts in
`spaces.rkt`, with dimension accounts and dispatch in `accounts.rkt`. The parser
remains in `core.rkt`. The evaluator does not dispatch on fruit, color or bird names.
The original 0.1 representations remain comparison snapshots.

```scheme
(space id (domains domain-id ...) (regions finite-boxes))
(property id domain-id (in space-id) (box (dimension support) ...))
(bind id (region space-id (box (dimension support) ...)))
(concept id (in space-id) (boundary region-id|?) (parents concept-id ...)
  (typical (property-id yes|no) ...) (basis "attributed conceptual commitments"))
(bind id (description space-id (about "referent" "object time" "source")
  (claims concept-id ...) (values (dimension support) ...)))
(bind id (prototype concept-id (source "prototype basis")
  (values (dimension support) ...)))
(geometry id (in space-id) (within euclidean) (across additive)
  (domain-weights (domain positive-weight) ...)
  (dimension-weights (dimension positive-scale positive-weight) ...)
  (warrant "why this comparison geometry is supplied"))
```

Finite supports are `?`, `(one value)`, `(set label ...)`, `(interval low high)`,
`(arc start end)`, or `(empty)`. A box omits unrestricted dimensions. Descriptions
and prototypes supply every dimension, explicitly using `?` where unknown.
Space dimensions must be disjoint across domains and have finite nominal, ordinal,
bounded ordered/measured, or angular accounts. This product account rejects
domains with applicability rules instead of silently discarding their joint semantics.
The existing domain state/view account continues to handle such conditional domains.
Circular zero and period aliases are equivalent, including at closed region boundaries.

| Receiver account | Calls | Contract |
| --- | --- | --- |
| Finite property/region/concept boundary | `assess region description` | Included iff all possibilities satisfy, excluded iff none, otherwise unresolved; empty evidence is inconsistent and an unspecified concept boundary is unavailable. |
| Finite property/region | `refine region description attribution` | Restricts possible states, preserving referent, time, category attribution and predecessor; conflict remains an empty set. |
| Region or known concept boundary | `intersect a b`, `union a b`, `subset a b` | Exact intersection/disjunction; no convex hull inserted. Subset failure includes a counterexample. Operands must share the same explicit space. |
| Region or known concept boundary | `project region (labels domain ...)` | Forgets other domain constraints, retaining an explicit loss record in the original ambient space; does not assert new psychological integrality. |
| Geometry | `distance geometry a b` | Requires exact points and a licensed `gap` on every quality; computes Euclidean distance within each domain and a weighted sum across domains. |
| Attributed description | `is-a description concept`, `identify description concept attribution` | Transitive inclusion follows attributed category claims; identification adds attributed knowledge without changing observed coordinates. |
| Attributed description | `expect description property` | Explicit specificity policy: a subclass default overrides its ancestor; incomparable conflicting defaults remain unresolved. Observations confirm or defeat expectations without being overwritten. |

Every row is used through `(call ...)`. Region results carry their own composition
contracts. Property declarations may restrict only their one domain, while a general
region or concept boundary may span several domains. A geometric comparison's trace
includes the dimension gap contracts it consumed. Positive scale and weight entries
must cover all dimensions/domains exactly once. `ordered` coordinates cannot obtain
a metric merely by appearing in a geometry declaration; `measured` explicitly adds
interval-scale meaning. Prototype proximity supplies neither membership nor preference.
No operation licenses numeric interpolation just because a metric is available.

The original samples are regression references, not runtime dependencies. Tests in
`sample-tests.rkt` compare the migrated judgments and distances with those references,
then challenge seam aliases, exact union, refinement, specificity conflicts, mismatched
spaces and missing measurement structure. Finite-region assessment uses endpoints
and intervening cells of the exact boundary partition, with a 100,000-representative
limit. It is not a sampled-grid approximation.

## Evidence and limits

This is the simplest adequate typed-record/function baseline with explicit
contracts and trace-preserving composition. It implements the five obligations
from proposal 0.2 and the four original samples; it does not implement the whole
six-object design. Generic metric spaces, color gamut geometry, convex generalization,
analogy, belief retraction, causal learning, calibrated probabilities, conditional
space composition, custom executable DSL operation definitions, and decision policies
remain outside this prototype. Integrality and
cross-quality alignment are attributed commitments, never inferred from grouping.

The test cases probe angular symmetry/rotation/midpoints, affine unit commutation,
typing, contextual properties, immutable evidence, and conditional predictions.
Laws in contracts are stipulated obligations. Finite passing probes are evidence
about the implementation, not mathematical proofs or empirical validation. Source
review is same-author; independent semantic admission remains open.
