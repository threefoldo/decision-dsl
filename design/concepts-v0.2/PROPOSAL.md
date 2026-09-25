# Concepts as meanings with operations

**Proposal 0.2 · 19 September 2026 · semantic design, not implemented grammar.**

The fundamental unit should be **an interpreted quality or concept together with the
operations and inferences its meaning supports**. A dimension is not just a column;
a domain is not just a collection of columns; a property is not just a stored boundary.
Their meaning includes what can be distinguished, compared, transformed, concluded,
and preserved when they are used.

Version 0.1 introduced useful conceptual structure, but encoded much of its behavior
in a fixed external evaluator. The next design should make that behavior part of the
conceptual account itself. The proposal is not to attach an arbitrary function list
to each data record. It is to describe **values, operations, relations, and governing
laws together**, with an explicit interpretation and evidence boundary.

The [book rereading and implementation review](BOOK-REVIEW.md) motivate this change.
The architecture below is our proposal, not an architecture prescribed by the book.
The [individual object reviews](OBJECT-REVIEWS.md) examine its meanings separately
from syntax. The existing candidate and notebooks remain snapshots of version 0.1.

## Start with an operation, not a field

Consider two hue readings, 359° and 1°. A stored pair of numbers does not determine
their separation. Under the same chromatic-color interpretation, their angular gap
is 2°. A shortest-arc midpoint is 0°, not the arithmetic coordinate average 180°.
For antipodal readings 0° and 180°, there are two shortest-arc midpoints, 90° and 270°;
an operation must preserve that ambiguity unless another convention selects one.

Now ask to mix the two colors. Neither a circular coordinate nor a perceptual distance
defines a physical mixing process. That requires an additional model of what is mixed,
under what conditions, and how the result is observed. The correct design makes both
the available angular comparison and the unavailable mixing model explicit.

This is the intended sense in which data cannot stand alone: **a datum used in reasoning
must be bound to a meaning that determines its legitimate uses**. A raw sensor reading
or source token may be retained before that interpretation is known. It remains evidence,
not an operand to which the system silently assigns arithmetic or conceptual conclusions.
Operational knowledge can also be partial: knowing an order need not supply a distance.

## Revised meanings of the objects

| Object | Meaning in this proposal | Operations it grounds or specializes |
| --- | --- | --- |
| Dimension | A distinguishable quality, with applicability conditions and a specified account of meaningful distinctions and changes in its values. | Identify equivalent values; compare where ordered; convert representations; measure differences or transform values only when the relevant structure is supplied. |
| Domain | A coherent joint interpretation of integral qualities, including admissible states and the relations, operations, and invariants that govern their use. | Construct and inspect valid states; compare them; form justified views and constraints; support declared transformations while respecting joint applicability. |
| Property | A domain-relative distinction, with an interpretation of what would establish it and how it constrains or characterizes applicable states. | Assess possession; refine possible states; identify incompatibility; compose with other distinctions. Boundary distance, degree, or generalization require further commitments. |
| Object concept | A category whose defining, characteristic, and relational organization supports specified recognition and inference. | Classify when supported; specialize; form and revise expectations; compare exemplars or prototypes; support generalization or analogy when their prerequisites hold. |
| Conceptual-space description | An explicit composition and alignment of domain interpretations, together with the joint relations and operations justified across them. | Assemble compatible descriptions; compare selected aspects; project views; transport meanings; evaluate cross-domain relationships. |
| Instance description | Attributed knowledge about a referent under an interpretation, including the possibilities, observations, and inference dependencies that its evidence supports. | Answer supported queries; refine or revise knowledge; expose conflict; preserve the distinction between an observation, an expectation, and a changed object. |

An operation's meaning is also an explicit review target: **a specified way of
answering a question or transforming an interpreted state, with conditions and
preservation requirements**. This belongs to the semantic account of the language;
it need not become a new domain-ontology object or a mandatory wrapper around every
fact. One operation can involve several dimensions or domains. It is not necessarily
a method belonging to exactly one object.

