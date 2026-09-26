# Decision DSL: reconstructing reasoning and checking it by results

**Foundation version: 2.2 — adopted September 25, 2026.**
This release amends [Foundation v2.1](FOUNDATION-v2.1.md) with a closed source of concepts,
rules and personal preferences. The generator selects and composes available elements; it
cannot invent a rule or a personal preference to make the observed selection fit.
V2.1's distinction between construction fit and results on withheld decisions remains in force.
Earlier foundation snapshots are preserved. The implementation remains DSL v0.2.

## 1. The task

Given a decision's context and its observed or reported selection, find a DSL program that runs
from the context to the selection. The program may use a permitted combination of:

- facts stated in the context;
- supplied personal preferences or goals, with their evidence and attribution;
- concepts, rules and operations from the declared, versioned library.

**No new rule definitions or invented personal preferences are allowed during reconstruction.**
A preference supplied in natural language may be extracted and bound to an existing rule template
when its meaning is supported; ambiguity remains explicit. A rule selected from the general
library may be a hypothesis about the process used in this case without being claimed as a
known personal preference. Definitions and permitted parameter bindings stay fixed for the round.

One working combination is an acceptable first result. The program does not have to reproduce a
source's explanation, and the source text does not have to be recoverable from the program.
Representation fidelity is no longer an acceptance check.

Every element keeps one of four statuses, as in v2.0:

| Status | Meaning |
|---|---|
| Observed or reported | Supplied by the evidence, with attribution |
| Interpreted | A proposed reading of the evidence in terms of a defined concept |
| Hypothesized | Selection, applicability or allowed composition of available elements proposed to explain the choice |
| Unresolved | Needed but not available |

The hypothesis concerns which available rules were used and how they were composed. It does not
create new rule meanings or fabricate a personal preference. Every used rule identifies its library
entry/version or supplied preference source. Thresholds, weights and other parameters must come
from context, supplied preferences, fixed library definitions, or a finite parameter set declared
by the library before reconstruction. The observed answer cannot supply an arbitrary new constant.
If a necessary rule, binding or preference is unavailable, record that gap.

## 2. Why one matching result is not enough

Two measurements from the [evaluation pilot](design/evaluation-pilot/v0.1/PILOT-REPORT.md),
2026-09-24:

**Most programs that fit one case are wrong.** Take Baron's diagnostic-test problem (TD-P195):
- the prior is .8;
- tetherscopy is positive in 90% of Chamber patients and 20% of the others;
- the smear is positive in 90% of Elks patients and 10% of the others.

The correct answer is the smear: choosing the more likely disease after the result, it is right
90% of the time, against 88% for tetherscopy. Now take every program of the pilot's policy shape:
compare two of the five stated numbers; if the comparison comes out a given way, choose one test,
otherwise the other. That is 120 programs.

| The programs must also be right on… | Programs still right |
|---|---|
| the book's case alone | **60 of 120** |
| 1 more case, with the rates changed and the correct test computed | 8 |
| 5 more cases | 2 |
| 10 more cases | **0** |

With one case, half of all programs pass. Ten more cases eliminate every program of this shape,
which also shows that the real answer needs an operation the shape lacks: multiplying the prior
by the rates.

**Matching results can come from disconnected reasoning.** In the pilot, a program reached "smear"
by comparing a different stored number that happened to equal the right one. Another program
(TD-P08) reproduced the book's test values of 0 and .1 from numbers typed into each branch. Those
values stayed the same after the treatment threshold they depend on was deleted.

So the result check is kept, and made meaningful: **it must be applied to results the program was
not built from.**

## 3. Two sets of decisions: build and check

Every round splits its decisions before any program is written:

- The **build set** may be seen by the program generator, selections included. A match there is
  recorded as *fit* only.
- The **check set** is never seen during construction or repair. The program is frozen, then run on
  the check set's contexts. The number of check selections it reproduces is the program's measured
  correctness.

A check decision used to repair the program moves to the build set for the repaired version.

**Where check decisions come from** determines what a correct result means:

| Source of check decisions | Example | What a correct result supports |
|---|---|---|
| Further decisions by the same actor in the same task | Later trials of one participant in a [Psych-101](corpus/psych-101/README.md) transcript | The program predicts this person's decisions: the primary evidence |
| Decisions by other actors in the same task | Other participants in the same experiment | A shared process, or differences between people |
| Variations whose answer follows from a stated rule | TD-P195 with changed rates, answer computed by expected accuracy | The program agrees with that rule. This is not evidence about people. |
| Authored counterfactuals with no recorded answer | Apartment A's commute raised to 45 minutes (v2.0 §4) | Shows what the program implies. It cannot confirm correctness. |

A single decision with no further decisions from the same process has no check set. Its program
is a fit and a hypothesis, reported as such. Most textbook examples and single survey answers are
in this position. They remain useful for building the library and testing the language, not for
establishing correctness.

## 4. A bounded search over available rules and preferences

