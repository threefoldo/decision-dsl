# Literature inventory v0.3 — chapter 2 of DQ and Baron

This working draft adds a full reading and candidate-discovery pass for **chapter 2 of
Decision Quality and Thinking and Deciding, fourth edition**. It adds **35 concept candidates
and 49 problem records**, and expands the existing birth-sequence seed into a source-checked account.
The cumulative inventory now contains **88 concept candidates and 117 problem records**.

The scope remains [Foundation v1.0](../../../../FOUNDATION-v1.0.md) and
[local-literature-v1](../../LOCAL-LITERATURE-v1.json). This is an evidence inventory, not a grammar
change, completed acceptance inventory, or DSL coverage result. All representation, back-translation
and execution verdicts remain unset. Earlier [v0.1](../v0.1/INVENTORY.md) and
[v0.2](../v0.2/INVENTORY.md) drafts remain unchanged.

## What these chapters add

DQ chapter 2 explains the six requirements and what their operations mean. Alternatives,
information and values have distinct roles in a decision basis. A frame sets the question and
its scope. Some alternatives contain several connected decisions. Ethical exclusions, in this
book’s account, constrain the frame rather than functioning as ordinary compensable preferences.
Commitment connects authority, resources and implementers, while remaining distinct from actual
implementation and realized value. These are source-attributed requirements of the DQ framework;
they do not prohibit representing an incomplete, mistaken or unethical decision account.

The quality scale is particularly easy to misread. **100% means further improvement is not
worth its effort or delay**, with a threshold appropriate to the decision. It is neither a
success probability nor perfect knowledge. The six links are necessary: strong scores elsewhere
do not compensate for a wrong frame. Endnote 2 also qualifies the recommendation to quantify
uncertainty: elicitation may cost more than it is worth, so a qualitative uncertainty statement
can remain. See DQ-C020 and DQ-C025–027 in the [concept records](CONCEPTS.json), grounded in the
[chapter’s EPUB](<../../Decision Quality/Decision Quality (Carl Spetzler, Hannah Winter etc.).epub>)
(member `index_split_009.html`, Judging the Quality of a Decision and endnote 2).

Baron chapter 2 distinguishes describing thinking, evaluating it under a standard, and designing
a way to improve it. It then examines what observations, verbal protocols, hypothetical answers,
training studies, and computational models can establish. A statement such as “this television
is too expensive” supports a local rejection while leaving a fixed price ceiling versus a
quality–price tradeoff unresolved. A program can reproduce reported reasoning without establishing
that this was the person’s actual causal process. These distinctions directly constrain the
meaning of future DSL replay results. See TD4-C031–045 in the [concept records](CONCEPTS.json),
grounded in the [Baron PDF](../../Thinking%20and%20Deciding/thinking-and-deciding-fourth-edition.pdf),
printed pp. 31–53 (PDF pp. 47–69).

## Reading and inventory state

The same 42 source paths, representing 40 distinct byte contents, map to 76 reading units.
A full reading records discovery work; it does not certify that every requirement has been
identified, made atomic, and independently checked.

| Reading state | Units | Meaning |
|---|---:|---|
| Full unit read; draft pending review | 4 | Chapters 1 and 2 of DQ and Baron 4e |
| Selected passages checked | 2 | RWC chapter 3 and the concept-operations paper |
| Existing seeds only | 23 | Located examples awaiting full extraction |
| Not started | 47 | No inventory reading pass yet |

Of the 117 problem records, **92 are source-checked partial accounts and 25 remain located seeds**.
Examples, methodology illustrations, worked problems and unanswered exercises are different forms
of evidence; these counts are not a measure of generality or a DSL success rate. No reading unit
has a final completeness claim.

This pass read the entire DQ chapter, both endnotes, and both figures. For Baron it read printed
pp. 31–60, including footnotes, Table 2.1, the four final exercises and the blank final page;
the matrix and both table pages were inspected as images. The [reading review](READING-REVIEW.json)
records passage dispositions and carries forward the previous chapter reviews.

## New candidate requirements

These candidates specify meanings, inputs, results and applicability. Their operation contracts
are requirements for a later representation review, not claims that the DSL implements them.
The [concept records](CONCEPTS.json) preserve source claims separately from proposed project meanings.

