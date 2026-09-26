# Operation requirements grounded in the uploaded sources

**V2.0 status:** these v1.0-era draft contracts remain operation-design resources.
The immediate milestone is now an executable process hypothesis from context and selection;
see [Foundation v2.0](../../FOUNDATION-v2.0.md). Source facts still remain separate from proposed rules.

**Foundation baseline: [v1.0](../../FOUNDATION-v1.0.md)**, source scope `local-literature-v1`.
These contracts address a subset of the fixed local collection. A stated contract, an implemented
operation, and demonstrated source coverage are separate claims. For a source that supplies
reasoning and a conclusion, later case acceptance requires executing that reasoning to reproduce
the conclusion, alongside the LLM back-translation check; a draft contract alone cannot pass it.

These are **draft semantic contracts**, derived from the uploaded Decision Quality book, fourth edition of Baron, and Decision Education Foundation fundamentals booklet. They make the [framework checklist](DSL-COVERAGE-CHECKLIST.md) more concrete. They are our design interpretation, not the books' syntax, new DSL primitives, implementations, or completed coverage judgments.

The first milestone needs to state what an operation means, what it consumes and produces, and when it applies. It need not provide every numerical algorithm. The contracts below cover D01–D08 and T01–T08; the conceptual-space families C01–C10 remain grounded in the [Reasoning with Concepts guide](<Reasoning with Concepts/CHAPTER-SUMMARIES.md>) and its critical review. None of the 26 framework accounts is marked reviewed merely by adding this table: a trace to frozen DSL meanings and contrast cases is still required.

**Sources:** Q = the [complete 2016 Decision Quality EPUB](<Decision Quality/Decision Quality (Carl Spetzler, Hannah Winter etc.).epub>); B = the [2009 fundamentals booklet](<Decision Quality/the-fundamentals-of-making-good-decisions.pdf>); T = [Thinking and Deciding, fourth edition](<Thinking and Deciding/thinking-and-deciding-fourth-edition.pdf>). Q references use chapters and named sections because the EPUB has no print-page map. B and T page numbers are printed pages. The [DQ guide](<Decision Quality/CHAPTER-SUMMARIES.md>), [booklet notes](<Decision Quality/FUNDAMENTALS-NOTES.md>), and [Baron guide](<Thinking and Deciding/CHAPTER-SUMMARIES.md>) explain the supporting ideas.

## Decision structure and appraisal

| Family and operation | Required inputs and result meaning | Applicability and distinction to preserve | Source |
|---|---|---|---|
| D01 — frame or reframe | A recognized situation, purpose, perspective, scope, and givens → an explicit decision question and boundary, or a revised one | A boundary is adopted for a purpose; omitted possibilities are not thereby impossible. Retain the prior frame when recording a revision. | Q ch. 4; B pp. 3, 6, 14 |
| D02 — develop alternatives | A frame, actor, and constraints → candidate feasible courses of action, including combinations or delay where relevant | The actor can choose an action; its favorable outcome is not itself a controllable action. Composed choices must be mutually compatible; generating a list does not prove completeness. | Q ch. 5; B p. 8 |
| D03 — assess information | A source claim or observation, its time and uncertainty, and a decision context → an attributed assessment of relevance and reliability | Relevance concerns possible effects on this decision; source credibility does not make a claim certain. Preserve observation, current unknown, and forecast. | Q ch. 6; B p. 9 |
| D04 — clarify a tradeoff | Consequences, the person's concerns, and stated amounts or changes → a preference relation or qualified exchange between consequences | Facts about consequences and evaluations of them are distinct. A preference belongs to a perspective and context. Equivalent-value, time, and risk transformations have separate contracts below. | Q ch. 7; B p. 7; T pp. 349–351 |
| D05 — compare and recommend | Candidate actions, consequence information, values, and reasoning assumptions → a comparison and supported recommendation | The rationale must expose its basis and conditions that could change the result. A recommendation does not authorize action. | Q ch. 8; B p. 10 |
| D06 — authorize and commit | A proposed course, decision roles, resources, and implementation responsibilities → an attributed authorization or commitment and its scope | Expertise, advice, veto, final authority, and implementation are different roles. Commitment is not evidence of execution. | Q ch. 9, 12, 15; B pp. 11, 20–21 |
| D07 — appraise and improve | A decision account, appraisals of the six requirements, and improvement costs → identified weaknesses, proposed revisions, or a reason to stop | The top appraisal means more improvement is not worthwhile. It is not a success probability or an average that hides a weak requirement. Confidence, consensus, and approval are distinct from quality. | Q ch. 2–3, 10–13; B pp. 4–5, 12–14 |
| D08 — learn from outcomes | The preserved decision-time account, later execution and outcomes, and new evidence → a qualified lesson or revised account | Do not rewrite earlier knowledge using hindsight. An unlucky result alone does not establish poor reasoning; a projected benefit is not an observed payoff. | Q ch. 1, 14; B pp. 5, 19; T p. 64 |

