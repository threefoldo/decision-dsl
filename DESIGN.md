# Decision DSL: goal, principles, and approach

**Aligned with [Foundation v1.0](FOUNDATION-v1.0.md)** and source scope `local-literature-v1`.
This document describes the active design approach, not a new grammar release or experiment result.

## Goal

Build one unified, constrained DSL for representing decisions, especially vague decisions extracted
from incomplete evidence, so that AI interpretations and reasoning can be inspected and evaluated.
Compress textual decision descriptions by removing irrelevant detail and redundancy and expressing
the remaining decision meaning through clear keywords and shared semantics.
Provide a unified representation in which thinking processes from the source text can be executed,
inspected step by step, compared, and debugged within this project. Execution traces describe the model;
whether that model recovers a person's thinking requires separate empirical evidence.
[FOUNDATION.md](FOUNDATION.md) defines the purpose, scope, and evaluation standard for this design.
All literature currently stored locally for this project defines the fixed scope, recorded in the
[local literature snapshot](learning/reference/LOCAL-LITERATURE.md). New literature can expand a
future version. Every in-scope concept and problem requirement must be satisfied without losing
essential meaning or inventing precision. The
[three-book coverage checklist](learning/reference/DSL-COVERAGE-CHECKLIST.md) organizes an existing
subset. Research-community adoption and external interchange are deferred until a later stage.
Improved AI reliability requires comparative evidence beyond representational coverage.

