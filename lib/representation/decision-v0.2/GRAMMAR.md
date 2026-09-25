# Decision DSL v0.2

**20 September 2026 · implemented candidate.** This is the current whole-language package.
It combines the operation-bearing conceptual model with the broad decision content library,
interpreted source observations, and explicit resolution. The older `choice-r10-candidate`
and `concepts-v0.2` packages remain frozen snapshots.

```racket
(decision-model example (version "decision-v0.2")
  (dimension urgency "Service urgency" (ordinal routine urgent critical))
  (dimension handling "Handling priority" (ordinal normal expedited))
  (bind request (value urgency urgent))
  (decision routing
    (subject "service handling priority")
    (entity requester person "requester")
    (information (about requester) request)
    (alternatives closed
      (option standard (answer (value handling normal)))
      (option fast (answer (value handling expedited))))
    (policy (basis hypothesis "Authored ordered policy")
      (rule routine (test (call compare request (value urgency urgent)) less) (choose standard))
      (otherwise fast)))
  (query result (call resolve routing)))
```

Run `racket lib/representation/run.rkt < program.dsl` from the repository root.
The CLI accepts exactly one data expression and emits JSON; rejected models exit nonzero.
It never evaluates Racket source, loads user procedures, reads external files, or registers
case-specific operators. Source acquisition and artifact generation are separate tools.

## Composition and ownership

A model contains declarations, bindings, decisions, and queries. Every conceptual declaration
and expression from the frozen [concepts-v0.2 contract](../concepts-v0.2/GRAMMAR.md) is included,
with the outer header replaced by `decision-model` / `decision-v0.2`:

- `dimension`, `domain`, `space`, `property`, `relation`, `concept`, `geometry`, `process`;
- `value`, `difference`, `state`, `instance`, `description`, `prototype`, `region`, `conditions`;
- `bind`, `query`, `call`, `label`, `labels`, `text`, and numerical operation parameters.

Dimension accounts supply nominal equality, ordinal comparison, ordered coordinates, measured
gaps, circular operations, affine positions/changes, and ratio quantities. Domains supply joint
validity and attributed coordinate views. Regions supply assessment/refinement and exact finite
set operations. Categories supply attributed inclusion and defeasible expectations. Geometry
supplies licensed distance. A process supplies conditional prediction with prerequisites.
None acquires operations merely because its coordinates happen to be numbers.

`call` dispatches through its first interpreted operand. Its immutable interpretation owns the
contract: operands, laws, effect, preserved information, warrant, implementation. Dependencies
and their traces compose. Unsupported, unimplemented, ambiguous, unknown, inapplicable, invalid,
inconsistent and blocked results remain explicit. No generic arithmetic or default resolver is
inferred from storage types. Mathematical/model/knowledge changes do not assert world events.

Top-level identifiers are unique symbols and refer backward. Query names are unique in a
separate result namespace. The model identifier labels the document. A decision has its own
local namespace for entities, definitions and options: `(ref ID)` accesses that namespace,
including checked forward references. Cycles and duplicate local identifiers are rejected.
`(datum ID)` and `(quality ID)` explicitly cross from local decision content to the outer scope.
All content definitions are checked, including unused ones. Internal `interpreted` and
`quality-account` nodes visible in query results cannot be supplied as surface syntax.

## Source observations and records

```racket
(dimension income "Total family income"
  (coded ordinal (scope partial) (warrant "Increasing source income brackets")
    (20 "$60,000 to $74,999") (23 "$110,000 to $129,999")))
(bind reported-income
  (observation income (source "case.json#/income")
    (recorded 20 "$60,000 to $74,999")))
(bind absent-income
  (observation income (source "case.json#/income") (missing "d" "don't know")))
(bind profile (record (source "case.json") (income reported-income)))
(query ordering (call compare reported-income (category income 23)))
```

`coded` attaches a partial source codebook to an interpretation. With `nominal` or `ordinal`
semantics, entries are unique integer
codes paired with unique source labels. Their **listed order**, when ordinal, supplies order;
the magnitude of a code supplies nothing. Its partial scope explicitly excludes a claim that
the sample covers the full survey codebook. An empty codebook can retain missing observations.
`category` constructs a known codebook value without attributing it as anyone's observation.
`observation` requires a matching recorded code/label or a missing tag/reason and a source.

The observation carries its quality, value, role, source, original code and label, and missing
tag/reason. All source nulls survive JSON serialization. Missing values are `?`; an `iap` tag
alone does not establish a conceptual domain applicability rule. Top-coded categories remain
categories, not exact counts or interval-scale measurements. Nominal accounts own `equal`;
ordinal accounts additionally own `compare`. Neither licenses difference, ratio or interpolation.
Quality identity is required even when two fields use identical code numbers or labels.

Recorded measurements can instead supply explicit decoding into an affine or ratio account:

```racket
(dimension age "Reported respondent age"
  (coded (ratio (year 1 0)) (scope partial) (warrant "Reported age in years")
    (68 "68" (value 68 year))))
```

Each measured entry requires an interpreted magnitude/unit mapping. The source code need not equal
the magnitude. Observations then carry a point or quantity and own that account's operations while
preserving the original code/label in provenance. A missing measurement retains the same quality
and an unknown value in the account's first declared unit. The GSS migration uses this for reported
age, number of children, household adult count and working hours. Education years and top-coded
child-age-group counts retain ordinal categories. No conversion from a top-coded label into an
exact count is inferred. Arithmetic here concerns reported measurements, not unreported physical
precision or a reconstructed event timeline.

`record` collects interpreted fields with source attribution. It supplies `view` and `fields`.
It is a heterogeneous record, not an assertion that its fields form an integral domain. Views
preserve the original interpreted value and add the record/field attribution. The existing
domain/state forms continue to govern genuinely joint qualities and applicability constraints.

