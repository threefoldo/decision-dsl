# Decision DSL: purpose, boundary, and evaluation

**Foundation version: 1.0 — adopted September 22, 2026.** Source scope:
`local-literature-v1`. This is the current foundation; the identical
[v1.0 snapshot](FOUNDATION-v1.0.md) is the permanent reference for this release.
Foundation versions define project commitments, literature versions fix source membership, and
DSL/library versions identify language behavior. Foundation v1.0 does not upgrade DSL v0.2.

Recorded September 22, 2026, from the project direction discussion. This document defines why the
project exists and what would count as success. [DESIGN.md](DESIGN.md) describes the design approach;
the [literature checklist](learning/reference/DSL-COVERAGE-CHECKLIST.md) organizes the supporting
requirements. Neither the current grammar nor the current examples define the project's boundary.

The [perspectives review](PERSPECTIVES-REVIEW.md) examines how these aims fit together, their tensions,
the current evidence, and the questions that remain open.

**Current stage:** develop and evaluate the DSL against all literature already stored locally for
this project. The [local literature snapshot](learning/reference/LOCAL-LITERATURE.md) fixes that
boundary now; later literature additions explicitly expand a future scope version. Research-community
adoption and external interchange are deferred while the DSL is not ready.

## Document authority and versioning

This foundation governs current project purpose, scope, and acceptance. Active design and reference
documents elaborate it; they cannot narrow the source boundary or substitute a different success
criterion. See the [version register](design/foundation/README.md) and
[document alignment review](design/foundation/v1.0/DOCUMENT-ALIGNMENT.md) for each document's role.

Versioned grammars remain authoritative about their own implemented semantics, not about what the
project ultimately needs. Historical design proposals, experiment plans, notebooks, results, and
imported research infrastructure retain their original scope. References in those records to
“current,” a three-book boundary, “most” requirements, survey fitting, or factory-wide authority do
not override this foundation. Existing experiments retain their original contracts and verdicts;
they are not retroactively regraded or claimed to pass v1.0 acceptance.

The v1.0 snapshot and its source-scope manifest are immutable release records. A change to the
foundation requires a new numbered snapshot with its rationale; a literature addition also requires
an explicit new source-scope version. Future evaluations must record their foundation, source-scope,
requirement-inventory, and DSL/library versions separately. Requirement inventories are not yet
complete or frozen: fixing the source set does not imply that those inventories exist.

## Source and evaluation contract

**Every decision account starts with extraction from text.** The text determines its extent:
represent the decision-relevant concepts, relations, reasoning, and conclusions it contains.
Earlier deliberation, later actions, or a hidden mechanism are not required unless the text includes
them. The account may describe part of a decision or a longer process, according to that source.

The user-defined acceptance contract has two complementary checks:

| Check | Requirement |
|---|---|
| Meaning through back-translation | An LLM translates the DSL back into text. The reconstruction must retain the source's major concepts, relations, and reasoning rules, together with any stated conclusion and essential qualifications. |
| Behavior through execution | If the source supplies reasoning and a conclusion, the decision must be represented as an executable process whose output matches the source conclusion under its stated premises. |

Back-translation should use the DSL and its declared semantic definitions without access to the
original source text. Compare that reconstruction with the source afterward, so omissions cannot
be concealed by the translator filling them from the original. This tests recoverable meaning,
not identical wording. Record missing, changed, and invented concepts, relations, and rules.

For execution, the source conclusion is comparison evidence, separate from the premises and rules
used to derive it. The trace must exercise the represented reasoning. Returning a copied answer
does not pass. Matching means the same alternative, judgment, quantity, or conditional conclusion,
with the same relevant scope and attribution; spelling and notation may differ.

When the source omits reasoning or a conclusion, preserve what it does supply. Execute supported
operations where applicable without inventing the missing process or a target answer. A conclusion
without its reasoning is an observed or reported conclusion, not a recovered executable procedure.

