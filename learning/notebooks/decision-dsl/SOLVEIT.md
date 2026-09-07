# SolveIt dialogue and generated-cell design

These notebooks use the SolveIt principle that **place determines context**: a question receives
every saved cell above it, in notebook order.

## Two independent choices

A `prompt` is an interaction role: it asks the assistant to produce something. `code`, `markdown`,
and `raw` are notebook cell types: they determine how the response is represented. These concepts
must not be collapsed into one cell taxonomy.

The notebook roles are:

| Role | Notebook representation | Purpose |
|---|---|---|
| code | ordinary executable cell | Run the Racket DSL and inspect results. |
| note | Markdown or `%%note` | Record an explanation, hypothesis, or interpretation. |
| raw | raw cell or `%%raw` | Preserve source material without treating it as executable code. |
| prompt | `(%%prompt "...")` in IRacket | Ask a question using all preceding cells as context. |

A prompt selects one native response cell type:

| `#:cell` | Assistant contract | Result |
|---|---|---|
| `'code` | Return executable Racket forms without a Markdown fence. | An unexecuted code cell. |
| `'markdown` | Return concise Markdown. | A rendered explanatory cell. |
| `'raw` | Return literal text without a fence. | An uninterpreted raw cell. |

The default is configurable when the notebook starts:

```racket
(solveit-init! "experiment.ipynb" #:cell 'markdown)
```

It can also be changed for later prompts or overridden once:

```racket
(solveit-default-cell! 'code)

(%%prompt
 "Write the smallest Racket expression that changes the offer and reruns this process."
 #:cell 'code)

(%%prompt
 "Explain which transition changed and why."
 #:cell 'markdown)
```

`'markdown` remains the adapter's initial default because the existing curriculum prompts ask for
predictions and explanations. Code-generating notebooks should select `'code` explicitly at setup.

## Generated-cell lifecycle

After the assistant responds, the adapter writes a generated cell immediately after the prompt in
the saved `.ipynb` file. It marks that cell with SolveIt metadata linking it to the prompt cell.
This gives reruns safe, deterministic behavior:

1. The first run inserts a managed response cell before any human-authored following cell.
2. Rerunning the same prompt replaces its managed response cell instead of adding a duplicate.
3. It never overwrites an unmarked, human-authored cell.
4. A generated code cell is deliberately left unexecuted for review.
5. The generated cell becomes context for later prompts after it is saved and visible in the
   notebook sequence.

The current Racket adapter persists the cell by updating the notebook file. Jupyter may detect that
external change without immediately adding the cell to an already-open view; reload the notebook
when instructed. Live frontend insertion would require a JupyterLab extension or comm-based UI
adapter and is separate from the context and persistence semantics.

Use `#:insert? #f` when an answer should appear only in the prompt output:

```racket
(%%prompt "Check this hypothesis without changing the notebook." #:insert? #f)
```

When `SOLVEIT_OFFLINE=1`, no assistant request is made and no cell is inserted. The adapter still
validates the prompt location, captures its context, and reports the selected target cell type.

## Required prompts

Every concept notebook must contain at least three meaningful `%%prompt` checkpoints:

1. **Prediction:** before an intervention, ask what should change and what should remain invariant.
2. **Explanation:** after execution, ask why the observed result follows from the represented
   process and trace.
3. **Transfer:** ask how the mechanism would behave in a new situation or how to construct a
   discriminating counterexample.

Framework and validation notebooks should additionally ask a **fidelity question**: which parts are
source-defined, study-estimated, operationalized, or excluded?

Example cells:

```racket
(%%prompt
 "Before I run the intervention below, which output and state fields should change? Which should be invariant, given the program above?"
 #:cell 'markdown)
```

```racket
(%%prompt
 "Explain the resulting branches from the DSL program and evaluator trace. Do not infer an unstated psychological construct."
 #:cell 'markdown)
```

```racket
(%%prompt
 "Construct the smallest new situation that would distinguish this process from the comparison process above. State the predicted action under each program."
 #:cell 'markdown)
```

## Authoring rules

- Put the prompt after all evidence it should see and before material that would reveal the answer.
- Save the notebook after editing earlier cells; the dialogue layer reads the notebook file.
- Questions should request reasoning over the actual program, state, output, and trace—not generic
  summaries that ignore notebook context.
- Generated response cells become context for later questions, so correct a mistaken response with
  a note before continuing.
- Use `%%prompt --api`, `%%prompt --cli`, or `%%prompt --local` only when the notebook's dialogue
  adapter declares that backend available.
- Do not allow a prompt answer to become validation evidence. Racket tests and native comparison
  fixtures remain authoritative.

## IRacket compatibility prerequisite

Some SolveIt-style dialogue helpers implement `%%prompt`, `%%note`, and `%%raw` as IPython magics.
IRacket does not execute those magics directly. This collection therefore provides
[`solveit.rkt`](solveit.rkt), where the same directive names are Racket procedures accepting string
content. The adapter preserves:

- the Racket kernel for DSL cells;
- the prompt role and three native response cell types;
- saved-cells-above context ordering;
- managed next-cell insertion and replacement;
- read-only access to repository sources.

Without offline mode, the assistant backend remains read-only with respect to repository sources;
only the adapter itself writes the selected generated cell into its initialized notebook.

## Design basis

This split follows two established conventions rather than introducing new cell vocabulary:

- SolveIt's interface distinguishes code, prompt, note, and raw modes, and normally returns to code
  after a prompt response.
- Jupyter notebooks already define code, Markdown, and raw as native cell types.

The Racket adapter keeps the useful part of both designs: prompt remains an operation, while its
result has an explicit native cell type. It differs from SolveIt's code-first default only for the
existing explanatory curriculum; a code-generating notebook can select `'code` in `solveit-init!`.

References:

- [A Guide to Solveit Features](https://www.fast.ai/posts/2025-11-07-solveit-features.html)
- [Jupyter Notebook file format](https://nbformat.readthedocs.io/en/latest/format_description.html)
