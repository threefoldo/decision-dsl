# How the three books support Decision DSL

**V2.0 status:** this earlier synthesis remains a theoretical resource. Its project-priority
statements are historical; [Foundation v2.0](../../FOUNDATION-v2.0.md) now governs reconstruction
of plausible reasoning from context and selection.

**Foundation baseline: [v1.0](../../FOUNDATION-v1.0.md)**, source scope `local-literature-v1`.
This synthesis supports the first framework milestone; it is not a complete source inventory,
grammar specification, implementation claim, or verdict on the books' problem coverage.

The [project foundation](../../FOUNDATION.md) defines why Decision DSL is needed and how to evaluate
it, emphasizing vague decisions, incomplete evidence, and reliable AI interpretation. The
[DSL coverage checklist](DSL-COVERAGE-CHECKLIST.md) organizes the literature requirements.
Its first target is the theoretical framework; detailed implementations and full coverage of the
books' concrete problems are later steps. This comparison explains how the books contribute.

The current boundary includes [all locally stored literature](LOCAL-LITERATURE.md). The three
books discussed here form a central subset, not the complete source set.

These books address different parts of the problem. *Decision Quality* asks what must be in place to make a defensible decision. *Thinking and Deciding* distinguishes how people think, how thinking should be evaluated, and how it can be improved. *Reasoning with Concepts* proposes representations that explain how conceptual content supports inference. The links below lead to chapter notes and their evidence, using the supplied fourth edition of Baron and complete 2016 DQ EPUB. All numbered chapter bodies are available; the guides record the limits of selective reading. The DQ fundamentals booklets are separately identified supplements.

The integration proposed here is **our interpretation for this project**. None of the three books presents this combined DSL architecture.

