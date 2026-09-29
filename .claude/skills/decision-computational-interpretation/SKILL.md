---
name: decision-computational-interpretation
description: >-
  Steps 4–5 of the decision pipeline (functional-v0.1): express each function of a Functional Specification as
  facts and preferences in the shared rule library's predicates, each quoting the person's words; mark uncertain
  readings as hypotheses; put statements of the choice in targets; record a gap wherever no predicate or shared
  rule can carry a function; then assemble the program. Never writes a rule. Use after the functional spec, or when
  asked to "translate to DSL", "write the facts", or "write the program".
---

# Facts, preferences and gaps (pipeline steps 4–5)

Part of `decision-pipeline`. Inputs: the record's `evidence` and `functions`, and the shared library (for
functional-v0.1, `lib/representation/functional-v0.1/library/`). Output: the record's `facts`, `targets`, `gaps`,
and the program.

## What step 4 may write

| Write | Never write |
|---|---|
| facts about the people, in the library's **person** predicates | a rule, a meaning, or an order of rules |
| preferences, such as `(values person GOAL)`, which are person facts too | a derived fact such as `(ruled-out …)` or `(not-free …)`: only rules conclude those |
| hypotheses: a fact that is one reading among several, with the other reading named | the person's statement of their choice as a fact |
| targets: the person's statements of their choice | a fact the words do not state, to make a chain work |
| gaps: a function that no predicate or shared rule can carry | |

Rules are functional and shared. A rule for this one person would say what they did and explain nothing, and it
could never be shared. So step 4 only describes the situation, in the library's terms. The runtime's search then
decides what follows from it.

## Step 4: each function as facts

Read the library's predicate declarations (`(predicate NAME ARITY person|world|derived (says "..."))`) and its
rules. For every function in the specification:

1. **Find the person predicates that state what the function takes in.** For example, "needing the task pay to
   make ends meet" → `(needed-for task-pay essentials)`.
2. **Write each fact** with the one evidence item whose exact words support it:
   `{"atom": "(needed-for task-pay essentials)", "function": "F2", "evidence": "E6", "hypothesis": null}`.
   - Use `person` for the decision-maker. Other people get plain names, such as `persuader`.
   - Use the task's names for the options and resources, as the task instructions give them. Use the
     library's constants (`essentials`, `nothing`) where it has them.
   - A fact about someone else, such as `(takes persuader donate-a-little)`, quotes that person's words and
     records `"speaker"`.
3. **Each sentence stands on its own.** Write a fact about the decision's options only when the sentence itself is
   about this choice. A sentence about another occasion, recipient or way of paying is not a fact about these
   options, even when it follows a statement about them. Do not join two sentences into one fact unless the words
   join them. (Pilot 03, 17221: "Is $2 ok?" and then "I will use a money order this time" are independent. The
   second one is not a postponement of the $2.)
4. **Attach the fact to the right thing.** Check that the fact matches what the rules' conditions actually read.
   Bills tied to a weekly paycheck are `(needed-for weekly-paycheck essentials)`, not `(needed-for task-pay …)`.
   This is where v0.4 went wrong.
5. **Hypotheses.** If the words admit another reading that would change the facts, set
   `"hypothesis": "the other reading"`. The search runs with and without each hypothesis (at most 6 per
   program).
6. **Gaps.** If no person predicate can say what the function takes in, record
   `{"function": "F3", "kind": "predicate", "note": "what a predicate would need to say"}`. If facts can be
   written but no shared rule reads them toward what the function favours, record `"kind": "rule"`. Gaps are
   evidence for library maintenance. Never fill a gap by writing a rule, or by bending a fact to fit an existing
   rule.

A function that is `resolved` usually needs no facts. Write the end-of-conversation state; a doubt that was
answered is not written as a doubt.

**Targets.** A target is a **committed declaration** of what the person does about this choice: a refusal ("No
thank you"), "I will donate $1", "for today it would be $0". `{"option": "...", "evidence": "E2"}`. It comes from
the evidence items, never from a fact. The following are **not** targets. They are facts or preferences about the
person, whether or not any rule reads them:
- a question about an amount ("Is $2 ok?" means considering $2, perhaps worried it is too little);
- interest ("I would be interested");
- a condition ("If I donate ten cents, will you…?");
- how a gift would be paid ("I will use a money order").

(Norman, 2026-09-28, on pilot 03's 17221.)

## Step 5: the program

The program has the task's fixed options (with their costs and goals), the world facts the task supplies, the
facts from step 4, and the targets. It uses the shared library, and it contains no rules, no order and no steps.

```racket
(decision donation-1154
  (uses general-v1)
  (asks "...")
  (options (donate (costs task-pay) (serves helping-children-abroad)) (give-nothing (costs nothing)))
  (facts
    (fact (needed-for task-pay essentials) (words "Grinding it out to make all ends meet.") (evidence E6))
    (fact (moves-action-later person donate) (words "...") (evidence E9) (hypothesis "a request for a receipt")))
  (targets (target give-nothing (words "No thank you.") (evidence E2)))
  (answer-with most-specific-chain))
```

When code assembles the program from the record, as in the pilot, step 5 is mechanical.
