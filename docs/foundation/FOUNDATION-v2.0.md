# Decision DSL: reconstructing plausible reasoning from a choice

**Foundation version: 2.0 — adopted September 25, 2026.**
This release records the user's pivot from representing supplied decision accounts to generating
an executable hypothesis about how a supplied selection could have been reached.
It supersedes [Foundation v1.0](FOUNDATION-v1.0.md) for new work. The implementation remains
DSL v0.2; this foundation does not claim that the existing grammar fully supports the new task.

## 1. The task

Given a decision's context and an observed or reported selection, generate a DSL program that
recreates **one plausible reasoning process** leading to that selection. Make explicit:

- Which available information the proposed process considers or ignores.
- Which concepts interpret that information, with relevant dimensions, domains, properties,
  relations and operations.
- Which goals, beliefs, comparisons, rules and priorities the process assumes.
- How those operations compose, including conditions, order and stopping behavior where relevant.
- How execution of that process produces the selection.

The program is a hypothesis about reasoning. The initial goal is one useful candidate, not proof
that this was the person's actual or only process. Several processes may fit the same observation.
A candidate may describe a bias or heuristic; matching a selection does not require making it
normatively optimal.

Decision evidence still starts from text, including experimental transcripts or descriptions of
recorded responses. Preserve the original evidence and provenance. Identify the actor or group,
available alternatives, information available at the decision time, selection and any supplied
reasons or process observations. Keep missing context, uncertainty and contradictions visible.

## 2. Work backward to construct, forward to check

Let `C` denote context, `y` the observed selection, and `L` the declared concept and rule library:

```text
(C, y, L) -> generate candidate program P
(P, C, declared hypothesis assumptions) -> execute -> (selection, trace)
compare selection with y; inspect the trace and the assumptions
```

**The generator may see the selection.** It is a legitimate constraint on construction, not a
held-out prediction target. Record choices and parameters introduced to fit it. A match on that
same case establishes reconstruction fit, not predictive accuracy.

**The executor must derive the selection.** It receives context and the candidate's declared
assumptions and definitions, not a target-answer field telling it what to return. A constant
answer, case-ID lookup, copied result or unexplained primitive does not establish a reasoning
process. Inspect data and control dependencies: which contextual assessments enable the selecting
rule? An option identifier in a meaningful rule consequence is legitimate; an unexplained shortcut
around reasoning is the problem.

The trace records actual program execution: assessments, applicable rules, intermediate results,
unresolved inputs and selection. A narrative written afterward explains that trace; it cannot
replace it. Opaque operations limit the transparency that can be claimed.

## 3. Missing reasoning becomes a hypothesis space

Under v1.0, missing reasoning remained missing in source representations. Under v2.0, that remains
true of the **evidence record**, while a separate candidate may propose missing concepts, beliefs,
goals, thresholds, attention choices or rules.

| Status | Meaning |
|---|---|
| Observed or reported | Supplied by evidence, with attribution and uncertainty |
| Interpreted | A proposed mapping from evidence to a defined concept |
| Hypothesized | A model commitment introduced to explain the selection |
| Unresolved | Information or mechanism the candidate cannot currently specify |

An assumed preference is not a discovered personal fact; a fitted threshold is not a measurement;
a generated rule is not a self-report. Hypotheses must be inspectable and compatible with the
known context and the actor's information. Supplied reasons and intermediate observations constrain
candidates rather than being discarded merely to fit the choice. Conflicting accounts may require
separate interpretations instead of one forced explanation.

The generator may consider several processes, but one provisional candidate is an acceptable first
deliverable. It must not imply uniqueness. If fitting requires implausible or contradictory
assumptions, or the language cannot express the process, report that limitation.

## 4. One choice, two possible processes

This is an authored illustration, not a source case or implemented DSL specimen. A person sees
two apartments and selects A:

| Alternative | Monthly rent, in currency units | Commute, in minutes |
|---|---|---|
| A | 1,500 | 30 |
| B | 1,800 | 15 |

One candidate compares rents and chooses the cheapest apartment. Another first excludes commutes
over 30 minutes, then chooses the cheapest remaining apartment. Both produce A. The second
candidate's commute limit is an explicit hypothesis; the observation did not supply it.

Change A's commute to 45 minutes without changing rents. The first candidate still chooses A;
the second chooses B. Their disagreement identifies a useful distinguishing question or additional
observation. Executing this intervention shows the models' implications, not what the person would
actually do in the changed situation.

