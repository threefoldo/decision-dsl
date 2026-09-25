**Worked examples for conceptual representation 0.1**

These examples apply the meanings in [CONCEPT-MODEL.md](../../CONCEPT-MODEL.md). They specify the representation, what can be concluded, and what remains missing. They contain no proposed grammar. Numerical boundaries introduced for the color and fruit examples are teaching stipulations, not measured human category boundaries. Financial scenario values come from an existing explicitly hypothetical example; no held-out answer was consulted.

**Example 1: a color domain and a property region.** The book's color example motivates a domain with hue, saturation, and brightness ([chapter 2](<../../learning/reference/Reasoning with Concepts/Conceptual Spaces as a Framework.pdf>), pp. 14–15). For a fully specified exercise, restrict the modeled objects to chromatic surface-color appearances under a fixed viewing condition. This restricted model omits achromatic colors and extreme brightness. It does not claim to be the full color space in the book.

| Component | Teaching definition |
| --- | --- |
| Referent and perspective | The appearance of one surface patch to a specified observer under the fixed viewing condition. The measurements below are stipulated. |
| Hue dimension | Angular position on a circle, written from 0 inclusive to 360 exclusive degrees. The position written as 360 is the position written as 0. |
| Saturation dimension | A stipulated ordered intensity scale from 0.2 to 1 inclusive for this restricted exercise. |
| Brightness dimension | A stipulated ordered scale from 0.2 to 0.8 inclusive. |
| Color domain | Joint states of those three dimensions. For this teaching model, every combination within the specified bounds is admitted. This simplification is explicit. |
| Comparison structure | Hue has circular order and angular separation. No complete perceptual distance between colors is supplied. Saturation and brightness are ordered; equal written increments are not claimed to be equally perceptible. |
| Property: teaching-red | Hue lies on the short arc from 345 through 0 to 15 degrees, saturation is at least 0.4, and brightness is between 0.3 and 0.7 inclusive. |
| Conceptual space | This example uses the color domain alone. A property can be represented without first inventing a larger kind concept. |

Teaching-red is one region that crosses a coordinate seam. A comparison treating hue as an ordinary line would place 359 and 1 far apart, even though their angular separation is two degrees in this coordinate system. This demonstrates why a dimension needs value structure beyond its name and unit.

| Instance description | Teaching-red assessment | Reason |
| --- | --- | --- |
| Hue 359, saturation 0.7, brightness 0.5 | Included | All three restrictions hold. |
| Hue 1, saturation 0.7, brightness 0.5 | Included | Crossing the hue seam does not leave the region. |
| Hue 345, saturation 0.4, brightness 0.3 | Included | All three stated boundaries are inclusive. |
| Hue 90, saturation 0.7, brightness 0.5 | Excluded | Hue is outside the red arc. |
| Hue known only to lie between 350 and 10 across the seam, saturation 0.7, brightness 0.5 | Included | Every allowed hue lies in the red arc. An exact hue is unnecessary. |
| Hue 359, saturation unobserved within the exercise's allowed range, brightness 0.5 | Unresolved | Saturation could be below or above the 0.4 boundary. |
| Hue unobserved, saturation 0.7, brightness 0.5 | Unresolved | Both included and excluded hues are possible. |
| An achromatic patch with saturation 0 | Outside this restricted model | The domain's applicability condition fails. The model supplies no classification for that patch; an expanded color model would need to handle inapplicable hue. |

The definition of teaching-red is separate from claims that an observer sees a patch as red. Changing illumination may change the appearance and require a new instance description. A missing coordinate is not supplied by the center of the red region.

**Example 2: fruit concepts across domains.** Use the same restricted color domain plus two explicitly stipulated one-dimensional domains: sweetness on an ordered scale from 0 to 1, and firmness on an ordered scale from 0 to 1. Their separability is a teaching-model assumption. Their psychological metrics and cross-domain distances are unspecified. The universe for this exercise is samples already identified as fruit; the model is not an edibility detector for arbitrary objects.

Define the property sweet-for-this-recipe as sweetness at least 0.6, and firm-for-this-recipe as firmness between 0.4 and 0.8 inclusive. Each belongs to its own domain. Define a dessert-sample class as fruit that has teaching-red color and satisfies both recipe properties. The recipe establishes these as necessary membership conditions; it does not establish a natural kind or a general preference for such fruit.

| Sample | Domain information | Dessert-sample class |
| --- | --- | --- |
| A | Hue 359, saturation 0.7, brightness 0.5; sweetness 0.8; firmness 0.6. | Included. |
| B | Hue 90, saturation 0.7, brightness 0.5; sweetness 0.8; firmness 0.6. | Excluded by this recipe's color requirement. |
| C | Hue 359, saturation 0.7, brightness 0.5; sweetness 0.2; firmness 0.6. | Excluded by this recipe's sweetness requirement. |
| D | Hue 359, saturation 0.7, brightness 0.5; sweetness unobserved; firmness 0.6. | Unresolved. |

