---
name: decision-trace-compare
description: >-
  Steps 6–7 of the decision pipeline (functional-v0.1): run the program's search, read every chain of rule
  firings to each option, trace each fact on each chain to the person's words and function, and report what the
  chains rest on — evidence, hypotheses, or nothing (blocked, with what was needed) — and which chains reproduce
  the targets. Use after a program is assembled, or when asked to "run and compare", "check the chains", or "trace
  it back".
---

# Search and trace back (pipeline steps 6–7)

Part of `decision-pipeline`.

## Step 6: search (runtime)

```sh
racket lib/representation/functional-v0.1/run.rkt < program.dsl
```

The output JSON has:
- `chains`: every chain of firings ending in a choice. Each has `steps` (rule, what it used, what it added or
  chose), `facts` (the facts used, with the person's words and evidence ids), `person_facts` (how many facts
  about the person it uses), and `assumes` (the hypothesis facts it needs true or false);
- `reachable`: the number of chains per option;
- `blocked_rules`: the rules that could not fire because something about the person is unknown, and what each
  needed;
- `prediction`: the policy's answer, or none with the reason (for example a tie, or no chain);
- `targets`: for each statement of the choice, how many chains reproduce it.

## Step 7: trace back and report

Per decision:
1. **Does any chain reach any option?** If not, `blocked_rules` says what was missing: an unknown fact, or a gap
   the library could not carry.
2. **Chains per option, with their facts.** Each fact is traced through its function (in the record) to the
   evidence item and the exact words.
3. **Rival chains.** If chains reach different options, name what separates them: different facts, or opposite
   assumptions about a hypothesis.
4. **Statements.** The runtime marks each chain `consistent` or `contradicts the statement`, against the binding
   statement (the latest one). Contradicting chains fail and do not count. A decision whose statement no chain
   agrees with is unexplained by the library. That is a finding, not an error to patch.
5. **Unused functions.** A function whose facts appear in no chain, and whose record has no gap, points to a fact
   that no rule reads.

Across decisions, report:
- how many decisions reach any option, and how many reproduce their target;
- the rules that fire most, and those that never fire;
- the gaps and blocked needs that recur. **These are the input to library maintenance.**

None of this needs an outcome. Compare predictions with what people actually did only after the programs are
frozen, and report that separately.
