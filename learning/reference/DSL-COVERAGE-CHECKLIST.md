# DSL coverage checklist: three-book subset of the local literature

**V2.0 status:** retained as a source-representation checklist and concept/rule resource.
Its framework-first milestone and complete-coverage acceptance target describe v1.0.
[Foundation v2.0](../../FOUNDATION-v2.0.md) governs new process-reconstruction work.

**Foundation baseline: [v1.0](../../FOUNDATION-v1.0.md)**, source scope `local-literature-v1`.
This is a working subset, not a frozen complete requirement inventory or a completion verdict.

**Purpose:** organize the three-book requirements within the [project foundation](../../FOUNDATION.md). The fixed current boundary is [all literature stored locally for this project](LOCAL-LITERATURE.md), with future additions expanding a later scope version. This checklist covers candidate families from *Decision Quality*, *Thinking and Deciding*, and *Reasoning with Concepts*, a subset of that collection. It is not the complete acceptance inventory. Research-community adoption and external interchange are deferred.

**Current milestone: the theoretical framework.** Establish the meanings, relationships, and kinds of operations that the DSL needs. Detailed domain models, numerical algorithms, full solutions to textbook problems, and population simulation come later. A domain's operations belong in this first framework even when their implementations do not.

This checklist is the use to which the [chapter guides](README.md) should be put. Summaries are supporting evidence, not the project's deliverable or success criterion by themselves. Prepared September 22, 2026, following the user's scope clarification; updated from the supplied PDFs and the subsequently identified Decision Quality EPUB. The working Baron edition is the fourth edition. All numbered chapters of the three working books are available; the DQ fundamentals booklets remain separate supplements.

**First executable review:** [47 chapter notebooks](../notebooks/decision-dsl/theory-coverage/README.md) now challenge frozen decision-v0.2 through 104 explicitly scoped requirements, with original and changed-input executions. The [findings](CHAPTER-COVERAGE-REPORT.md) identify working distinctions and substantial semantic gaps. A [family-to-notebook trace](../notebooks/decision-dsl/theory-coverage/FRAMEWORK-TRACE.md) links all 26 families below to evidence. The family checkboxes remain unchecked because selective probes and same-author reviews do not complete every family account or admit full source cases.

## 1. What counts as coverage

A concept is covered when a reader can recover its important meaning and distinctions from a structured representation. A problem is covered when its relevant participants, information, goals, alternatives, relations, uncertainty, and question can be recovered without inventing missing facts. Not every problem is a choice: classification, inference, analogy, and judgment also belong to the literature-based scope.

