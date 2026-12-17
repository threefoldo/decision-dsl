# Survey Reversal v1 — Constrained NarrativeGraph Search, Verified Derived Rules & Multi-LLM Replay

Implements constrained survey reversal (from recorded survey responses back to a unified, answer-blind reasoning NarrativeGraph) on real GSS 2021 participants (`satfin`, `satjob`, `health`, `happy`).

## Architecture

1. **Complete Verified Core Logic in Lean 4** ([SurveyReversal.lean](../../DecisionPrinciples/V2/SurveyReversal.lean), [SurveyRunner.lean](../../DecisionPrinciples/V2/SurveyRunner.lean)):
   - 25 domain-free core rules (`coreRules`) covering factor activation, compound strain, structural caps, cross-domain spillover, appraisal tension, dominance/balanced tradeoffs, and 3-point/4-point ordinal appraisal.
   - Machine-checked formal guarantees (audited in [Verify.lean](Verify.lean), **zero `sorry`, zero custom axioms**):
     - `coreRules_wellFormed`, `coreRules_no_hyp`
     - `kbWellFormed_no_contradiction`
     - `derive_preserves_arity`, `derive_preserves_seed`, `no_silent_hypothesis`
     - `witness_sound` and `derivedLibrary_conservative`: any shortcut rule accepted by `checkWitness` is provably entailed by `coreRules` alone (`witness.length >= 2`), guaranteeing strict step compression with zero semantic drift.
   - Anti-laundering & ecological firewall (`validateSurveyRequest`, `checkGraphConsistency`): forbids Likert answer tokens in hypotheses, requires every latent `holds` fact to be grounded in reusable `world_kb.json`, rejects contradictions and stratum incompatibilities, and requires unique coherent appraisals per item.

2. **Agent-Managed Skill Loop** ([orchestrator.py](orchestrator.py), [skills_runtime.py](skills_runtime.py)):
   - Coding agent (`agy`) orchestrates four registered project Skills:
     - [survey-story-propose](../../../../.claude/skills/survey-story-propose/SKILL.md) — proposes minimal non-circular `H_latent` and tradeoff resolutions.
     - [survey-kb-update](../../../../.claude/skills/survey-kb-update/SKILL.md) — proposes reusable domain-knowledge additions gated by Lean `--verify-kb`.
     - [survey-rule-derive](../../../../.claude/skills/survey-rule-derive/SKILL.md) — mines recurring multi-step patterns and proposes domain-free shortcut rules gated by Lean `--verify-derived-rule` (`synthesizeWitness` + `checkWitness`).
     - [survey-reasoning-audit](../../../../.claude/skills/survey-reasoning-audit/SKILL.md) — compares `agy`'s natural-language explanation for each answer against Lean's structured derivation trace (evaluated on an independent reviewer backend `claude-code` plus deterministic concept overlap).

3. **Multi-LLM Answer-Blind Replay & Counterfactual Coherence**:
   - Independent models (`agy`, `codex`, `claude-code`) answer all 4 GSS questions reading only the survey wording, recorded background, and answer-blind NarrativeGraph (stripped of target answers and Lean conclusions).
   - Counterfactual perturbation (`finalter`: `better -> worse` on `P0997`) verifies coherent unanimous shift across Lean and all 3 LLM families.

## Saved Live Results (`summary.json`)

| Participant | Split | Target `(satfin, satjob, health, happy)` | Iter Solved | Lean Core | `agy` Replay | `codex` Replay | `claude-code` Replay | Core → Derived Steps | Reasoning Audit Sim |
|---|---|---:|---:|---|---|---|---|---:|---:|
| `P0997` | evaluation | `(2, 2, 3, 3)` | 1 | `(2, 2, 3, 3)` | `(2, 2, 3, 3)` | `(2, 2, 3, 3)` | `(2, 2, 3, 3)` | `21 → 4` (`-81.0%`) | `0.90` (`aligned`) |
| `P0910` | development | `(2, 2, 3, 2)` | 2 | `(2, 2, 3, 2)` | `(2, 2, 3, 2)` | `(2, 2, 3, 2)` | `(2, 2, 3, 2)` | `20 → 4` (`-80.0%`) | `0.84` (`audit_ok`) |

- **Closed-loop self-correction (`P0910`):** On iteration 1, Lean matched `(2, 2, 3, 2)` and `codex`/`claude-code` matched, while `agy` replayed `happy=1` because `outweighs(regular_kin_support, solo_infant_parenting_pressure)` under-constrained the boundary between `1` and `2`. Feeding the mismatch diagnostic back to `survey-story-propose` produced explicit `balanced_tradeoff` resolutions (including the cross-domain `health -> happy` spillover `impaired_health_wellbeing_drag`), achieving unanimous 3-LLM convergence and `fully_verified = true` on iteration 2.
- **Verified derived shortcut rules:** 6/6 proposed domain-free shortcut rules machine-proved from `coreRules` (`5–6` core steps compressed into `1` step each; **41 → 8 total steps**, **80.49% step reduction**, `appraisalsMatchExact = true` on every case).
- **World KB & negative controls:** 88 reusable `.worldKnowledge` facts verified by Lean `kbWellFormed` (`0` contradictions), including `keeping_house` ecological incompatibilities; 7/7 negative controls pass (answer laundering, ungrounded bespoke hypotheses, contradictions, socioeconomic stratum violations, keeping-house wage clash, unsound shortcuts, and domain-noun leaks).
- **Counterfactual check (`P0997`, `finances_improving → finances_worsening`):** Lean, `agy`, `codex`, and `claude-code` all shift unanimously from `(2, 2, 3, 3)` to `(3, 2, 3, 3)`.

## Replay & Verification

```sh
(cd lib/decision-principles && lake build survey-reversal-v1 && lake env lean studies/survey-reversal-v1/Verify.lean)
python3 lib/decision-principles/studies/survey-reversal-v1/test_survey_reversal.py
```
