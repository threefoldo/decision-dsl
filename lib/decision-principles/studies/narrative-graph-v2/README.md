# DecisionDSL v2 Cross-Domain Experiment (`narrative-graph-v2`)

**Historical results.** This table and [saved summary](summary.json) describe the original 18-entry knowledge base. The current [knowledge file](world_kb.json) contains 22 entries. The [v2.1 study](../narrative-graph-v2-1/README.md) reruns these 20 inputs and provides a separate source review of 23 episodes. Use that study for event coverage and current evidence checks.

[Minimal Case Verification Sheet (20 Narrative Graphs)](CASES.md) · [2,000-Case Scale Experiment](SCALE_2000.md) · [v2 Design Spec](../../../../design/narrative-graph-v2/DESIGN.md) · [Interpreter](../../DecisionPrinciples/V2/NarrativeGraph.lean) · [18 universal rules](../../DecisionPrinciples/V2/Rules.lean) · [JSON Runner](Run.lean) · [Shared World KB](world_kb.json) · [20 Real Cases](cases.jsonl) · [Evaluation Summary](summary.json) · [Translator Skill](../../../../.claude/skills/narrative-extract/SKILL.md)

This study evaluates **DecisionDSL v2 (`DecisionPrinciples.V2.NarrativeGraph`)** on **20 real cases across all 6 datasets** in this repository (`HappyDB`, `PersuasionForGood`, `Scruples`, `Stack Exchange`, `Reddit SHP`, `Amazon`) using the exact same **18 fixed universal reasoning rules ($O(1)$)** and one bounded declarative World Knowledge Base (`world_kb.json`, **18 compressed canonical facts**, down from 40).

## Experiment Design

- **Batch 1 (`batch1`, 8 core cases):** Initial cross-domain set (`HappyDB-78836`, `75932`, `114065`, `110046`, `78466`, `80675`, `PFG-15830`, `Scruples-Sad7s15`).
- **Batch 2 (`batch2`, 12 fresh cross-domain cases, +0 universal rules added):** `PFG-971`, `Scruples-Satp2to`, `Sb6qtzb`, `Sb3spbj`, `Saiy2tk`, `SE-E06`, `SE-E08`, `SHP-R06`, `SHP-R10`, `AMZ-A02`, `AMZ-A08`, plus **null control `SHP-R03`** (unexplained refusal — source reports no reason for declining a hug).
- **6 Automated Scientific Controls (120 Lean evaluations in one batch):**
  1. Zero silent `.hypothesis` nodes in 0-hypothesis runs.
  2. Post-outcome isolation (removing `.after` leaves `.before` materialized dots identical).
  3. Decision-blindness (removing `.decision` & `.after` leaves `.before` materialized dots identical).
  4. Adversarial KB non-interference (injecting 6 unrelated KB facts changes 0 cases).
  5. Story-dot order invariance (reversing `dots` yields the same materialized atom set).
  6. Counterfactual knockout (`Easter` → `ordinary_weekend` in `HappyDB-78836` removes `active_norm`, `expected_behavior`, and `tension`).

## Summary Results

| Split / Dataset | Cases | 0-Hyp Closed | Tension Detected | Null Control Open | +Bridge Closed |
|---|---:|---:|---:|---:|---:|
| **Batch 1 (core)** | 8 | 3 | 5 | 0 | 8 |
| **Batch 2 (fresh, +0 rules)** | 12 | 8 | 4 | 1 (`SHP-R03`) | 11 |
| `HappyDB` | 6 | 3 | 3 | 0 | 6 |
| `PersuasionForGood` | 2 | 0 | 2 | 0 | 2 |
| `Scruples` | 5 | 3 | 2 | 0 | 5 |
| `Stack Exchange` | 2 | 1 | 1 | 0 | 2 |
| `Reddit SHP` | 3 | 2 | 0 | 1 (`SHP-R03`) | 2 |
| `Amazon` | 2 | 2 | 1 (`AMZ-A02` dominance) | 0 | 2 |
| **Total** | **20** | **11** | **9** | **1** | **19 (+1 null)** |

- **Compression metrics (`evaluate.py --compression`):** **18 universal rules** (`1.11` cases/rule, `15/18` reused ≥ 2 cases), **18 world KB facts** (`1.11` cases/fact, `11/18` reused ≥ 2 cases, mean `2.17` cases/fact), and **3.05 hops** mean max derivation depth across non-null cases.
- **Control failures:** `0 / 120` evaluations across all 5 batch controls + counterfactual knockout passed + all 4 validator leakage/phase attacks rejected.
- **Universal rule reuse:** **15 / 18** fixed universal rules fired across 2–15 cases (`u_property_cost` & `u_cost_deters`: `15/20`; `u_category_promotes` & `u_goal_promotes`: `12/20`; `u_competing_forces`: `9/20`; `u_connect_avoid_precedence`: `5/20`; `u_connect_outcome`: `4/20`; `u_category_norm`, `u_norm_expects`, `u_expectation_motivates`, `u_category_harms`, `u_goal_harms`, `u_connect_initial_plan`, `u_connect_action_precedence`: `3/20`; `u_unmet_prereq`: `2/20`).
- **Key implementation discovery (`AMZ-A02`):** Running `AMZ-A02` (printer repair vs. expensive replacement) exposed the structural distinction between **strict dominance** (`repair_personally` promotes `restore_device` AND avoids `monetary_cost`, closing with 0 hypotheses) and **genuine tradeoff** (`PFG-15830` gives up `help_children` to preserve `verify_org_trust`, staying open until bridged).

## Check the original inputs with the current engine

The following commands leave the archived reports intact. The compression figures reflect the current knowledge base. See [the v2.1 replay](../narrative-graph-v2-1/README.md#replay) for corrected source codings.

```sh
(cd lib/decision-principles && lake build narrative-graph-v2 && lake env lean studies/narrative-graph-v2/Verify.lean)
python3 lib/decision-principles/studies/narrative-graph-v2/evaluate.py --verify-library
python3 lib/decision-principles/studies/narrative-graph-v2/evaluate.py --compression
python3 lib/decision-principles/studies/narrative-graph-v2/test_v2.py
python3 lib/decision-principles/studies/narrative-graph-v2/evaluate.py --case HappyDB-78836
```
