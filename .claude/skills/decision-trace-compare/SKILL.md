---
name: decision-trace-compare
description: >-
  Steps 6–7 of the decision pipeline: execute a DecisionDSL program, find the paths to every option, and trace
  each fact on each path back through its function to the evidence — reporting which paths rest on evidence, which
  on hypotheses, gaps or no function, and whether each what-if behaves as the functional account expects. Use
  after a program is generated, or when asked to "run and compare", "check provenance", or "trace it back".
---

# Execute and compare with the evidence (pipeline steps 6–7)

Part of `decision-pipeline`. Input: a complete record (see `decision-pipeline`). Output: the record's `paths`,
`provenance` and `whatif_results`.

## Step 6: execute (runtime)

```sh
racket lib/representation/search-v0.4/run.rkt < program.dsl                 # the prediction
( cat program.dsl; echo "(explain NAME (observed OPTION))" ) | racket …/run.rkt   # paths, once per option
```

A path is an evaluated candidate with status `answers`. Its `uses` list names the facts it read, in the form
`the FIELD of person = VALUE`. Run `explain` for **every** option, not only the predicted one.

## Step 7: compare

For every path, label each fact in its `uses` by where it came from:

| label | when |
|---|---|
| `evidence` | the fact is set by a function with status `supported`, and cites an `E` item |
| `hypothesis` | the function is a `hypothesis` |
| `gap` | the function that set the fact has a gap whose `field` is that fact |
| `no function` | the fact is in `unassigned_facts` |
| `aggregate` | the fact is not about the person (for example, the group rate) |

A path's label is its weakest fact's label, in the order `evidence` < `hypothesis` < `gap` < `no function`.

Report, per decision:
1. **Paths per option, with labels.** For example, "give nothing: 3 paths (evidence, hypothesis, gap); donate:
   2 paths (evidence, aggregate)".
2. **Unimplemented functions:** functions that favour an option but appear on no path to that option. The person's
   most explicit statement having no path is a finding in its own right.
3. **The predicted path's label.** A prediction carried by a `gap` or `no function` path rests on an assumption,
   not on the evidence.
4. **What-ifs:** for each what-if, change the one fact, run again, and compare the answer with `expect`. File each
   disagreement as one of:
   - **translation error:** the functional account and the evidence support `expect`, but a fact or the `try`
     order was written wrong;
   - **expressiveness gap:** the account needs something the vocabulary, library or grammar cannot say (it
     should already be in `gaps`; if not, add it);
   - **ambiguous account:** the functional spec admits both answers (a "not settled" relation).

Across decisions, report counts: paths by label, predictions by label, gaps by kind, unimplemented functions, and
what-if agreement. These counts need no outcome.

**Only after the programs are frozen** is the prediction compared with what the person actually did. Report that
separately from everything above.
