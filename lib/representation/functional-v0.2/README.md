# functional-v0.2 (in progress)

It starts as a copy of functional-v0.1 (runtime, tests, libraries general-v1…v7), which stays unchanged, as
Milestone 1 used it. Changes, from Norman's review of Milestone 1 (2026-09-29):

- **Distinct paths** (done). The output lists one path per option, per kind (`support` or `elimination`), per set of
  facts about the person, and per set of assumptions. Reorderings of the same firings are collapsed: `variants`
  counts them, and `derivations` gives the total. Test 24.
- **Case knowledge in categories** (being designed; `design/functional-v0.2/`). Rules are universal. Everything else
  is case-specific and changeable: facts (events that happened, which cannot change), preferences, biases, and
  statements that constrain chains (the choice, approval).

```sh
racket lib/representation/functional-v0.2/run.rkt < program.dsl
python3 lib/representation/functional-v0.2/tests/run_tests.py      # 24 tests
```
