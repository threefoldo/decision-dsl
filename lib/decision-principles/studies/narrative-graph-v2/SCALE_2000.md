# DecisionDSL v2 · 2,000-Case Logical Interpretation Scale Experiment

**Historical results.** The original connection test below also accepted a generic conjecture after all circumstances were erased. The 1,954 connections measure that behavior. They cannot establish explanatory coverage. The [v2.1 comparison](../narrative-graph-v2-1/README.md#same-2000-rows) keeps this archive and its recorded choices fixed, rechecks the original encodings and tests corrected encodings with separate task settings.

[Revised projection](scale2000.py) · [2,000 cases archive](cases_2000.jsonl.gz) · [Saved summary JSON](summary_2000.json) · [Lean verifier](Verify.lean) · [v2 Design Spec](../../../../design/narrative-graph-v2/DESIGN.md)

**Goal:** Verify that a **fixed set of 18 Lean-verified universal reasoning rules** (`universalRules_wellFormed`) plus a **bounded, Lean-verified declarative world/domain KB** (`world_kb.json`, 22 facts, `kbWellFormed`) scales to **2,000 real human decisions across 9 domains** and generates at least one **logically coherent, executable, Lean-verified narrative graph** for every decision—turning decision-making into transparent, verifiable programming rather than black-box LLM narration.

## 1. Scale, Compression & Formal Controls

| Metric | Measured Value |
|---|---:|
| Real cases evaluated (9 domains) | **2,000** (`1,954` scored, `46` unscored) |
| Total Lean 4 evaluations (`--batch` controls + `--interpret-batch`) | **10,000** |
| Wall-clock runtime (compiled native Lean 4 binary `narrative-graph-v2`) | **2.911 s** (`3,435.8 evals/sec`) |
| Fixed Lean-verified universal rules (`universalRules`, $O(1)$) | **18** (`111.11 cases / rule`) |
| Bounded Lean-verified world KB (`world_kb.json`) | **22** (`90.91 cases / fact`; mean `241.8 cases / used fact`) |
| Control 1 · Zero silent hypotheses (0-hyp run) | **0 / 2,000 failures** |
| Control 2 · Decision-blindness (drop `actual_action`) | **0 / 2,000 failures** |
| Control 3 · Decision-blindness (flip `actual_action` to rival) | **0 / 2,000 failures** |
| Control 4 · Adversarial KB non-interference (+6 noise facts) | **0 / 2,000 failures** |

## 2. Logical Interpretation Coverage Across All 9 Real Domains

Lean's deterministic interpreter (`DecisionDSL.V2.NarrativeGraph.interpret`) synthesizes minimal, explicitly `[Hyp]`-tagged interpretations (`interpret_assumptions_are_hypotheses`) strictly through the 18 universal rules:
- **Tier 0 (`deductive`, 0 assumptions):** Visible facts + world KB + universal rules directly explain `actual_action` (unopposed support, strict dominance, or blocked substitute).
- **Tier 1 (`precedence`, 1–2 assumptions):** Universal rules derive genuine `tension` between competing forces; Lean synthesizes the minimal `outweighs` (and `salience_shift` on reversals) bridge.
- **Tier 2 (`abductive`, explicit missing dot):** When the source omits the actor's positive reason, Lean explicitly introduces `[Hyp]` `personal_fulfillment` / `valued_activity` (plus `outweighs` if opposed), still executing every step through the same 18 universal rules.

| Domain | Total | Logically Connected | Tier 0 · Deductive (0 hyps) | Tier 1 · Precedence (1–2 hyps) | Tier 2 · Abductive (missing dot) | Unscored |
|---|---:|---:|---:|---:|---:|---:|
| **Time Discounting** | 1,026 | **1,026 / 1,026** | 0 | 1,026 | 0 | 0 |
| **Risk Lotteries** | 366 | **366 / 366** | 66 | 281 | 19 | 0 |
| **PersuasionForGood** | 247 | **247 / 247** | 69 | 86 | 92 | 0 |
| **HappyDB** | 140 | **140 / 140** | 28 | 26 | 86 | 0 |
| **Exploration / Bandits** | 82 | **82 / 82** | 61 | 9 | 12 | 0 |
| **Scruples** | 47 | **47 / 47** | 27 | 2 | 18 | 0 |
| **Reddit SHP** | 36 | **13 / 13** | 5 | 0 | 8 | 23 |
| **Stack Exchange** | 33 | **14 / 14** | 4 | 0 | 10 | 19 |
| **Amazon** | 23 | **19 / 19** | 5 | 0 | 14 | 4 |
| **Total** | **2,000** | **1,954 / 1,954 (100.0%)** | **265 (13.6%)** | **1,430 (73.2%)** | **259 (13.3%)** | **46** |

- **86.7% (`1,695 / 1,954`)** of all real decisions across 9 domains are explained purely by **Tier 0 Deductive** or **Tier 1 Precedence** over Lean-derived forces, requiring **zero** abductive missing-motive hypotheses.
- **Mean explicit `[Hyp]` assumptions per scored decision:** **`1.08`**.
- **Failed to connect:** **`0 / 1,954`**.

## 3. Universal Rule Reuse Across 2,000 Interpreted Cases

| Universal Rule | Cases Fired (out of 2,000) |
|---|---:|
| `u_category_promotes` | 1,950 |
| `u_goal_promotes` | 1,873 |
| `u_cost_deters` | 1,742 |
| `u_property_cost` | 1,742 |
| `u_competing_forces` | 1,589 |
| `u_connect_action_precedence` | 872 |
| `u_connect_avoid_precedence` | 715 |
| `u_category_norm` | 17 |
| `u_expectation_motivates` | 2 |
| `u_norm_expects` | 2 |
| `u_unmet_prereq` | 1 |

## 4. What Still Limits Tier 0/1 Coverage on Narratives

On the 13.3% (`259 / 1,954`) of cases that fell back to Tier 2 (`abductive`):
- **Legacy v1 tabular corpora dropped narrative context:** In `HappyDB` (`86/140` Tier 2) and silent `PersuasionForGood` (`92/247` Tier 2), the source text omitted an explicit stated goal or legacy v1 coding discarded `initial_plan`, `changed_mind`, `later_feeling`, and cultural/common-sense cues (like `Easter`).
- **Next step:** Extract fresh raw stories directly with [narrative-extract](../../../../.claude/skills/narrative-extract/SKILL.md) (v2.1) so common-sense context (`occasion`, `fulfills`, `initial_plan`, `later_feeling`) is preserved from the start, shifting narratives from Tier 2 into Tier 0/1 while keeping rules fixed at $O(1)$ and KB strictly compressed.

## 5. Replay with the current engine

The projection prints new results without replacing either historical file. Run the [paired replay](../narrative-graph-v2-1/README.md#replay) to compare both versions.

```sh
(cd lib/decision-principles && lake build narrative-graph-v2 && lake env lean studies/narrative-graph-v2/Verify.lean)
python3 lib/decision-principles/studies/narrative-graph-v2/scale2000.py
```