| ID | Candidate meaning |
|---|---|
| DQ-C015 | The decision basis gives alternatives, information, and values different roles |
| DQ-C016 | A frame specifies purpose, scope, and perspective at an appropriate scale |
| DQ-C017 | An alternative can be a coordinated collection of decisions |
| DQ-C018 | Information relevance and reliability are separate assessments |
| DQ-C019 | An elicited probability belongs to a specified event and time |
| DQ-C020 | Quantifying uncertainty is a qualified recommendation with an effort tradeoff |
| DQ-C021 | Values can be nonmonetary and conflict through tradeoffs |
| DQ-C022 | Ethical limits act as frame exclusions in the DQ account |
| DQ-C023 | Sound reasoning connects the basis to a defensible recommendation |
| DQ-C024 | Commitment links authority, implementation roles, and resources |
| DQ-C025 | Six necessary requirements form a weakest-link quality appraisal |
| DQ-C026 | A 100% quality rating is a marginal-improvement stopping judgment |
| DQ-C027 | Quality ratings can disagree across participants |
| DQ-C028 | Risk and uncertainty terminology is scoped to the source |
| TD4-C031 | Description, normative appraisal, and prescription are different model roles |
| TD4-C032 | A costly normative calculation can be a poor practical prescription |
| TD4-C033 | Exact sequence probability requires event identity and independence |
| TD4-C034 | A trace move can have several functions at nested levels |
| TD4-C035 | Observed traces, verbal experiences, and inferred causes need separate provenance |
| TD4-C036 | Elicitation conditions affect what an answer is evidence about |
| TD4-C037 | An assessment rubric can distinguish differentiation and integration |
| TD4-C038 | Average bias and measured traits do not identify every individual |
| TD4-C039 | Association needs competing causal explanations and comparisons |
| TD4-C040 | Training success requires transfer beyond the practiced task |
| TD4-C041 | Measurement level and psychological explanation are distinct |
| TD4-C042 | Task performance and simulation of human reasoning are different program goals |
| TD4-C043 | Experimental comparison structure can change both judgments and inference |
| TD4-C044 | Demonstrating an effect differs from estimating its prevalence or reach |
| TD4-C045 | Normative standards need justification and applicability beyond observed agreement |
| TD4-C046 | A heuristic proposes a promising transformation without guaranteeing discovery |
| TD4-C047 | A prescription may target reasoning, computers, or institutional procedures |
| TD4-C048 | Bias, violated standard, and proposed explanation form provisional relations |
| TD4-C049 | Equal physical differences can have unequal subjective effects |
| TD4-C050 | Desires influencing beliefs differs from beliefs reshaping desires |
| TD4-C051 | Other-regarding preferences need not be a failure of rationality |

## Problems and their different obligations

The [problem records](PROBLEMS.json) keep premises, supplied reasoning, conclusions, unknowns,
and meaning checks separate. An incomplete account can still contain an intermediate conclusion
that later needs executable replay. Unknown parts cannot be filled in merely to make the case run.

