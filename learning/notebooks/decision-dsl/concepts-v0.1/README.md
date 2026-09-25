# Concepts and operations in executable DSL

**Historical v0.1 snapshots.** The same four samples now have compact
[v0.2 representations and operations](../concepts-v0.2/README.md).

Four independent notebooks turn familiar examples into complete, editable programs in
the shared **concepts-v0.1 candidate**. Each runs its displayed DSL through the actual
parser/evaluator, shows intermediate results and a meaningful failure, and ends with
a source-based representation review. The examples are theoretical controls, not
empirical measurements or an admitted ontology.

| Notebook | Example | Operations and distinction |
| --- | --- | --- |
| [01 · Color regions](01_color_regions.ipynb) | Red surfaces near the hue-circle seam; missing saturation | Declare dimensions/domains; assess property and class membership; circular distance; refine an attributed partial description |
| [02 · Fruit similarity](02_fruit_similarity.ipynb) | Apple, tomato, and date; an atypical apple | Compare to a prototype; change domain salience; preserve membership, typicality, and observation as different claims |
| [03 · Concept composition](03_concept_composition.ipynb) | Green banana template and imagined purple variant | Intersection, exact union, whole-domain projection, and subset with a counterexample |
| [04 · Bird expectations](04_birds_expectations.ipynb) | Bird identified as a penguin; direct evidence of inability to fly | Lexical inclusion, defeasible expectation, specificity, evidence refinement, and conflicting observations |

Use **SolveIt (GPT-5.6)** and **Restart Kernel and Run All**. The notebooks require the
checkout, Racket, and the installed Python notebook environment with matplotlib.
Outputs are saved; execution is offline. Empty native `%prompt` cells do not call a
model. Populated questions are user-triggered and require the SolveIt JupyterLab
extension and configured backend; no live model connection was tested for this release.

Edit the displayed DSL cell and rerun from it downward. Counterfactual cells operate on
that live text, not a hidden copy. The adjacent `.concept` files are the original
specimens used when authoring the notebooks. Rebuilding the notebooks replaces their
authored content, so preserve personal notebook edits before running the builder.

The [grammar and operation contracts](../../../../lib/representation/concepts-v0.1/GRAMMAR.md)
define the shared candidate. Racket [core.rkt](../../../../lib/representation/concepts-v0.1/core.rkt)
provides the parser and evaluator; the Python helper only transports and presents results.
All four examples use the same implementation. Choice-r10 and R01 are unchanged.

```bash
raco test lib/representation/concepts-v0.1/tests.rkt
python3 data_processing/notebooks/build_concept_showcases.py --execute
```

The [source notes](../../../reference/Concept%20operations/SOURCE-NOTES.md) explain why
these examples were selected and what was added to make them executable. The preceding
[conceptual foundation notebook](../02_conceptual_foundation.ipynb) remains a pre-grammar
design snapshot. This candidate implements only the subset taught here: finite unions of
boxes, explicit point metrics, region composition, attributed taxonomy, and explicit
defaults. Relational regions such as reserve ≥ reference, full fuzzy models, general
coordinate inapplicability, learned correlations, analogy, and a decision resolver are
not implemented by this candidate.
