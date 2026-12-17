#!/usr/bin/env python3
"""Agent-managed constrained NarrativeGraph search, multi-LLM replay, derived-rule mining,
and reasoning-process alignment loop for GSS survey reversal.

Managed by the coding agent (`agy`), invoking project Skills:
  1. `survey-story-propose`  — propose minimal, non-circular `H_latent` + tradeoffs
  2. `survey-kb-update`      — propose reusable domain KB additions (Lean-gated)
  3. `survey-rule-derive`    — mine multi-step shortcut rules (Lean-proved from coreRules)
  4. `survey-reasoning-audit`— compare `agy` natural-language explanations vs Lean trace
"""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from typing import Any, Callable

from lean_bridge import (
    DERIVED_RULES_PATH,
    HERE,
    KB_PATH,
    eval_case,
    get_core_rules,
    load_derived_rules,
    load_kb,
    save_derived_rules,
    save_kb,
    verify_derived_rule,
    verify_kb,
)
from skills_runtime import (
    invoke_derive_rules,
    invoke_explain_answers,
    invoke_kb_update,
    invoke_propose_story,
    invoke_reasoning_audit,
    run_multi_llm_replay,
)
from stats_constraints import check_cohort_stats, check_local_stats_constraints
from translator import (
    INT_TO_OPT,
    OPT_TO_INT,
    encode_background,
    load_dataset,
    render_answer_blind_narrativegraph,
    render_lean_trace_for_audit,
)

SUMMARY_PATH = HERE / "summary.json"
REPLAY_BACKENDS = ["agy", "codex", "claude-code"]


def _extract_lean_answers(lean_eval: dict[str, Any]) -> dict[str, int | None]:
    out: dict[str, int | None] = {}
    for item, opts in lean_eval["derivedAppraisalsCore"]:
        if len(opts) == 1 and opts[0] in OPT_TO_INT:
            out[item] = OPT_TO_INT[opts[0]]
        else:
            out[item] = None
    return out