## Separate operations in the complete DQ examples

These refine D04–D05 within the existing framework families. They do not add mandatory keywords. Q chapter 7, “Michael's Values and Tradeoffs” and “Making Tradeoffs in Business Decisions,” separates equivalent-value, time, and risk transformations. Chapter 8, “Reasoning for Michael's Job Decision,” applies them; chapter 13's Robin case also includes decisions contingent on later events. Exact EPUB members and anchors are in the [source manifest](<Decision Quality/SOURCES.json>).

| Operation | Required inputs and result meaning | Applicability and distinction to preserve |
|---|---|---|
| Make an even swap | Consequence bundles, an evaluator, and an elicited indifference relation → a comparison-equivalent bundle with fewer differing attributes | The substitution preserves that evaluator's preferences in the stated context. A dollar equivalent for free time is not money actually received or a universal exchange rate. |
| Discount for time | Dated values on an identified scale, a reference date, and a stated time-preference rule → values expressed at that reference date | Preserve timing and rate interpretation. A time discount alone does not account for risk; no default rate follows from a date field. |
| Compute an expectation | Conditional outcome values on a suitable common scale and a coherent probability model → a probability-weighted mean on that scale | Probabilities describe uncertain outcomes, not preference weights. The mean need not be a possible outcome. Choosing by monetary expectation requires a separate justification for the risk treatment. |
| Find a certain equivalent | A risky prospect and an evaluator's risk-preference model → a guaranteed consequence judged indifferent to the prospect | It need not equal the expected monetary value. Preserve whose risk preference applies; the book's business rule of thumb for when to use this operation is not a universal DSL constraint. |
| Evaluate a contingent plan | Ordered decision and chance stages, information available at each stage, feasible actions, and a consequence-evaluation rule → evaluated alternatives and a policy for later choices | Chance branches are aggregated; action branches are compared under the stated objective. A later choice can use only information available then. The resulting recommendation does not establish authorization or execution. |

Michael's extra working hours become an income equivalent under his own tradeoffs, then enter a five-year comparison using his stated time preference. Robin's later job search is a controllable follow-up decision. Neither case can be faithfully represented by treating all branches as uncertain events or all dollar amounts as cash flows.

## Thinking, inference, and choice

