# Decision DSL: searching for a reasoning path under uncertainty

**Foundation version: 2.4 — adopted September 25, 2026.**
Supersedes [v2.3](FOUNDATION-v2.3.md) for new work. It keeps:
- the scope of v2.3: the DSL is for uncertainty, and exact numerical problems go to Racket;
- the task of [v2.0](FOUNDATION-v2.0.md): work backward from context and choice to a program;
- the rule of [v2.2](FOUNDATION-v2.2.md): rules come from a library and are never invented.

It replaces v2.3's central operation. **The main reasoning task is search, not estimation.**
Earlier snapshots are unchanged. The implementation remains DSL v0.2, which does not yet support
what this foundation requires (§7).

## 1. Scope

If a problem can be stated exactly in numbers, write it in Racket. The DSL is for decisions stated
with uncertainty and vague terms: "a cheap car", "a safe phone", "don't spend too much". Several
choices are reasonable there, and none is provably best.

## 2. The task

Given a decision's context and the person's choice, the program **searches the problem space for a
combination that already exists in it** and leads from the context to the choice. The problem
space contains:

| Part | Examples |
|---|---|
| **This person's information** | What they said, their profile, their history, their other choices |
| **Group and population information** | What people like them do, and typical values in their group |
| **Rules** | The library of reasoning rules: the three books and common decision rules |
| **Options** | The alternatives and their properties |

Nothing is invented and nothing is guessed directly. A combination that meets every constraint
and reaches the choice is a good answer: one reasonable path, not a claim about the person's
actual thoughts.

## 3. Search, not estimation

Take **"I need a cheap car."**

| | Estimation (v2.3) | Search (v2.4) |
|---|---|---|
| What happens to "cheap" | A value is picked for it: "cheap ≈ under \$20k, the average car price" | Its meaning is looked for in the person's information, their group's information and the rules |
| Where the value comes from | One general figure | The combination of facts and rules that satisfies all constraints |
| Output | A number | A path: which facts, which rules, which options survive, and why the others failed |
| When nothing fits | The guess is used anyway | The search reports that no path exists, and which constraint blocks it |

A population figure can still enter. It enters as a **fact found during the search**, such as
what households like this one usually pay, together with the rule that uses it. It is never a free
guess.

## 4. Worked example

All figures here are illustrative, not data.

**Context.** "I need a cheap car to get to work. We have two kids."
- **Profile:** household income \$50–60k.
- **Group information:** households in that income bracket who bought a car last year mostly bought
  used cars, typical price paid \$14k.
- **Rules in the library:**
  - R1 "cheap" means below the typical price paid by the person's reference group;
  - R2 the car must seat the household;
  - R3 for a daily commute, running cost matters.

**Options.**

| Car | Price | Seats | Running cost |
|---|---|---|---|
| A new SUV | \$38k | 7 | high |
| B used minivan | \$12k | 7 | high |
| C used compact | \$9k | 5 | low |
| D used sedan | \$15k | 5 | medium |

**She chose C.** The search:

1. **Person first.** Her own words give no amount for "cheap", so the search moves on to the group.
2. **Group.** Typical price \$14k, applied through R1: A and D are not cheap for her.
3. **R2.** Four people: B and C both seat them.
4. **R3.** Daily commute: C has the lower running cost.
5. **Result.** The path {income bracket → group price fact → R1, household size → R2, commute → R3}
   reaches C. It is a good answer.

**If she had chosen A (\$38k).** No combination in this space passes R1, so the search reports
that the choice is not explained by this space. The missing piece is named: some other meaning
of "cheap", such as a low monthly payment, or a fact such as a large trade-in. The estimation
approach would have used "under \$20k" and, just as unhelpfully, failed without saying why.

The record of the search is the reasoning: what was tried, in which order, and which constraint
rejected each alternative.

## 5. How the search is conducted and recorded

1. **Most specific information first:** the person, then their group, then the general population
   and general rules. A more specific fact overrides a general one.
2. **Constraints come from the context:** stated needs, stated limits, the meaning rules for vague
   terms, and the options' properties. A combination must satisfy all of them.
3. **Every step is recorded:**
   - which facts and rules were consulted;
   - which combinations were tried;
   - which constraint rejected each one;
   - which combination reached the choice.
4. **A new fact reruns the search.** The trace shows which steps and results changed.
5. **Several paths may reach the same choice.** Any one is a good answer. The others are kept for
   comparison.

## 6. What makes one answer better than another

The gate comes first: a combination from the problem space satisfies every constraint and reaches
the choice. Among answers that pass:

1. **Specificity:** the path uses this person's information where it exists, rather than group or
   general information.
2. **Coverage:** it uses what the person said, and drops no stated need or limit.
3. **Rule fit:** each rule is applied to the kind of fact it is about. Rules that ignore every
   difference between the options (for example "go with your gut") do not count.
4. **Economy:** fewer facts and rules for the same result.
5. **Correctability:** a new fact reruns the search cleanly and the change is traced.

**"No path found" is a valid result.** It is reported with the constraint that blocks every path
and the kind of fact or rule that is missing.

## 7. What the language needs

DSL v0.2 was run on "I like iPhone because it's safe, but I don't want to spend too much"
(`design/foundation/v2.3/phone-v0.2.dsl`, 2026-09-25). It keeps the belief and the reasons for and
against, but reaches no choice. For search, the language needs:

- **A problem space:** person facts, group and population facts, library rules with the
  conditions under which they apply, and options. Each has a source and a scope.
- **Vague terms as constraints to resolve:** "cheap" as "below the reference group's typical
  price", to be satisfied by the search, not as an unknown number that stops execution.
- **A search operation:**
  - enumerate combinations in the declared order;
  - check every constraint;
  - return the paths that reach the choice, or the blocking constraints;
  - record the whole trace.
- **Reasons for and against in combination:** rules that weigh them, not only compare numbers.
- **Rerun on a new fact** with a traced difference.

None of these exists in v0.2. They are the first language work under this foundation. The
[evaluation pilot](design/evaluation-pilot/v0.1/PILOT-REPORT.md) found related gaps: a group cannot
choose, a policy must end in a choice, and assumptions live only in strings.

## 8. Material and boundaries

- **Material:** decisions with vague terms, a known choice, and information about the person and
  their group. Candidates already in the repository:
  - the R01 survey profiles (`corpus/decision-v0.2`), which hold person facts inside a surveyed
    population;
  - Psych-101 transcripts;
  - qualitative book cases.
- **Literature:** `local-literature-v1` supplies the rule library. Its inventories (v0.6) are a
  source of rules and cases, not a coverage target.
- **Pinning:** foundation, source scope, data and DSL versions are pinned separately.
- **Earlier work:** v2.4 does not change DSL v0.2, R01, the chapter probes, the evaluation pilot,
  protocol v1.0, or their verdicts.
- **Still open:**
  - how large a search may be, and how to report its cost;
  - which group information is admissible, and how "people like this person" is defined;
  - the first rule library;
  - the first case set.

See the [change rationale](design/foundation/v2.4/CHANGES.md) and the
[version register](design/foundation/README.md).