def solve_participant(
    llm_fn: Callable[..., Any],
    bg_record: dict[str, Any],
    tg_record: dict[str, Any],
    questions: list[dict[str, Any]],
    target_statistics: dict[str, Any],
    world_kb: list[dict[str, Any]],
    derived_rules: list[dict[str, Any]],
    *,
    split: str = "development",
    replay_backends: list[str] = REPLAY_BACKENDS,
    max_iters: int = 3,
    min_audit_similarity: float = 0.80,
    llm_batch_fn: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Run the full closed search + Lean + multi-LLM replay + reasoning-audit loop on one person."""
    pid = bg_record["id"]
    target_answers = tg_record["answers"]
    story_facts = encode_background(bg_record)

    diagnostics: list[str] = []
    history: list[dict[str, Any]] = []
    kb_updates_applied: list[dict[str, Any]] = []

    best_record: dict[str, Any] | None = None

    for it in range(1, max_iters + 1):
        # 1. Invoke `survey-story-propose` skill (managed by agy)
        proposal = invoke_propose_story(
            llm_fn,
            bg_record=bg_record,
            story_facts=story_facts,
            target_answers=target_answers,
            questions=questions,
            world_kb=world_kb,
            prior_diagnostics=diagnostics,
            backend="agy",
        )
        hypotheses = proposal.get("hypotheses", [])
        missing_need = proposal.get("missing_kb_need")

        # Optional 1b. If skill flagged a missing general domain concept, invoke `survey-kb-update`
        if missing_need:
            kb_prop = invoke_kb_update(llm_fn, str(missing_need), world_kb, backend="agy")
            additions = kb_prop.get("additions", [])
            if additions:
                existing_atoms = {json.dumps(x["atom"], sort_keys=True) for x in world_kb}
                fresh_adds = [
                    a for a in additions
                    if json.dumps(a["atom"], sort_keys=True) not in existing_atoms
                ]
                if fresh_adds:
                    candidate_kb = world_kb + fresh_adds
                    kb_chk = verify_kb(candidate_kb)
                    if kb_chk.get("ok"):
                        world_kb[:] = candidate_kb
                        save_kb(world_kb)
                        kb_updates_applied.append(
                            {
                                "iter": it,
                                "added": fresh_adds,
                                "justification": kb_prop.get("justification", ""),
                            }
                        )
                    else:
                        diagnostics.append(
                            f"Iter {it} KB update rejected by Lean: {kb_chk.get('error')}"
                        )

        # 2. Run Lean 4 formal validation + derivation (`coreRules` and `derivedRules ++ coreRules`)
        case_data = {
            "id": pid,
            "storyFacts": story_facts,
            "hypotheses": hypotheses,
            "targetItems": ["satfin", "satjob", "health", "happy"],
        }
        lean_resp = eval_case(world_kb, case_data, derived_rules)
        if not lean_resp.get("ok"):
            err = f"Iter {it} Lean validation failed: {lean_resp.get('error')}"
            diagnostics.append(err)
            history.append({"iter": it, "stage": "lean_validate", "ok": False, "error": err})
            continue

        lean_eval = lean_resp["result"]
        cons = lean_eval["consistency"]
        lean_answers = _extract_lean_answers(lean_eval)
        lean_match = (lean_answers == target_answers) and cons["ok"] and lean_eval["appraisalsMatchExact"]

        if not lean_match:
            mismatches = [
                f"{k}: lean={lean_answers.get(k)} vs target={target_answers[k]} (raw={dict(lean_eval['derivedAppraisalsCore']).get(k)})"
                for k in ("satfin", "satjob", "health", "happy")
                if lean_answers.get(k) != target_answers[k]
            ]
            err = (
                f"Iter {it} Lean derivation mismatch. Consistency={cons}. "
                f"Item mismatches: {mismatches}. "
                f"Hint: verify exact reason names in world_kb and ensure every domain derives the exact opt_k."
            )
            diagnostics.append(err)
            history.append(
                {
                    "iter": it,
                    "stage": "lean_eval",
                    "ok": False,
                    "lean_answers": lean_answers,
                    "consistency": cons,
                }
            )
            continue

        # 3. Statistical & parsimony constraint check
        stats_chk = check_local_stats_constraints(
            target_answers, hypotheses, target_statistics, split=split
        )

        # 4. Multi-LLM Answer-Blind Replay across independent models (in parallel!)
        blind_story = render_answer_blind_narrativegraph(bg_record, story_facts, hypotheses, world_kb)
        replay = run_multi_llm_replay(
            llm_fn, blind_story, questions, replay_backends, llm_batch_fn=llm_batch_fn
        )
        replay_matches = {
            b: (r.get("ok") and r.get("answers") == target_answers)
            for b, r in replay.items()
        }
        all_replay_exact = all(replay_matches.values())

        # 5. Reasoning-Process Alignment Audit:
        #    Ask coding agent (agy) to explain each answer, then compare with Lean trace!
        expl_obj = invoke_explain_answers(
            llm_fn, bg_record, blind_story, target_answers, questions, backend="agy"
        )
        explanations = expl_obj.get("explanations", {})
        lean_trace_text = render_lean_trace_for_audit(lean_eval, story_facts, hypotheses)
        audit = invoke_reasoning_audit(
            llm_fn,
            bg_record=bg_record,
            target_answers=target_answers,
            agent_explanations=explanations,
            lean_trace_text=lean_trace_text,
            lean_eval=lean_eval,
            reviewer_backend="claude-code",
        )
        audit_sim = float(audit.get("overall_similarity", 0.0))
        audit_ok = audit_sim >= min_audit_similarity

        record = {
            "id": pid,
            "split": split,
            "iter_solved": it,
            "target_answers": target_answers,
            "story_facts": story_facts,
            "hypotheses": hypotheses,
            "rationale": proposal.get("rationale", ""),
            "blind_story": blind_story,
            "lean_eval": lean_eval,
            "lean_answers": lean_answers,
            "stats_check": stats_chk,
            "multi_llm_replay": replay,
            "replay_matches": replay_matches,
            "all_replay_exact": all_replay_exact,
            "agent_explanations": explanations,
            "reasoning_audit": audit,
            "audit_ok": audit_ok,
            "kb_updates_applied": kb_updates_applied,
            "history": history,
            "fully_verified": bool(lean_match and stats_chk["ok"] and all_replay_exact and audit_ok),
        }
        best_record = record
        history.append(
            {
                "iter": it,
                "stage": "complete",
                "lean_match": lean_match,
                "replay_matches": replay_matches,
                "audit_similarity": audit_sim,
            }
        )

        if record["fully_verified"]:
            return record

        # Feed concrete replay or alignment diagnostics into next iteration
        if not all_replay_exact:
            for b, r in replay.items():
                if not replay_matches[b]:
                    diagnostics.append(
                        f"Iter {it} multi-LLM replay mismatch on `{b}`: got {r.get('answers')} vs target {target_answers} "
                        f"(reasons={r.get('brief_reasons')}). Strengthen or clarify upstream life circumstances / tradeoffs without answer laundering."
                    )
        if not audit_ok:
            diagnostics.append(
                f"Iter {it} reasoning-audit similarity too low ({audit_sim:.2f} < {min_audit_similarity}): "
                f"suggested_refinement={audit.get('suggested_refinement')}"
            )

    if best_record is not None:
        return best_record
    return {
        "id": pid,
        "split": split,
        "target_answers": target_answers,
        "fully_verified": False,
        "diagnostics": diagnostics,
        "history": history,
    }


def mine_and_verify_derived_rules(
    llm_fn: Callable[..., Any],
    solved_records: list[dict[str, Any]],
    derived_rules: list[dict[str, Any]],
) -> dict[str, Any]:
    """Invoke `survey-rule-derive` and verify every candidate via Lean `synthesizeWitness`."""
    core_rules = get_core_rules()
    existing_ids = [d["rule"]["id"] for d in derived_rules]
    proposal = invoke_derive_rules(
        llm_fn,
        core_rules=core_rules,
        solved_traces=solved_records,
        existing_derived_ids=existing_ids,
        backend="agy",
    )
    candidates = proposal.get("candidates", [])
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []

    for cand in candidates:
        cid = cand.get("id", "")
        if cid in existing_ids:
            continue
        res = verify_derived_rule(cand)
        if res.get("ok") and res.get("verified"):
            entry = res["entry"]
            derived_rules.append(entry)
            existing_ids.append(cid)
            accepted.append(
                {
                    "id": cid,
                    "coreStepsCompressed": res["coreStepsCompressed"],
                    "summary": cand.get("summary", ""),
                    "witness_rules": [w["ruleId"] for w in entry["witness"]],
                }
            )
        else:
            rejected.append({"id": cid, "error": res.get("error", "unknown")})

    if accepted:
        save_derived_rules(derived_rules)

    return {
        "proposed_count": len(candidates),
        "accepted": accepted,
        "rejected": rejected,
        "total_verified_derived_rules": len(derived_rules),
    }


def run_counterfactual_check(
    llm_fn: Callable[..., Any],
    solved_record: dict[str, Any],
    bg_record: dict[str, Any],
    questions: list[dict[str, Any]],
    world_kb: list[dict[str, Any]],
    derived_rules: list[dict[str, Any]],
    replay_backends: list[str] = REPLAY_BACKENDS,
    llm_batch_fn: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Perturb `finances_improving` -> `finances_worsening` on a solved case and verify
    that BOTH Lean and all independent LLMs shift `satfin` coherently toward opt_3!"""
    pid = solved_record["id"]
    cf_facts = deepcopy(solved_record["story_facts"])
    changed = False
    for n in cf_facts:
        if n["atom"] == {"pred": "holds", "args": [pid, "finances_improving"]}:
            n["atom"]["args"][1] = "finances_worsening"
            n["source"] = f"{pid}/counterfactual_finalter_worse"
            changed = True
    if not changed:
        return {"skipped": True, "reason": "finances_improving not present in record"}

    # Remove satfin balanced_tradeoff since finances_improving no longer supports satfin
    cf_hyps = [
        h for h in deepcopy(solved_record["hypotheses"])
        if not (h["atom"]["pred"] == "balanced_tradeoff" and h["atom"]["args"][1] == "satfin")
    ]
    cf_bg = deepcopy(bg_record)
    cf_bg["attributes"]["finalter"]["raw_code"] = 2
    cf_bg["attributes"]["finalter"]["display_value"] = "worse"

    lean_cf = eval_case(
        world_kb,
        {
            "id": f"{pid}_cf_finWorse",
            "storyFacts": cf_facts,
            "hypotheses": cf_hyps,
            "targetItems": ["satfin", "satjob", "health", "happy"],
        },
        derived_rules,
    )
    cf_lean_ans = _extract_lean_answers(lean_cf["result"]) if lean_cf.get("ok") else {}
    cf_blind = render_answer_blind_narrativegraph(cf_bg, cf_facts, cf_hyps, world_kb)
    cf_replay = run_multi_llm_replay(
        llm_fn, cf_blind, questions, replay_backends, llm_batch_fn=llm_batch_fn
    )
    return {
        "skipped": False,
        "perturbation": "finalter: better -> worse (finances_improving -> finances_worsening)",
        "original_satfin": solved_record["target_answers"]["satfin"],
        "counterfactual_lean_answers": cf_lean_ans,
        "counterfactual_replay": {
            b: r.get("answers") for b, r in cf_replay.items()
        },
        "all_shifted_satfin_to_3": (
            cf_lean_ans.get("satfin") == 3
            and all((r.get("answers") or {}).get("satfin") == 3 for r in cf_replay.values())
        ),
    }


def run_study(
    llm_fn: Callable[..., Any],
    participant_specs: list[tuple[str, str]],
    *,
    replay_backends: list[str] = REPLAY_BACKENDS,
    max_iters: int = 3,
    min_audit_similarity: float = 0.80,
    reset_derived_rules: bool = True,
    llm_batch_fn: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Run the full end-to-end study across a list of `(split, participant_id)` pairs."""
    ds = load_dataset()
    world_kb = load_kb()
    kb_chk = verify_kb(world_kb)
    assert kb_chk.get("ok"), f"Initial KB failed Lean check: {kb_chk}"

    if reset_derived_rules:
        derived_rules: list[dict[str, Any]] = []
        save_derived_rules(derived_rules)
    else:
        derived_rules = load_derived_rules()

    solved: list[dict[str, Any]] = []
    bg_map: dict[str, dict[str, Any]] = {}

    for split, pid in participant_specs:
        bg = ds["dev_bg"][pid] if split == "development" else ds["eval_bg"][pid]
        tg = ds["dev_tg"][pid] if split == "development" else ds["eval_tg"][pid]
        bg_map[pid] = bg
        rec = solve_participant(
            llm_fn,
            bg_record=bg,
            tg_record=tg,
            questions=ds["questions"],
            target_statistics=ds["target_statistics"],
            world_kb=world_kb,
            derived_rules=derived_rules,
            split=split,
            replay_backends=replay_backends,
            max_iters=max_iters,
            min_audit_similarity=min_audit_similarity,
            llm_batch_fn=llm_batch_fn,
        )
        solved.append(rec)

    # Phase 2: Mine & Lean-verify derived shortcut rules from the solved core traces
    lean_valid_solved = [r for r in solved if "lean_eval" in r]
    derivation_report = mine_and_verify_derived_rules(llm_fn, lean_valid_solved, derived_rules)

    # Phase 3: Re-evaluate EVERY solved case with the newly Lean-verified derived shortcut rules
    # to confirm 100% identical appraisals + measure exact step reduction!
    for rec in lean_valid_solved:
        re_eval = eval_case(
            world_kb,
            {
                "id": rec["id"],
                "storyFacts": rec["story_facts"],
                "hypotheses": rec["hypotheses"],
                "targetItems": ["satfin", "satjob", "health", "happy"],
            },
            derived_rules,
        )
        assert re_eval.get("ok") and re_eval["result"]["appraisalsMatchExact"]
        rec["lean_eval"] = re_eval["result"]

    cohort = check_cohort_stats(lean_valid_solved, world_kb)

    # Phase 4: Counterfactual sensitivity check on P0997 (if present)
    cf_report = None
    for rec in lean_valid_solved:
        if rec["id"] == "P0997":
            cf_report = run_counterfactual_check(
                llm_fn,
                rec,
                bg_map["P0997"],
                ds["questions"],
                world_kb,
                derived_rules,
                replay_backends,
                llm_batch_fn=llm_batch_fn,
            )
            break

    summary = {
        "study": "survey-reversal-v1",
        "replay_backends": replay_backends,
        "kb_verified": verify_kb(world_kb),
        "derivation_report": derivation_report,
        "cohort_stats": cohort,
        "counterfactual_check": cf_report,
        "participants": solved,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n")
    return summary
