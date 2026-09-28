# Design process-v0.1, shown on real cases

[01 · An LLM reads, a DSL program reasons](01_reading_and_reasoning.ipynb) walks through one person from each test of
[design process-v0.1](../../../../design/process-v0.1/DESIGN.md):
- **an IPIP respondent:** the LLM reads which statements share or oppose a meaning, and the DSL program predicts 10
  hidden answers. 8 are exact, against 2 for the country group;
- **a PersuasionForGood persuadee:** a firm, accurately read promise, and no donation.

It then shows the totals:

| Test | Result |
|---|---|
| [process-test-02](../process-test-02/README.md), IPIP | 1,275 of 3,000 hidden answers, against 914 for the country baseline: supported |
| [process-test-01](../process-test-01/README.md), donation chat | 112 of 196, against 111 for "everyone donates": not supported |

The roles of the LLM, the DSL and the runtime, and what a matching program does and does not show, are discussed in
[DISCUSSION.md](../../../../design/process-v0.1/DISCUSSION.md).

`showcase.py` loads the frozen test data for display. `make_notebook.py` builds the notebook, and checks that the
shortened IPIP program shown there gives the frozen program's answers.
