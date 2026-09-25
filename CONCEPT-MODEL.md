**Conceptual representation for Decision DSL — design 0.1, 2026-09-19**

The design gives concepts an explicit internal structure: dimensions form domains, properties occupy regions within domains, and object concepts organize regions and relationships across domains. A decision program interprets a situation through that structure and then applies a policy. This makes the meanings used by a program inspectable alongside its control flow.

This is a semantic design proposal with worked examples and object-level review. It is not an executable grammar, an admitted ontology, or an empirical claim about a respondent. The existing [choice-r10 grammar](lib/representation/decision-choice-r10-candidate/GRAMMAR.md) remains the descriptive kernel for R01. The complete [examples](design/concepts-v0.1/EXAMPLES.md) and [individual object reviews](design/concepts-v0.1/OBJECT-REVIEWS.md) are part of this design. The [executable learning notebook](learning/notebooks/decision-dsl/02_conceptual_foundation.ipynb) demonstrates the proposal and its limits through editable color, fruit, and financial-coverage examples.

**Why the current representation is insufficient.** Choice-r10 declares a dimension by name, nominal unit, and short phrase. It supports measurements, qualitative comparisons, attributed beliefs, uncertainty, and decision descriptions. It does not define a dimension’s value structure, integral domains, reusable property regions, or the structure of an object concept. The current SATFIN program can compare reserve duration with interruption duration, but its semantics do not expose a reusable representation of the situation being classified. Writing additional rules would leave that representational gap in place.

The design adopts the central distinctions in Gärdenfors and Osta-Vélez’s [chapter 2](<learning/reference/Reasoning with Concepts/Conceptual Spaces as a Framework.pdf>), particularly pp. 14–15 and 21–26. The [book review](<learning/reference/Reasoning with Concepts/REVIEW.md>) separates these representational ideas from issues in particular inference formulas. This proposal does not depend on those formulas.

**The six objects.** These definitions concern meaning, independently of storage format or authoring syntax.

| Object | Definition | Distinction it preserves |
| --- | --- | --- |
| Dimension | A distinguishable quality along which applicable instances can vary under a specified interpretation. | The quality differs from its unit, an observed value, and a preference about that value. |
| Domain | A quality space whose dimensions form an integral group, separable from dimensions outside that group within the stated model. | Joint representation differs from topical grouping and statistical correlation. |
| Property | A condition on a single domain, represented by the region of applicable domain states that satisfy it. | A property differs from a particular object’s possession of it and from a relation spanning domains. |
| Object concept | A representation of a category that organizes admissible and characteristic configurations across one or more domains. | Category structure differs from the category’s observed members and from a decision policy. |
| Conceptual-space description | An account of the domains composing a space and the admissibility and comparison structure available over their joint states. | A common space differs from any particular region, concept, or instance within it. |
| Instance description | An attributed, time-scoped description of a particular referent’s position or possible positions in a conceptual space. | An object or situation differs from what one source or person knows about it. |

“Object” here includes a bounded situation, such as a household’s circumstances at a specified time. It does not imply that actions, obligations, or relations can all be reduced to object concepts. Their existing representations remain necessary.

```mermaid
flowchart TD
    D[Dimensions] -->|joint quality structure| O[Domains]
    O -->|compose| S[Conceptual space]
    O -->|regions define| P[Properties]
    P -->|admissible and characteristic regions| C[Object concepts]
    S -->|locates| C
    R[Relationships across domains] --> C
    E[Source evidence and attribution] --> I[Partial instance description]
    S -->|coordinate interpretation| I
    I --> Q[Conceptual assessment]
    C --> Q
    Q --> J[Decision procedure]
    V[Goals, values, and policy] --> J
    J --> A[Answer or action with trace]
```

**Dimensions carry structure.** A dimension needs an intelligible quality, applicability conditions, and a description of its possible values. Available structure can include equality, order, betweenness, cyclic arrangement, or a calibrated distance. These capabilities need not all be known. An ordinal scale supports ordering without assuming equal intervals; a circular dimension has a seam in its notation rather than two distinct endpoints. A nominal survey code supplies no distance merely by being a number.

