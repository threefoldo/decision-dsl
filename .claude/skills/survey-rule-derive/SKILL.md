---
name: survey-rule-derive
description: Mine recurring multi-step derivation patterns from verified Lean NarrativeGraph traces and propose domain-free shortcut rules (`derivedRules`) that Lean proves derive solely from `coreRules` and strictly reduce reasoning steps.
metadata:
  version: "1.0"
---

# Derive Verified Shortcut Rules from Core Logic

Inspect multi-step derivation cones produced by `coreRules` across solved survey cases. Identify recurring domain-free multi-hop patterns (2+ core steps) and propose candidate shortcut `Rule` objects that compress those steps into a single rule firing.

## Hard rules

1. **100% domain-free.** Arguments in premises and conclusions MUST be pattern variables (`?p`, `?d`, `?f`, `?r`, etc.) or structural scale/level constants (`scale3`, `scale4`, `opt_1`, `opt_2`, `opt_3`, `opt_4`). Zero survey/domain nouns (`satfin`, `low_income`, etc.).
2. **Range-restricted and arity-valid.** Every conclusion variable must appear in at least one premise; every predicate must match `predicateArity` in [SurveyReversal.lean](../../../lib/decision-principles/DecisionPrinciples/V2/SurveyReversal.lean).
3. **Must derive solely from `coreRules` in >= 2 steps.** Lean's `survey-reversal-v1 --verify-derived-rule` runs `synthesizeWitness` + `checkWitness` and rejects any rule not provably entailed by `coreRules` in at least 2 core steps.
4. **Guaranteed conservativity.** By Lean theorem `derivedLibrary_conservative`, accepted derived rules can ONLY accelerate reasoning (fewer steps); they can never alter derived conclusions.

## Output JSON contract

```json
{
  "candidates": [
    {
      "id": "d_shortcut_name",
      "layer": "derived",
      "summary": "Short description of the multi-step core pattern compressed.",
      "premises": [{"pred": "...", "args": ["?p", "..."]}],
      "conclusions": [{"pred": "...", "args": ["?p", "..."]}]
    }
  ]
}
```

## Verification

Each candidate rule is piped into `survey-reversal-v1 --verify-derived-rule`. Only rules returning `{"ok": true, "verified": true}` with a machine-checked `witness` are saved to `derived_rules.json`.
