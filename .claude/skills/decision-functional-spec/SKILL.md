---
name: decision-functional-spec
description: >-
  Step 3 of the historical seven-step decision pipeline: turn an evidence matrix into a functional specification — the roles that parts of
  the evidence played in one person's decision (what each takes in, what it favours or blocks, how it relates to
  the others), each citing evidence ids, with no weights or mechanisms. Written without the rule library. Use after
  a legacy evidence matrix or when explicitly reviewing source roles; executable concept synthesis uses decision-concept-stage.
metadata:
  version: "1.1"
---

# Functional specification (pipeline step 3)

Part of `decision-pipeline`. Input: the record's `evidence` and `unknown`. Output: the record's `functions`.

This produces an interpretation of evidence roles. New discovery uses
[decision-concept-stage](../decision-concept-stage/SKILL.md) to generate and evaluate executable
concept bodies before independent representation review; prose roles do not supply those bodies.

**Do not look at the rule library or its predicates during this step.** The functions must come from the
evidence. If they are shaped to the rules on offer, step 4 can no longer find what the library lacks.

## What a function is

A function states **what some part of the decision did**, not how it was computed and not which factor was
involved.

| Not a function (a factor) | A function |
|---|---|
| "money" | "needing the savings for rent means they cannot go toward the car" |
| "enthusiasm" | "liking the team pushes toward accepting the offer" |
| "the commute" | "a two-hour commute rules the offer out, as long as no remote work is offered" |
| "trust" | "believing the organization uses help well gives a reason to volunteer there" |

Each function:

```json
{"id": "F2", "name": "savings needed for rent",
 "does": "needing the savings for rent means they cannot pay for the larger car",
 "favours": "smaller-car",
 "relations": "not settled against F1: liking the larger car came later, but nothing says the rent need went away",
 "evidence": ["E6"],
 "status": "supported"}
```

- `does`: one sentence: what it takes in (the information, and a reference point if any) and what it does to the
  decision.
- `favours`: the option it pushes toward. Use `null` when it favours no option: it acts on another function, or it
  is a fact about the person that bears on the decision without pushing it, such as how they would pay or what
  they asked about.
- `relations`: how it bears on other functions: overrides, is overridden by, enables, or **not settled**. Write
  "not settled" when the evidence does not decide it. Order evidence is the usual thing that settles it.
- `evidence`: the `E` ids it rests on. There must be at least one.
- `status`:
  - `supported`: the evidence states it directly;
  - `hypothesis`: the evidence admits another reading; name it in `does` or `relations`;
  - `resolved`: it was active and later stopped mattering, as the evidence shows (for example, a question that was
    answered). A `resolved` function still goes in the record.

## Checks before moving on

1. Every `verbal`, `behaviour` and `intervention` item is cited by some function, or has a one-line reason in the
   record's `notes` for having no role.
2. There are no weights, thresholds or orderings the evidence does not give. "Price is weighted 0.4" is never a
   function.
3. Where two functions favour different options, `relations` says which wins, or says "not settled". Do not settle
   it by taste: this is where rival chains come from.
4. A question, an expression of interest, or a condition is a function of its own (considering, wanting to know,
   making it depend on something). It is not a commitment to an option.
