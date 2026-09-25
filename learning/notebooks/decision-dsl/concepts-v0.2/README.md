# Concept representation and operations

The current whole-language notebooks are in [decision-v0.2](../decision-v0.2/README.md).
These concept-only notebooks preserve the preceding runtime snapshot.

**concepts-v0.2 · 20 September 2026.** Each notebook contains a short case description,
the editable concept representation, and executable operations with their results.
The original four samples now use v0.2 operation accounts.

| Migrated sample | Operations |
| --- | --- |
| [Color regions](06_color_regions.ipynb) | Assess a property, compare colors, refine partial information. |
| [Fruit similarity](07_fruit_similarity.ipynb) | Change comparison salience; distinguish similarity, membership and expectations. |
| [Concept composition](08_concept_composition.ipynb) | Intersect, union, project and test subset with counterexamples. |
| [Bird expectations](09_bird_expectations.ipynb) | Follow category inclusion, specialize defaults, refine observations and retain conflicts. |

| Further v0.2 example | Operations |
| --- | --- |
| [Hue](01_hue_operations.ipynb) | Circular gap, rotation, ambiguous midpoint and applicability. |
| [Temperature](02_affine_temperature.ipynb) | Difference, shift, interpolation and unit conversion. |
| [Volume](03_volume_process.ipynb) | Conditional conservation and an explicitly unimplemented height prediction. |
| [Apples](04_apple_expectations.ipynb) | Derive and defeat an expectation through an attributed association. |
| [Contextual properties](05_contextual_properties.ipynb) | Generate a property from a relation, assess it and refine knowledge. |

Use **SolveIt (GPT-5.6)** and restart/run all. Racket and the installed Python notebook
environment are required. Execution is offline; all outputs are saved. Edit the
representation or operations and rerun from the changed cell. `%%racket` reads the
visible representation; `%%concept_ops` appends the visible operation forms and runs
that model through the same Racket evaluator. It does not reload a hidden specimen.
The one-line setup verifies dependency digests stored in notebook metadata.

The examples are authored theoretical controls. Source boundaries appear briefly in
each notebook; [source reviews](../../../../design/concepts-v0.2/NOTEBOOK-REVIEWS.md)
and [grammar/contracts](../../../../lib/representation/concepts-v0.2/GRAMMAR.md) contain
the supporting details. Earlier 0.1 notebooks remain historical comparison snapshots.

SolveIt dialogue remains available if wanted: insert a native `%prompt` or `%%prompt`
question and use `%context` to inspect the preceding live text. No question is submitted
by these notebooks. Browser/live backend operation has not been tested.

Checks and rebuild (rebuilding overwrites notebook edits):

```bash
raco test lib/representation/concepts-v0.2/tests.rkt lib/representation/concepts-v0.2/sample-tests.rkt
python data_processing/notebooks/build_concept_operations.py --execute
```
