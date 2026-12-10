---
name: decision-trace-compare
description: >-
  Steps 6–7 of the historical decision pipeline (functional-v0.1): run a program's search, read every chain of rule firings to
  each option, check each chain against the person's statement of the choice, trace each fact on each chain to the
  person's words, and report what the chains rest on — evidence, hypotheses, or nothing (blocked, with what was
  needed). Use for legacy program execution and source-to-chain tracing;
  new phase-gated discovery review uses decision-evaluation-stage.
metadata:
  version: "1.1"
---

# Search and trace back (pipeline steps 6–7)

Part of `decision-pipeline`.

For new discovery follow [decision-evaluation-stage](../decision-evaluation-stage/SKILL.md).
Reuse the evidence/dependency tracing here under its phase and split boundaries. The Racket
`prediction` below is selected among choice-consistent chains and measures reconstruction.
The JSON backend preserves proof DAGs and rivals; neither representation licenses independent
prediction, and a matching target alone does not pass explanation review.

## Step 6: search (runtime)

```sh
racket lib/representation/functional-v0.5/run.rkt < program.dsl
```

The output JSON has:
- `chains`: every chain of firings ending in a choice. Each has:
  - `steps`: the rule, what it used, and what it added or chose;
  - `facts`: the facts used, with the source's words and evidence ids;
  - `person_facts`: how many facts about the person it uses;
  - `assumes`: the hypotheses it needs true or false;
  - `status`: `consistent`, `contradicts the statement`, or `conflicts with an approval` (with `conflicts` saying
    which fact contradicts which approval);
  - `kind`: `support` (a rule chose the option for a reason) or `elimination` (the other options were ruled out),
    and `variants`: how many reorderings of the same path were collapsed into it.
- `eliminations`: how each ruled-out option was ruled out. These rules shape the result but never appear in a
  chain to the choice that remains.
- `blocked_rules`: the rules that could not fire because something about the person is unknown, and what each one
  needed.
- `binding_statement`: the latest statement of the choice, and `consistent_chains`: how many chains agree with it.
- `prediction`: the policy's answer among consistent chains, or none with the reason: a tie, no chain, or no chain
  agreeing with the statement.

## Step 7: trace back and report

Per decision:
1. **Does any chain reach an option?** If not, `blocked_rules` names what was missing: an unknown fact, or a gap the
   library could not carry.
2. **Chains per option, with their facts.** Trace each fact through its function (in the record) to the evidence
   item and its exact words.
3. **The statement.**
   - A chain that contradicts the binding statement has failed and does not count.
   - If some chain agrees, the library **explains** the statement: name the chain and what it rests on.
   - If none agrees, the decision is **unexplained by the library**. That is a finding, not an error to patch.
4. **Rival chains.** If consistent chains reach different options, name what separates them: different facts, or
   opposite assumptions about a hypothesis.
5. **Eliminations.** Say which rules removed which options. A rule that only eliminates never shows up in the
   chains, so count it from `eliminations`.
6. **Unused facts.** A fact that appears in no chain is not an error: it may be one no rule reads yet. A function
   that favours an option, whose facts appear in no chain and which has no gap, points to a missing rule.

Across decisions, report:
- how many decisions reach an option;
- how many have a statement, and how many of those are explained;
- the rules used, both in chains and in eliminations, and those used nowhere;
- the gaps and blocked needs that recur. These are the input to library maintenance (`decision-library-update`).

If a result looks wrong, check the representation first: facts joined across sentences, a question recorded as a
statement, or a fact attached to the wrong thing. Only then question the rules or the policy.

None of this needs an outcome. Compare with what people actually did only after the programs are frozen, and report
that separately.