Every decision account starts from text and extends as far as the decision content in that text.
An LLM back-translation from the DSL and its declared definitions must preserve the major concepts,
relations, reasoning rules, and any conclusion supplied. When the source includes reasoning and a
conclusion, the representation must execute that reasoning and reproduce the conclusion. Preserve
partial sources without inventing missing steps. These are the
[source and evaluation contract](FOUNDATION.md#source-and-evaluation-contract).

The boundary between LLM/Jev and DSL remains an open research question. Execution visibility and
the ability to change reasoning without retraining are concerns to investigate; a fixed division
of responsibilities has not been adopted. The foundation records this deferred question separately
from the established project motivations.

The **first milestone is the theoretical framework**: the meanings, relationships, distinctions,
and kinds of operations that the language must support. An operation's semantic contract belongs in
this framework even when its numerical algorithm or domain implementation remains unspecified.
The local literature's concrete problems test this framework as their requirement inventories are completed.
The checklist distinguishes a specified framework from demonstrated DSL coverage and implemented
computation. None is established merely by adding a keyword or storing the source as prose.

A **person-specific decision program** is a later application of that framework. It contains the
person's source-grounded background and experiences, conceptual interpretation, alternatives,
question, and supported rules or policies connecting the situation to a choice. Population simulation
and comparison with observed answer statistics remain later evaluation targets. They do not define
the first milestone or replace concept and problem coverage.

The conceptual foundation is specified provisionally in
[`CONCEPT-MODEL.md`](CONCEPT-MODEL.md): dimensions form integral domains, properties occupy regions
within domains, and object concepts organize regions and relationships across domains. An attributed
instance description locates a person, object, or bounded situation within that structure, preserving
partial information. A decision procedure uses the resulting assessments together with goals and
policy. This semantic design has worked examples and individual object reviews. A bounded subset is
implemented in the separate [concepts-v0.1 candidate](lib/representation/concepts-v0.1/GRAMMAR.md)
and its [four learning notebooks](learning/notebooks/decision-dsl/concepts-v0.1/README.md).
It has not been admitted into the frozen R01 grammar.
The [0.2 operational design](design/concepts-v0.2/PROPOSAL.md) extends this account with
associated operations, laws, applicability and preservation requirements. Its separate
[executable candidate](lib/representation/concepts-v0.2/GRAMMAR.md) and
[nine compact notebooks](learning/notebooks/decision-dsl/concepts-v0.2/README.md) established the
bounded concept implementation. The current [whole DSL v0.2](lib/representation/decision-v0.2/GRAMMAR.md)
integrates those operations with decision content, source observations and ordered resolution.
Its [13 compact notebooks](learning/notebooks/decision-dsl/decision-v0.2/README.md) and
[migrated samples](corpus/decision-v0.2/README.md) exercise the shared runtime. Source reviews are
recorded separately; independent semantic admission and human-process recovery remain open.

## Design principles

1. **Source fidelity first.** Preserve what was observed, where it came from, its time and vantage,
   uncertainty, missingness, alternatives, and unresolved ambiguity. Never turn a missing fact into
   an invented fact merely to make execution succeed.
2. **Review source accounts before aggregation.** Establish what each text supports before combining
   coverage or behavior results. Individual-person and population reconstruction are later survey
   applications; a literature account may concern a concept, inference, or collective decision.
3. **Evidence, concepts, reasoning, and comparison conclusions stay distinct.** Retain source text
   and provenance separately from its interpretation. Concept definitions state meanings; reasoning
   rules state what follows. A conclusion supplied in the text is represented as such, but cannot
   serve as a hidden resolving premise when claiming to reproduce it. JSON/CSV survey inputs are
   an application format, not a requirement that all text originate as structured person data.
4. **Freeze the grammar for each round.** R01 uses the choice-r10 candidate and native Racket for
   executable process behavior, as specified in its named plan. Improve the shared language through
   documented representational losses and versioned review; do not create per-case syntax or aliases.
   The integrated v0.2 language is a separate versioned package and sample set; it does not
   silently change the frozen r10 round or its historical outputs.
5. **Meaning first, execution where claimed.** Framework representations must preserve inspectable
   meanings and support readable reconstruction. A named operation can have a defined contract before
   an algorithm is implemented; it must not pretend to compute a result. Programs accepted as executable
   must validate and run in a controlled runtime. Passing a parser or producing the expected label is
   execution evidence, not proof of source fidelity or theoretical coverage.
6. **Keep evaluation independent of the target.** Give the back-translator only the DSL and declared
   semantic definitions, withholding the original text. Compare its reconstruction with the source
   afterward. Execution must exercise source-supported reasoning with the expected conclusion kept
   separate. A matching output alone does not establish faithful reasoning.
7. **Shared meanings, explicit variation.** Cases share semantic contracts and reusable libraries,
   while preserving their attributed context and uncertainty. A shared concept definition does not
   prove that every person or theory uses the same regions, prototype, or salience. Attribute
   supported differences; label researcher-supplied conceptualizations as hypotheses.
8. **Errors remain diagnosable.** Label losses as translation error, grammar gap, source ambiguity,
   missing evidence, runtime/tool error, or population scope error. Keep source evidence,
   programs, back-translations, evaluations, and judgments separately reviewable.
9. **Keep success claims separate.** Coverage, compression, executable source agreement, AI reliability,
   and human prediction require different evidence. Population distribution fit does not establish
   representational coverage. Parameter-fitting rules belong to the survey experiment that adopts them.
10. **Reproducibility and provenance.** Pin input hashes, grammar/library versions, model names,
    prompts, random seeds, and run artifacts. Retain rejected attempts and negative results.
11. **Conceptual structure is explicit.** Distinguish quality dimensions, integral domains, property
    regions, object concepts, and partial instance descriptions. Preserve necessary membership
    conditions separately from characteristic expectations. Covariation does not establish integrality
    or causality, and similarity does not establish preference. Missing geometry remains missing.
12. **Meaning governs operations.** Associate interpreted qualities and concepts with explicit
    operation contracts. Validate the meanings of every operand, preserve dependencies through
    composition, and distinguish representation change, knowledge refinement, model/context change,
    and predicted world processes. A method name or numeric encoding alone does not justify an operation.
13. **Compress while preserving decision meaning.** Omit detail irrelevant to the declared decision
    scope, express redundant meaning once, and reuse clear keywords with shared definitions. Preserve
    uncertainty and all distinctions needed by the required questions and operations. Retain source
    evidence separately for review. Evaluate concision alongside fidelity, including the cost of
    definitions needed to interpret the representation.
14. **Make process models replayable and debuggable.** Represent relevant information states,
    operations, dependencies, and stopping conditions under shared semantics. Expose actual
    intermediate execution states and record enough context to replay a run and trace the effects
    of changes. Keep unknown mechanisms and opaque external components explicit. Compare competing
    explanations under the same evidence, and distinguish a model's trace from observed human thought.

## Approach: framework before detailed applications

1. **Work within the fixed literature boundary.** Use all sources in the local literature snapshot
   to identify meaningful concepts, distinctions, and problem families. Complete the requirement
   inventories within that fixed source set. The three-book summaries support part of this work;
   they do not exhaust the boundary or establish acceptance. Later additions create a new scope version.
2. **Specify the framework accounts.** For each admitted family, state its meaning, required
   relationships, operation contracts, and a contrasting case. Share accounts across books where
   meanings agree, and retain conflicting theories as distinct accounts. Map each requirement to
   existing semantics or a named gap before changing grammar.
3. **Evaluate literature-based representation.** Freeze a language/library version, represent actual
   source problems, and compare LLM back-translations with their sources. Give the back-translator
   the DSL and declared definitions, withholding the original text. Where reasoning and a conclusion
   are supplied, require execution to reproduce that conclusion through the represented rules.
   Keep the expected conclusion separate from execution premises. Review concepts and problems
   separately. Keep `represented`, `partially represented`, `not represented`, and `source unresolved`
   distinct; unreviewed cases have no verdict.
4. **Bound further work by the findings.** Address losses demonstrated by the theory and problems,
   prioritizing preserved meaning under vague and incomplete evidence. Freeze complete concept and
   problem inventories, including justified scope exclusions, before acceptance evaluation. The
   stopping target is every in-scope requirement in each local source; partial, unreviewed, or unresolved
   coverage remains incomplete. Separate semantic gaps from unimplemented numerical algorithms.

The initial [problem register](learning/reference/BOOK-PROBLEMS.md) contains discovery seeds, not
passing examples. The first step does not require solving all textbook problems, recovering human
reasoning, fitting populations, or implementing every theory discussed by the authors.

## Later application: individual programs and survey populations

The existing survey research proceeds in bounded rounds under its own evidence requirements.
The historical R01 contract and artifacts remain unchanged by the new framework priority.

1. **Acquire and audit source cases.** Start with public survey answers and available respondent
   fields. Record the raw source, codebook question, missing tags, and hashes. Keep held-out answers
   out of executable inputs.
2. **Define the question contract.** Specify the exact question identity, answer type and domain,
   observation boundary, provenance, and what is unknown. The contract is fixed for the round.
3. **Define the conceptual interpretation.** Use independently reviewed proposals to identify the
   question-relevant qualities, their domain structure, property regions, concepts, and relationships.
   A list of factors is an input to this work, not a complete conceptual model. Mark which definitions
   and person-specific conceptual commitments are observed, inferred, hypothetical, or unavailable.
   Use complete examples before selecting authoring syntax, and keep held-out answers out of this work.
4. **Describe each situation and construct its decision program.** Locate the available evidence
   within the proposed conceptual interpretation, preserving missingness and attribution. Generate a
   program with external data and separate reusable rules. The current v0.2 package provides
   interpreted source observations, meaningful answer alternatives, and explicit attributed
   policies. Missing source reasoning is represented as an unknown policy. Historical R01 uses the frozen r10 grammar
   and native Racket process behavior; record conceptual distinctions that the grammar cannot express
   as design gaps. The decision procedure must derive its answer from the information boundary and
   rules, with explicit unresolved outcomes when the required information is insufficient.
5. **Back-translate and review.** Have an independent model describe the program in plain language;
   compare it with the source account. Check chronology, alternatives, uncertainty, provenance,
   invented facts, and answer leakage. Repair the program or record a grammar/source defect.
6. **Run population experiments.** Sample a declared population (initially 1,000 cases, later
   larger cohorts) and execute all programs with a fixed runtime. Compare marginal distributions,
   correlations, calibration, and individual answer changes with the recorded statistics.
7. **Fit only shared decision parameters.** If fitting is justified, optimize shared factor weights
   or policy parameters across all responses. Penalize movement from original answers and report
   both distribution error and correlation error. Never edit individual answers directly.
8. **Diagnose and iterate.** Use controls and planted signals to separate model translation limits,
   prompt/context effects, grammar expressiveness, source ambiguity, and population mismatch. Each
   round records its prediction, checks, evidence, verdict, and next decision.

## Current scope and status

The current implementation is [Decision DSL v0.2](lib/representation/decision-v0.2/GRAMMAR.md).
It preserves the broad decision content library while replacing bare quantities with interpreted
values and adding decision-owned resolution. The [current sample set](corpus/decision-v0.2/README.md)
contains 30 complete survey profiles (600 fields), nine concept specimens and four authored controls.
None of the 30 source rows supplies a source-grounded resolver. Their answers remain unresolved;
the existing P0001 policy demonstrates computation under explicitly hypothetical circumstances.
No population fitting or human-reasoning recovery is claimed.

The historical teaching material concerns the 2021 General Social Survey SATFIN question. The
[R01 notebooks](learning/notebooks/decision-dsl/r01-samples/README.md) include one worked executable
policy hypothesis for P0001 and two earlier source-inspection examples with unresolved processes.
Scenario assumptions are explicitly hypothetical, not facts recorded by GSS. The available frozen
descriptive kernel is
[`choice-r10`](lib/representation/decision-choice-r10-candidate/GRAMMAR.md), with native Racket
providing process control. Earlier references to a V6 grammar do not describe an available grammar
file in this checkout.

The proposed conceptual foundation is documented in [CONCEPT-MODEL.md](CONCEPT-MODEL.md), with
[color, fruit, and SATFIN examples](design/concepts-v0.1/EXAMPLES.md) and
[six individual semantic object reviews](design/concepts-v0.1/OBJECT-REVIEWS.md). Those documents
establish a reviewable semantic design, not an implemented runtime or a recovered human concept model.

The project is still validating representation fidelity. Aggregate agreement alone is insufficient
for a generality claim; acceptance requires useful, independently reviewed cases across relevant
decision families.
