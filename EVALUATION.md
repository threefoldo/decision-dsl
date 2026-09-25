# Decision DSL evaluation

**Current protocol: [v1.0](design/evaluation/v1.0/PROTOCOL.md), September 24, 2026.**
It implements the evaluation contract in [Foundation v1.0](FOUNDATION-v1.0.md) using
[inventory v0.6](learning/reference/inventory/v0.6/INVENTORY.md). It does not change the
foundation, source boundary, language, or historical experiment verdicts.

The changes respond to [EVALUATION-REVIEW.md](EVALUATION-REVIEW.md): separate questions from
answers, prepare itemized meaning criteria and justified computation targets before translation,
use fixed obligation and verdict categories, test whether results depend on their premises, and
compare the DSL with concise prose and typed JSON early.

Start with the [protocol](design/evaluation/v1.0/PROTOCOL.md) and the
[response to the ten findings](design/evaluation/v1.0/REVIEW-RESPONSE.md).
The [inventory audit](design/evaluation/v1.0/AUDIT.json) reproduces the mechanical counts.
The [preparation register](design/evaluation/v1.0/PREPARATION.json) tracks all 648 records;
unreviewed questions and obligations cannot enter an acceptance run.

Ten [worked preparation cards](design/evaluation/v1.0/PILOT-CARDS.json) demonstrate the new
contract, including mixed obligations and source ambiguity. The
[reference-calculation check](design/evaluation/v1.0/REFERENCE-CHECKS.json) checks exact arithmetic
and deliberately wrong answers for TD-P195. These are preparation and oracle checks, **not a
completed DSL or source-blind LLM pilot**. No case has newly passed DSL acceptance.

The [split register](design/evaluation/v1.0/SPLIT.json) prospectively reserves material while
recording prior exposure and overlap risks. The [20-record comparison](design/evaluation/v1.0/COMPARISON.json)
is a fixed development experiment specification, not a held-out generalization result. A clean
translator session and a second reviewer are still needed to run and adjudicate it.

Run the local verification from the repository root:

```sh
python design/evaluation/v1.0/verify.py
```

Verification checks this release's artifacts, the arithmetic controls and preservation pins.
It does not turn unreviewed semantics, a copied answer, or a missing translation into a pass.