## Operations come from structure; they are not all available everywhere

There should be reusable accounts of structure that dimensions and domains can
instantiate. These accounts include laws, not merely operation names. They form
overlapping capabilities, not one hierarchy in which every numeric quality eventually
inherits every mathematical operation.

Sharing an operation account does not make two qualities identical: mass and duration
can share arithmetic structure while measuring different things. The interpretation
of the quality remains indispensable. Likewise, learning an additional valid operation
can enrich our account of a quality without creating a different quality.

| Supplied structure | Meaningful operations | What does not follow from it |
| --- | --- | --- |
| Nominal distinctions | Equality, inequality, finite alternatives, compatible restriction | Order, subtraction, distance, or averaging |
| Order | Compare, bound, choose extrema where they exist | Equal intervals, ratios, or arithmetic averages |
| Affine quantity structure | Difference between positions; shift a position by a difference; weighted interpolation with justified weights | Adding two positions as though each were a displacement, or taking arbitrary ratios of positions |
| Circular structure with angular measure | Normalize coordinate aliases, compare angular gaps, rotate, inspect oriented arcs | A global linear order, a unique midpoint for every pair, or a physical mixing process |
| A specified metric | Distance and metric-relative comparisons | A point halfway between every pair, linear interpolation, a natural prototype, or a probability |
| A specified region and betweenness relation | Membership; a conditional convexity claim; generalization if that claim is licensed | Convexity merely because the region is named, or admission of an arbitrary hull as observed truth |
| A supported cross-domain relationship | Its particular constraint propagation, expectation, or prediction | Interchangeability of implication, correlation, causation, and preference |

For example, order labels encoded as 1, 2, 3 can be recoded as 1, 2, 100 without
changing their ordinal meaning. Numeric gaps change drastically. A distance operation
that depends on those gaps therefore needs more than an order declaration.

Similarly, a two-point metric space containing only 0 and 2 has a perfectly good
distance but no member halfway between them. “Metric” cannot automatically authorize
an interpolation operation. These are semantic counterexamples, not defects that
should be patched by adding more cases to a global numeric evaluator.

## A domain determines the valid setting for its operations

Integrality remains part of domain meaning; sharing a function or belonging to the
same topic does not establish integrality. The operational addition makes that joint
meaning consequential. A domain specifies which configurations are meaningful,
which questions apply to them, and which transformations preserve its commitments.

For color, reading a hue may require a chromatic state. A missing hue in a chromatic
observation differs from hue being inapplicable in an achromatic state. Constructing
a full color state must respect that distinction. Individual dimensions cannot each
accept a value and thereby guarantee that their combination describes a valid color.

A domain can offer an analytical view of selected coordinates without claiming those
coordinates form an independent domain. Projecting color onto hue loses saturation
and brightness, and can be undefined for achromatic states. The result is a view with
stated scope and lost information, not a replacement for the original color state.
The book's dimension-selective analogy procedures make this important.

Not all domain operations return states of the same domain. Comparing two colors may
return a difference measure; assessing a color property returns a judgment. A declared
physical process can relate states in several domains. Association with a domain means
its semantics govern the operation, not that every operation must have the same input
and output shape.

## A property is an operational distinction

Take a stipulated red region: hue from 345° through 0° to 15°, saturation at least
0.4, and brightness 0.3–0.7. Its account must say which color interpretation it uses,
what these cutoffs mean, and what evidence can establish a position relative to them.
It can then support several related uses:

* **Assess:** determine whether available information establishes red, excludes it,
  or leaves both possibilities. An empty information state signals conflict.
* **Refine:** accepting red as new evidence restricts possible states to those
  compatible with it. This changes knowledge about the surface, not the surface.
* **Compare distinctions:** determine whether this red region overlaps or includes
  another under an aligned interpretation.
