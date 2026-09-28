---
name: decision-functional-spec
description: >-
  Step 3 of the decision pipeline: turn a Function Evidence Matrix into a Functional Specification — the roles
  that parts of the evidence played in one person's decision (what each takes in, what it favours or blocks, how
  it relates to the others), each citing evidence ids, with no weights or mechanisms. Use after the evidence matrix
  and before choosing library rules, or when asked for "the functional spec" or "what functions were involved".
---

# Functional Specification (pipeline step 3)

Part of `decision-pipeline`. Input: the record's `evidence` and `unknown`. Output: the record's `functions`.

**Do not look at the rule library or the fact vocabulary during this step.** The functions must come from the
evidence. If they are shaped to the available rules, step 4 can no longer find gaps.

## What a function is

A function states **what some part of the decision did**, not how it was computed.

| Not a function (a factor) | A function |
|---|---|
| "money" | "needing the pay for bills limits how much can be given" |
| "enthusiasm" | "warmth toward the cause pushes toward giving" |
| "the promise" | "the promise commits the person to giving the whole payment" |

Each function:

```json
{"id": "F2", "name": "money constraint",
 "does": "needing the pay for bills limits giving",
 "favours": "give-nothing",
 "relations": "not settled against F1: the promise came after this constraint, but nothing says it went away",
 "evidence": ["E2"],
 "status": "supported"}
```

- `does`: one sentence: what it takes in (the information, a reference point if any) and what it does to the
  decision.
- `favours`: the option it pushes toward, or `null` if it acts on another function (for example, it removes an
  obstacle).
- `relations`: how it bears on other functions: overrides, is overridden by, enables, or **not settled**. Write
  "not settled" when the evidence does not decide it. Order evidence is the usual thing that settles it.
- `evidence`: the `E` ids it rests on. There must be at least one.
- `status`:
  - `supported`: the evidence states it directly;
  - `hypothesis`: the evidence admits another reading, and the other reading is named in `does` or `relations`;
  - `resolved`: it was active and later stopped mattering, as the evidence shows (for example, a
    misunderstanding cleared up). A `resolved` function still goes in the record, so step 7 can show it has no
    role.

## Checks before moving on

1. Every `verbal`, `behaviour` and `intervention` item is cited by some function, or has a one-line reason in
   the record's `notes` for having no role.
2. There are no weights, thresholds or orderings that the evidence does not give. "Price is weighted 0.4" is never
   a function.
3. Where two functions favour different options, `relations` says which wins, or says "not settled". This is where
   rival paths will come from, so do not resolve it by taste.
