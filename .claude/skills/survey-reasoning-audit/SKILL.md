---
name: survey-reasoning-audit
description: Compare the coding agent's natural-language explanation of each survey answer against the Lean 4 NarrativeGraph derivation representation in code, scoring causal-factor, polarity, and tradeoff alignment.
metadata:
  version: "1.0"
---

# Audit Reasoning Alignment: Agent Explanation vs. Lean Code Representation

Evaluate whether the reasoning process encoded in Lean (`coreRules` + verified `derivedRules` + `world_kb.json` + `H_latent`) genuinely matches how the coding agent explains each recorded answer in natural language.

## Inputs

- Participant recorded background and the 4 survey questions + recorded answers.
- The coding agent's (`agy`) natural-language explanation for each of the 4 items (`satfin`, `satjob`, `health`, `happy`).
- The Lean 4 structured derivation trace (`storyFacts`, `hypotheses`, fired rules, active signals, tensions, tradeoffs/precedences, cross-domain spillovers, and derived appraisals) for each of the 4 items.

## Evaluation criteria (per item, 0.0 to 1.0)

1. **Factor alignment:** Do the key life circumstances cited in prose appear as active facts/hypotheses in the Lean trace?
2. **Polarity & direction match:** Do supporting vs. straining forces match in direction?
3. **Tradeoff / aggregation match:** When prose describes offsetting tension, a ceiling cap, or cross-domain spillover, does the Lean trace use the matching mechanism?
4. **Non-circularity:** Does the Lean trace avoid answer laundering (deriving the answer from upstream life circumstances rather than restating the answer label)?

## Output JSON contract

```json
{
  "overall_similarity": 0.90,
  "per_item": {
    "satfin": {"similarity": 0.92, "shared_factors": ["..."], "prose_only_gaps": [], "code_only_extras": [], "verdict": "aligned"},
    "satjob": {"similarity": 0.88, "shared_factors": ["..."], "prose_only_gaps": [], "code_only_extras": [], "verdict": "aligned"},
    "health": {"similarity": 0.90, "shared_factors": ["..."], "prose_only_gaps": [], "code_only_extras": [], "verdict": "aligned"},
    "happy":  {"similarity": 0.90, "shared_factors": ["..."], "prose_only_gaps": [], "code_only_extras": [], "verdict": "aligned"}
  },
  "suggested_refinement": null
}
```
