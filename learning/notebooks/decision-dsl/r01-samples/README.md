# R01 verification notebooks

These preserve the r10/native-Racket snapshot. The current whole-language examples are
[survey data](../decision-v0.2/10_survey_profile.ipynb) and the
[DSL-native policy](../decision-v0.2/11_satfin_policy.ipynb); see the [current index](../decision-v0.2/README.md).

Start with [P0001-verify.ipynb](P0001-verify.ipynb), the complete worked policy hypothesis. It includes
the exact SATFIN question, all recorded background and missingness, the separately labeled added
circumstances, a written account of the proposed rules, and the essential native Racket decision
code. A step-by-step table compares the test description with actual execution events, followed by
the separate observed answer and editable counterfactuals. The execution trace is the program's
reasoning record; it is not evidence that this was the respondent's actual reasoning.

Use the global SolveIt kernel and Restart & Run All. The notebook retains its executed outputs.
Input locations are resolved from the repository root. Editing the visible Racket cell and executing
it updates the code used by subsequent trials, including unsaved edits. No model call is required.
The frozen r10 grammar supplies typed predicates; the visible native Racket conditional supplies
the policy and stopping order. No resolver keyword has been added to r10.

P0000 and P0002 remain earlier source-inspection notebooks with unresolved process evidence. They
do not yet contain a proposed personal process comparable to the P0001 example.

The P0001 notebook is built by `data_processing/notebooks/build_r01_p0001.py --execute` from the
Racket source in `../programs/P0001.rkt`. Regenerating it overwrites notebook edits; ordinary use and
counterfactual tests do not require regeneration. Shared Racket instrumentation is in
`lib/representation/r01-process-trace.rkt`; display and comparison helpers are in
`data_processing/notebooks/r01_review.py`.
