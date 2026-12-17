---
name: survey-kb-update
description: Propose reusable common-sense or socioeconomic domain knowledge additions to `world_kb.json` when an unmodeled general mechanism is needed across survey cases, subject to Lean `kbWellFormed` verification.
metadata:
  version: "1.0"
---

# Propose a Reusable World-Knowledge Addition

When a NarrativeGraph search encounters a genuinely general human/socioeconomic mechanism not yet represented in [world_kb.json](../../../lib/decision-principles/studies/survey-reversal-v1/world_kb.json), propose minimal reusable `.worldKnowledge` triples.

## Hard rules

1. **Reusable across respondents — never case-specific.** Never mint participant IDs, single-case labels, or Likert answer labels.
2. **Allowed KB predicates only:**
   `supports_domain(f, d, r)`, `strains_domain(f, d, r)`, `severely_strains(f, d, r)`, `compound_strain(f1, f2, d, r)`, `compound_severe(f1, f2, d, r)`, `caps_domain(f, d, r)`, `positive_spillover(d1, lvl, d2, r)`, `negative_spillover(d1, lvl, d2, r)`, `severe_spillover(d1, lvl, d2, r)`, `contradicts(f1, f2)`, `incompatible_with(f1, f2)`.
3. **Non-contradictory:** A circumstance `f` cannot both support and strain the same domain `d`.
4. **Ecological guardrails:** Whenever adding a new latent circumstance, include `incompatible_with` or `contradicts` triples for strata where that circumstance is ecologically impossible.

## Output JSON contract

```json
{
  "additions": [
    {"atom": {"pred": "strains_domain", "args": ["example_factor", "health", "example_reason"]}, "kind": "worldKnowledge", "source": "kb/health", "depth": 0}
  ],
  "justification": "Why this is general common-sense/domain knowledge reusable across respondents."
}
```

## Verification

Every candidate update is merged tentatively and MUST pass `survey-reversal-v1 --verify-kb` (Lean 4 `kbWellFormed`) before acceptance.