## 5. Why a DSL?

The DSL constrains candidate programs through shared meanings, valid operations and explicit
composition. It should make concepts and rules readable, executable, comparable, editable and
debuggable. A researcher can inspect where two candidate processes first differ and rerun them
after changing an assumption or operation.

Compression remains useful: express explanatory structure concisely, reuse definitions and omit
irrelevant narrative. Count the costs of the program, assumptions and definitions together. A
short call hiding the whole answer in a private procedure is not useful compression. Concision
alone does not establish psychological plausibility.

Concepts retain operational meanings. A dimension name or numeric code is insufficient without
its interpretation and permitted operations. A candidate may hypothesize which concepts a person
used; the language still defines what those concepts and operations mean.

Benefit over concise prose, a typed process record or a general-purpose program remains an
empirical question. Compare them under equivalent evidence, assumptions and access to the
selection. Back-translation checks whether the proposed process can be recovered; it is not an
oracle for unobserved human thought.

## 6. What counts as evidence of progress?

Keep these assessments separate:

1. **Context compatibility:** respect known facts, chronology, alternatives, available information
   and supplied process evidence.
2. **Explicit hypotheses:** state proposed concepts, attention, beliefs, goals, parameters and
   rules, distinguishing additions from observations.
3. **Executable reconstruction:** produce the selection through those operations with inspectable
   dependencies and intermediate states.
4. **Plausibility:** give a defensible rationale from the case, declared background knowledge or
   literature, beyond the fact that a program fits the choice.
5. **Mechanism checks:** change relevant inputs or rules, remove necessary information and inspect
   consequences justified by the proposed process.
6. **Readable, economical explanation:** recover the process and its uncertainty from the program
   and definitions without hidden prose or per-case magic.
7. **Additional evidence, where available:** compare the frozen candidate with further choices,
   process traces or interventions withheld from construction and revision.

The first six can support a reviewed provisional process hypothesis, not actual-process recovery.
Additional evidence may distinguish hypotheses. An authored counterfactual tests program
implications, not measured human behavior. A relevant change need not always reverse the choice:
the trace may change or become unresolved. Record same-author and independent review separately.

The [evaluation design](EVALUATION.md) requires an explicit construction boundary: which selections
and explanations the generator saw, and which observations, if any, remain genuinely withheld.

## 7. Boundary and first milestone

The existing `local-literature-v1` snapshot remains the declared theoretical source collection.
Decision Quality, Thinking and Deciding, and Reasoning with Concepts supply concepts, reasoning
patterns and contrasting cases. Their inventories help select families and locate constraints
and gaps; inclusion in a book is not evidence that a particular person used that theory. New
sources require an explicit later scope version.

**The first milestone is a bounded set of executable process hypotheses reconstructed from context
and selection.** Each needs its evidence, proposed process, assumptions, forward trace and
meaningful checks. Supplied reasoning constrains reconstruction further. A case with no selection
cannot be a direct choice-reconstruction target; it may support the library or a labeled authored
control. Group frequencies do not supply an individual's reasoning process.

Universal representation coverage across the literature is no longer a prerequisite for this
milestone. The existing coverage work remains useful evidence about vocabulary, operations and
language gaps; coverage alone is not success for the new task. Declare a case set and completion
conditions for each round. No sample size, completed reconstruction, aggregate score or generality
claim is adopted by this release.

## 8. Architecture, versions and open questions

A generator, potentially an LLM, proposes and revises programs from context and selection. The
DSL runtime executes them, and separate review evaluates their assumptions and behavior. This is
the adopted task-level separation. The choice of generator, search method and role of Jev remain
open. The project does not claim access to an LLM's internal reasoning or the person's actual thought.

Bounded experiments must settle which candidate processes to allow, how to compare plausibility
and complexity, how much missing context to hypothesize, and what evidence best distinguishes
explanations. Do not invent probability scores or weights without a declared model and basis.

Foundation versions describe the objective; source versions describe the evidence collection;
grammar/library versions define execution. Pin them separately. V2.0 does not amend DSL v0.2 or
retroactively change R01, chapter probes or evaluation pilots. Their holdouts, rules and verdicts
remain under their original contracts. New work identifies its v2.0 construction and evaluation
conditions. See the [release rationale](design/foundation/v2.0/PIVOT.md) and
[version register](design/foundation/README.md).