Unit conversions preserve a dimension when they preserve its quality and relevant relationships. Reserve coverage and interruption duration share a physical unit but have different operational meanings. Household income and individual income likewise require different interpretations. A dimension’s scope must make its referent, basis, and time interpretation clear enough to compare values correctly.

**Domains represent integrality.** The book’s example is color: hue, saturation, and brightness jointly describe a color experience. A domain describes admissible combinations and any coordinate degeneracies; it is not automatically an unrestricted Cartesian product. A coordinate may be inapplicable at some states, as hue is for an achromatic color, rather than simply unobserved.

Integrality concerns joint representation in a stated cognitive or modeling account. It is distinct from covariance across observations and from mathematical dependence between derived quantities. “Finance” is a subject area, not yet a domain. Grouping reserve coverage and remembered interruption duration into one integral psychological domain would require evidence the current case does not provide. The financial example therefore uses two provisional one-dimensional domains. This is an explicit modeling choice, not a finding about the respondent’s cognition.

For one declared decomposition, integral groups determine domain boundaries. Alternative decompositions must be identifiable as different model versions or different attributed conceptualizations. A shared quality appearing in two spaces needs an explicit alignment; matching names or units alone does not establish equivalence.

**Properties and concepts have regions.** A property restricts states of one domain. “Red” restricts the color domain, potentially involving several of its dimensions. A condition combining sweetness and firmness spans domains and belongs to a concept-level combination or relationship. The existing proposition language can still express that a person asserts, believes, or desires that condition.

An object concept must distinguish its admissible configurations from its characteristic ones. A characteristic region or prototype may guide expectations without defining a necessary condition of membership. An atypical member can remain a member. Hard exclusion requires an explicit conceptual commitment; the model must not turn a typical attribute into a universal membership rule.

The book distinguishes kind concepts from class concepts (pp. 21–22). This design preserves that distinction. A kind claim says the category supports a structured cluster of characteristic properties and relevant cross-domain relationships. A class can be defined for a task without that claim. “Reserves sufficient for this interruption” is a precisely defined class of situations; it is not automatically a psychological kind called financial security. A concept’s kind status can remain unresolved.

A concept can include known subordination, cross-domain relationships, and prototypes when supported. Their absence can be explicitly recorded as a gap. Convexity is a proposed constraint on natural properties and kind representations, not a license to replace observed counterexamples with a convex approximation. It must be assessed relative to a declared notion of betweenness. A disconnected region may indicate a disjunctive class, an unsuitable space, or missing distinctions; none of these diagnoses follows automatically.

**Relationships require an interpretation.** A necessary constraint excludes combinations from the represented class. A defeasible association supports expectations while allowing exceptions. A causal claim concerns changes under an intervention or process. These meanings cannot be exchanged merely because all three relate dimensions. A numeric covariance estimate also needs its sample and measurement interpretation. An unavailable coefficient stays unavailable; no default covariance matrix or independence assumption is introduced.

The joint admissible region of a concept may be narrower than the product of its separate domain regions. This is necessary for financial coverage: each duration can be nonnegative, while the sufficient-reserve class additionally requires coverage to be at least the reference interruption. Independent ranges alone cannot represent that class.

**Partial descriptions preserve uncertainty and disagreement.** An instance can have an exact coordinate, a bounded set of possible values, a qualitative region, or missing information. Possibility sets do not imply probabilities. A source may identify an apple without giving enough measurements to derive its classification from geometry. That categorization remains an attributed claim, with its own provenance.

An instance description has a referent, time, conceptual interpretation, and evidential perspective. Two descriptions of the same referent can conflict without being merged. Two independent exact reports of two months and five months are a disagreement; they do not automatically become an interval from two to five months. A prototype-based completion is an inferred expectation attached to the description, and never overwrites its observations.

For fully specified membership conditions, assess the nonempty set of states allowed by the available information. Membership holds if every admissible completion satisfies the condition, fails if none do, and remains unresolved if both possibilities remain. If constraints leave no possible state, the description is inconsistent; it does not satisfy every property by vacuous reasoning. If the concept boundary itself is unknown, or the instance cannot be aligned to its domain, report that specific limitation. Inapplicability is distinct from missing data and false membership.