The search may select, bind, order and compose available elements using only the library's
composition operations. It cannot create a fresh predicate, operator, exception or preference to
fit an answer. New library entries require a separate library-development step and a new declared
version before a later reconstruction run.

A finite rule pool alone does not bound the number of possible compositions. Declare limits on
program size, composition depth, repetition and allowed parameter values before searching. Keep
missing parameters unresolved rather than fitting arbitrary values. Four further constraints keep
a match from being trivial:

1. **Only declared inputs.** The program refers to context facts, the declared library, supplied
   preferences and explicit hypotheses about selecting and composing those elements. No selection
   literal in a condition, no lookup by case identifier, no value that
   exists only to produce the answer. An option identifier as the consequence of a rule is
   legitimate.
2. **A declared program family.** Before searching, freeze the library and supplied preference
   set, the permitted shapes and composition limits, and any finite parameter choices allowed by
   their definitions. Report how many programs of that
   family fit the build set. In the table above that count was 60 of 120 for one case: a large
   count means fit carries little information.
3. **Prefer the simpler program.** Between programs that do equally well on the build set, choose
   the one with fewer rules, fitted parameters and hypothesized elements. Report the size of the
   program and of the definitions it needs, counted together.
4. **Beat the baselines on the check set.** The minimum comparisons are:
   - always choosing the build set's most common selection;
   - a program drawn at random from the declared family among those that fit the build set.

   A program that does not beat both has not been shown to capture a process.

## 5. What is checked, in order

1. **Check-set results:** matched selections, against the baselines, with the pass level fixed
   before the check runs. This is the correctness claim.
2. **Execution:** the selection is derived at run time from the context. Premise deletion confirms
   the dependence: removing a fact the program uses must remove or change what depends on it.
   The TD-P08 failure is caught here.
3. **Context compatibility:** no contradiction of stated facts, timing, available alternatives or
   the actor's information.
4. **Stated hypotheses and rule provenance:** label the proposed selection/composition of rules
   and give each rule or preference an admissible source. Reject invented rules or preferences even
   if their program matches the observed selection.

Plausibility review, perturbation behavior, readability and back-translation (v2.0 §6) remain
useful diagnostics. They are not acceptance checks. When two programs do equally well on the check
set, these diagnostics and further decisions chosen to separate them decide between the programs.
No single program is claimed to be the actor's actual process: two programs that do equally well
on all available decisions are equally supported.

## 6. Why a DSL

The DSL's value under this foundation is practical and testable:

- **Programs are inspectable.** A matched result comes with a trace of which facts and rules
  produced it.
- **Programs can be edited and compared.** A researcher can change one rule and rerun, or locate
  where two candidate programs first diverge.
- **The program family can be declared.** Its operations and composition rules define what the
  search may try, so "number of programs that fit" is countable.

Whether the DSL helps is measured by comparison with other program families searched on the same
build and check sets: plain Python, a typed rule table, a learned model. The measures are
check-set accuracy, program size, and whether a person can read and edit the result. Language gaps
show up directly: in the pilot the correct TD-P195 process could not be written because DSL v0.2
cannot multiply or condition a probability, and no allowed program survived ten check cases.

## 7. First milestone

**One task with repeated decisions per actor, checked on withheld decisions.**

- **Data:** choose one Psych-101 experiment. Its transcripts record many trials per participant.
- **Split:** within each participant, the first half of trials forms the build set and the second
  half the check set. The split is fixed before any program is written.
- **Before searching, declare:**
  - the frozen rule library and supplied preference sources;
  - the program family, composition limits and finite parameter choices;
  - the pass level against the two baselines;
  - the number of participants.
- **Report:**
  - check-set accuracy per participant and overall;
  - both baselines;
  - how many programs fit each build set;
  - program sizes;
  - the language gaps met.

Literature cases (the three books, inventory v0.6) serve as a library of concepts and rules and as
variation-based checks of the language (§3, third row). Universal literature coverage is not a
prerequisite. No sample size or pass level is fixed by this foundation; the round fixes them in
advance.

## 8. Versions and boundaries

- **Sources:** the source scope remains `local-literature-v1` for the literature. Psych-101 is
  already stored locally under `corpus/psych-101`, with its own verified manifest. A round that uses
  it names that manifest as its data source.
- **Pinning:** foundation, source scope, data manifest and DSL version are pinned separately.
- **Earlier work keeps its own rules:** v2.2 does not change DSL v0.2, R01, the chapter probes, the
  evaluation pilot or the evaluation protocol v1.0, or their verdicts.
- **Architecture:** the generator may be an LLM, an enumerative search or a person; the choice is
  open. The DSL runtime executes the program; results are compared mechanically.
- **Still open:**
  - how to count program size across definitions;
  - which Psych-101 experiment to start with;
  - how to handle choices recorded with noise or inconsistency.

See the [rule-source clarification and apartment example](design/foundation/v2.2/RULE-SOURCES.md),
the [release manifest](design/foundation/v2.2/MANIFEST.json) and the
[version register](design/foundation/README.md).
