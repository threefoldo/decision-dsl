# Review of the perspectives on Decision DSL

**V2.0 status:** this is the retained v1.0 perspectives review. Its source-representation
priorities and deferred individual-program milestone are historical. The
[new foundation](FOUNDATION-v2.0.md) now targets a plausible executable process from context and selection.

**Foundation baseline: [v1.0](FOUNDATION-v1.0.md)**, source scope `local-literature-v1`.
This review supports that foundation; it does not add adoption criteria or settle the deferred architecture.

Reviewed September 22, 2026, against [FOUNDATION.md](FOUNDATION.md), [DESIGN.md](DESIGN.md), the
[information-theory note](learning/reference/INFORMATION-THEORY.md), and the existing
[chapter-coverage findings](learning/reference/CHAPTER-COVERAGE-REPORT.md).
This is a synthesis and critical review of the project direction. It adds no experimental results,
grammar changes, or conclusions about Jev's capabilities. The deferred LLM/Jev–DSL boundary remains
open.

**Subsequent clarification:** every decision account starts from text; its extent follows what the
text contains. Sources with reasoning and a conclusion require executable representations whose
outputs match those conclusions. LLM back-translation must preserve the major concepts, relations,
and reasoning rules. The [source and evaluation contract](FOUNDATION-v1.0.md#source-and-evaluation-contract)
makes these criteria explicit; source scope is no longer an unconstrained design choice.

**Current-stage clarification:** all literature currently stored locally for this project fixes
the boundary, recorded in the [local snapshot](learning/reference/LOCAL-LITERATURE.md). Future
additions expand later scope versions. Research-community adoption and external interchange are
deferred; internal consistency, execution, and debugging remain current concerns.

## Overall assessment

The perspectives form a coherent research direction: preserve the meaning of incomplete decisions
in a compact, shared representation whose specified processes can be executed and investigated.
They impose different obligations, however. Compression, semantic fidelity, internal semantic reuse,
execution transparency, and improved AI reliability each need their own evidence. Success on one
does not imply success on the others.

The project can pursue these goals without first establishing that learned models are inherently
incapable of meeting them. Its justification should come from demonstrated representational and
research value. The exact role of LLM/Jev remains a separate question.

## 1. How the perspectives fit together

The following rows organize ideas already raised in the discussion. They are not eight independent
projects or eight proposed language primitives.

| Perspective | Role in the project | Requirement or implication | Assessment |
|---|---|---|---|
| Vague decisions and incomplete evidence | Central problem | Preserve what is known, uncertain, disputed, or absent, with attribution and scope; support useful reasoning at that level. | Essential. A representation must be allowed to remain partial without fabricating a policy or threshold. |
| Compression | Representational objective | Remove irrelevant detail and repeated meaning; reuse clear keywords and definitions while retaining required distinctions. | Essential objective. Compactness must be evaluated together with fidelity and the cost of shared definitions. |
| Unified decision-research representation | Project research objective | Represent concepts, decision accounts, and reasoning under common meanings; compare and reuse them across the local examples. | Central motivation. Wider community interchange is deferred. |
| Dimensions, domains, and operations | Design principle | Give values and concepts explicit meanings, dependencies, applicable operations, and result interpretations. | The connection between representation and execution. Numeric storage or a property name is insufficient. |
| Reliable AI interpretation | Expected practical benefit | Make assumptions and interpretation differences inspectable; reduce semantic errors and unsupported commitments. | A hypothesis requiring comparison with prose and simpler structured representations. No reliability improvement has been measured here. |
| Execution visibility and control | Research capability | Inspect actual modeled steps, alter specified assumptions or operations, replay, and debug their effects. | A desired capability. Comparative claims about LLM/Jev and training requirements remain deferred. |
| Information theory | Constraint on claims | State what compression preserves and what evidence can identify; avoid treating fluent prediction as proof of a recovered process. | Useful supporting rationale under explicit assumptions. It does not choose an architecture or prove DSL superiority. |
| All current local literature | Fixed scope and acceptance boundary | Use the current source snapshot, complete its concept/problem inventories, and evaluate every admitted requirement. | Later additions expand a new version. Coverage does not by itself establish compression or AI reliability. |

The three books contribute complementary requirements within this boundary. *Decision Quality*
organizes the decision and its quality conditions. *Thinking and Deciding* supplies accounts of
search, judgment, choice, and their evaluation. *Reasoning with Concepts* connects conceptual
structure to inference. The [existing synthesis](learning/reference/THEORETICAL-FOUNDATIONS.md)
records this project interpretation; the books need not agree on one theory of thinking.

## 2. The central tensions and how to evaluate them

### Compression and transparency

A concise program can invoke a well-defined reusable operation while its execution produces a
long trace. These are compatible: source evidence, program text, shared definitions, and execution
trace serve different purposes. Their links must remain inspectable. Report their sizes and costs
explicitly; hiding prose or an unexplained procedure behind a short name fails the objective.

The hardest compression choice is relevance. A detail irrelevant to one observed answer may be
essential to another question or a changed circumstance. Define the required questions and contrasts
before evaluating compression. Preserve the original evidence so a changed research question can
prompt a new extraction rather than relying on an irreversible summary.

### Precise semantics and vague source meaning

A precise language can express an imprecise claim. For example, it can identify who reports a
constraint while leaving its boundary unspecified. Precision should govern the representation's
commitments; it should not manufacture precision in the source.

Unknown values, vague category boundaries, conflicting testimony, alternative readings, and
unsupported operations need distinguishable treatment where the admitted problems require it.
Writing `unknown` everywhere would erase useful differences and prevent useful partial reasoning.

### Shared representation and competing theories

Unification requires agreement on how meanings and differences are expressed. It need not require
that everyone use one utility function, category definition, or reasoning theory. The representation
must identify the account, perspective, and assumptions under which an operation is meaningful.

[Psych-101](corpus/psych-101/README.md) supplies an example of experimental transcripts. An explicit
process account tied to observations remains a project motivation. Wider exchange of such accounts
may be studied later, after the DSL is ready; it is not a current acceptance requirement.

### Partial representation and executable thinking

The source text determines the obligation. When it supplies reasoning and a conclusion, execution
must reproduce that conclusion through the represented reasoning. When it supplies only part of
the account, preserve that part and execute supported operations without inventing missing steps.
A separately labeled hypothesis may supply a candidate mechanism for study, but it does not count
as extracted source reasoning. A failure to execute a supplied process remains a gap to diagnose.

The first framework milestone must define the meanings needed for execution. Its completion alone
cannot establish full process execution, debugging, or literature problem coverage. Conversely,
an absent arithmetic implementation need not indicate an absent decision meaning.

### Program execution and human thinking

Three different objects must remain identifiable: observed human behavior, a proposed decision
program, and the trace of that program's execution. A program trace can be exact about its own
execution while the model remains a poor explanation of the person.

Debugging needs a declared standard. A descriptive model can intentionally reproduce a bias. Changing
it to satisfy a normative rule may alter the model's purpose rather than repair an implementation.
Comparing hypotheses that produce the same answer but take different steps is particularly useful
for testing whether the representation captures processes as well as outputs.

### A finite literature boundary and empirical usefulness

The current local source snapshot fixes the boundary; complete requirement inventories within it
provide the stopping rule for bounded semantic coverage. Each problem
must be assessed according to its task and assumptions, including qualitative and underdetermined
problems. Representing a disputed theory does not require declaring it correct.

An unresolved represented decision can pass a fidelity requirement when that is what the source
supports. An unresolved *coverage judgment* means the reviewer cannot yet establish whether the
requirement is satisfied. The latter prevents a completion claim; the former may be the correct
result. This distinction is especially important for the project's central use case.

## 3. What current evidence supports

The [47 chapter notebooks](learning/notebooks/decision-dsl/theory-coverage/README.md) exercise 104
selected requirements with saved executions and same-author reviews. They establish useful local
evidence and expose gaps. They do not form complete acceptance inventories.

| Claim | Existing evidence | What remains to establish |
|---|---|---|
| Useful semantic building blocks | Probes exercise attributed beliefs, interpreted quantities, licensed operations, defaults, and unknown-stops behavior. | Complete representations, broader distinctions, and review against all admitted requirements. |
| Meaningfully connected processes | Some explicit rules and operations run with recorded results. A probe changing raw price leaves separately stored utility unchanged because its transformation is absent. | Required process relationships, intermediate states, and propagation through the whole represented account. |
| Compression | Shared vocabulary and reusable operation accounts exist. | Measured reduction against faithful prose and structured baselines, with semantic losses and definition costs reported. |
| Local replay and debugging | Artifacts and fixed runtime dependencies support local replay. | Required process states, controlled edits, and diagnosis within the project; community interchange is deferred. |
| AI reliability | The project has a proposed evaluation approach. | Controlled comparative evidence; parsing and final-answer agreement do not establish it. |
| LLM/Jev comparison | A concern and deferred research question are recorded. | A separate capability investigation when the user is ready. No architectural conclusion follows now. |

The implementation findings in this table come from the recorded chapter review, not a new runtime
audit. Its numerical and semantic findings retain their original scope.

## 4. What should count as success

Use separate acceptance questions rather than one aggregate quality score:

1. **Meaning:** does an LLM back-translation from the DSL and its declared definitions retain the
   source's major concepts, relations, and reasoning rules, including essential uncertainty and
   missing information, without unsupported additions?
2. **Compression:** does the representation remove irrelevant and repeated content while preserving
   that meaning, accounting for the definitions required to interpret it?
3. **Operations:** do questions and transformations respect their conceptual contracts, dependencies,
   and conditions of use?
4. **Consistent reuse:** do shared concepts and operations retain their declared meanings across
   the project's source accounts? Community interchange is outside current acceptance.
5. **Execution and control:** when reasoning and a conclusion are supplied in the text, does running
   the represented reasoning reproduce that conclusion? Does execution expose relevant states and
   support deliberate changes whose effects can be traced?
6. **AI reliability:** do comparable trials show fewer semantic errors and unsupported commitments
   than suitable alternatives, at documented cost?
7. **Bounded coverage:** does every admitted literature requirement meet its declared acceptance
   criteria, with complete inventories and no hidden exclusions?

These questions support different claims. A compressed but ambiguous program fails fidelity. A
faithful partial account may pass representation while leaving process execution incomplete. A
runnable program with inconsistent semantics may fail reuse across local cases. Literature coverage
cannot compensate for missing evidence of an empirical benefit.

The alternatives to compare remain credible: concise prose, a typed data representation with
operation libraries, and the proposed DSL may satisfy different portions of these requirements.
Special syntax alone does not settle that comparison. The learned-model boundary remains deferred.

## 5. Direction after this review

Retain compression and unified research representation as complementary motivations. Use the
fixed local literature boundary to define the meanings and operations that must survive. Treat AI
reliability and process control as capabilities to demonstrate, with claimed comparative advantages
evaluated separately. Defer community adoption and external interchange.

The immediate emphasis remains the first framework milestone: meaningful structures for incomplete
decisions and explicit operation contracts. Existing chapter probes can reveal where meanings and
process relationships are lost. Their gaps can guide further work without settling the LLM/Jev
architecture, adding syntax in this review, or treating numerical solver breadth as the primary aim.

The project statement remains: **develop a compact, shared representation of decision meaning that
preserves incompleteness and supports explicit, executable, inspectable process models, with its
scope grounded in a fixed body of decision literature.** Compression, faithful representation,
execution, and empirical usefulness must each earn their corresponding claims.
