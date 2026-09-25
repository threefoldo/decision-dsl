# Learn Decision DSL v0.2, one section at a time

Start with [01 · A model, a value, an operation](01_model_and_calls.ipynb).
These new notebooks explain the grammar progressively; the existing
[sample notebooks](../decision-v0.2/README.md) remain a separate collection.

Each lesson starts with an ordinary situation and explains why its distinction matters before
introducing syntax. It reads the key forms, walks an input through the operation, and explains
the result. A complete editable example makes that reasoning inspectable. You can read the
course in order, but every notebook runs independently.

To check your understanding, work through one lesson at a time:

1. Read the explanation, then answer the prediction question before looking at the operation's output.
2. Replace `?` with A, B or C in its `%%check_understanding` cell. Run it for a reason specific to
   your answer. Blank answers remain unanswered; wrong answers receive corrective feedback.
3. Run the actual DSL and compare its result with the numbered worked explanation.
4. Answer the diagnosis and transfer questions, then make the specified edit and inspect the changed result.
5. Write your own explanation in the supplied Markdown cell. Compare it with the worked answers
   and reasoning before continuing. A correct letter alone is not evidence that you can explain the mechanism.

All 42 questions have offline feedback and visible worked answers. No dialogue subscription or
model call is needed to study, run examples, or check the multiple-choice answers. Questions
refer to their stated scenarios; their feedback does not automatically change when you edit the DSL.

| Section | Notebook | The question it answers |
|---|---|---|
| 01 | [Model and calls](01_model_and_calls.ipynb) | How does a value acquire meaning and operations? |
| 02 | [Qualities and roles](02_qualities_and_roles.ipynb) | Why are positions, changes and quantities different? |
| 03 | [Domains and states](03_domains_and_states.ipynb) | How does a domain govern joint validity and applicability? |
| 04 | [Properties and evidence](04_properties_and_evidence.ipynb) | How do membership and refinement handle partial information? |
| 05 | [Region composition](05_region_composition.ipynb) | What do intersection, union and projection preserve or forget? |
| 06 | [Categories and expectations](06_categories_and_expectations.ipynb) | Why does a defeated default not remove category membership? |
| 07 | [Geometry and prototypes](07_geometry_and_prototypes.ipynb) | What determines similarity, and what does it not determine? |
| 08 | [Relations and context](08_relations_and_context.ipynb) | How does a reference value create a contextual property? |
| 09 | [Process predictions](09_process_predictions.ipynb) | When is a transformation prediction justified? |
| 10 | [Observations and records](10_observations_and_records.ipynb) | How do source coding, measurements and missingness survive interpretation? |
| 11 | [Decision content](11_decision_content.ipynb) | How do data, local content and meaningful alternatives compose? |
| 12 | [Actions, reasons and scope](12_actions_reasons_and_scope.ipynb) | How do requests, beliefs, reasons, adoption and occurrence differ? |
| 13 | [Uncertainty and probability](13_uncertainty_and_probability.ipynb) | What distinguishes support, probability and valuation? |
| 14 | [Policies and resolution](14_policies_and_resolution.ipynb) | How do ordered rules compute an answer and stop on unknown information? |

Use **SolveIt (GPT-5.6)** and **Shift+Enter** to run one cell at a time. **Restart & Run All**
replays the complete notebook; when studying, pause at the questions before continuing. The actual
Racket runtime executes all DSL operations. After editing the representation, rerun that cell and
the following operations. Operation cells extend the displayed model using its live source,
including unsaved edits. Save the notebook to preserve your changes and results.

Question cells are provided beside the worked reasoning and your own explanation; you can also
insert `%prompt Your question` in a code cell anywhere. Empty `%prompt` cells make no model call.
`%context` shows the live preceding
cells and text outputs that will be sent to the configured `gpt-5.6-sol` backend. If context is
unavailable, use `%solveit` and the JupyterLab command **SolveIt: Connect current notebook**.
Registration and context handling were checked without making a live model call. Worked answers
are already in the notebooks, so dialogue is optional.

This course teaches the existing [grammar](../../../../lib/representation/decision-v0.2/GRAMMAR.md)
and its main compositions, rather than reproducing the complete
[operator reference](../../../../lib/representation/decision-v0.2/CONTENT.md). For example, the
attribute-association form of `concept` also appears in the existing
[apple operations notebook](../decision-v0.2/04_apple_expectations.ipynb). The lesson examples are
authored controls except for the clearly marked three-field GSS excerpt in section 10. They do
not constitute independent validation of psychological models or recovered human reasoning.

The grammar and existing samples were not changed. Runtime and source dependencies are pinned
in each notebook's metadata. Rebuilding uses
`data_processing/notebooks/build_grammar_lessons.py --execute`; `--lesson 03` selects one lesson.
Regeneration overwrites edits to generated lessons, so it is unnecessary for ordinary use.

Validation details are recorded in [VALIDATION.md](VALIDATION.md). Execution checks the runtime
examples and feedback behavior; it does not establish that a reader has understood the lesson.
