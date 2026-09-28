---
name: decision-computational-interpretation
description: >-
  Steps 4–5 of the decision pipeline: map each function in a Functional Specification to the facts and library
  rules that implement it in DecisionDSL grammar v0.4, record every gap by kind (vocabulary, rule, grammar), write
  what-ifs from the functions, then generate the program. Use after the functional spec, when asked to "translate
  to DSL", "write the program", or "map functions to rules".
---

# Computational interpretation and program (pipeline steps 4–5)

Part of `decision-pipeline`. Inputs: the record's `evidence` and `functions`, the rule library, and the fact
vocabulary. Output: the record's `interpretation`, `whatifs` and `program`.

## Step 4: map every function

Under grammar v0.4, a computational operation is **a fact with a value, plus a library rule that reads it**. A
program cannot write a rule or a reading. For each function, including `resolved` ones:

```json
{"function": "F1",
 "facts": [{"field": "enthusiasm", "value": "high", "evidence": "E5"},
           {"field": "stated-amount", "value": "unstated", "evidence": "E4"}],
 "rules": ["enthusiasm-predicts-donation"],
 "gaps":  [{"kind": "vocabulary", "field": "stated-amount",
            "note": "'whole payment' is a commitment, but `specific` requires a dollar figure, so commit-to-explicit-amount cannot carry the promise"}]}
```

- `facts`: the fact values this function sets. Each cites the one `E` item whose words justify the value.
- `rules`: the library rules that read those facts **and give the answer this function favours**. A rule reading
  the fact but favouring the other option is not an implementation of this function. It belongs to another
  function or to a gap. A rule may also read facts set by other functions; list it under the function whose
  favoured answer it gives. A function with `favours: null`, or a `resolved` one, needs no rule.
- `gaps`: where the function cannot be carried faithfully. `field` names the fact the gap concerns. A
  `vocabulary` gap always names one. `null` is only for a `rule` or `grammar` gap about no single fact, such as a
  missing relation between two functions.
  `kind` is one of:
  - `vocabulary`: no field, or no allowed value, says what the evidence says;
  - `rule`: the facts can be recorded, but no rule turns them into what the function favours, or no rule
    encodes a `relations` claim such as "F1 overrides F2";
  - `grammar`: grammar v0.4 could not express the needed rule even if the library were extended. This is a
    finding about the DSL. Name what is missing.

  A `resolved` function normally gets no facts, no rules and no gaps.

**A fact describes the person's state at the moment of decision**, which for a conversation is usually its end.
An earlier state the person withdrew (a doubt answered, a refusal reversed) stays in the evidence as an `order`
item of kind `reversal`, and its function is `resolved`. The field takes the later value, with no gap when that
value fits.

**Never close a gap by bending a fact.** If "whole payment" is not `specific` under the vocabulary's definition,
record `unstated` and a `vocabulary` gap. Do not record `specific` because the rule would then fire the way the
function says. If no value fits at all (the evidence falls between two values), record the closest value and a
`vocabulary` gap naming the field, so that step 7 labels every path through it as `gap`.

**Each field is set exactly once**, by one function or in `unassigned_facts`. Cite an `E` item whenever one
supports the value, absence values included. `evidence: null` only for an absence value with nothing to cite.

**Facts no function asked for.** The vocabulary may require every field. A field no function touches gets the
value the evidence supports, usually an absence value, in a separate list `unassigned_facts`
(`{"field", "value", "evidence", "gap"}`). Step 7 reports any path through such a fact as resting on no function.

## What-ifs (before the program)

Write the what-ifs from the **functions**, before writing the program. For each: pick a function, change one fact
it set to another allowed value, and state the choice the functional account expects. Write only what-ifs whose
answer the functions already settle, and never add, drop or reshape a function to make one possible. The what-ifs
test the functional specification, so they must not shape it. How many are settled is itself a measure; none is an
acceptable answer. A function may be used by
more than one what-if. Choose what-ifs whose expected choice the functions settle, and never one that rests on a
relation marked "not settled".

```json
{"function": "F2", "field": "money-worry", "value": "absent", "expect": "donate"}
```

The expectation comes from the functional spec, not from running rules in your head.

## Step 5: the program

Write the program in grammar v0.4 (`lib/representation/search-v0.4/GRAMMAR.md`) in the form the task
instructions give. In particular:
- facts come from `interpretation` and `unassigned_facts`; a fact citing an `E` item uses its exact words as the
  quote, and only a fact with `evidence: null` has an empty quote;
- `try` lists the rules from `interpretation`. Order them by the functions' `relations`: a function that
  overrides another has its rules listed first. Where a relation is "not settled", order by the evidence that
  bears most directly on the final act (a promise or refusal at the end over a feeling in the middle), and say so
  in the record's `notes`;
- no `reads`, `rule` or `meaning` clause may be written in the program.

The program describes the decision. The runtime's search finds the paths, and those paths are the process. Do not
try to encode a sequence of steps.
