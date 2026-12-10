# Decision DSL design

**Current concept/rule discovery:** [functional-v0.6](design/functional-v0.6/DESIGN.md), October 3, 2026.
The implemented workflow separates observation/concept adequacy from rule/program plausibility.
Use its [stage operations](design/functional-v0.6/STAGES.md) and
[manager skill](.claude/skills/decision-discovery-cycle/SKILL.md) for new discovery runs.
Candidate definitions come from declared executable synthesis/search, with frozen inputs,
independent phase reviews, and scoped theory accumulation. This does not amend historical
library contracts or migrate existing DSL programs.

**Earlier search proposal:** [A first design for reasoning by search](design/search-v2.4/PROPOSAL.md),
design draft 0.2 under [Foundation v2.4](FOUNDATION-v2.4.md), September 26, 2026.
It specifies the goal, problem space, permitted hypotheses and acceptable explanations.
The [first-step dataset contract](design/search-v2.4/DATASET-CONTRACT.md) requires executable
programs on real narrative, dialogue, behavioral and survey cases in the initial milestone.
It includes the existing batch 01 sources and the five recommended sources from the local review.
The [sample review](design/search-v2.4/NOTEBOOK-REVIEW.md) records its basis in the three search
notebooks and earlier designs. That draft deferred implementation and grammar work.

## Retained v2.2 design

The account below is historical context for the current proposal. Its experiment priorities,
including mandatory held-out prediction, are not the acceptance contract of the v2.4 draft.

**Historical guidance under [Foundation v2.2](FOUNDATION-v2.2.md), September 25, 2026.**
The implementation remains [DSL v0.2](lib/representation/decision-v0.2/GRAMMAR.md).
This design introduces no new syntax and claims no completed reconstruction experiment.

## Target artifact

For a text-grounded context and a supplied selection, construct one plausible executable process:
which information is considered, how concepts interpret it, which rules operate on those
assessments, and how the selection follows. Keep the proposed process separate from the evidence
so selecting a library rule never becomes falsely claiming that the person stated it.
Concepts and rules come from a frozen library or supplied personal preferences; reconstruction
selects and composes them without inventing new definitions or preferences.

The unit of work is a **case plus a candidate process**, with five linked artifacts:

| Artifact | Contents |
|---|---|
| Evidence packet | Source, actor, alternatives, available information, selection, supplied reasons, uncertainty and conflicts |
| Hypothesis account | Selected library concepts/rules and supplied preferences, bindings, order and stopping behavior; provenance and rationale of the composition |
| Executable program | Grammar/library versions, operational definitions, parameters, assumptions and entry point |
| Execution evidence | Intermediate assessments, applicable rules, dependencies, result, failures and unresolved states |
| Evaluation record | Context compatibility, choice fit, plausibility, perturbations, readable reconstruction and any withheld evidence |

These are artifact roles, not new DSL keywords. Programs may reuse shared concepts and rules;
case-specific bindings and any selection among finite library-authorized parameter values remain visible.

## Construction loop

1. **Extract and freeze evidence.** Identify the decision and selection, separating the actor's
   information at the time from later facts. Preserve missingness, disagreements and supplied
   intermediate reasoning. Record what the generator will see; freeze the library, supplied
   preference packet, finite parameter choices, and program-size/composition limits.
2. **Search backward from the selection.** Select applicable interpretations and rules from the
   frozen library and supplied preferences; compose them within the permitted program family.
   The generator may see the selection. Favor hypotheses with
   explainable assumptions and inspectable consequences. One provisional candidate is a useful
   first deliverable, without implying that other processes have been excluded.
3. **Describe the process before adding notation.** Specify meanings, operations, dependencies,
   conditions and priorities using those available entries. Trace each rule and binding to its
   source. If something necessary is unavailable, record a gap. An unexplained score
   chosen only to hit the answer is not a process account.
4. **Translate under a frozen language.** Use the declared grammar and library. Record missing
   language capacity instead of concealing it in prose or an external per-case solver. Reference
   code can explain an intended operation without counting as its DSL implementation.
5. **Execute forward without the target answer as input.** Run the context and declared candidate
   assumptions. Inspect the actual trace and compare the selection with the observation. Separate
   implementation repair from model revision and retain rejected attempts and fitting history.
6. **Challenge the mechanism.** Change relevant inputs or rules, remove necessary information and
   test irrelevant changes or identifier renaming with meanings preserved. Predict probe results
   before running them. Compare competing candidates where useful. These tests inspect models;
   independent observations are needed to check a person's behavior.
7. **Check results and decide.** Validate admissible rule sources, bindings, execution and context
   compatibility. Freeze the program before evaluating withheld selections against the declared
   baselines. Construction fit and diagnostic plausibility review are not independent correctness
   evidence. A library extension belongs to a separate reviewed version, followed by a new run.

## Semantics and operational boundaries

Concepts need meanings and associated operations. Retain dimensions, integral domains, property
regions, conceptual relations and partial descriptions when they help explain the process.
Correlation does not establish psychological integrality, and similarity does not establish a
preference. The [concept proposal](CONCEPT-MODEL.md) and its
[operational revision](design/concepts-v0.2/PROPOSAL.md) remain prior design resources.

Attention and control flow matter. Considering cost first, rejecting unaffordable alternatives,
then comparing familiarity has different dependencies from a weighted sum. Selected concepts,
rule use and order may be hypotheses; thresholds must be supplied bindings or finite values
permitted by the frozen library. Make these sources recoverable alongside execution.
Do not require a threshold or geometric model when a qualitative rule is sufficient.

Known facts and supplied preferences constrain the search. Missing facts and bindings remain
unresolved; the generator cannot create a personal preference or arbitrary threshold to rescue
a fit. A general library rule may be selected without being a known personal preference: its use
in this person's process is the hypothesis. The admitted rule definition itself is fixed.
Prefer a simpler admissible program between equally fitting candidates, while reporting both
program and definition costs. Simplicity does not prove that a person used that process.

The generator sees `(context, observed selection, frozen library, supplied preferences)` and
selects a permitted composition. The runtime sees the context, admissible bindings, preferences
and selected rules, and returns `(selection, trace)`.
The evaluator compares the result with the observation. This boundary prevents directly passing
an answer as a resolving input, but fitting can still create disguised constant answers. Inspect
actual dependencies and contrasting inputs. A named alternative may occur in a meaningful rule
consequence; opaque case-ID lookup is not an explanation.

An LLM back-translation describes the candidate using its program and definitions, without the
source. This is a readability diagnostic, not an acceptance gate. Compare it with the declared
process and assess context compatibility separately. Hypothesized use of an existing rule must
not be confused with observing the person use it.

## Immediate scope

Following v2.1, the first correctness experiment is one task with repeated decisions per actor.
Select a Psych-101 experiment and freeze participants, the early-trial build/late-trial check split,
rule/preference sources, program family, parameter choices and pass criteria before construction.
Compare against a constant-choice baseline and a random fitting program from the same family.
No particular experiment, participant sample or execution run is selected by this document.

Literature inventories support concepts, rules, conditions and case selection. Theory-only passages
and cases lacking a selection are resources, not observed reconstruction targets. Individual process
programs are the immediate task, with construction fit separated from held-out results.
Population fitting and actual-process recovery need separate experiments.
The [evaluation design](EVALUATION.md) governs new rounds.

R01's answer-blind synthesis contract and all earlier experiments remain historical. They are not
automatically v2.2 successes or failures. Change grammar in a separate version when concrete process
requirements justify it; do not alter frozen examples to make a new method appear to have passed.