Every decision account is extracted from text, with its extent determined by the content supplied.
Use LLM back-translation from the DSL and its declared definitions to test preservation of major
concepts, relations, and reasoning rules, comparing with the original source afterward. When the
text supplies reasoning and a conclusion, full problem acceptance also requires executing that
reasoning and obtaining an output matching the source conclusion. Keep this execution verdict
separate from representational fidelity, following the
[source and evaluation contract](../../FOUNDATION-v1.0.md#source-and-evaluation-contract).

Coverage does **not** require a keyword for every book term. A concept may be expressed by a reusable composition or shared library. Conversely, a matching keyword, an arbitrary string, an opaque callback, or a label containing the intended answer does not establish coverage.

The DSL should also compress the source's decision representation: remove irrelevant detail and redundant meaning, and use clear keywords with shared semantics. Judge relevance against the declared decision scope and required operations. Evaluate compactness alongside preserved meaning, including the definitions needed to interpret the program, as specified in the [project foundation](../../FOUNDATION.md). A shorter representation that loses an essential distinction fails coverage.

An operation needs an account of its inputs, result, conditions of use, and the distinctions it preserves. At this milestone, those meanings must be representable and inspectable; an algorithm that computes every result is not required. “Distance is not yet supplied for this domain” is an honest limit. Treating an unexplained numeric field as distance is a semantic defect.

Keep three claims separate:

| Claim | Evidence required |
|---|---|
| Framework specified | Defined meanings, relationships, operation contracts, and boundaries |
| Representable in this DSL version | Structured DSL specimen, readable reconstruction, and a contrast case that retains the important distinction |
| Operation implemented correctly | Executable inputs/results and checks of the specified behavior |

A design note can satisfy the first claim. It cannot, on its own, satisfy the second or third. Unknown **case information** may be representable; an undefined **language meaning** is still a gap.

## 2. Framework checklist

These 26 families organize the three-book subset of the fixed local boundary. They are requirements to investigate, not 26 approved new language primitives. The other local sources still need their requirement inventories. Each row groups related distinctions at framework level; it is not an atomic concept inventory or a denominator for a coverage percentage.

Evidence labels: **F** = substantive full-chapter material available; **P** = substantive primary summary or selected excerpt only; **U** = insufficient chapter evidence for a full requirement account; **B** = direct support from the complete supplementary fundamentals booklet. B does not imply full access to the corresponding 2016 book chapter. Availability is distinct from reading scope: the guides and manifests identify which sections were read. These labels describe sources, not DSL coverage verdicts. The examples below are original minimal challenges, not counted as problems from the books. An empty checkbox means the framework account and its review remain to be completed, not that the current DSL is known to lack it.

### Decision Quality: the structure and quality of a decision

| Account reviewed | ID | Meaning the framework must preserve | Minimal distinguishing challenge | Source and evidence |
|---|---|---|---|---|
| [ ] | D01 | Purpose, perspective, scope, and which decisions are given, current, or deferred | Selecting a supplier differs from deciding how to obtain a capability | Ch. 4; F. B p. 6 |
| [ ] | D02 | Alternatives as possible courses of action, including combinations of related choices | A strategy combines location and staffing; these are not competing whole strategies by themselves | Ch. 5; F. B p. 8 |
| [ ] | D03 | Information connecting actions to consequences; relevance, reliability, source, and uncertainty | An expert forecast differs from an observation, and may be irrelevant to the choice | Ch. 6; F. B p. 9 |
| [ ] | D04 | Values, whose values they are, consequences, and tradeoffs; distinct transformations for equivalent value, time, and risk | A salary-equivalent value of free time is not cash received; discounting it does not establish its risk treatment | Ch. 7; F. B p. 7 |
| [ ] | D05 | A comparison or recommendation and the information, values, and reasoning supporting it | Averaging over uncertain events differs from selecting a controllable action | Ch. 8; F. B p. 10 |
| [ ] | D06 | Decision authority, commitment, resources, implementation responsibility, and action | A favored proposal has not yet been authorized or implemented | Ch. 9, 12, 15; F. B pp. 11, 20–21 |
| [ ] | D07 | Quality appraisal and improvement of a decision process; different effort for different problems; confidence, consensus, and approval distinguished from quality | Agreement on one proposal does not establish that strong alternatives were considered | Ch. 2–3, 10–13, 15–16; F, including all five megabiases. B pp. 4–5, 12–14, 17–19 |
| [ ] | D08 | Decision-time quality, subsequent execution, and realized outcome | The same justified decision can lead to different outcomes | Ch. 1, 14; F. B pp. 5, 19 |

Sources and access details: [DQ guide](<Decision Quality/CHAPTER-SUMMARIES.md>) and [manifest](<Decision Quality/SOURCES.json>), supplemented by the [fundamentals notes](<Decision Quality/FUNDAMENTALS-NOTES.md>). B references are printed pages in that booklet. These are general roles, not a requirement to implement every diagramming or organizational management tool described in the book.

### Thinking and Deciding: thinking, judging, and choosing

| Account reviewed | ID | Meaning the framework must preserve | Minimal distinguishing challenge | Fourth-edition source and evidence |
|---|---|---|---|---|
| [ ] | T01 | Search for possibilities, goals, and evidence, distinguished from inference over what has been found | A new option changes the problem before any scoring rule changes | Ch. 1, 3, 9; pp. 6–9, 61–62, 199–200; F |
| [ ] | T02 | Descriptive, normative, and prescriptive accounts; the standard under which reasoning is judged | Predicting a person's answer differs from recommending that answer | Ch. 2–4; pp. 31–32, 74–75, 88–89, 97; F |
| [ ] | T03 | Belief, uncertain possibilities, conditional probability judgments, their holder and evidential basis; coherence versus forecast calibration | A possible event is not thereby a probable event, and neither is an observed event | Ch. 5–6; pp. 103–104, 118, 121–123, 159–160; F |
| [ ] | T04 | Competing hypotheses, tests, new evidence, and belief revision; association versus causal interpretation | A confirming observation may fit several explanations and distinguish none | Ch. 7–9; pp. 161–162, 177–180, 183–184, 199–200; F |
| [ ] | T05 | Uncertain consequences and risk; normative comparison versus observed choice; probability versus decision weight and reference-dependent value | Equal expected money need not imply equal value or identical risk | Ch. 10–11, 20; pp. 233–234, 258, 262–263, 267, 497–498; F |
| [ ] | T06 | Preference and utility elicitation; attribute scales, ranges, tradeoffs, and dependencies; judgment versus action selection | A performance rating does not by itself choose a project | Ch. 12–15; pp. 289–290, 311–312, 341–342, 349–351, 363–364; F |
| [ ] | T07 | Moral considerations, allocation, affected parties, and conflicts between individual and collective interests | A personally beneficial action can undermine a shared benefit | Ch. 16–18; pp. 389–390, 417–418, 441–442; F |
| [ ] | T08 | Present and future goals, temporal consequences, plans, and later choices | An intention now differs from what is chosen or done later | Ch. 19; pp. 471–472, 478–480, 482; F |

The [Baron guide](<Thinking and Deciding/CHAPTER-SUMMARIES.md>) now uses the complete uploaded **fourth edition**, with chapter openings, conclusions, and selected substantive passages read. The [fifth-edition preview notes](<Thinking and Deciding/CHAPTER-SUMMARIES-5E-PREVIEW.md>) are archived separately. In the fourth edition, risk is chapter 20 and decisions about the future is chapter 19. The eight families retain their IDs while their sources become grounded. This does not approve a particular algorithm or establish DSL coverage.

### Reasoning with Concepts: meaning and conceptual operations

| Account reviewed | ID | Meaning the framework must preserve | Minimal distinguishing challenge | Source and evidence |
|---|---|---|---|---|
| [ ] | C01 | Meaningful dimensions and the comparisons or transformations their structures license | Hue wraps around; length does not. Ordered labels do not automatically permit averaging | Ch. 2–3; F |
| [ ] | C02 | Domains, joint structure, integrality/separability, and relations across domains | A jointly constrained state differs from a bag of independent attributes | Ch. 2; F |
| [ ] | C03 | Properties, object concepts, kinds/classes, and partial descriptions of instances | A task-defined class need not be a natural kind; missing information is not exclusion | Ch. 2, 4; F |
| [ ] | C04 | Category membership, prototypes, similarity, typicality, diagnosticity, and relevant context | An atypical member remains a member; a common feature may not distinguish its category | Ch. 2, 6; F |
| [ ] | C05 | Entailment supported by conceptual relations, with operations appropriate to those relations | Taxonomic inclusion and a spatial relation need different semantic structures | Ch. 3; F |
| [ ] | C06 | Defeasible expectations, exceptions, specificity, and updates to knowledge | A new observation defeats an expectation without changing the earlier observation | Ch. 5; F |
| [ ] | C07 | Generic claims, characteristic properties, contrast classes, and their difference from universals | A kind-level generic does not assert that every individual has the property | Ch. 6; F |
| [ ] | C08 | Learning relations among concepts/properties and projecting properties from premises to a target | Two premise categories can provide different coverage from two repetitions of one | Ch. 4, 7; F |
| [ ] | C09 | Analogical correspondences over concepts, properties, events, and part-whole structures | A hand-to-arm analogy differs from an object-to-color analogy | Ch. 8; F |
| [ ] | C10 | Cross-property dependence, conceptual coherence, and attributed or hypothesized essence | A learned statistical component does not automatically establish a cause or necessary property | Ch. 9–10; F |

Sources: [RWC guide](<Reasoning with Concepts/CHAPTER-SUMMARIES.md>) and its linked chapter PDFs. Chapters 1 and 11 motivate and synthesize these families rather than introduce additional mandatory object types. The detailed mathematical concerns in [REVIEW.md](<Reasoning with Concepts/REVIEW.md>) remain open. Covering a proposed theory does not require endorsing its disputed formulas.

**Cross-cutting requirement:** distinguish source claims, an agent's beliefs, researcher assumptions, possible states, and observed events; preserve who knows what and when. Every applicable family needs these boundaries. A language may represent competing theories or mistaken reasoning without declaring them correct.

## 3. The framework account to write for each family

The [source-grounded operation contracts](FRAMEWORK-OPERATIONS.md) begin the operational part for D01–D08 and T01–T08, including operands, result meanings, and applicability. They do not complete the representation trace or justify checking off a family.

Use one short account per family before proposing grammar changes:

1. **Meaning:** the phenomenon in ordinary language, grounded in a precise source passage. Record disputed definitions and source gaps.
2. **Structure:** participants, quantities, relationships, scope, time, and information state that cannot be lost.
3. **Operations:** what can meaningfully be asked or changed, with operands, result meaning, and applicability. Do not invent an algorithm where the theory leaves one open.
4. **Boundary:** one near-miss that must remain different and what lies outside the account.
5. **Representation trace:** existing semantic objects and compositions that preserve each required distinction, or an explicit language gap. Compare with the simplest adequate natural-language or typed-data description.

For example, C06 needs a category attribution, an expectation and its basis, a later observation, and a revisable conclusion. It must preserve the distinction between learning more about an object and changing the object. It does not require implementing every belief-revision algorithm to establish this account.

The first-step deliverable is a coherent set of these accounts and their connections. Checking off a row means that account is source-supported and reviewed; it does not mean every associated operation has been implemented.

## 4. Concepts and book problems are separate inventories

Keep two linked lists across the local literature, retaining source-specific subsets. The **concept inventory** records independently meaningful concepts and distinctions. The **problem inventory** records actual exercises, worked examples, and explanatory problems in the available text. Include non-decision problems where they exercise the targeted conceptual framework. A cited work's unavailable full text is not part of this version merely because a local source references it. Repeated copies and overlapping examples should retain provenance without inflating the requirement count.

Each problem needs a stable ID, edition/page/section, source statement, the question being asked, its required distinctions, relevant concept IDs, a DSL specimen, and a readable reconstruction. Record any supplied solution separately from the problem's premises. Missing details remain missing. Preserve variants that test a different distinction; do not inflate the inventory with cosmetic rewordings.

The [initial problem register](BOOK-PROBLEMS.md) names examples already located. It is a discovery list, not an extracted, translated, or evaluated benchmark. The examples in the framework checklist are our diagnostic examples and must never be counted as additional book problems.

After reviewing an actual representation, use these judgments and keep the reason and lost meanings:

| Judgment | Meaning |
|---|---|
| `represented` | All essential source distinctions survive in the fixed language/library version |
| `partially represented` | Useful structure survives, but an essential distinction is lost or remains only in prose |
| `not represented` | The required meaning cannot be expressed under that version |
| `source unresolved` | Source access, ambiguity, or disagreement prevents a defensible coverage judgment |

Not-yet-reviewed entries have no judgment. Do not confuse them with source-unresolved cases. Do not average these judgments into a semantic quality score. Report concept and problem coverage separately, per book and per family, with links to the cases and gaps.

An unresolved represented decision is different from an unresolved coverage judgment. A program that faithfully preserves source uncertainty and supports the required questions can be `represented`, even when no final choice is warranted. Use `source unresolved` when the source prevents a defensible assessment of coverage, not merely because the represented situation is incomplete.

## 5. Boundary and completion

**Step 1 — framework:** account for the required meanings, relationships, and operation contracts across the fixed local sources. The families above organize the three-book portion. Merge overlapping accounts where meanings agree; retain competing accounts where they do not. Trace distinctions to the current framework or explicit gaps. The supplied Baron fourth edition and complete DQ EPUB ground the T and D families in chapter text. The [local snapshot](LOCAL-LITERATURE.md) fixes source membership; requirement inventories and semantic review remain unfinished.

**Step 2 — literature coverage:** complete and freeze the two requirement inventories within the current local source snapshot, translate actual problems, and apply the back-translation and execution checks. Revisions should repair a demonstrated loss shared by a concept or problem family. They should not create one private operator for each example. Later literature additions create a new scope version and additional requirements.

**“Good enough” for this bounded project:** every in-scope concept and problem requirement from **each source in the current local snapshot** is satisfied at the level claimed, following the [project foundation](../../FOUNDATION.md). Do not exclude a requirement because it is difficult to represent. Partial, unreviewed, and source-unresolved coverage does not establish completion. Problem success follows the source task: it may require a calculation, a qualitative or conditional conclusion, or justified underdetermination with the missing dependencies identified. Step 1 retains its immediate framework focus; final DSL coverage and comparative AI reliability require further evidence. Community adoption and external interchange are outside current acceptance.

**Outside the first milestone:** comprehensive optimization, automatic concept learning, psychological prediction accuracy, population fitting, neuroscience, every cited theory's implementation, and universal coverage of arbitrary domains. These may become later applications or separate research questions. Their absence does not invalidate a framework representation; an omitted central meaning does.

## 6. Relationship to the existing DSL

The starting implementation is [Decision DSL v0.2](../../lib/representation/decision-v0.2/GRAMMAR.md), its [fixed content meanings](../../lib/representation/decision-v0.2/CONTENT.md), and the incorporated [concepts-v0.2 contract](../../lib/representation/concepts-v0.2/GRAMMAR.md). A coverage review must pin these exact files and any relevant library versions before grading examples. The selective chapter review linked above pins its dependencies; this checklist does not change those definitions or establish complete coverage.

The documents already distinguish interpreted qualities, domains, regions, attributed information, expectations, decisions, and occurrences. They also explicitly limit resolution to ordered rules and leave many operations outside the implementation. Neither the presence of those names nor the absence of a general solver settles framework coverage. Further review must extend the selective chapter probes to the complete inventories and examine actual meanings and compositions against the accounts above.

An existing language feature with no necessity in the current local literature's framework or problems is not automatically a new requirement. Keep it as a documented extension, or reconsider it separately. The fixed source boundary should constrain language growth as well as expose missing capacity. Historical R01 survey work remains an application and evidence source; it does not define the first milestone's boundary.