If reasoning and a conclusion are supplied but the program cannot reproduce them, the execution
requirement remains unmet. Diagnose whether the loss comes from extraction, DSL translation,
language capability, implementation, or a missing or conflicting premise in the source. Preserve
source inconsistencies rather than silently changing a rule or forcing the answer. Agreement with
the text tests faithful representation of its account; normative correctness is a separate question.

This clarification establishes the source boundary and concrete tests of meaning and behavior.
The first framework milestone defines the necessary semantics; completing that milestone alone
does not claim that every source account is already executable. The broader LLM/Jev–DSL architecture
remains open, with LLM back-translation specified here as an evaluation step.

## 1. Why a decision DSL is necessary

The project aims to find a unified way to represent decisions, especially vague decisions extracted
from incomplete evidence. When alternatives, weights, and formulas are already specified, ordinary
programming languages can perform the calculation. The central problem here comes earlier: what
does the available evidence mean, which decision does it describe, and what conclusions does it
actually support?

Natural language can describe these decisions, but leaves many commitments implicit. Two AI
interpretations can silently disagree about whose preference is expressed, whether a condition is
mandatory, whether an option is merely considered, or whether something has already happened.
Unrestricted prose gives us no shared, sufficiently constrained contract for comparing those
interpretations and checking downstream reasoning at scale.

Two complementary motivations are to compress decision meaning into a clear representation,
and provide a unified, executable representation of thinking for decision-making research.

The DSL should compress a decision expressed in text by removing irrelevant information and
redundancy, and expressing the remaining meaning through clear keywords, shared semantics,
composition rules, and operation contracts. These constraints make commitments explicit and limit
what an operation can conclude. Source prose remains evidence; the compressed representation makes
the decision meaning inspectable and testable.

This is an engineering hypothesis to evaluate. A DSL does not possess expressive power unavailable
to general programming languages, and syntax alone does not make AI reliable. An adequate typed
data model with the same semantics may serve the same purpose. The project must demonstrate the
benefit of its semantic constraints, rather than assume that a special notation is sufficient.

### Compression that preserves decision meaning

Compression is a core design objective. It has three parts:

1. **Select relevant information.** Retain what matters to understanding the declared decision,
   its context, and the questions and operations the representation must support. Omit unrelated
   narrative detail from the decision representation while retaining the original source separately.
2. **Remove redundancy.** Express repeated meaning once and reuse shared concepts, relations, and
   definitions. Preserve differences in speaker, time, evidence, or emphasis when they affect meaning;
   repeated wording is not always redundant information.
3. **Use clear keywords with defined semantics.** Replace recurring verbal explanations with
   reusable structures whose meanings and valid operations are specified. The same construct should
   carry the same contract across cases.

The compressed representation, interpreted with its shared definitions, must allow a reader or AI
to recover the decision-relevant meaning. Recovering the original wording is unnecessary. Recovering
the applicable distinctions, uncertainty, and reasoning dependencies is essential. Relevance is
relative to the declared scope; it cannot be judged solely by whether a detail changes one final
answer. If relevance is unresolved, do not silently discard the information as noise.

Concision must not turn ambiguity into certainty. “Might leave” cannot become “decided to leave,”
and “large pay cut” cannot acquire an invented numeric threshold merely to shorten the program.
Making implicit meaning explicit may lengthen an already concise source; compression should be
evaluated across representative cases, including reuse of shared definitions.

### A unified, executable representation for this project's research

The project needs a common representation of how decisions are made: the concepts interpreted,
information considered, alternatives generated, beliefs revised, comparisons performed, and rules
for acting or stopping. These accounts should be readable, comparable, composable, and executable
across the local literature examples. Unification means shared semantic contracts under which
competing models can be expressed; it does not require one explanation of all thinking.