This class has a complete stipulated membership boundary. It uses properties from three domains and exposes what each contributes. It has no supplied prototype, covariance model, or psychological kind status; none is required to apply its stated definition. A change to the recipe's membership conditions creates a different class definition. Merely paying less attention to color during a similarity comparison does not remove the existing color requirement.

Now contrast this deliberately constructed class with an **apple kind concept**. The book represents apples through regions of color, taste, texture, shape, and other domains, including covariation ([chapter 2](<../../learning/reference/Reasoning with Concepts/Conceptual Spaces as a Framework.pdf>), pp. 22–24). Its expectation examples distinguish red/sweet and green/sour associations ([chapter 5](<../../learning/reference/Reasoning with Concepts/c003300_9780262053419.pdf>), pp. 71–72). These examples provide conceptual commitments to describe, not calibrated membership thresholds for all apples.

| Part of the apple account | Available meaning and status |
| --- | --- |
| Category identity | Apple is treated as a kind of fruit in the book's illustrative account. This is separate from the dessert-sample class. |
| Relevant domains | Color, taste, texture, shape, and others named in the account. Their complete spaces have not all been specified in this exercise. |
| Characteristic regions | Roundness, sweetness, smoothness, and characteristic colors are discussed as expectations. They are not all necessary conditions of being an apple. |
| Cross-domain structure | The color/taste associations are represented as defeasible expectations in the book's illustration. Their strength, scope, and any quantitative covariance are unspecified here. |
| Prototype | The book permits partial prototypes. This exercise does not invent a complete prototype coordinate. |
| Membership boundary | A complete distinguishing region for apple versus other fruit is unavailable. The dessert recipe's thresholds cannot supply it. |
| Particular instance | A source can identify one fruit as an apple while reporting that it is green and sweet. The observed categorization and qualities can coexist with a violated default expectation. |

This is a complete account of the available information, including its explicit gaps; it is not a complete numerical model of apple categorization. A green, sweet apple need not cease to be an apple because it violates a characteristic association, and it can still fail the red-dessert recipe. The two classifications have different meanings.

If a fruit's taste is unknown, a prototype or association may support an expectation about taste, but the observation stays missing. If no relevant association has been supplied, the model cannot generate that expectation merely because other domains are known. The instance, its category claim, and any inferred completion remain separately attributable.

The examples distinguish three levels that a flat list of predicates obscures: joint dimensions within color, a property region within color, and combinations or associations across color and taste. They also distinguish a precisely defined task class from an incompletely known kind concept.

**Example 3: reserve adequacy in the existing SATFIN scenario.** The available case already separates three sources:

- The [P0001 process record](../../corpus/R01/round-01/process-records/P0001.json) states that the survey row contains no observed decision process and that the mapping to SATFIN is unknown.
- The [generated scenario](../../learning/notebooks/decision-dsl/data/P0001-generated.json) explicitly labels its contents as an illustrative policy hypothesis. It supplies essential bills paid, reserve coverage of two months, and a reference interruption of four months. Its proposed process uses the longest remembered harmful interruption as the benchmark; no observed memory trace establishes that selection.
- The [Racket program](../../learning/notebooks/decision-dsl/programs/P0001.rkt) executes the proposed checks and maps them to survey options. Its trace is a program trace, not a recovered human process.

The represented referent is the household situation in that stipulated scenario, assessed at the question's present-time boundary. The evidence does not establish that the respondent actually represents the situation using the following conceptual structure.

| Element | Definition in the proposed interpretation |
| --- | --- |
| Reserve-coverage dimension | How long the available reserve covers essential spending under the scenario's fixed spending basis. Admissible values are nonnegative durations in months. |
| Reference-interruption dimension | Duration of the harmful interruption selected as the comparison benchmark in the hypothetical policy. Admissible values are nonnegative durations in months. |
| Resource-coverage domain | A provisional one-dimensional domain containing reserve coverage. |
| Interruption-reference domain | A provisional one-dimensional domain containing reference duration. |
| Domain status | Separate domains are declared for this example. Neither their separation in human cognition nor an integral “financial security” domain is established by the survey row. |
| Joint space | Pairs of reserve-coverage and reference-interruption values under the same duration convention and stated interpretation. |
| Numeric structure | Each duration has its usual order; the two values can be compared under the shared month convention. No psychological similarity metric between household situations is assumed. |
| Concept | Reserve-adequate-for-reference: the class of situations in which reserve coverage is at least as long as the reference interruption. |
| Necessary cross-domain relationship | The adequacy condition relates the two coordinates. Individual nonnegative ranges alone do not determine adequacy. |
| Kind, prototype, covariance | No psychological kind claim, prototype, or probabilistic covariance is supplied. The class is defined by the policy's comparison. |
| Instance description | Reserve coverage two months; reference interruption four months; both stipulated in the hypothesis file, not observed survey facts. |
| Other information | Essential-bills-paid remains an attributed proposition used by the decision procedure. It need not be forced into a geometric dimension. |