* **Generalize:** extend membership to intermediate states only under a supported
  convexity commitment and the appropriate betweenness relation.

These operations should reuse the property's domain and its own interpretation. They
should not independently reconstruct red's meaning in unrelated query functions.
Adding a `make-red` operation would require a distinct account of an action and its
effects; a property assessment does not supply that account.

Region storage is an implementation choice. A box may realize this teaching property;
other properties may require curved boundaries, a relational condition, a graded
assessment, or an explicitly incomplete criterion. Each must expose what operations
its interpretation supports. A graded response and a probability of possession are
different meanings even if both happen to use numbers between zero and one.

## Each operation needs a reviewable contract

Before syntax or implementation, state the following in ordinary language:

1. **Question or effect:** what the operation means, including its inputs and results.
2. **Applicability:** which interpretations, states, evidence, and contextual parameters
   it requires. Unknown inputs and inapplicable questions are distinct.
3. **Governing relationships:** the definitions, laws, or attributed empirical models
   that justify the result. A law may be stipulated, proved relative to a model, or
   empirically supported; these are different warrants.
4. **Preservation and change:** what remains invariant, what knowledge or state changes,
   and what information a lossy operation discards.
5. **Composition:** what another operation may legitimately consume from its output,
   including its uncertainty and provenance.
6. **Failure and multiplicity:** what happens when prerequisites are missing, evidence
   conflicts, several results are possible, or only an approximation is available.

Two implementations that compute the same declared operation are interchangeable
only to the extent that they preserve this contract. Merely matching names or a few
example outputs is insufficient. Some contracts specify relations or sets of answers
rather than a single total function. A method can also be meaningful but currently
unimplemented; that differs from an operation unsupported by the interpretation.

The contracts should be shared and parameterized. Every property does not need its
own copy of intersection code. Conversely, a generic operation such as compare cannot
choose its meaning solely from the storage type `number` or `list`.

## Concrete examples of the better design

**1. Hue: comparison and transformation have different meanings.**
Under an angular color interpretation, 359° and 1° have separation 2°. Rotating both
readings by 20° produces 19° and 21° and preserves that separation. These are declared
properties of angular comparison and rotation. A request to blend the physical colors
remains unsupported until a mixing model is supplied. A change of coordinates must
not turn a small gap into a large one.

**2. Temperature: a value is not the same type of thing as a change.**
In a temperature interpretation with the usual Celsius/Fahrenheit conversion, positions
10°C and 20°C differ by 10°C of temperature change, equivalent to 18°F of change.
The positions themselves are 50°F and 68°F. Naively adding the two positions gives
30°C in one representation but 118°F in the other; converting 30°C gives 86°F.
That addition fails to preserve meaning under a representation change. An explicit
affine midpoint, by contrast, gives 15°C or 59°F consistently. It is still a numerical
interpolation, not a prediction of what mixing physical samples will produce.

**3. Liquid volume: transformation has an invariant.**
The book's pouring example distinguishes height from volume. In an authored idealized
case, 250 mL occupies different heights in two vessels. A transfer operation with no
loss or added liquid, and unchanged material, temperature, and pressure, preserves
250 mL under that model. A prediction of the new height additionally
needs vessel geometry. The volume concept supplies a relevant conserved quantity;
the process model supplies the conditions under which conservation applies. Neither
the number 250 nor a label `volume` alone supplies the complete operation.

**4. Green apple: a relation enables a defeasible inference.**
An attributed APPLE category and an observed green color may activate an explicitly
supported color/taste association. Its output is an expectation of sourness, not a
measured taste or a necessary APPLE condition. Later sweetness evidence defeats that
expectation and preserves the original category claim as attributed. This operation
depends on the concept's relationship model; it cannot be obtained from color-region
intersection or a universal subtype rule alone. The book motivates the qualitative
example, but supplies no calibrated conditional probability for this instance.