| Source examples | IDs | What a later evaluation must preserve |
|---|---|---|
| Framing, Quebec expansion, compound alternatives | DQ-P14–15, DQ-P24 | Scope and connected choices; the three comparison alternatives are unnamed, and no final expansion choice is supplied |
| Technology forecast, values, ethical limits | DQ-P16–18 | Event and deadline, nonfinancial meanings, and DQ-specific exclusions |
| Qualitative recommendation and implementation handoff | DQ-P19–20 | Supplied reasons, responsibility and commitment; no invented scoring model or observed outcome |
| Weakest link, 100% threshold and disagreements | DQ-P21–23 | Noncompensatory sufficiency, improvement costs, and separate participant judgments |
| Birth-order sequences | TD-P01, enriched existing ID | Independence, exact order, equal probabilities, the 1/64 calculation, and estimated 72 versus observed counts |
| Umbrella method, casino goals and apartment trace | TD-P46–48 | Method cost and the difference between observed behavior and inferred goals/rules |
| Ten-move matrix protocol | TD-P49 | Ordered candidate revisions, subgoals, multi-role annotations and the final composite symbol |
| Television and nightgown explanations | TD-P50–51 | Local conclusions with competing explanations left unresolved |
| Integrative-complexity rubric | TD-P52 | Source-specific levels 1, 3 and at least 5, not a fully specified cardinal scale |
| Bat/ball and infection prompts; jelly-bean choice | TD-P53–55 | Two requested solutions without supplied proofs; a source-provided bowl comparison |
| Heterogeneous bias and training examples | TD-P56–61 | Individual versus aggregate results, transfer, study design and causal alternatives |
| Fairness gift, trolley measurements, baseball and chess | TD-P62–65 | Other-regarding goals, measurement/explanation levels, and task success versus human-process simulation |
| Surgeon outcome ratings, sign probability and counterbalanced cases | TD-P66–68 | Presentation design, attribution of standards, statistical assumptions, order and carryover |
| Reflective equilibrium, raindrops and quartic substitution | TD-P69–71 | Framework applicability and supplied transformations without inventing a completed proof |
| University, plane crash and button-control examples | TD-P72–74 | Ignored goals, tentative availability explanation and missing comparison conditions |
| Motivated beliefs, adaptive preferences and subjective differences | TD-P75–79 | Direction of influence, unresolved standards, physical units and baseline-dependent judgments |
| Seasons, orientation reading, poem and square-number generalization | TD-P80–83 | Four distinct unanswered tasks and the source’s protocol-annotation instructions |

Baron’s Table 2.1 contains **53 rows with 52 distinct bias labels**. The
[bias index](BIAS-INDEX.json) records every row’s named bias, normative standard and proposed
explanation. These are mentions awaiting detailed definitions in later passages; they are not
counted as 53 completed requirements. Dynamic inconsistency occurs in two categories. The source
explicitly treats its classification as provisional, with potentially multiple standards and
explanations per bias (printed pp. 54–58).

## Review of the earlier inventory

The bounded same-author review produced two clarifications in this draft: DQ-C005 now distinguishes
accepting an adequate option from stopping when further decision work is not worthwhile;
TD4-C003 explicitly limits a qualitative rejection to its source context. Earlier versions retain
their original wording. Existing candidate IDs are reused where the new passages supply further
evidence, including DQ-C001 for the surgeon outcome example and DQ-C011 for training claims.

Other apparent overlaps remain separate for a reason:

- Decision-time quality, implementation contributions, and correctness of an underlying theory
  are different appraisal targets (DQ-C001, DQ-C012, TD4-C020).
- Taxonomy correction and wider conceptual restructuring share a change relation but preserve
  different source meanings (RWC-C003, TD4-C018). This was a comparison of existing records,
  not a fresh full RWC reading.
- The three area cases test transfer, discrimination between rules, and expression-domain
  equivalence respectively (TD-P30, TD-P39, TD-P40).
- A goal-based appraisal, a model’s descriptive/normative/prescriptive role, and justification of
  a standard are related but distinct (TD4-C029, TD4-C031, TD4-C045).

These dispositions are recorded in [READING-REVIEW.json](READING-REVIEW.json). They do not settle
semantic-object identity or complete the independent review.

## Source questions retained

The two earlier issues remain: the area quotient’s undefined cases and ambiguous matchstick-solution
placement. A third concerns Baron’s five-sign calculation on printed p. 48. The displayed
`2^-5 ≈ .031` is correct for independent fair signs all in a **specified** direction; either
unanimous direction would have probability `.0625`. The passage leaves the directional interpretation
implicit. This is a reviewer qualification of assumptions, not a replacement of the source’s
arithmetic or a demonstrated DSL defect. See TD-P67 and `SRC-TD4-CH02-01` in the reading review.

## What remains

The four fully read units still require completeness, atomicity, fidelity and case-identity review.
The remaining reading units and detailed bias definitions still need inventory work. A subsequent
DSL evaluation will need to preserve the recorded meanings, perform source-blind back-translation,
and execute the portions for which the source provides applicable reasoning and conclusions.
No such representation or execution evaluation was performed in this draft.

The [manifest](MANIFEST.json) pins inputs and version-local artifacts. The [checks](CHECKS.json)
verify source hashes, IDs, cross-references, source locations, local links, and unchanged earlier
artifacts. Foundation v1.0, v0.1/v0.2 inventories, all notebooks, experiments, data and runtime files
remain unchanged. Only the two navigation pages point to the new draft.