| Family and operation | Required inputs and result meaning | Applicability and distinction to preserve | Source |
|---|---|---|---|
| T01 — search and judge | A question, currently considered possibilities, goals, and evidence → additions to that material or a revised judgment over it | Discovering another possibility is different from changing an existing possibility's evaluation. Search costs and deadlines can justify stopping. | T pp. 6–9, 61–62, 199–200 |
| T02 — evaluate an account | A task, assumptions, response or process, and an identified standard → an attributed appraisal | Prediction of behavior, a normative assessment, and practical advice are distinct outputs. An unsuitable standard or omitted goal can undermine the appraisal. | T pp. 31–32, 58–59, 74–75, 97 |
| T03 — revise a probability | A proposition, prior information, evidence and likelihoods under alternatives → a conditional probability judgment | Preserve conditioning direction, provenance, and information time. Conditionalization requires a specified model and conditioning event of positive probability. Unknown probabilities cannot be invented by this operation. | T pp. 103–104, 121–123 |
| T03 — assess forecasts | A collection of attributed forecasts, their probabilities and resolutions → calibration or a score under a stated assessment rule | Internal coherence, calibration, and scoring are different assessments. A single outcome does not settle calibration. | T p. 118 and pp. 121, 134–135 |
| T04 — choose a test | Competing hypotheses, candidate inquiries, possible results, costs, and subsequent decisions → a test recommendation under a stated goal | Distinguishing hypotheses and improving a choice are different benefits. If no result changes action and no other benefit is in scope, decision value can be zero. Association alone does not license an intervention claim. | T pp. 161–162, 177–180, 183–184 |
| T05 — compare uncertain consequences | Options, their outcome distributions, a person's goal-based utility model, and a comparison standard → an expected-utility comparison or a distinct descriptive prediction | Utilities need a suitable scale and probabilities need a coherent model. A prospect-theory decision weight is not a probability judgment; a reference-dependent value is not automatically experienced utility. | T pp. 233–234, 255, 258, 262–263, 267 |
| T05 — compare risk reduction | Baseline and changed harms, probabilities, exposed parties, and mitigation costs → a comparison of expected benefit and cost under an explicit standard | Equal absolute reductions need not have equal relative reductions. Equal expected benefit additionally requires the same consequence valuation. Eliminating one risk can displace better uses of resources. | T pp. 497–498, 524–525 |
| T06 — elicit and combine values | A respondent, elicitation question and response, outcome anchors, attribute ranges, and tradeoff assumptions → an interpreted utility scale or a justified combination | Raw attributes, ordinal ranks, utility scales, and weights are different. Additive multiattribute utility requires suitable independence and scale alignment; dependent or duplicated benefits cannot be silently added. | T pp. 311–312, 339–342, 349–351 |
| T06 — rate, rank, or classify | Cases, cues, a criterion, and an evaluator → a rating, ordering, or category judgment | State which output is produced. A predicted performance score does not select an action or establish the value of that action. | T pp. 363–364, 387 |
| T07 — assess joint or moral consequences | Actors, affected people, actions or allocations, joint consequences, and a named moral or allocation standard → attributed assessments or recommendations | Preserve individual and collective interests and possible disagreement between standards. Baron's utilitarian account is attributed, not the language's universal moral default. | T pp. 389–390, 415–418, 440–442, 468–469 |
| T08 — plan and reconsider | Present goals and information, dated actions and consequences, a future condition, and a commitment → a plan or policy, later revision, or assessment of fulfillment | Decision time, execution time, and consequence time differ. A recurring policy is not a single occurrence. Discounting needs an explicit interpretation; no default rate follows from having dates. | T pp. 471–472, 478–480, 482; B p. 18 |

## Why a dimension is not just a numeric field

Baron's computer example makes the user's concern testable. Memory size, disk size, and price are attributes of candidate computers. Utilities assigned to their endpoints express a particular evaluator's goals. Tradeoff weights align the resulting scales. These are three layers of meaning, with different operations. T pp. 349–351.

Suppose an object contains three numbers named `memory`, `disk`, and `price`. That record alone does not license adding them. Even after converting each to a 0–100 utility scale, the total is not justified until their relative ranges and tradeoffs are defined. If the usefulness of disk space depends on memory, the simple additive account may fail. If ease of use is added alongside features that already account for the same benefit, the account may double-count it.

The framework must therefore let a reader answer:

1. What does each value measure, on which scale, and for whom?
2. Which comparisons and transformations preserve that meaning?
3. Which dependencies or constraints restrict combination?
4. What additional assumptions license the proposed aggregation?
5. What result is returned: a measurement, utility, comparison, recommendation, or action?

These questions connect the three foundations: conceptual structure licenses operations; values and information give comparisons their basis; decision quality places the comparison within a frame and a process leading to action. They do not require a universal optimizer at the first milestone.

## Boundary of this artifact

The rows specify source-grounded design obligations. They do not establish that current DSL v0.2 meets or fails them. That judgment requires an exact semantic version, a structured specimen, a readable reconstruction, and a contrasting example. The [book-problem register](BOOK-PROBLEMS.md) supplies located examples for that later work. Missing source details must remain missing during translation.

The [chapter coverage review](CHAPTER-COVERAGE-REPORT.md) now supplies the first fixed-version probes of these obligations. It distinguishes existing computations, such as binary weighted means through affine interpolation, from missing semantic connections, such as probability-tree structure and value-scale transformations. Its findings do not change these draft contracts or the runtime.
