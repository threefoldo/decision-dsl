# What the book implies about operations

19 September 2026. Targeted rereading of Gärdenfors and Osta-Vélez,
*Reasoning with Concepts: Conceptual Spaces as a Framework* (MIT Press, 2026),
DOI `10.7551/mitpress/15931.001.0001`, against the concepts-v0.1 candidate.
This review responds to the user's criticism that dimensions, domains, and
properties must determine meaningful operations, not merely organize data.

The criticism identifies a real limitation. Version 0.1 has operations, including
metric-dependent distance and domain-checked property assessment. However, their
meanings are mostly fixed by one external evaluator. Declaring a domain selects
little more than a grouping and a metric flag. The domain cannot state a different
admissibility condition, a meaningful transformation, or the laws needed to justify
an inference. The [new proposal](PROPOSAL.md) addresses that semantic limitation.

## Passages and consequences

| Inspected passage | What the book says | Consequence for the proposed design |
| --- | --- | --- |
| [Ch. 2](../../learning/reference/Reasoning%20with%20Concepts/Conceptual%20Spaces%20as%20a%20Framework.pdf), p. 14 | Separating liquid volume from height permits understanding that pouring into a differently shaped vessel conserves volume. | A quality is understood through distinctions and invariants under operations, not just a number and unit. A pouring model still needs conditions such as no loss; those conditions are our explicit operational interpretation. |
| Ch. 2, pp. 14–16 | Integral dimensions jointly constitute a domain; color has circular hue and a structured joint space. Convexity depends on betweenness. | Domain meaning must constrain operations on joint states. Cyclic structure, distance, interpolation, and physical color mixing are different commitments; none should be obtained by an unexamined numeric default. |
| Ch. 2, pp. 21–27 | Properties, kinds, and classes have different roles; concept representations include cross-domain covariation. Prototypes and context-sensitive geometry support further measures. | A property requires domain-relative interpretation. Concept operations depend on category structure, relationships, and context, rather than treating every concept as the same kind of box. |
| [Ch. 4](../../learning/reference/Reasoning%20with%20Concepts/c002600_9780262053419.pdf), pp. 53–54 | Convexity is offered as a basis for generalization to states between known members. | Generalization has a prerequisite: the relevant convexity and betweenness commitments. Membership examples alone do not license it. |
| Ch. 4, pp. 56–60 | Knowledge-what concerns identifying kinds and understanding their characteristic relations. The seven-legged spider illustrates characteristic information without universal necessity; concept/property relations include distinct forms of inclusion and covariation. | Concept meaning is partly its role in recognition and inference. Logical consequence, characteristic expectation, empirical generalization, and causal prediction need different operation contracts. |
| [Ch. 5](../../learning/reference/Reasoning%20with%20Concepts/c003300_9780262053419.pdf), pp. 70–72 | Subtype information shifts the prototype and expectation ordering; property information removes incompatible possibilities; cross-domain relationships can shift expectations elsewhere. | These are different updates. One generic set intersection or subtype-default override does not implement all of them. Updates must declare their evidence, dependencies, and the claims they revise. |
| [Ch. 8](../../learning/reference/Reasoning%20with%20Concepts/c005800_9780262053419.pdf), pp. 138–144 | Analogy draws on meaningful dimensions and conceptual roles. The account explicitly calls for different procedures, and selects relevant dimensions before a geometrical comparison. | A universal vector analogy is insufficient. Operation selection depends on the participating meanings. A projection can be an analytical view without asserting that the selected dimensions constitute a new integral domain. |
| [Ch. 9](../../learning/reference/Reasoning%20with%20Concepts/c006800_9780262053419.pdf), pp. 155–156 | Coherence is related to clustered covariation across a concept's properties. | Relationships must participate in inference, not survive only as a descriptive string. Their evidential force must remain explicit. |
| [Ch. 10](../../learning/reference/Reasoning%20with%20Concepts/c007400_9780262053419.pdf), pp. 186–188 | The authors discuss causal interpretations, forces, and their hypothesis concerning essences. | The book motivates considering action and causation, but this does not establish that covariance or a geometric principal component supplies an intervention model. Such operations need additional support. |
| [Ch. 11](../../learning/reference/Reasoning%20with%20Concepts/c008200_9780262053419.pdf), pp. 193–195 | The synthesis connects conceptual structure and derived measures to several forms of reasoning. | Representing conceptual structure without the associated reasoning commitments preserves only part of the proposed explanatory account. |

These are targeted passage readings, not a new audit of every proof or cited
experiment. Chapter texts were read from the supplied PDFs through the existing
extractions. No new empirical evidence was acquired. The book's detailed numerical
measures are not automatically accepted: the earlier [review](../../learning/reference/Reasoning%20with%20Concepts/REVIEW.md)
identified issues in particular formulas, which remain separate from this architectural
argument. The proposal does not require those formulas to be correct.

## What must change in our candidate

The concrete implementation makes its commitments inspectable:

* [`support`](../../lib/representation/concepts-v0.1/core.rkt#L61) dispatches on a fixed
  list of coordinate structures. It cannot distinguish an order-only quality from
  an affine quantity through an appropriate set of allowed operations.
* [`region`](../../lib/representation/concepts-v0.1/core.rkt#L102) interprets all
  property and class geometry as finite unions of boxes in an unrestricted product.
  This is a valid bounded representation, not a general meaning of property or domain.
* [`distance-result`](../../lib/representation/concepts-v0.1/core.rkt#L164) fixes scaled
  numeric gaps, Euclidean combination within domains, and an additive combination
  across domains. The candidate does not model a domain's alternative comparison
  theories or explain which further operations follow from each theory.
* [`expect-result`](../../lib/representation/concepts-v0.1/core.rkt#L191) implements
  one explicit specificity policy. It preserves observations, but it does not implement
  prototype shifts, property-induced exclusion, and covariation-based updates as distinct
  mechanisms grounded in their relevant conceptual relationships.
* Projection currently operates only on whole domains, and all instances share one
  full space. This cannot express the book's more selective comparison views while
  recording their loss of information and applicability limits.

The earlier notebooks remain honest demonstrations of those bounded mechanisms.
Their successful execution is not evidence that these choices constitute the desired
general concept design.

## Attribution boundary

The book supports the dependence of reasoning on conceptual structure. It does **not**
present the operation-contract architecture proposed here, or prescribe object methods,
type classes, a protocol registry, or a programming language. Those are our design
inferences, to be assessed on their own merits.

Nor does the book identify conceptual knowledge with executable procedure alone:
chapter 4 explicitly distinguishes knowledge-what from knowledge-how. The useful
engineering conclusion is that a representation of meaning must state its legitimate
uses and inferences. It is not that knowing a concept consists of possessing a
particular implementation, or that all raw evidence must already have complete semantics.
