# Concepts v0.1 — executable candidate for the concept notebooks

2026-09-19. This separate, provisional language realizes a bounded part of
`CONCEPT-MODEL.md`. It does not extend or replace frozen choice-r10 or migrate R01.
The four teaching models are theory-inspired controls, not an admitted ontology.
Ordinary typed records and functions remain an adequate alternative.

The semantic targets precede this syntax: structured dimensions; integral domains;
single-domain properties; class boundaries versus characteristic kind information;
partial attributed instances; explicit comparison contexts; and revisable expectations.
The examples motivate four families of operations: assessment, comparison, region
composition, and attribution-preserving inference. No decision resolver is added.

## Forms

```text
Model = (concept-model ID
          (version "concepts-v0.1")
          (evidence "source and status")
          Declaration ... Query ...)

Declaration = (dimension ID Unit Structure Scale "quality interpretation")
            | (domain ID (dimensions ID ...) (metric none|euclidean) (basis "..."))
            | (space ID Domain ...)
            | (property ID Domain (box Coordinate ...))
            | (concept ID kind|class Region (parents Concept ...) (typical Default ...))
            | (derive ID Region)
            | (instance ID (about "referent" "time" "source")
                           (claims Concept ...) (values Coordinate ...))
            | (prototype ID Concept (values Coordinate ...))
            | (context ID (domain-weights (Domain Positive) ...)
                          (dimension-weights (Dimension Positive) ...))
            | (revise ID Instance (evidence "additional evidence")
                                 (claims Concept ...) (values Coordinate ...))
Structure = (linear Low High) | (circle Period) | (nominal Symbol ...)
Scale = Positive | ?
Coordinate = (Dimension Support)
Support = ? | (one Value) | (interval Low High) | (arc Start End)
          | (set Symbol ...) | (empty)
Region = ? | ID | (box Coordinate ...) | (and Region Region ...)
         | (or Region Region ...) | (project Region Domain ...)
Default = (Property yes|no)
Query = (query ID Operation)
Operation = (inspect ID) | (assess Instance PropertyOrConcept)
          | (distance InstanceOrPrototype InstanceOrPrototype Context)
          | (subset PropertyOrConcept PropertyOrConcept)
          | (is-a Instance Concept) | (expect Instance Property)
```

Exactly one version, evidence statement, and space are required. Names are unique
across kinds and queries. Declarations precede queries; declaration references must
already exist. This prevents cycles and ambiguous rebinding. Every dimension belongs
to exactly one domain; the space includes every domain. All instances share that
explicit space. Duplicate coordinates/weights, wrong reference kinds, malformed
supports, unsupported forms, and out-of-domain values are rejected. A property may
restrict only its named domain. Unknown boundaries are allowed for concepts but
cannot be silently composed into known regions.

The CLI reader accepts one datum, with reader extensions disabled, and never uses
`eval`. Errors are JSON with status `rejected`; successful queries return structured
results. `core.rkt` is the parser/evaluator; `run.rkt` is only its JSON entry point.

## Operation contracts

**Location and assessment.** Numeric supports are closed interval unions; hue's
period endpoint aliases zero. Nominal supports are finite sets. `?` retains the full
declared range, without a probability or typical completion. `(empty)` preserves
inconsistent information. The admitted space is a product; coupled possibility
sets and conditional applicability are outside this candidate. Values outside its
scope are rejected instead of clamped.

Regions are finite unions of boxes. `and` takes exact intersections; `or` takes
exact union, without taking a hull or inventing intermediate members. Assessment
returns included if all possible states lie in the region, excluded if none do,
and unresolved if both exist. An inconsistent description takes precedence over
vacuous truth. Unknown concept boundaries return boundary-unavailable.

The evaluator partitions supports at all region boundaries and checks endpoints
and one representative per open cell. This is exact for this grammar's box unions,
not approximate grid sampling. Results include counts and inside/outside witnesses.
A guard rejects queries exceeding 100,000 partition representatives rather than
returning an approximate answer. This is a teaching implementation, not a scalable
geometric engine.

**Comparison.** Domain Euclidean distance is explicitly declared. Linear gaps or
shortest circular gaps are divided by the dimension's declared scale. For context
weights `w`, distance is `sum_domain w_domain * sqrt(sum_dimension w_dim * gap²)`.
Dimension weights sum to one within each domain; domain weights are strictly
positive with no normalization requirement. Contexts provide every weight exactly
once. Missing scale, domain metric, or coordinates produces an unavailable or
unresolved result, not an invented metric. Nominal dimensions have no metric here.
Only singleton coordinates support numeric distance. The result records each
domain's contribution. Comparing to a prototype does not define membership,
probability, preference, or the book's full typicality measure. This implements
explicit toy comparison geometries, not empirical psychological measurements.

**Projection and inclusion.** `project` keeps whole domains and existentially
forgets the others. Its result is represented as a cylinder in the original ambient
space, making later intersection well-defined. Instance observations are not erased.
`subset` checks exact region containment with a counterexample when false. Empty
regions obey ordinary set inclusion. A region hierarchy differs from the lexical
parent claims of a kind; no natural taxonomy is inferred from toy boxes.

**Claims and expectations.** `is-a` follows declared parent links from attributed
instance claims, returning included with a path or unresolved if no path is known.
It is not a geometric category detector and does not convert absence into exclusion.
Concept parents encode source-stipulated lexical inclusion. Where both parent and
child boundaries are known, the evaluator also requires child-region inclusion.

`expect` collects defaults from claimed kinds and ancestors, discards a rule when a
strictly more specific applicable kind supplies a rule for the same property, and
preserves conflicting incomparable defaults as unresolved. It checks observations
separately: they can confirm or defeat the expectation and are never overwritten.
This small explicit default policy illustrates defeasibility. It does not implement
the book's numerical ordering of all properties or learn any coefficients.

`revise` makes a new description of the same referent at the same object time,
adds attributed category claims, intersects coordinate evidence, and retains an
evidence history. It refines knowledge; it does not model a changing object or erase
an earlier report. Conflicting exact reports produce an empty support. An expectation
is never inserted into observed values. Unknown/inapplicable are not conflated: this
candidate has unknown values but no general inapplicability operator; models must
declare restricted applicability, as the chromatic-color notebook does.

## Boundaries and review

No arbitrary curved regions, continuous relational inequalities, joint uncertain
distributions, fuzzy concept learning, analogy, causal inference, or full expectation
ordering is claimed. The earlier finance example needs a relational region beyond
this candidate's box grammar. A generic concept runtime must address that gap rather
than rewrite the relation as independent ranges.

The local source review and notebook evaluations are same-author reviews. Execution
tests establish this implementation's behavior within the declared grammar, not
independent semantic admission, psychological validity, or generality. The previous
foundation notebook remains a versioned pre-grammar snapshot.
