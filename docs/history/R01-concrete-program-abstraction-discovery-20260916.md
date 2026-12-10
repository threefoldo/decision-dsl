# R01 · Concrete Program Abstraction Discovery · 2026-09-16

Plan ID: `R01-concrete-program-abstraction-discovery-20260916`

This stable ID names the round for progress comparisons, artifacts, and reports.

## Next round plan: concrete person programs and abstraction discovery

## Objective

Test whether a corpus of person-specific executable decision programs reveals reusable structures that
can be promoted into the Decision DSL without losing source fidelity or counterfactual behavior.

The round will produce a reviewed pilot corpus, not a claim that human reasoning has been recovered.
The initial scope is 30–50 heterogeneous cases from one or more bounded questionnaires, with a
smaller process-evidence subset when explanations or behavioral traces exist.

## Fixed constraints

- Work in this `decision-dsl` workspace.
- Use the current `decision-choice-r10-candidate` grammar as the frozen descriptive kernel.
- Keep executable process behavior in Racket; Python is limited to acquisition, generation, audit,
  and analysis.
- Keep personal data, source evidence, and shared rules in separate files.
- Hold recorded answers out of program inputs and prompts used for program synthesis.
- Never alter individual answers to fit population statistics.
- Preserve missing information, unsupported operations, rejected candidates, and negative results.

## Deliverables and gates

### 1. Corpus packet

Create `corpus/round-01/` containing one record per case:

- source pointer and immutable input hash;
- question contract and answer domain;
- person data and information boundary;
- observed process evidence, observed answer, and hypotheses in separate fields;
- explicit `gap` records for unavailable or unsupported process details.

**Gate:** every case has provenance, a held-out answer, and a machine-readable missingness audit.
Cases failing this gate remain in `rejected/` with a reason.

### 2. Concrete program packet

For each admitted case, generate:

- a Racket program using the frozen grammar and shared runtime;
- a source-to-program mapping for each asserted fact and rule;
- a back-translated account from an independent model;
- a validation and execution trace.

Two independent LLM passes must generate the process record and back-translation. They may propose
an extension only in `proposals/`; proposed operators are not silently added to the grammar.

**Gate:** parser/runtime checks pass, no answer leakage is detected, and a reviewer can distinguish
observed, inferred, hypothetical, and unresolved content.

### 3. Behavioral checks

Run each accepted program on:

1. the source boundary;
2. a missing-information boundary; and
3. at least one pre-registered counterfactual that changes one relevant input.

Record answer agreement, unresolved behavior, and whether the change follows the stated process.

**Gate:** execution agreement is reported separately from source-fidelity judgment. A mismatch is
classified as translation error, grammar gap, source ambiguity, or runtime defect.

### 4. Pattern and compression analysis

Normalize programs into comparable AST fragments without erasing provenance. Cluster recurring
fragments and report:

- occurrence count and case coverage;
- raw and normalized size;
- compression before and after a proposed abstraction;
- execution and counterfactual preservation;
- unsupported-gap count.

**Gate:** a pattern becomes an abstraction proposal only if it occurs across multiple cases and
reduces description length without changing tested behavior or increasing unsupported assumptions.

### 5. Transfer test

Hold out at least 20% of cases. Apply each promoted abstraction to the held-out cases through a
fresh synthesis pass.

**Gate:** accept, defer, or reject each abstraction based on held-out compression and behavior. A
pattern that only helps the discovery cases remains provisional.

## Execution order

1. Audit available source data and select a stratified 30–50-case sample.
2. Freeze the question contracts, answer holdout, prompts, model versions, and random seeds.
3. Generate typed process records with explicit gaps.
4. Compile records into Racket programs and quarantine unsupported operators.
5. Validate, execute, and run the three behavioral checks.
6. Back-translate independently and complete fidelity review.
7. Normalize, cluster, and measure compression.
8. Propose abstractions and run the held-out transfer test.
9. Write a round report with accepted, rejected, and unresolved findings.

## Controls and failure handling

- **Answer leakage:** reject the artifact, preserve the diagnostic, regenerate from a source-free
  prompt.
- **No process evidence:** retain a behavioral-consistency label; do not claim reasoning recovery.
- **Grammar gap:** record a typed proposal and continue with the concrete fallback program.
- **Parser/runtime failure:** repair once, rerun the positive control, then classify as a tool defect.
- **Counterfactual inconsistency:** reject the abstraction or mark the individual program unresolved.
- **No recurring structure:** close the round with a negative result and acquire richer process data;
  do not expand the grammar speculatively.

Retry limits are two synthesis attempts and one repair per case. The round stops after all admitted
cases have passed the gates or after 50 cases have been processed, whichever comes first.

## Completion condition

The round is complete when the corpus packet, program packet, behavioral results, pattern analysis,
transfer results, and failure ledger are present and reproducible from a fresh environment. The
permitted conclusion is one of: abstraction promoted provisionally, abstraction deferred, or no
repeatable abstraction found. A high answer-match rate alone cannot close the round.

## Readiness record

Available now: the r10 grammar and parser, notebook conventions, Racket execution environment, and
project design documents. Discoverable: audited survey inputs and any richer decision traces in the
sibling research workspace. Requires no external authority. The only material dependency before
execution is confirming the exact source dataset and 30–50-case sampling frame; if no process-rich
source is available, proceed with the behavioral-consistency scope and state that limitation.

Excluded from this round: universal grammar redesign, population-scale fitting, psychological theory
claims, and changing the recorded answers.
