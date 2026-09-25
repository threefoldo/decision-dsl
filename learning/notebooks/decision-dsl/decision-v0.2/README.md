# Decision DSL v0.2 notebooks

For a progressive explanation of the language, use the new
[grammar course](../grammar-v0.2/README.md). This directory contains the compact worked samples.

All 13 notebooks use the current [whole-language grammar](../../../../lib/representation/decision-v0.2/GRAMMAR.md).
Each has six cells: a short case description, setup, representation, and operations with saved
results. Use **SolveIt (GPT-5.6)** and Run All. Edit the visible DSL and rerun from the representation
cell; operations use the live cell source, including unsaved edits. No model call is required.

Start with the new decision examples:

| Notebook | Essential distinction |
|---|---|
| [10 · Survey profile](10_survey_profile.ipynb) | Category coding, ordinal operations, missingness, meaningful answers, unknown policy |
| [11 · SATFIN policy](11_satfin_policy.ipynb) | Domain judgments compose into an explicit hypothetical resolver |
| [12 · Action scope](12_action_scope.ipynb) | Directives, beliefs, commitments and occurrences preserve different roles and scopes |
| [13 · Typed uncertainty](13_typed_uncertainty.ipynb) | Quality identity and unit conversion apply inside decision arithmetic and distributions |

The original concept examples now use the same runtime:

| Notebook | Essential operations |
|---|---|
| [01 · Hue](01_hue_operations.ipynb) | Gap, rotation, midpoint, applicability |
| [02 · Temperature](02_affine_temperature.ipynb) | Position/change, conversion, difference, shift |
| [03 · Volume](03_volume_process.ipynb) | Conversion and conditional process prediction |
| [04 · Apples](04_apple_expectations.ipynb) | Expectation and observation |
| [05 · Reserves](05_contextual_properties.ipynb) | Context specialization, assessment, refinement |
| [06 · Color](06_color_regions.ipynb) | Regions, partial observations, distance |
| [07 · Fruit](07_fruit_similarity.ipynb) | Similarity, attribution, characteristic expectation |
| [08 · Composition](08_concept_composition.ipynb) | Intersection, union, projection, subset |
| [09 · Birds](09_bird_expectations.ipynb) | Category inclusion, default specificity, conflicting evidence |

Notebook 10 shows a two-field excerpt. The [complete migrated samples](../../../../corpus/decision-v0.2/README.md)
contain every field of all 30 source profiles. Notebook 11 preserves the existing authored hypothesis;
its result is not evidence of the respondent's actual reasoning. The other decision controls are
authored semantic checks. Reviews, source boundaries and validation details are in the
[integration review](../../../../design/decision-v0.2/REVIEW.md).

The concept-only v0.2, concept v0.1, and r10 notebooks remain historical snapshots. Current notebook
dependencies are hashed in metadata. Regeneration uses
`data_processing/notebooks/build_decision_operations.py --execute` and overwrites notebook edits;
ordinary use does not require regeneration.