## Decision content

```racket
(decision ID
  (subject "short noun phrase")
  (question ID (text "exact question wording") (source "source pointer")) ; optional
  (entity ID person|group|object|place|institution|model "short noun phrase") ...
  (define ID ContentExpression) ...
  (information (about LocalEntityID) InterpretedExpression) ...
  (alternatives open|closed (option ID ContentExpression) ...)
  (context ContentExpression) ...
  Policy)
```

Exactly one subject, alternatives clause, and policy is required. An optional question citation
retains its identity, exact wording and source without acting as an executable policy. Closed alternatives have at
least two options; open alternatives may be empty. Definitions describe content without asserting
it. A context is a source-described outer proposition, not an independently verified fact.
Information attaches interpreted data to a local entity without claiming that the entity knew
it, believed it, used it, or supplied the resolution policy.

Local content is `?`, truth, `(ref ID)`, or a fixed library application. It also admits:

- `(datum OuterBindingID)` for a scalar/uncertain dimension operand;
- `(quality DimensionID)` for an operation-bearing quality;
- `(value DimensionID Value [Unit])`, `(difference DimensionID Value [Unit])`, and
  `(category DimensionID Code)` as interpreted literal values;
- `(answer InterpretedValue)` as the meaning of an offered response category.

The [content operator reference](CONTENT.md) defines every fixed operator and operand. Actions,
communications, attitudes, reasons, preferences, plans, consent qualifications, emotions,
uncertainty, temporal relations and occurrences retain their distinct scopes and roles.
`answer` closes r10's graded-response gap: an option now carries a typed response value instead
of a suggestive option name with body `?`. It does not assert the respondent answered that way.

The old `(quantity Number Unit)` and passive local `(dimension ID Unit Phrase)` forms are
rejected. Arithmetic/comparison content now delegates to the dimension's licensed operations,
checks quality identity and value role, and converts declared units through those operations.
Difference returns a difference, not another position. Nominal quality supports equality only.
Measurement/reference and uncertainty supports must match their declared quality, not just units.
`range` takes a quality and inclusive base-unit bounds for affine/ratio accounts. Closed finite
supports reject duplicate states even across equivalent units. Distribution masses are exact
nonnegative rationals, exhaustive and sum to one. Query serialization uses JSON numbers; internal
probability arithmetic remains exact. Valuation `weight` is not a probability.

Content evaluation computes only the explicitly supported mathematical/Boolean fragment.
Reported beliefs, actions or permissions do not become truth through evaluation. Boolean unknown
uses three-valued conjunction/disjunction; invalid operations remain errors. Structural queries
retain nested scope. An implementation commitment can prescribe a response when its cue is
provided true; it does not execute the response or assert an event.

## Policy and resolution

```racket
(policy unknown (basis "source pointer and missing process evidence"))

(policy (basis hypothesis|reported "source attribution")
  (rule RuleID (test Expression ExpectedJudgment) (choose OptionID)) ...
  (otherwise OptionID))
```

A known policy is an **ordered first-match resolver**, with at least one rule and exactly one
final otherwise target. Targets must belong to this decision; rule IDs are unique. A test accepts
a Boolean, an ordering judgment (`less/equal/greater`), or a membership judgment (`included/excluded`).
Expected and actual judgment types must match. Coordinates, records, process predictions and
prose cannot stand for guards. This is a bounded resolver account, not a universal policy language.

Guards are checked as pure immutable expressions when the decision is constructed; resolution
consumes their results in declared order and reports only visited guards and their dependencies.
A true test resolves to its target. A false test permits the next rule. Unknown, ambiguous,
inapplicable, inconsistent or unresolved judgments stop with an unresolved resolution; later
rules and otherwise are not selected. Unsupported, unimplemented, invalid and blocked computations
retain their error status. Only all-false guards permit otherwise. No scoring, probabilistic
choice, inferred rule, preference aggregation or fallback repair is supplied.

`(call resolve Decision)` returns a resolution with policy attribution, option and full meaning,
visited checks and operation trace, plus `adopted: false` and `occurred: false`. An unknown policy
returns no option. `reported` attributes a rule to a source; it does not verify it. A hypothetical
policy remains hypothetical even when its output matches an observed response. Recorded adoption
requires separate `selected` content; occurrence requires separate `occurs` content.

Other decision-owned operations are `question`, `alternatives`, `information`, `term`, `contexts`,
`occurrences`, `evaluate`, `probability`, `response`, and `intersect-time`. Identifier arguments
use `(label ID)`, external truth uses `(truth #t|#f|?)`, and interval-relation sets use `labels`.
`occurrences` retrieves only outer contexts of its operator, preserving the boundary between an
event reported in the source and an event nested inside a belief. `intersect-time` computes an
intersection of explicit Allen relation sets, not a temporal-network solver.

## Compatibility and evidence boundary

This is a versioned integration, not an in-place change to R01's frozen r10 round. Current samples
live in `corpus/decision-v0.2`; old source cases, executable hypotheses and notebooks remain intact.
The nine concept specimens preserve all prior query values, statuses and traces. Their outer
header is the only required migration. Decision content requires explicit qualities and answer
meanings; external Racket control flow is replaced by the declared ordered policy where available.

The 30 GSS cases contain survey profiles and process-evidence gaps. Their migration preserves all
600 source fields and resolves none of the respondents' answers. Four authored controls exercise
the executable grammar; they are not natural evidence for universal decision coverage. The existing
P0001 policy is one such hypothesis. Source-fidelity, complete human-process recovery, independent
semantic acceptance and population prediction are separate claims; none follows from these tests.