**5. Adequate reserves: a relation generates a contextual property.**
Reserve coverage and reference-interruption duration have different interpretations,
even when both are in months. An explicit relationship compares their aligned duration
meanings. Fixing the reference at four months gives the reserve-quality property
“coverage of at least four months.” At two months, assessment excludes adequacy; at
four, it includes it; with possible reserves from three to five, it is unresolved.
Changing the reference to six months changes the contextual property, not the observed
reserve. This derived property is a one-domain slice of a cross-domain relation; it
does not require pretending the relation is a product of independent ranges or that
both qualities are one psychological domain. A satisfaction policy is a separate step.

## Operations compose through their meanings

The important separation is between four kinds of change:

| Kind of operation | Example | What changes |
| --- | --- | --- |
| Representation change | Degrees to another angular coordinate convention; Celsius to Fahrenheit | Encoding, with the relevant distinctions and results preserved |
| Knowledge update | Learn that a described surface is red; revise an expectation after taste evidence | An attributed information state and its dependent inferences |
| Model change or abstraction | Forget a color constraint; adopt a revised category boundary | The interpretation or view, with explicit information loss and scope |
| World process | Pour liquid, heat a sample, paint a surface | The modeled object's state, under a process description and preconditions |

The system should not use the same undifferentiated update operation for these.
For example, logical refinement of an accepted information state can only restrict
its possibilities. Belief revision may retract an earlier premise. Projection loses
distinctions. A physical transformation predicts another state at another time. These
have different laws and different evidence requirements.

```mermaid
flowchart TD
    E[Source evidence] --> I[Attributed instance under a conceptual interpretation]
    D[Dimensions and domains with operations and laws] --> P[Properties and concept relationships]
    D --> I
    P --> O[Applicable comparison or inference]
    I --> O
    C[Declared context and prerequisites] --> O
    O --> R[Result with meaning, dependencies, and limitations]
    R --> N[Further conceptual operation]
    R --> Q[Decision policy with goals and values]
```

Alignment between interpretations is itself a substantive commitment. A translation
that claims to preserve an operation must give equivalent results whether we operate
first and translate afterward, or translate inputs and then operate. A lossy projection
does not promise this for every operation: it must identify the relationships it
preserves and those it cannot support.

## Consequences for the DSL

Keep the useful dimension/domain/property/concept distinctions. Replace the assumption
that their meaning is exhausted by the current record shapes and global query cases.
The next language design should make it possible to:

* Associate a dimension or domain with a reusable, explicit account of its operations
  and laws, parameterized by interpretation and context.
* Define property and concept operations from those accounts and their relationships,
  with no special cases for particular fruits or colors in the evaluator.
* Select an operation from the meanings of all its operands, and reject or qualify
  a use whose prerequisites are unavailable.
* Preserve evidence, inference dependencies, invariants, and loss when operations compose.
* Distinguish an abstract semantic operation from an algorithm that realizes it and
  from a recorded execution or real-world occurrence.

Whether the realization uses interfaces, modules, type classes, or another mechanism
is secondary. We should first choose the shared semantic contracts. Retaining ordinary
typed records with explicitly associated lawful functions is the simplest adequate
implementation baseline. Adding methods to each record without these contracts would
leave the underlying problem unresolved.

## What would make this proposal ready for grammar work?

Use the five examples above as semantic obligations, then require an independent
review of their source fidelity and operation meanings. A grammar proposal should
show how the same general operation accounts explain:

* invariance under angular and temperature representation changes;
* valid, invalid, ambiguous, and unavailable operations without arbitrary defaults;
* properties derived from context without altering observed data;
* expectation revision that cannot overwrite observations or become a causal claim;
* refinement, abstraction, and world change with distinct effects.

A prototype must expose which laws are checked, assumed, or unsupported; no finite
test set proves all of them. Integrality, calibration, causal models, and a person's
actual conceptual commitments still need independent grounding. This proposal changes
what the representation must express; it does not manufacture that missing evidence.
