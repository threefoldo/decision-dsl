# Evaluating discovery and reconstruction

## Current Lean checks

Review translated fields against the source separately from the rule calculations. Run `/usr/bin/python3 pages/test_pages.py` after building the pages to compare Lean outputs with the original library calculations and test whether changing the observed choice affects forward predictions. See the [current workflow](library/catalog.v1.md).

## Historical functional-v0.6 discovery gates

The [functional-v0.6 design](design/functional-v0.6/DESIGN.md) used the following gates.

| Phase | Required checks | Permitted revisions |
|---|---|---|
| Representation, before rules | Source fidelity, semantic coverage, executable concept meaning, uncertainty | Observation or concept, from proposal evidence |
| Explanation, after program search | Intermediate grounding, executable validity, applicability, reconstruction, counterexamples | Earliest evidenced observation, concept, or rule defect, from proposal evidence |

Each required check reports pass/fail/unknown and permitted hashed evidence with a locator.
Preserving an unknown can pass uncertainty; an unanswered required review cannot pass its gate.
Protected-check findings remain dispositions and cannot repair same-run construction.
Use fresh independent review contexts, and label self-review or synthetic controls explicitly.
Hashes establish artifact identity; they do not establish semantic truth or reviewer independence.

A matching conclusion alone does not establish plausible intermediate reasoning. Reused theory
must be freshly evaluated against current evidence and reviewed within its current scope.
Scoped admission additionally needs evidenced meaning, applicability, counterexamples,
usefulness, and reuse. Report worker cost and dependency reuse separately from discovery quality.
The implemented harness checks do not establish autonomous cross-domain discovery performance.
The [historical process](library/processes/two-loop-discovery.v1.md) describes the executable gates and feedback format.

## Historical fixed-library reconstruction

**Guidance under [Foundation v2.2](FOUNDATION-v2.2.md), September 25, 2026.**
V2.2 restricts rule sources to a declared library and supplied personal preferences. It retains
v2.1's distinction between construction fit and results on decisions withheld from construction.
This document reports no new experiment or implemented library.

## Freeze the search and evidence boundaries

A round records the decision context, actor, alternatives, observed selection, supplied preferences,
information available at the time, and any reported reasoning, uncertainty or conflicting evidence.
Separate individual choices, joint choices, aggregate frequencies, recommendations and authored controls.

Before reconstruction, freeze:

- the versioned concept/rule library and supplied preference packet;
- admitted composition operations, maximum program size, nesting and repetition limits;
- parameter bindings from context/preferences or finite choices authorized by library definitions;
- the build/check split, search budget, baselines, pass criteria and review procedure.

The generator may see build selections and choose a permitted composition that fits them. It may
not invent a predicate, rule, preference, exception or arbitrary threshold. An observed selection
cannot be reclassified as a personal preference authorizing the rule needed to return it.

## Rule-source validity comes first

Each used rule identifies a library entry/version or a supplied personal-preference source. Each
parameter identifies its source value or authorized library choice. Translating a stated preference
into an existing template is allowed when meaning is preserved; ambiguous preferences stay unresolved.
Selecting a general library rule does not establish that the person explicitly holds that preference.
The hypothesized element is its use and composition in this person's process.

Check these sources before scoring outputs. A matching result does not excuse an invented rule or
invalid binding. Missing entries or parameters are gaps; search other admitted compositions or report
that no candidate was found within the search budget. Do not claim impossibility without exhaustive
coverage of the finite family. Library development is separate, with a new frozen version before reuse.

## Build fit and check results

Build selections are available during construction and repair. Matching them measures fit.
The check set remains unseen until the program is frozen; run the same program on its contexts
without passing the target answers. Any check observation used for revision becomes development
evidence for the revised version.

Following v2.1, the initial correctness experiment uses one task with repeated decisions per actor:
select a Psych-101 experiment and specify the early-trial build/late-trial check split, participants,
rule family and pass criteria. Compare with both the build set's most frequent-choice baseline and
a randomly selected fitting program from the same declared family. No particular sample is chosen here.

Report selection agreement per actor and overall, both baselines, program/definition size and the
number of fitting programs when the family has been enumerated. State search incompleteness rather
than claiming an exact count after a partial search. These are result-based checks; matching held-out
choices does not identify a unique actual reasoning process.

The source of check answers limits the claim:

| Check evidence | What agreement supports |
|---|---|
| Additional choices by the same actor | Predictive support within that actor and task |
| Choices by other actors | Cross-actor performance under the declared shared/personal model |
| Answers computed from a specified rule | Agreement with that rule, not evidence about human choices |
| Authored intervention with no observed answer | Program implications only; no correctness measurement |

A single decision with no additional observations can yield a fitting hypothesis. It cannot by
itself provide independent result-based support.

## Execution and compatibility

The runtime receives context, supplied preferences, selected rules and admissible bindings. It
computes the selection and actual trace. The target answer is not a resolving input. Reject
constant-return shortcuts, case-ID lookup and hidden per-case solvers. Option identifiers in
meaningful rule consequences are legitimate.

Trace the selecting operation's dependencies. Deleting a necessary premise must remove support
for the dependent path, though another supported path may still select the same alternative.
A relevant perturbation may change the trace, result or unresolved status without always reversing
the choice. Rule interventions select other admitted rules or permitted parameter values; they do
not create new rules within a frozen run. Irrelevant details and nonsemantic ID renaming preserve
behavior when semantic definitions and source bindings are retained.

Known facts, chronology, available alternatives and supplied preferences constrain every candidate.
No invented preference or context fact may be disguised as observed evidence. Record failures in
rule availability, bindings, composition, runtime and fit separately.

## Diagnostics and report

Plausibility, competing-process contrasts, readability, compression and back-translation are
useful diagnostics under v2.1, not independent acceptance gates. A back-translation describes the
selected program and its assumptions; it cannot verify a process the source never recorded.

Retain the evidence and preference packet, library version, candidate program, rule-source map,
bindings, search history, actual trace, build fit, withheld results, baselines and diagnostic checks.
Report same-author and independent review separately. Reject inadmissible programs even if they
score well. Keep a build-fitting hypothesis distinct from a program supported by check results.

Earlier [v1.0 representation evaluation](design/evaluation/v1.0/PROTOCOL.md), the
[12-case pilot](design/evaluation-pilot/v0.1/PILOT-REPORT.md) and the
[teaching notebook](learning/notebooks/decision-dsl/evaluation-pilot/01_cases_and_expectations.ipynb)
retain their original contracts. They are not v2.2 reconstruction results. Historical manifest
hashes and recorded failures are preserved even where the active root guidance has changed.
