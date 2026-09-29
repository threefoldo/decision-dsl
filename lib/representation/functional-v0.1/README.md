# functional-v0.1

Rules with conditions and actions, and a search that chains them. The design is in
[design/functional-v0.1/NOTE.md](../../../design/functional-v0.1/NOTE.md).

```sh
racket lib/representation/functional-v0.1/run.rkt < lib/representation/functional-v0.1/examples/1154.dsl
python3 lib/representation/functional-v0.1/tests/run_tests.py        # 19 conformance tests
python3 lib/representation/functional-v0.1/check_library.py general-v1  # the library tests (skill decision-library-update)
```

- **A program** holds only facts (each with the person's words and evidence), preferences, options with their
  properties, and targets (statements of the choice, which rules never see). It contains no rules. A program that
  includes a rule is rejected.
- **Rules** live only in a shared library (`library/`). They are functional: each names no domain, person or
  situation. `general-v1` is illustrative, written by hand from three conversations.
- **The output** is every chain of rule firings that ends in a choice. Each chain lists the facts it used, with the
  person's words and what it assumes about any hypothesis fact. The output also names the choice rules that were
  blocked and what they needed, the prediction, and which chains reproduce the targets.
