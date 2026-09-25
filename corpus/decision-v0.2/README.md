# Samples applied to Decision DSL v0.2

All current `.dsl` files use the [same whole-language package](../../lib/representation/decision-v0.2/GRAMMAR.md).
Run any file through `racket lib/representation/run.rkt < FILE` from the repository root.

| Directory | Scope | What execution establishes |
|---|---|---|
| [survey](survey/) | All 30 R01 source profiles, 20 fields each; individual `.dsl` and `.result.json` files | Source coding, category labels, missingness and question wording are retained; policies remain unknown |
| [concepts](concepts/) | Nine concept examples | All 92 previous query results and operation traces remain unchanged |
| [controls](controls/) | Existing SATFIN hypothesis, action scope, typed uncertainty, ordinal choice | Explicit operation/role/scope and resolution behavior under authored assumptions |

The survey migration reads only the original `cases` and `process-records` files and the local
question snapshot. It does not open the answer holdout, selection audit, or original target data.
Every known source code/label pair is checked against one shared partial codebook; every missing
tag/reason is retained. Ordered codes are categories, not measurements. Top-coded child counts and
income brackets therefore support order without unjustified subtraction or ratios. Household
profiles are heterogeneous records, not asserted integral domains.

Each survey decision retains the exact question citation, three typed answer alternatives, an
explicit unknown policy, and its information attribution. All 30 resolutions are unresolved;
none invents respondent beliefs, reference levels, policies or answers. These are representations
of available survey evidence, not admitted complete accounts of human decision processes.

The [SATFIN control](controls/satfin-hypothesis.dsl) uses the existing P0001 hypothesis: essential
bills paid, two months of reserves, four-month interruption reference. It computes the middle answer.
Changing the reserve to four months selects the high answer; unpaid bills selects the low answer;
an unknown early guard stops resolution. The result remains hypothetical and asserts no adoption.

The [manifest](manifest.json) records the source and runtime hashes, five source-profile pilots,
all field round-trip checks, and sample scope. Reproduce the migration with:

```bash
racket data_processing/samples/apply_decision_v02.rkt
raco test lib/representation/decision-v0.2/tests.rkt
```

The original R01 corpus and its frozen language remain intact. See the
[review](../../design/decision-v0.2/REVIEW.md) for the distinction between source fidelity,
implementation checks, authored controls and outstanding independent semantic admission.
