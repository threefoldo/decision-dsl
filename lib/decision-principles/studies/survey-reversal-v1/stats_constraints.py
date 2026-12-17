#!/usr/bin/env python3
"""Local & cohort statistical constraint checks grounded in GSS 2021 target-statistics.json."""
from __future__ import annotations

import math
from typing import Any


def check_local_stats_constraints(
    target_answers: dict[str, int],
    hypotheses: list[dict[str, Any]],
    target_statistics: dict[str, Any],
    split: str = "development",
    max_latent_holds: int = 5,
) -> dict[str, Any]:
    """Check parsimony and empirical GSS marginal plausibility for one respondent."""
    marginals = target_statistics[split]["marginals"]
    item_probs: dict[str, float] = {}
    log_p = 0.0
    for item, code in target_answers.items():
        probs = marginals[item]["probabilities"]
        p = float(probs[code - 1])
        item_probs[item] = p
        log_p += math.log(max(p, 1e-9))

    latent_holds = [h for h in hypotheses if h["atom"]["pred"] == "holds"]
    structural_hyps = [h for h in hypotheses if h["atom"]["pred"] != "holds"]
    parsimony_ok = len(latent_holds) <= max_latent_holds

    return {
        "ok": parsimony_ok,
        "latent_holds_count": len(latent_holds),
        "structural_hypotheses_count": len(structural_hyps),
        "total_hypotheses": len(hypotheses),
        "max_latent_holds": max_latent_holds,
        "empirical_item_marginals": item_probs,
        "marginal_log_likelihood": round(log_p, 4),
    }


def check_cohort_stats(
    solved_records: list[dict[str, Any]],
    world_kb: list[dict[str, Any]],
) -> dict[str, Any]:
    """Track cross-case reuse of KB concepts and derived rules across solved participants."""
    from collections import Counter

    hyp_fact_counts: Counter[str] = Counter()
    rule_counts: Counter[str] = Counter()
    derived_rule_counts: Counter[str] = Counter()
    total_core_steps = 0
    total_acc_steps = 0

    for rec in solved_records:
        for h in rec["hypotheses"]:
            if h["atom"]["pred"] == "holds":
                hyp_fact_counts[h["atom"]["args"][1]] += 1
        ev = rec["lean_eval"]
        total_core_steps += ev["coreStepCount"]
        total_acc_steps += ev["acceleratedStepCount"]
        for r in ev["rulesFiredCore"]:
            rule_counts[r] += 1
        for r in ev["rulesFiredAccelerated"]:
            if r.startswith("d_"):
                derived_rule_counts[r] += 1

    return {
        "n_solved": len(solved_records),
        "kb_entries": len(world_kb),
        "distinct_latent_facts_used": len(hyp_fact_counts),
        "latent_fact_usage": dict(hyp_fact_counts.most_common()),
        "core_rule_usage": dict(rule_counts.most_common()),
        "derived_rule_usage": dict(derived_rule_counts.most_common()),
        "total_core_steps": total_core_steps,
        "total_accelerated_steps": total_acc_steps,
        "total_step_reduction": total_core_steps - total_acc_steps,
        "step_reduction_pct": (
            round(100.0 * (total_core_steps - total_acc_steps) / total_core_steps, 2)
            if total_core_steps > 0
            else 0.0
        ),
    }
