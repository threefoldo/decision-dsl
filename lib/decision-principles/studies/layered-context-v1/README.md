# Layered Context & Verified 3-Stage Evaluation (`layered-context-v1`)

[Design specification](../../../../design/context-and-process/layered-context.md) · [Lean 4 core](../../DecisionPrinciples/V1/LayeredContext.lean) · [Anchor checks & axiom audit](Check.lean) · [Batch Lean driver](Run.lean) · [Run totals](summary.json)

This study implements and evaluates the four-layer architecture separating **Observed Context** (pure data), **Knowledge Hierarchy** (versioned defeasible OO priors), **Explicit Resolution** (provenance-preserving completion with no silent MRO), and a **Shallow 3-Stage Process** (`screen → evaluate → resolve` with zero `drop` screens and zero `unlessPresent` negations).

All frozen inputs, checksums, and outputs in `properties-v1` and earlier studies remain untouched.

## Formal Invariants Verified in Lean 4

`DecisionPrinciples.V1.LayeredContext` proves the following properties with zero `sorry` and zero custom axioms (audited via `#print axioms` in [Check.lean](Check.lean)):

- `activeClaims_excludes_non_earlier`, `resolveProperty_cutoff_sound`, `evaluate_cutoff_sound` — post-cutoff (`disclosure`, `later`, `hypothetical`) claims cannot affect context completion or forward decisions.
- `strict_ignores_hierarchy` — in `strict` mode, the knowledge hierarchy cannot alter any resolved property.
- `observed_dominates_priors` — a direct observation always dominates every domain, group, role×domain, and personal-history default.
- `observedCandidates_ignores_counterparty` — counterparty/third-party claims cannot satisfy actor-speaker premises.
- `equal_tier_conflict_preserved` — conflicting values at the winning tier emit `.conflict` rather than silently breaking ties by class/rule order.
- `unknown_blocks_select` and `failed_option_excluded` — unknowns never coerce to pass/fail, and hard-screen violations exclude options monotonically.

## Anchor Cases (`Check.lean`)

Five real cross-domain cases are verified directly in Lean 4 with `#guard` tests:

| Case | Dataset / Domain | Demonstrated property |
|---|---|---|
| `PFG-15830` | PersuasionForGood (`CharitableGiving`) | Strict conflict `{G, K}`, Prior-Gate `K` (`PersonalHistory`), Prior-Soft conflict `{G, K}`, Cold-Start `G` (`Parent×CharitableGiving`), counterparty impact boundary (`P@15850`), post-cutoff invariance (`@15851`). |
| `Satp2to` | Scruples (`Relationships`) | Explicit actor binding requirement requires `B` (wait); counterfactual satisfaction releases the restriction (`{A, B}`). |
| `E50` | Stack Exchange (`Purchase`) | Clean re-encoding of inquiry + unknown condition stays open (`noReason`), never inferring rejection from a question. |
| `Samkcf2` | Scruples (`SharedSpace`) | Third-party group rule does not block `A` (build) under actor-only screening; explicit hypothetical compliance policy switches to `B` (wait). |
| `H82998` | HappyDB (`Purchase`) | New parent buying a changing table combines observed `low_price` with `Parent×Purchase` prior (`values_item`), both tagged by tier. |

## Corpus-Wide Ablation Ladder (406 Existing Cases, 6 Datasets)

Running [apply_cases.py](apply_cases.py) projects all 406 answer-free cases from `studies/properties-v1/programs.jsonl.gz` into Layer 1 `ObservedContext`, runs Lean 4 (`Run.lean --short`) blind to answers, freezes digests in `forecasts.jsonl.gz`, and scores separately (`Run.lean --score`) against `cases.psv` (360 scored, 46 unscored).

| Policy | Mode | Single | Contrary | Open | Precision | Obs-Only Decisive | Prior-Involved Decisive |
|---|---|---:|---:|---:|---:|---:|---:|
| `properties-v1` (`bounded`, 107 steps) | legacy | 162 | 26 | 172 | 86.2% | n/a | n/a |
| `1_strict_observed` | `strict` | 74 | 4 | 282 | **94.9%** | 85 | 0 |
| `2_domain_equal` | `withDomain` | 163 | 43 | 154 | 79.1% | 51 | 162 |
| `3_priors_soft` | `withPriors` | 159 | 48 | 153 | 76.8% | 50 | 167 |
| `4_priors_ordered` | `withPriors` | 177 | 59 | 124 | 75.0% | 50 | 196 |
| `5_priors_plus_third_party` | `withPriors` | 175 | 58 | 127 | 75.1% | 56 | 192 |

### Key Empirical Findings

1. **Strict observed mode reaches 94.9% precision (74/78) with zero `unlessPresent` or `drop` hacks** — 100% precision on 5 of 6 datasets (`Amazon` 16/16, `HappyDB` 11/11, `PersuasionForGood` 6/6, `Reddit SHP` 9/9, `Stack Exchange` 8/8; `Scruples` 24/28 = 85.7%) and cleanly returns `incomplete` on `A25` where a binding requirement has an unknown option flag.
2. **Domain defaults expose where priors help vs. hurt:** Adding `Event` domain defaults lifts `Scruples` from 24/28 (85.7%) to 33/35 (94.3%) while keeping `Amazon`, `HappyDB`, `Reddit SHP`, and `Stack Exchange` at 100%. Meanwhile, treating conversational `actor.approval` in `PersuasionForGood` as a `values_cause` domain default drops PFG precision to 66.9% (83/124) — showing exactly why the ablation acceptance criterion keeps weak priors quarantined and explicitly tagged as `priorVotes`.
3. **Speaker boundary validated empirically (`Samkcf2`):** Tagging `basis.policy` as `speaker = thirdParty` keeps `Samkcf2` honestly open under `1_strict_observed`..`4_priors_ordered`; only enabling the explicit `5_priors_plus_third_party` policy branch predicts `A` (Wait), which is contrary to the recorded `B` (Build).
4. **All automated controls pass with 0 failures across 406 cases × 5 policies (2,030 runs):** option reversal (0), key rename (0), post-cutoff injection (0), strict-mode adversarial hierarchy injection (0), and counterparty speaker injection (0).

## Reproduce

Run from the repository root (requires Python 3.10+, Lake, and the pinned Lean toolchain):

```sh
(cd lib/decision-principles && lake build DecisionPrinciples.V1.LayeredContext && lake env lean studies/layered-context-v1/Check.lean)
python3 lib/decision-principles/studies/layered-context-v1/apply_cases.py
python3 lib/decision-principles/studies/layered-context-v1/test_layered.py
```
