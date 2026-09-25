# Grammar lesson revision — 20 September 2026

The revision adds authored explanations, worked reasoning, prediction/diagnosis/transfer
questions, feedback for each offered answer, editable free responses and worked short answers
to all 14 lessons. The represented DSL examples and runtime semantics are unchanged.

Verification performed:

- All 14 notebooks execute in fresh SolveIt kernels: 101 code cells, with saved outputs and no
  notebook error or stderr output. Empty question cells make no model call.
- All 42 study questions start unanswered. All 126 A/B/C feedback branches were checked,
  including correct and incorrect choices; blank, lowercase, malformed and repeated responses
  were also checked. The feedback checks each stated scenario, not an arbitrary edited program.
- Twenty-five executions through the Racket runner check counterfactuals and repairs across
  all 14 lessons, including invalid probability totals and unknown policy guards.
- A separate notebook execution checked actual answer-cell feedback for a wrong prediction
  and two correct answers, then confirmed unsaved edits in both DSL cells reached the runtime.
  That execution did not overwrite the saved lesson.
- Saved notebooks pass format validation. Runtime/source hashes, local links, execution counts
  and visible learner cells were inspected. Meaningful DSL failures remain displayed results.
- SolveIt context was checked with a mocked backend: unsaved preceding text and displayed output
  are included; missing live context prevents dispatch. No live dialogue backend was tested.

The P0001 lesson retains the three inspected source fields: income code 20 and its bracket
label, 40 working hours, and adult count missing with tag y and reason “not available in this
year.” Its comparison category is not an additional observation. No held-out answers were read.
Other lessons are authored grammar controls, not recovered human reasoning.

Review was by the same author against the implemented grammar, examples and source excerpt.
There was no independent semantic admission or reader study. Execution establishes behavior
under the declared accounts. Correct multiple-choice responses do not establish understanding;
the learner also has an explanation exercise, worked answer and executable transfer task.
