# Evaluation pilot: cases and expectations

Open [Ten cases and what to expect](01_cases_and_expectations.ipynb).

The notebook explains all ten selected cases: the source situation, why it matters,
what a faithful representation should preserve, and what an appropriate result would be.
Each case has a prediction, an editable Python example, and worked feedback.

Use the **SolveIt (GPT-5.6)** Python kernel for Restart & Run All. Empty `%prompt`
cells make no model calls; add a question only when you want live dialogue.
With a regular Python kernel, skip those question cells. The calculations use the
standard library and IPython, and saved outputs allow reading without execution.

These are reference calculations and teaching fragments, not new DSL syntax or
completed pilot evaluations. The notebook ends with a source-based review of each
case and explains the remaining work for the actual pilot.

Snapshot: 2026-09-24; evaluation protocol v1.0, inventory v0.6, unchanged DSL v0.2.
[Validation and provenance](VALIDATION.json) record execution, source hashes and
the scope of the offline dialogue checks. Live model access was not tested.

The [frozen pilot cards](../../../../design/evaluation/v1.0/PILOT-CARDS.json)
remain drafts pending independent review. Existing experiments and notebooks are unchanged.

## Problems found by running the pilot

Open [What went wrong, run live](02_pilot_problems.ipynb). It runs the real DSL v0.2 interpreter on
the [evaluation pilot v0.1](../../../../design/evaluation-pilot/v0.1/PILOT-REPORT.md) programs and
shows nine problems, each with a prediction, the run, and an editable one-line change. Among them:
meaning carried by names (32 of 66 meaning items kept with names, 4 of 66 with names scrambled), a
matching number that survives deletion of its premise, a right answer reachable only for the wrong
reason, and language gaps such as groups that cannot choose.