| Question | Principal foundation | Relevant chapters |
|---|---|---|
| What is being decided, by whom, and within what scope? | Decision Quality | [3–4](<Decision Quality/CHAPTER-SUMMARIES.md#chapter-03>) |
| How are goals, possibilities, and evidence found and reconsidered? | Thinking and Deciding | [1–3](<Thinking and Deciding/CHAPTER-SUMMARIES.md#chapter-01>), [9](<Thinking and Deciding/CHAPTER-SUMMARIES.md#chapter-09>) |
| What gives a property or concept its meaning and valid operations? | Reasoning with Concepts | [2–3](<Reasoning with Concepts/CHAPTER-SUMMARIES.md#chapter-02>) |
| How can partial information support revisable conclusions? | Reasoning with Concepts | [4–7](<Reasoning with Concepts/CHAPTER-SUMMARIES.md#chapter-04>) |
| How should uncertainty and outcome value enter a comparison? | Thinking and Deciding; Decision Quality | Baron [5](<Thinking and Deciding/CHAPTER-SUMMARIES.md#chapter-05>), [10–15](<Thinking and Deciding/CHAPTER-SUMMARIES.md#chapter-10>); DQ [6–8](<Decision Quality/CHAPTER-SUMMARIES.md#chapter-06>) |
| How do multiple parties, future decisions, and implementation matter? | All three contribute different pieces | DQ [9](<Decision Quality/CHAPTER-SUMMARIES.md#chapter-09>), [12–15](<Decision Quality/CHAPTER-SUMMARIES.md#chapter-12>); Baron [16–19](<Thinking and Deciding/CHAPTER-SUMMARIES.md#chapter-16>); RWC [8](<Reasoning with Concepts/CHAPTER-SUMMARIES.md#chapter-08>) for relational representation, not an organizational process |

## What each book contributes

**Decision Quality supplies a practical standard for completeness and quality.** Its six requirements keep the project from reducing a decision to an option identifier and a score. It also distinguishes analysis from commitment and decisions from outcomes. A record can express all six requirements while still having poor alternatives or unreliable evidence; representational coverage is not the same as good decision making. [Chapter guide](<Decision Quality/CHAPTER-SUMMARIES.md>).

**Thinking and Deciding supplies distinctions needed to model deliberation and evaluate it.** A system can predict a person's choice, help the person think, or recommend an action under a stated standard. Those are different tasks. The verified chapter structure also prevents the project from treating probability, utility, moral allocation, social interaction, and intertemporal choice as interchangeable scoring problems. The supplied fourth edition now grounds these distinctions in chapter text, with especially concrete constraints on information value (pp. 177–180) and multiattribute aggregation (pp. 349–351). [Chapter guide](<Thinking and Deciding/CHAPTER-SUMMARIES.md>).

**Reasoning with Concepts supplies a theory of semantic representation and content-sensitive inference.** Dimensions, domains, regions, prototypes, and dependencies support operations such as comparison, expectation revision, induction, and analogy. Their structure determines what can be computed meaningfully. Some proposed mathematical measures have unresolved issues in the existing project review, so the representational framework and each particular formula should be evaluated separately. [Chapter guide](<Reasoning with Concepts/CHAPTER-SUMMARIES.md>), [critical review](<Reasoning with Concepts/REVIEW.md>).

## Representation and operations belong together

The user's concern that a dimension or domain must carry operations has a clear engineering consequence: storing a value should identify the structure that gives that value meaning. The table illustrates this consequence; it is our proposed design interpretation, not a list of requirements quoted from the books.

| Represented quantity | Structure needed | Meaningful operation | Operation that needs more justification |
|---|---|---|---|
| A nominal category | Identity and membership rules | Equality or category membership | Averaging its numeric identifier |
| An ordered rating | Ordering and interpretation of levels | Rank comparison | Treating adjacent levels as equal numerical intervals |
| Hue | A cyclic coordinate system and suitable distance | Circular comparison | Ordinary subtraction across the wraparound boundary |
| A probability judgment | Event, conditioning information, and a probability model | Coherent updating or expected-value calculation | Treating typicality as a probability without a model |
| A utility value | Perspective, scale, and preference assumptions | A justified comparison of consequences | Assuming utility equals cash, or averaging arbitrary ranks |
| A part-whole relation | A structural relation between entities | Traversal or role-preserving correspondence | Substituting a generic vector-distance comparison |

The representation must distinguish **having a coordinate** from **having a valid interpretation of an operation on that coordinate**. Likewise, a reusable domain definition and a particular observation in that domain are different objects. The [operation requirements](FRAMEWORK-OPERATIONS.md) now record source-grounded inputs, results, and applicability for decision and reasoning operations. Which belong in the core language or domain libraries remains a separate design decision.

DQ's Michael example makes this distinction concrete across operations. Working hours and salary become a preference-equivalent income through an even swap; dated equivalent income becomes a present equivalent through time discounting; a distribution of those consequences becomes an expected value or, under a stated risk preference, a certain equivalent. These transformations answer different questions even when every result is denominated in dollars. Their assumptions and result meanings must remain visible. [DQ chapters 7–8](<Decision Quality/CHAPTER-SUMMARIES.md#chapter-07>).

## Distinctions the combined design should preserve

| Distinction | Why it matters |
|---|---|
| Conceptual domain vs. decision scope | A color domain specifies a structure for qualities; a decision frame specifies which problem and choices are being considered. |
| Typicality vs. probability | Resemblance to a prototype and likelihood of an event answer different questions. Neither can replace the other without an explicit model. |
| Description vs. value | Predicting an outcome does not determine how desirable it is or to whom. |
| Lexical entailment vs. expectation | A necessary consequence of meaning and a revisable default have different commitments. |
| Descriptive generic vs. normative claim | What a kind is characteristically like does not establish what its members ought to do. |
| Statistical dependence vs. causation | A correlation can support prediction without justifying intervention. |
| Observed choice vs. recommended choice | A good model of human behavior can reproduce a poor decision. |
| Selection vs. commitment | A preferred alternative may lack authorization, resources, or implementation ownership. |
| Decision quality vs. outcome | Good reasoning can have an unlucky result; success alone does not establish good reasoning. |

Each distinction is explained in the corresponding chapter guide. The table is a synthesis for design review, not evidence that all authors use identical definitions.

## One example through the three perspectives

Consider selecting a sensor for a field study. This is an original illustration, not a case from any of the books.

The **decision-quality perspective** asks what the study needs, which options are feasible, what is known about their consequences, how accuracy, cost, and maintenance are valued, how the comparison is justified, and who will procure and operate the sensor. A recommendation without implementation responsibility is incomplete.

The **thinking-process perspective** asks how candidates and evidence were found. Did the team compare alternatives to its familiar supplier? Did it look for failures as well as successes? Would another test change the choice? A correct ranking of a selectively chosen candidate set can still reflect an inadequate search process.

The **conceptual-representation perspective** asks what “accuracy,” “rugged,” and “compatible” mean and what evidence licenses operations on them. Accuracy may require an error measure under specified conditions. Ruggedness may involve several linked properties and a context-dependent expectation. Compatibility may be an exact relation between an interface and a device. One generic similarity score cannot automatically answer all three questions.

Together, the perspectives call for a connected account: meaningful properties support evidence and predictions; evidence and values support comparison; the comparison belongs within a frame and a process that leads to action. They do not imply that every stage can be reduced to the same data type or aggregation operation.

## Tensions to retain rather than hide

*Reasoning with Concepts* sometimes explains responses to classical reasoning tasks in terms of conceptual expectations or coherence. Baron's book organizes much of its inquiry around normative standards and systematic departures from them. These positions cannot be reconciled simply by declaring every plausible response rational: one must specify what the task asks, what the person understood, what quantity the answer represents, and which standard is being applied. The fourth-edition discussion of concept learning (pp. 169–171) also distinguishes artificial feature-defined categories from broader accounts of concepts. A detailed adjudication still requires matching the actual tasks, claims, and assumptions; chapter-level synthesis alone does not settle it.

The DQ framework emphasizes a practical endpoint where further improvement is not worth its cost. This does not demand exhaustive search or perfect information. For the DSL, a stopping decision should be distinguishable from a claim that every possible alternative or fact has been enumerated.

The covariance models in *Reasoning with Concepts* explain proposed aspects of conceptual organization. They should not be treated as proofs of causal mechanisms or as automatically reliable decision criteria. Existing mathematical criticisms remain documented in the earlier review.

## How to check understanding

Try answering these before reading the suggested answers.

1. A system perfectly predicts what users select. What has it demonstrated? **Answer:** Behavioral prediction on the tested cases. It has not thereby demonstrated normative decision quality or useful assistance.
2. A property is highly typical of a concept. Can it be asserted of every member? **Answer:** No. Typicality can support a default; universality requires a stronger claim.
3. A domain stores ordered labels as integers. Can the runtime average them? **Answer:** Only if a justified scale interpretation supports averaging. Numeric encoding alone is insufficient.
4. A recommendation follows correctly from the supplied options and scores. Is the decision complete? **Answer:** Not necessarily. The frame, option coverage, information, value model, and commitment still need examination.
5. A chosen option produced a bad outcome. Which record should be reviewed first? **Answer:** The information, alternatives, values, and rationale available at decision time, followed by execution and later developments.

These are conceptual checks, not implementation tests. A later grammar review can turn specific requirements into executable examples after the semantics and operation contracts are settled.
