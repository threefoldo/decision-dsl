---
name: survey-story-propose
description: Propose minimal, ecologically plausible, non-circular latent hypotheses (`H_latent`) and tradeoff resolutions for a survey respondent so Lean's verified core rules derive the exact recorded answer vector without answer laundering.
metadata:
  version: "1.0"
---

# Propose a Constrained Survey NarrativeGraph (`H_latent`)

Given a respondent's recorded background facts (`storyFacts`), the four GSS survey questions and target recorded answers (`satfin`, `satjob`, `health`, `happy`), the current reusable [world_kb.json](../../../lib/decision-principles/studies/survey-reversal-v1/world_kb.json), and any diagnostic errors from prior attempts (Lean consistency failures, multi-LLM replay mismatches, or explanation-code divergences), propose a minimal list of explicit `.hypothesis` nodes.

## Hard rules

1. **No answer laundering.** Never mention Likert option labels (`opt_1`..`opt_4`, `very_happy`, `fair_health`, etc.) or derived predicates (`domain_pos`, `domain_neg`, `domain_appraisal`, etc.) in hypotheses.
2. **Only allowed hypothesis predicates:**
   - `holds(actor, circumstance)` — where `circumstance` MUST already exist in `world_kb.json` and MUST NOT violate `contradicts` or `incompatible_with` against any recorded fact.
   - `outweighs(actor, winning_reason, losing_reason)` — resolves a `domain_tension` when one derived reason dominates another.
   - `balanced_tradeoff(actor, domain, pos_reason, neg_reason)` — resolves a `domain_tension` when opposing derived reasons genuinely offset.
   - `primary_driver(actor, domain, reason)` — promotes an unopposed derived reason (valid ONLY when no opposing signal exists on that domain).
   - `top_reachable(actor, domain)` — marks that no structural ceiling blocks option 1 (valid ONLY when `ceiling_blocked` does not fire on that domain).
3. **Parsimony and ecological realism.** Use the fewest latent `holds(...)` facts needed to jointly explain all four items as one coherent person in their recorded socioeconomic stratum.
4. **If a genuine reusable domain concept is missing from `world_kb.json`**, report it in `missing_kb_need` instead of inventing ungrounded symbols.

## Output JSON contract

```json
{
  "hypotheses": [
    {"atom": {"pred": "holds", "args": ["P0997", "low_wage_pay_ceiling"]}, "kind": "hypothesis", "source": "hyp/work_pay", "depth": 0}
  ],
  "missing_kb_need": null,
  "rationale": "Short neutral explanation of why these latent circumstances fit the respondent's stratum and jointly explain all 4 items."
}
```

## Verification

Every proposal is validated and executed through Lean 4 (`survey-reversal-v1 --eval`), checked against statistical constraints, replayed answer-blind across independent LLMs (`agy`, `codex`, `claude-code`), and audited against the coding agent's explanation.
