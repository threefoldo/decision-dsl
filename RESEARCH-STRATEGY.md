# Review of the Grothendieck-style research strategy

**V2.0 status:** the framework-first priority below is historical. The
[new foundation](FOUNDATION-v2.0.md) makes context-and-selection reconstruction the immediate task.
The retained strategy is a design resource, not the new round contract.

**Status: historical strategy review, contextualized under [Foundation v1.0](FOUNDATION-v1.0.md).**
The retained proposal below is not the current project contract. Its references to “current”
evidence, a recommended next experiment, or a long-term architecture describe that proposal.
The LLM/Jev–DSL division of responsibilities remains undecided. No historical experiment is changed.

**Scope update — September 22, 2026.** The active first milestone is the theoretical framework
grounded in [all current local literature](learning/reference/LOCAL-LITERATURE.md): meanings,
relationships, and operation contracts. The [three-book checklist](learning/reference/DSL-COVERAGE-CHECKLIST.md)
organizes an existing subset. The source boundary is fixed now; future literature additions expand
a later version. Actual source problems evaluate coverage. The review below is retained for later empirical
abstraction discovery and survey applications; its experiment is not the current first step.
Concrete cases can refine a theory-backed framework, but population fit and program compression
do not define this project's initial boundary or establish that the framework is sufficient.

## Retained strategy proposal

The proposed change in direction is strong: the project should discover reusable decision
structures from concrete person-level programs instead of guessing a universal ontology first. It
also fits the current evidence. Factor-plus-weight models have been useful for fitting answer
distributions, but they do not preserve chronology, exceptions, search, stopping, memory, or the
difference between a person's information and the environment.

## What is sound

- Start with heterogeneous, source-grounded individual cases.
- Treat a decision as a state and information transformation that produces an action or answer.
- Separate person state, available evidence, and the decision procedure.
- Let repeated, behavior-preserving program fragments motivate abstractions.
- Validate execution, counterfactual behavior, compression, and transfer separately.
- Keep prediction secondary to faithful, inspectable representation during discovery.

## Corrections needed

### Do not let temporary syntax become unreviewable semantics

Allowing each LLM to invent arbitrary primitives is useful for discovery, but unsafe as the main
corpus format. It makes programs incomparable, hides unsupported assumptions, and can encode the
answer in a private operator. Use a two-level artifact instead:

1. a typed, source-grounded process record whose unknown or unsupported operations are explicit
   `gap` records; and
2. a candidate DSL program compiled from that record.

Temporary operators may appear only in a quarantined proposal file with a definition, source
evidence, expected semantics, and a test case. They are not accepted into the shared grammar until
they survive cross-case review.

### Survey answers do not identify the decision process by themselves

An answer and demographic profile constrain possible programs but rarely identify one. A fitted
program that reproduces the answer can still be invented. The corpus should therefore distinguish:

- **observed process evidence**: think-aloud, interview explanation, diary, behavioral sequence;
- **observed choice**: the recorded survey answer;
- **available context**: facts shown to the respondent or known at the time; and
- **hypothesized process**: LLM-generated structure consistent with those observations.

For ordinary survey rows, the valid claim is usually “behaviorally consistent hypothesis,” not
“recovered human reasoning.” Process-fidelity experiments need a smaller subset with explanations
or repeated/counterfactual behavior.

### Executability must be a first-class grammar requirement

The current r10 candidate is a descriptive choice language. It can preserve alternatives and
context, but it cannot by itself execute a general decision process. The discovery corpus may use an
intermediate process IR, but any claim about predicted answers must name the executable runtime and
show that the answer is derived from loaded person state and environment data.

### Compression is not sufficient evidence of a psychological construct

Repeated syntax may reflect prompt habits, annotation conventions, or accidental code reuse. Treat
compression as a discovery signal. Require behavioral preservation, source-fidelity review, and
held-out transfer before calling an abstraction a reusable decision pattern. Psychological naming
comes after those tests.

## Recommended next experiment

Use 30–50 cases, stratified across answer patterns and available evidence, rather than a convenience
sample. For each case:

1. freeze the question, source fields, information boundary, and held-out answer;
2. have two independent LLM passes produce a typed process record, including explicit gaps;
3. compile each record into a concrete Racket program using only the current kernel plus quarantined
   extensions;
4. run the source case, missing-information case, and at least one counterfactual;
5. obtain an independent back-translation and review invented facts, chronology, and leakage; and
6. record AST size, gap count, execution agreement, counterfactual agreement, and reviewer judgment.

Then cluster normalized program fragments. Promote a proposed abstraction only when it reduces
description length across multiple cases, preserves executions and counterfactuals, and transfers
to held-out cases without increasing unsupported assumptions. Keep the original concrete programs
so every abstraction can be expanded and audited.

## Success criteria for the discovery round

The round succeeds if it produces a reproducible corpus and a small number of justified pattern
proposals, even if answer accuracy is unchanged. A useful negative result is that survey answers do
not contain enough process evidence, or that recurring fragments are prompt artifacts. In that case,
the next action is to acquire richer decision traces rather than add more syntax.

The long-term architecture is therefore:

```text
source evidence -> typed process record -> concrete executable program
                                      \-> explicit gaps and provenance
concrete programs -> normalized fragments -> tested shared abstractions
program + person state + environment -> answer/action
```