The conceptual assessment is exclusion from the reserve-adequate class, because two months does not cover four. The existing hypothetical policy then maps paid bills plus inadequate reserves to “more or less satisfied.” That mapping is a separate policy commitment. The concept's meaning alone does not establish subjective satisfaction or imply that every person in that class chooses the same option.

The defined region is relational: a reserve of two months can be sufficient for one benchmark and insufficient for another. Representing “sufficient reserve” as a fixed threshold on reserve alone would lose this dependence. A changed reference is a changed instance context under this concept, not necessarily a change in the concept's meaning.

The following are worked semantic expectations for the proposed representation. They were checked by direct reasoning, not by a new runtime. In particular, interval propagation and domain-bound reasoning are not claimed to be features of the existing r10 evaluator.

| Reserve coverage | Reference interruption | Adequacy result | Explanation |
| --- | --- | --- | --- |
| 2 months | 4 months | Excluded | The existing stipulated scenario. |
| 4 months | 4 months | Included | Equality satisfies the declared boundary. |
| 5 months | 4 months | Included | Coverage exceeds the benchmark. |
| Between 1 and 3 months inclusive | 4 months | Excluded | Every possible reserve value is insufficient. |
| Between 3 and 5 months inclusive | 4 months | Unresolved | Both sufficient and insufficient states remain possible. |
| Unobserved nonnegative duration | 4 months | Unresolved | Missing coverage cannot be completed from income, age, or the held-out answer. |
| Unobserved nonnegative duration | 0 months | Included under this stipulated definition | Every admitted reserve value covers a zero-duration benchmark. No exact reserve value is required. |
| 2 months | Benchmark not selected or unknown | Unresolved | The relation needs a reference interpretation and value; no average or prototype is inserted. |

If bills are explicitly unpaid, the existing hypothetical policy can select its corresponding option without evaluating reserve adequacy. A partial conceptual description need not block a decision whose policy has enough other information. Conversely, exact concept membership need not settle a decision when the policy is unknown.

Two incompatible reserve reports must retain their sources. If someone attempts to assert both exact values as jointly true at the same time under the same interpretation, that joint description is inconsistent. Treating its empty set of possible states as satisfying every membership condition would be a semantic error.

The source-only P0001 case still has a gap: observed income and demographics do not establish these reserve and reference durations or the policy that uses them. Adding the conceptual representation makes the hypothesis more explicit. It supplies no new observation of the person.

**Adversarial checks of the design.** These are semantic checks of the proposal, not automated test results or case-admission verdicts.

| Challenge | Required behavior | Where the design handles it |
| --- | --- | --- |
| Same unit, different qualities | Do not identify reserve coverage with reference interruption. | Dimensions have operational meanings as well as units. |
| Correlated dimensions | Do not infer an integral domain solely from covariance. | Domain definition and explicit relationship interpretation. |
| Coordinate seam | Preserve neighboring hue states across 0/360. | Circular value structure in the color example. |
| Missing coordinate | Do not replace it with a prototype. | Partial instance descriptions and separate inferred expectations. |
| Fully determined property with incomplete coordinates | Permit a conclusion when every admissible completion agrees. | The bounded hue and reserve examples. |
| Inapplicable coordinate | Preserve its difference from an unobserved coordinate. | Restricted color applicability and the achromatic boundary case. |
| Atypical category member | Preserve membership when only a characteristic expectation is violated. | Green, sweet apple versus the red-dessert class. |
| Independent ranges lose a relationship | Preserve conditions linking domain states. | Reserve adequacy depends on both durations. |
| Conflicting reports | Keep provenance; do not silently average or widen to an interval. | Instance-description semantics. |
| Empty possibility set | Identify inconsistency rather than infer every property. | Membership contract. |
| Absent metric | Allow known order and membership checks, but leave numeric similarity unresolved. | Financial space with no psychological distance. |
| Attention changes | Change the comparison view without rewriting observed coordinates or necessary membership conditions. | Separation of salience, observations, and concept identity. |
| Class membership used as an answer | Require a separate policy connecting classification to the choice. | SATFIN assessment versus option mapping. |
| Person's conceptual model is unobserved | Retain the researcher-model hypothesis status. | Explicit separation of source-only and stipulated P0001 descriptions. |

The new representation expresses these distinctions on paper. It remains to be given a versioned authoring language and implementation. The critical empirical gaps are the intended human domain structures, category boundaries, prototypes, and context effects; these examples do not resolve them by stipulation.
