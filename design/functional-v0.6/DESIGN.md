# functional-v0.6: concepts, rules, and discovery through failure

2026-10-02. From Norman's "DecisionDSL: Concept and Reasoning Rule Discovery Architecture" (pasted 2026-10-02; the
paste ends partway through its §17, "Conclusion accuracy is not enough"). He said: "Make it v0.6, which is quite
different from previous versions."

His answers before building:
- the 4814 walk-through is the idea;
- support / oppose / outweigh rules are **not seeded**: the discovery engine may propose them, if they repair
  failures and are reused;
- candidate concepts come from **enumerative search** over primitives, not from the LLM.

## 1. The problem

Observed context → **? reasoning process ?** → observed conclusion. The first milestone, as the paste states it:

> Construct at least one plausible, executable, reusable reasoning program that transforms the observed context into
> the observed conclusion.

The paste also separates outcome correctness from reasoning-process plausibility. A program that reaches the stated
choice is not thereby the person's reasoning.

## 2. Three layers, and a loop

| layer | what it holds | who writes it |
|---|---|---|
| observations | what the evidence states, in kinds: event, state, belief, preference, habit, goal, relation, action, statement (the choice, judgments, reasons, claims), with words and turn | the LLM (extraction), and nothing else |
| concepts | executable functions over observations and other concepts: what reasoning-relevant property can be computed | the concept library; new ones come from the discovery engine |
| rules | how observations, concepts and reasoning states produce new states, and finally a choice | the rule library; new or extended ones come from the discovery engine |

The loop:

```text
observations ─▶ concepts ─▶ rules ─▶ search ─▶ chains ─▶ compare with the stated choice
                                                              │
                                     match: keep, rank the strongest
                                     failure ─▶ discovery engine:
                                        1. another combination of existing rules (the search already does this)
                                        2. a different composition of existing rules
                                        3. an existing rule, minimally extended (one condition relaxed)
                                        4. a new concept: a small function over the observations that supplies a
                                           premise some existing rule is missing
                                     ─▶ score across all cases ─▶ accept or reject ─▶ search again
```

The principle carried over from AI-Newton: **a concept is not invented on its own. It exists because it lets an
existing, or minimally changed, rule reconstruct a decision, and because it does so in more than one case.**

## 3. How each layer is built here

**Observations (the semantic data store).**
- One store per decision, holding everything the evidence states, at its turn. This is richer than a v0.5 program:
  the store keeps what no current rule reads, because discovery searches over it.
- Norman's rule "anything in the program should be usable by chains" applies to the **program**. A concept or rule
  enters the program only when the search can use it, and the store is what the search draws from.
- The vocabulary is controlled. It starts from the v0.5 predicates, and a new observation predicate is added only
  when none fits. It is named generally, so it can recur across cases. Without a shared vocabulary, nothing can be
  reused.

**Concepts.**
- A concept is `(concept NAME (says "...") (when ...) (then (add (NAME ...))))`. Its body is a composition of
  primitives over observations and other concepts:
  - `and` (conjunction);
  - `exists` (a pattern);
  - `no` (absence);
  - `before` (turn order);
  - `same` (shared arguments).
- Concepts are relational (true or false of their arguments), not numeric.
- A concept may read a statement observation (a judgment, a claim, the other side's choice). It never reads the
  person's own choice, because that is the conclusion being explained.

**Rules.** These are the v0.5 rules, which read concepts as well as observations. No support, oppose or outweigh
rules are seeded.

**Search.** This is the v0.5 runtime: chains, statements as constraints, and the strongest chains.

## 4. The discovery engine

- **Failure:** no chain agrees with the person's stated choice.
- **Stage 3 (rule extension):** for each rule whose conclusion leads to the stated choice, drop one of its conditions
  and see whether a chain now reaches the choice.
- **Stage 4 (concept discovery):** for each rule that would reach the choice, take the premise that is missing in this
  case. Then enumerate candidate concepts that would supply it. A candidate is a conjunction of 1 to 3 observation
  patterns from the case, generalized: constants become variables wherever two patterns share them. A `before` order
  is optional.
- **Scoring:** every candidate is run on **all** the cases:

  | measure | what it counts |
  |---|---|
  | explanatory gain | failures it repairs |
  | breakage | cases where a chain it enables contradicts the stated choice |
  | reuse | cases where it holds at all |
  | compression | patterns it replaces |
  | complexity | number of conditions |
  | redundancy | it holds in exactly the cases an existing concept holds in |

  Weights are experimental. Acceptance needs gain of at least 1, reuse in at least 3 cases, and no breakage, and the
  accepted concepts and rules are listed for Norman's review.

## 5. What is built, and where

- Runtime: `lib/representation/functional-v0.6/`.
- Data and notebooks: `learning/notebooks/decision-dsl/functional-v0.6/`.
- The 20 PersuasionForGood conversations are the first cases, with the evidence and functions of the earlier steps.
  Observations are extracted afresh into the store.

## 6. From the AI-Newton paper (arXiv:2504.01538; review in learning/reference/ai-newton-review/REVIEW.md)

1. **Two levels.**
   - A *case program* reconstructs one decision, like AI-Newton's specific law.
   - A *library rule* is proposed only when the same case-level pattern reconstructs several decisions, like its
     general law.
2. **Rule extension adds as well as relaxes.** AI-Newton's plausible reasoning restores a general law that fails by
   **adding a term**: kinetic-energy conservation plus an elastic potential. Stage 3 therefore tries both:
   - dropping one condition;
   - adding one alternative condition from the case's observations.
3. **Two sources of concepts.**
   - Repairing a failure, as in Norman's §12.
   - Compressing a pattern that recurs across case programs, like AI-Newton's "conserved quantity becomes a concept".
4. **Concepts about a person record how they are observed**, as AI-Newton's intrinsic concepts (mass) record their
   measurement procedure, so the same concept is recovered the same way in each case.
5. **Equivalent concepts are merged, and the equivalence is reported.** Two concepts found by different routes that
   hold in exactly the same cases are one concept (cf. inertial and gravitational mass).
6. **Simplest first.**
   - Work on the failed decisions with the fewest observations first.
   - Enumerate concepts of size 1, then 2, then 3, raising the bound only when nothing is found (cf. era control).

What does **not** transfer:
- controlled-variable analysis, because a decision cannot be re-run;
- a numeric noise model;
- rediscovering known laws as the test, because there is no agreed list of human reasoning rules.

Acceptance therefore rests on repairs, reuse, transfer to held-out decisions and compression.