**Comparison depends on an explicit interpretation.** Geometric similarity requires a justified metric or another explicitly specified comparison relation. The book’s full conceptual spaces include metrics; this design also permits incomplete descriptions of such spaces so that missing geometry can be preserved. Such a description cannot silently supply numeric similarity. This is a deliberate accommodation for sparse source evidence.

A context can determine which domains are attended to and how an available metric is weighted. These salience choices govern comparison; they do not alter observed coordinates or establish what the person values. Equal weights and Euclidean distance are not universal defaults. Projecting away distinctions for a task must not collapse object identity or make two concepts identical. Prototypes can be multiple, partial, context-dependent, or absent. Distance to a prototype is not automatically probability, desirability, or membership.

**The connection to decision programs.** A conceptual assessment supplies a result together with its basis: the instance description, conceptual interpretation, active context, and distinctions used. A decision procedure then determines how that assessment affects a choice under its stated goals and policy. Concept membership does not itself prescribe action. The same represented state can support different decisions when goals, information, or policy differ.

For the existing SATFIN example, conceptual assessment can determine whether the reserve is sufficient for the selected reference interruption. The program separately checks bills and maps assessments to survey options. The proposed concept structure exposes what “sufficient” means and which reference it depends on. It does not establish the respondent’s subjective satisfaction, select a remembered event without evidence, or recover an unrecorded process.

The semantic obligations of the main operations are:

| Operation | Required information | Result and limit |
| --- | --- | --- |
| Locate an instance | Aligned domain meanings and attributed observations. | A partial location, preserving unknown and inapplicable coordinates. |
| Check a property | A domain, its property region, and applicable instance information. | Supported membership, exclusion, or a specific unresolved result. |
| Classify under a concept | Its membership commitments and any necessary cross-domain relationships. | A classification claim with provenance; no automatic typicality or preference. |
| Compare similarity | Compatible spaces, a comparison relation, and the relevant context. | A comparison under that interpretation; no invented metric. |
| Form an expectation | An attributed concept and an explicit prototype or defeasible relationship. | A defeasible inferred claim; observed information is preserved. |
| Revise an assessment | New information and the earlier description and inference dependencies. | A revised assessment with what changed and why; earlier evidence remains traceable. |
| Resolve a decision | Conceptual assessments plus goals, alternatives, and a policy. | An answer, action, or unresolved outcome; its explanation cites both conceptual and procedural steps. |

These are semantic contracts, not new DSL keywords or an API. The object reviews evaluate each of the six objects separately before any syntax is proposed.

**Design choices and alternatives.** Keeping the current representation and adding more named predicates would preserve familiar programs but leave concept structure implicit. Giving all concepts a single embedding would permit vector operations but would not by itself establish interpretable qualities, integral domains, provenance, or valid cross-domain comparisons. The selected design makes those meanings explicit while allowing unresolved geometry. Its principal cost is the work of grounding domain boundaries, property regions, and relationships. The three worked examples expose that cost directly.

The immediate design is bounded to domain-based object and situation concepts. It does not assert a universal representation for every abstract or relational concept, require every concept to have a prototype, or treat compression as proof of a psychological mechanism. Those gaps have named consequences rather than placeholder operators with unspecified meanings.

**Compatibility and completion.** This design is complete as a provisional semantic proposal: the six objects have individual identity and boundary reviews, the examples specify the available and missing content, and the behavioral expectations expose the relevant distinctions. It is not implemented or empirically validated. A grammar proposal must preserve these meanings and show their use in complete cases before changing a frozen version. The R01 plan and existing case artifacts continue to describe their original execution contract.

The remaining research questions are concrete: which financial qualities a source supports, which are integral for a particular conceptualization, how a person’s characteristic regions differ from shared conventions, and when a similarity metric can be independently grounded. They limit claims about particular people; they do not prevent representing the distinctions defined here.