The local [Psych-101 dataset](corpus/psych-101/README.md) illustrates the motivation. Its
[publisher's dataset card](corpus/psych-101/raw/train/README.md) describes natural-language transcripts
of psychological experiments, with `text`, `experiment`, and `participant` fields. These records
include task instructions and trial-by-trial behavior, so their scope is broader than surveys.
The exchangeable record captures the experimental interaction. A proposed process that generated
the responses requires a further model; the transcript alone does not specify that model.

Thinking, at the level of the represented model, should be represented and executed like a computer
program. For the project's own development and evaluation, it should be possible to:

- Inspect the initial information, conceptual interpretation, assumptions, and proposed operations.
- Step through execution and inspect intermediate states, dependencies, updates, and stopping points.
- Replay a run with its inputs, model version, and any stochastic choices recorded.
- Change an input or operation and trace how its effects reach later reasoning and the result.
- Compare competing models and locate the first meaningful divergence, including when they produce
  the same final answer.
- Diagnose whether a discrepancy comes from evidence, interpretation, a modeling assumption, a
  proposed reasoning step, or an implementation defect.

Exchange with the wider research community remains a possible later use. Community adoption,
external usability, and cross-researcher interchange do not define acceptance at the current stage.

Transparency requires exposing the relevant computation and state changes. An explanation written
after an opaque prediction does not establish this trace. Unimplemented operations and external
components must have explicit boundaries; an opaque component limits the process transparency
that can be claimed. A partial account must expose where execution lacks information or a defined
mechanism instead of filling the gap silently.

An execution trace describes the proposed model's process. Establishing that a person used that
process is a separate empirical claim: the same observed choices can be compatible with different
models. Debugging also needs a stated standard. A model may deliberately represent a human bias;
that behavior can be correct execution of a descriptive model while failing a normative standard.

These two motivations reinforce each other. Compression supplies reusable expressions for decision
meaning; executable semantics make their consequences inspectable. Both remain subject to the
literature boundary and to evidence that AI can use the representation reliably.

### Information limits

Information theory supports a qualified argument for this design. Processing observations cannot
create additional information about an underlying decision process beyond the evidence and
background knowledge supplied. Several processes may remain compatible with the same observed
choices. A DSL shares this limit: making a hypothesis executable does not establish that it is the
person's actual process.

Compression also needs an explicit account of relevance. Preserving information sufficient to
predict a final answer may omit distinctions needed to explain, compare, or debug the process.
Our literature requirements specify the meanings and questions that compression must preserve.
The [information-theory note](learning/reference/INFORMATION-THEORY.md) records the sources,
formal assumptions, and boundaries of this argument.

Information theory does not determine how responsibilities should be divided between learned
models and a DSL. It does not prove that an LLM cannot represent decisions or that this DSL is
uniquely necessary. Predictions alone do not establish the fidelity, identifiability, or process
transparency required here. Those properties need their own evidence.

### Open perspective: execution visibility and control in LLM/Jev versus DSL

The discussion raises another motivation to investigate: whether an LLM or the decision model
referred to here as Jev exposes its actual execution at the level of meaningful reasoning steps,
and whether researchers can directly manipulate those steps without training the model again.
This concern is recorded as a research question. No capability review of Jev or general proof of
these limitations has been completed here.

The desired research capabilities are to inspect the process that actually produced a result,
alter a particular assumption or operation, and trace the consequences. We still need evidence on:

- What execution each approach exposes, and how that trace relates to the result it produces.
- Which reasoning components can be changed directly, how precisely, and at what training or
  other intervention cost.
- Which roles an LLM/Jev, a DSL, or a combination should perform to meet the project requirements.

**The boundary between LLM/Jev and DSL is undecided.** An LLM authoring a DSL program is one possible
arrangement, not an adopted architecture. Compression and a unified research representation remain
project motivations; claims about the comparative limitations of these models require further
evidence. Investigation and architectural commitment are deferred to allow more time and evidence,
as requested in the discussion. This supersedes earlier wording that assigned the components
fixed roles.

## 2. What the representation must preserve

A unified language needs shared ways to express different decisions without forcing them into one
scoring formula or theory of rationality. It must preserve partial knowledge, vague concepts,
competing interpretations, and the distinction between evidence and assumptions.

Consider this authored illustration:

> I might leave my job. Growth matters, but I can't afford a large pay cut.

| Source meaning | Required representational commitment |
|---|---|
| “I might leave” | Leaving is being considered; selection, commitment, and departure have not been established. |
| “Growth matters” | The speaker values growth; its interpretation, measurement, and tradeoffs remain unspecified. |
| “Can't afford a large pay cut” | The speaker reports an affordability constraint; the meaning and threshold of “large” remain unresolved. |
| No offer, probabilities, or decision rule supplied | These remain absent. The representation must not invent an offer, a probability distribution, weights, or a policy to obtain an answer. |

The representation should support identifying these gaps and stating what additional information
or interpretation a further conclusion requires. A defensible result can remain conditional or
unresolved. Inventing a precise threshold would make this example less faithful, even if it made
execution easier.

Different kinds of incompleteness matter. An unknown value, an imprecise category boundary, two
plausible readings, disagreement between people, and contradictory evidence are different states.
The language should preserve the distinctions needed by the admitted reference problems. Where
several readings are supported, they should remain identifiable alternatives to interpretation,
rather than being silently collapsed into one account.

Concepts also determine operations. Dimensions, properties, and domains must specify which
comparisons, transformations, and inferences their meanings license, including applicability and
dependencies. A numeric encoding alone licenses nothing: ordered ratings do not automatically
support averaging, and similarity does not automatically establish preference or probability.
An operation's contract belongs to the framework even before its algorithm is implemented.

The DSL cannot prove a person's intended meaning from ambiguous text. It can expose which reading
was chosen, its supporting evidence, what remains uncertain, and which conclusions follow under
that reading. This is the form of verification the project targets.

## 3. A finite boundary from the literature

**The current boundary is all literature already stored locally for this project.** It is fixed
now and may be expanded in the future by adding literature. The
[local literature register](learning/reference/LOCAL-LITERATURE.md) and its versioned file snapshot
record the current source set. This supersedes the earlier boundary limited to three books.

The three books remain central foundations within that collection:

- *Decision Quality* — Spetzler, Winter, and Meyer, 2016.
- *Thinking and Deciding* — Jonathan Baron, fourth edition.
- *Reasoning with Concepts* — Peter Gärdenfors and Matías Osta-Vélez, 2026.

The local collection also includes papers, supplements, and saved publisher excerpts. Only the
available text of a partial source belongs to the current version; a citation alone does not add an
unavailable full text. The [reference library](learning/reference/README.md) records source identity,
access, reading scope, and chapter guides. Identical copies do not create duplicate requirements.
The existing three-book checklist and chapter notebooks cover a subset of this fixed collection.

For a fixed reference corpus, build two complete, linked inventories:

1. **Concept requirements:** meanings, distinctions, relationships, and operation contracts that
   the language must preserve, each grounded in a source passage.
2. **Problem requirements:** actual exercises, worked examples, and explanatory problems, with
   their premises, question, required concepts, and source-supported criteria for an adequate result.

Classification, inference, analogy, and judgment problems belong where they exercise the admitted
framework; the scope is broader than choosing an action. Overlapping requirements may share a
representation. Competing theories must remain distinguishable. Representing a theory or a bias
does not require endorsing it.

“Good enough” means satisfying **every in-scope concept and problem requirement** in these frozen
inventories. This replaces the earlier “most concepts and problems” target. Admission rules and
exclusions must be recorded before the acceptance evaluation, with reasons grounded in the project
boundary. A difficult requirement cannot be excluded merely because the DSL fails it. An incomplete
inventory, an unreviewed requirement, or an unresolved coverage judgment prevents a completion claim.

An unresolved decision can still be faithfully represented and satisfy its source-defined task.
An unresolved coverage judgment means the reviewer cannot establish whether the requirement is
satisfied. These are different: the first may be a correct result; the second leaves coverage open.

This bounds the project without claiming a universal theory of all decisions. New literature can
motivate a new scope version; it must not silently move the finish line of an existing evaluation.

## 4. How to evaluate the DSL

Evaluation must separate the claims below. Passing one does not establish the others.

| Claim | Evidence needed |
|---|---|
| The framework defines the required meaning | A source-grounded account of meanings, relationships, operations, applicability, and a contrasting case. |
| This DSL version can represent it faithfully | An LLM back-translation from the DSL and its declared definitions retains the source's major concepts, relations, reasoning rules, conclusion where supplied, and essential qualifications without invented facts. |
| The DSL compresses decision representation | Less irrelevant detail and duplicated meaning, with compact reusable expressions; compare representation size only alongside preserved meaning and explicit accounting for required definitions. |
| Process models can be replayed and debugged locally | Saved inputs and a versioned model reproduce the claimed execution; actual state changes can be inspected and the effects of changed inputs or operations traced. |
| The representation supports the required reasoning | Questions and changed-input examples that exercise those distinctions, with justified conclusions, conditional results, or justified limits. |
| A claimed computation works | Executions checked against the declared operation contract and an independently justified expected result. |
| Supplied reasoning and conclusion are reproduced | Execution follows the represented source reasoning and produces an output matching the source conclusion under its premises; the answer is not copied into the resolving logic. |
| AI processing becomes more reliable | Controlled comparisons with prose and simpler structured baselines, measuring semantic errors, unsupported commitments, unresolved ambiguity, and downstream task results. |

The evaluation procedure for each concept or problem is:

1. **State the requirement before writing the program.** Record its source, essential distinctions,
   admissible interpretations, and expected behavior. Keep source solutions separate from premises.
2. **Freeze the language and libraries.** Translate using that version. Record unsupported meanings
   instead of adding private syntax or hiding the solution in a label or callback.
3. **Review an LLM back-translation.** Translate the DSL and its declared definitions back into text
   without giving the translator the source, then compare the two. Check the major concepts,
   relations, and reasoning rules, together with the conclusion where supplied. Preserve
   who believes or values what, scope and time, unknowns, alternatives, and the difference between
   consideration, choice, commitment, and occurrence. Independent review strengthens this evidence;
   same-author review must remain labeled.
4. **Probe the important distinctions.** Change a relevant fact or interpretation and check what
   should change and what should remain unchanged. Remove necessary evidence and check that the
   result loses the corresponding support. Do not require invariance where a change is meaningful.
5. **Check reasoning at the level claimed.** Where the text supplies reasoning and a conclusion,
   require executable reasoning with an output matching that conclusion under the source premises.
   A numerical problem needs the warranted calculation;
   a qualitative problem may need a relation, a conditional conclusion, or a set of admissible
   answers. An underdetermined source may warrant an explicit unresolved result with the missing
   dependencies identified. Merely returning “unknown” for every difficult problem does not pass.
6. **Record the verdict and cause.** Separate full, partial, missing, and source-unresolved coverage,
   with unreviewed entries marked separately. Diagnose translation errors, language gaps, unavailable
   evidence, source ambiguity or dispute, and implementation failures independently.
7. **Report against the complete inventory.** Show results per literature source and concept family, with links
   to programs and remaining gaps. A large count of easy examples cannot offset an omitted central
   distinction. Counts describe progress; all required entries must pass for bounded completion.

A chapter notebook is a useful explanation and probe, but one program per chapter cannot establish
complete chapter coverage. A parser accepting a program, a matching final answer, a keyword named
after a book concept, or source text stored in a field is insufficient evidence on its own.

For compression, compare the source text, a faithful concise prose account, and the DSL under the
same required questions and distinctions. Report size using a declared measure, such as tokens under
a fixed tokenizer, and report semantic losses and unsupported additions separately. Account for
case-specific definitions and referenced content needed to interpret the program; report shared
library cost and its reuse across the corpus. Moving prose behind an opaque identifier does not
demonstrate compression. Adding irrelevant narrative or redundant paraphrases should preserve the
same decision meaning, while changing a relevant condition must remain detectable. Matching one
answer is insufficient: the compressed account must support the required reasoning and contrasts.

For local replay and debugging, retain the model's semantic dependencies, input evidence,
assumptions, execution conditions, and reference traces. Use competing processes that agree on an
observed answer, then inspect their distinct steps and changed-input predictions. Introduce a known
discrepancy and test whether the trace reveals its origin and the effect of a correction. These
checks assess execution transparency within the project. Research-community interchange is deferred;
whether a process explains human behavior remains a separate empirical question.

“Solve the problems” means meet each problem's stated task under its assumptions. Reproducing a
documented human error, explaining a normative comparison, and recommending an action are different
tasks. Where the source leaves a question open or a formula disputed, preserve that status and
bound the claim; do not fabricate a definitive answer.

Numerical execution can use an ordinary programming library if the DSL makes the operands,
assumptions, operation contract, and result meaning inspectable. A missing local arithmetic
implementation differs from being unable to represent whose values are being compared. External
execution must be identified and checked; it cannot hide the semantic work.

## 5. Stages and success conditions

**First establish the theoretical framework.** Define and review the admitted meanings,
relationships, and operation contracts, including incomplete and vague information. Trace them to
existing DSL structures or explicit gaps. This milestone does not require implementing every
algorithm, but an undefined language meaning is a framework gap, not merely missing code.

**Then establish bounded DSL coverage.** Complete and freeze the inventories, represent all admitted
concepts and problems, and demonstrate the required reasoning and computations at the level claimed.
A specified framework alone is not a completed language or a solved problem set.

**Demonstrate local execution and debugging.** Make represented processes replayable and inspectable
through their actual states and operations. The first framework milestone must define the required
meanings, even where execution is still unimplemented. A few executable queries do not establish
all of these capabilities. Research-community adoption and external interchange are later concerns,
not completion conditions for the current DSL.

**Also test the reason for using a DSL.** On reviewed cases, compare AI interpretation and downstream
reasoning using the DSL, natural language, and suitable simpler structured representations. Use
comparable evidence and tasks; record models, prompts, resource budgets, and versions. Include
repeated runs, meaning-preserving paraphrases, changed meanings, and missing evidence. Measure
agreement with reviewed admissible meanings and detection of unresolved information, alongside task
results and cost. Consistent repetition of the same error is not reliability. Numerical performance
thresholds must be specified for the experiment before judging its results; none is established here.

Literature coverage bounds what the DSL must express. Comparative experiments establish whether
its constraints actually improve AI processing. These are related but separate success claims.
Human choice prediction, population fitting, and universal optimization remain separately evaluated
applications; they do not replace the representational objective.

## 6. Current evidence and how this foundation guides work

The existing [47 chapter notebooks](learning/notebooks/decision-dsl/theory-coverage/README.md) test
104 selected requirements against frozen v0.2. They are diagnostic evidence with recorded gaps and
same-author reviews. They are not complete concept/problem inventories or proof of improved AI
reliability. Their [coverage report](learning/reference/CHAPTER-COVERAGE-REPORT.md) remains a record
of that bounded review; this foundation does not change those programs or results.

Future proposals should identify the admitted meaning or problem they serve, the distinction lost
without the change, and the evidence that would demonstrate improvement. Prioritize failures that
erase or invent decision meaning, especially under incomplete evidence. Report computational
limitations separately and address them when a required problem or claimed operation needs them.

The project's objective is a unified language that compresses decision meaning through clear
keywords and semantics, and makes represented thinking processes executable, transparent, replayable,
and debuggable. It must preserve incomplete and vague meaning, enable reliable AI
interpretation and reasoning, and satisfy explicit concept and problem requirements drawn from a
fixed body of decision literature. Its compression and execution must preserve required meaning
without manufacturing certainty or claiming an unverified human mechanism.
