# Information theory, LLMs, and Decision DSL

**V2.0 status:** this supporting note retains its original argument and references.
The [new foundation](../../FOUNDATION-v2.0.md) uses the distinction between a compatible model
and an identified process while making hypothesis construction the immediate task.

**Foundation baseline: [v1.0](../../FOUNDATION-v1.0.md)**, source scope `local-literature-v1`.
This supporting argument does not expand the local source set or establish comparative performance.
Research-community adoption and external interchange remain deferred.

Prepared September 22, 2026, to examine the claim that an LLM alone is insufficient for representing
decision-making. This is a supporting argument for the [project foundation](../../FOUNDATION.md).
The [local literature snapshot](LOCAL-LITERATURE.md) fixes the current source boundary. The external
citations below do not add unavailable full texts; later acquisitions can expand a future version.

**Conclusion:** information theory explains limits on recovering decision processes from incomplete
evidence and on compressing information without losing what matters. It does not establish a general
impossibility theorem for LLM decision representation, or prove that a DSL is the unique solution.
An explicit semantic and execution contract is a candidate engineering response. The boundary
between LLM/Jev and DSL remains undecided; the information-theoretic limits below do not settle
execution visibility, control over reasoning, or whether a particular intervention requires training.
The [open perspective in the foundation](../../FOUNDATION-v1.0.md#open-perspective-execution-visibility-and-control-in-llmjev-versus-dsl)
records the user's decision to allow more time and evidence before drawing that boundary.

## 1. Processing cannot supply missing evidence

Let `D` denote a candidate underlying decision process, `X` the available observations, `K` all
background information supplied to the system, and `R` its generated representation. Include model
weights, retrieved evidence, and supplied theory in the information boundary. If `R` depends on `D`
only through `(X, K)`, then the data-processing inequality gives:

\[
D \rightarrow (X,K) \rightarrow R,
\qquad I(D;R) \leq I(D;X,K).
\]

Here `I` denotes mutual information under a specified joint distribution. Random generation does
not evade the bound when its randomness supplies no additional information about `D`. These are
assumptions for applying the theorem, not measured properties of the current corpus.
[Mai Vu, information-theory lecture notes, §5, PDF p. 8](https://www.ece.tufts.edu/ee/194NIT/lect01.pdf).

Our application is that computation can expose implications already supported by evidence and
background knowledge, but cannot guarantee which of several indistinguishable processes actually
occurred. Relevant training knowledge can help; omitting it from the information boundary would
misstate the argument. The same limit applies to an LLM, a DSL, and a human analyst.

For an authored example, choosing the cheaper option might follow a binding budget constraint or
a preference for saving money despite being able to afford both options. The observed choice alone
does not settle which explanation applies. A changed budget or additional evidence may separate
the hypotheses. Translating either explanation into a program does not itself verify it.

Related primary evidence comes from inverse reinforcement learning. Cao, Cohen, and Szpruch show
that a known policy in a fixed environment can be consistent with multiple reward functions; their
theorem 1 characterizes this ambiguity for an entropy-regularized model. They also analyze conditions
under which additional environments or discount factors support identification. This is a specific
mathematical setting, not a theorem about every cognitive model.
[Identifiability in inverse reinforcement learning, §§3–4](https://proceedings.neurips.cc/paper/2021/file/671f0311e2754fcdd37f70a8550379bc-Paper.pdf).

## 2. Compression needs a declared target

Shannon's original communication formulation deliberately separates message transmission from
semantic interpretation. Its information measure alone does not specify which decision meanings
our representation must preserve.
[A Mathematical Theory of Communication, introduction](https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf).

Tishby, Pereira, and Bialek's information-bottleneck formulation makes relevance explicit through a
target variable `Y`: compress `X` into `Z` while retaining information about `Y`. Their objective is
`I(X;Z) - β I(Z;Y)`, under the stated encoding model. The choice of target determines what information
is relevant to that objective.
[The information bottleneck method, introduction and §3.1, equation 15](https://www.princeton.edu/~wbialek/our_papers/tishby%2Bal_99.pdf).

Our design inference is that preserving the final choice alone is too narrow for Decision DSL.
The required questions also concern constraints, attribution, uncertainty, alternative processes,
and responses to changed circumstances. A representation sufficient for one prediction may omit
distinctions needed for these other tasks. The literature inventory specifies those requirements.

This is an analogy that guides evaluation, not a claim that the DSL currently optimizes the
information-bottleneck objective. Token counts are not mutual information. No joint distribution,
semantic distortion function, or measured information bound has been established for this project.

## 3. Research requirements and an unresolved role for learned models

An LLM can propose useful concepts, infer candidate processes, write programs, and help inspect
them. Nothing in the preceding arguments prohibits it from emitting a faithful decision program.
Prediction quality alone, however, does not establish that the emitted account is source-faithful,
that its steps produced the prediction, or that it identifies the participant's process.

The project seeks the following capabilities, while leaving their allocation between components open:

- The representation identifies its concepts, operations, assumptions, evidence, and unresolved gaps.
- Defined semantics make interpretations comparable across authors and model versions.
- Execution exposes the represented program's actual state changes and dependencies.
- Validation checks both semantic commitments and operation behavior against reviewed requirements.
- Empirical tests distinguish competing process hypotheses when the available evidence permits it.

These are engineering requirements derived from the project's goals. They are not guaranteed by
information theory or by writing DSL syntax. A generated explanation is not automatically an
execution trace; a real program trace explains that program's behavior, with separate evidence
needed to connect it to human thinking. A more capable model can satisfy more of these requirements,
but those capabilities still need to be demonstrated through inspectable artifacts and tests.

## 4. Consequences for evaluation

Use cases where distinct processes agree on the observed answer. Require the representation to
preserve the alternatives or label the chosen hypothesis, rather than imply a uniquely recovered
mechanism. Add discriminating evidence and check whether the account updates appropriately.

Test compression against all admitted questions and contrasts, including uncertainty and process
structure. Evaluate what the code and its shared definitions preserve, not just whether an answer
matches. Keep semantic loss, unsupported additions, computational correctness, process
identifiability, and predictive performance as separate findings.

The bounded conclusion is: **Predictions alone do not establish a faithful, identifiable,
inspectable, and debuggable account of decision-making. An explicit contract is one candidate
approach to constructing and evaluating such accounts. How LLM/Jev and DSL should contribute remains
an open research question.**
