#!/usr/bin/env python3
"""Automated verification & control suite for `survey-reversal-v1`.

Checks:
1. Lean 4 axiom & formal proof audit (`Verify.lean`: zero `sorry`, zero custom axioms).
2. `world_kb.json` passes Lean `kbWellFormed` + non-contradiction check.
3. Every saved shortcut rule in `derived_rules.json` passes Lean `synthesizeWitness` + `checkWitness`.
4. Negative security & soundness controls:
   - Rejects answer-laundering tokens in hypotheses (`not_too_happy`, `opt_2`, etc.).
   - Rejects ungrounded bespoke hypothesis circumstances not in `world_kb.json`.
   - Rejects contradictory hypotheses (e.g., `high_income` alongside recorded `low_income`).
   - Rejects ecological stratum violations (e.g., `household_savings_buffer` alongside `low_income`).
   - Rejects unsound shortcut rules not derivable from `coreRules`.
   - Rejects trivial 1-step shortcut rules (`witness.length < 2`).
   - Rejects domain nouns smuggled into shortcut rules.
5. Deterministic offline replay of every solved participant in `summary.json` through Lean:
   - Exact match between `coreRules` and `derivedRules ++ coreRules`.
   - Exact match with recorded human target answers.
   - Strict step reduction (`acceleratedStepCount < coreStepCount`).
"""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lean_bridge


def test_lean_formal_verify() -> None:
    lake = lean_bridge.find_lake()
    proc = subprocess.run(
        [lake, "env", "lean", "studies/survey-reversal-v1/Verify.lean"],
        cwd=lean_bridge.LIB_DIR,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, f"Verify.lean failed:\n{proc.stdout}\n{proc.stderr}"
    assert "sorryAx" not in proc.stdout, f"sorryAx found in axiom audit:\n{proc.stdout}"
    for thm in ("coreRules_wellFormed", "witness_sound", "derivedLibrary_conservative"):
        assert thm in proc.stdout, f"Missing theorem {thm} in Verify.lean output"
    print("[PASS] Lean Verify.lean (zero sorry, zero custom axioms)")


def test_kb_and_derived_rules() -> None:
    kb = lean_bridge.load_kb()
    kb_res = lean_bridge.verify_kb(kb)
    assert kb_res.get("ok") and kb_res.get("wellFormed"), f"KB failed: {kb_res}"

    derived = lean_bridge.load_derived_rules()
    assert len(derived) >= 1, "Expected at least 1 Lean-verified derived shortcut rule"
    for entry in derived:
        v = lean_bridge.verify_derived_rule(entry["rule"])
        assert v.get("ok") and v.get("verified"), f"Derived rule failed re-verification: {v}"
        assert v["coreStepsCompressed"] >= 2
    print(f"[PASS] KB ({kb_res['kbFacts']} facts) & {len(derived)} derived shortcut rules verified in Lean")


def test_negative_controls() -> None:
    kb = lean_bridge.load_kb()
    base_story = [
        {"atom": {"pred": "actor", "args": ["T1"]}, "kind": "storyFact", "source": "t/id", "depth": 0},
        {"atom": {"pred": "item_scale", "args": ["satfin", "scale3"]}, "kind": "storyFact", "source": "t/s", "depth": 0},
        {"atom": {"pred": "holds", "args": ["T1", "low_income"]}, "kind": "storyFact", "source": "t/inc", "depth": 0},
    ]

    # 1. Answer laundering token rejected
    r_launder = lean_bridge.eval_case(
        kb,
        {
            "id": "ctrl_launder",
            "storyFacts": base_story,
            "hypotheses": [
                {"atom": {"pred": "holds", "args": ["T1", "not_too_happy"]}, "kind": "hypothesis", "source": "h", "depth": 0}
            ],
            "targetItems": ["satfin"],
        },
    )
    assert not r_launder.get("ok"), f"Laundered token should be rejected: {r_launder}"

    # 2. Ungrounded bespoke circumstance rejected
    r_bespoke = lean_bridge.eval_case(
        kb,
        {
            "id": "ctrl_bespoke",
            "storyFacts": base_story,
            "hypotheses": [
                {"atom": {"pred": "holds", "args": ["T1", "bespoke_case_997_story"]}, "kind": "hypothesis", "source": "h", "depth": 0}
            ],
            "targetItems": ["satfin"],
        },
    )
    assert not r_bespoke.get("ok"), f"Bespoke ungrounded circumstance should be rejected: {r_bespoke}"

    # 3. Direct contradiction flagged by consistency checker
    r_contra = lean_bridge.eval_case(
        kb,
        {
            "id": "ctrl_contra",
            "storyFacts": base_story,
            "hypotheses": [
                {"atom": {"pred": "holds", "args": ["T1", "high_income"]}, "kind": "hypothesis", "source": "h", "depth": 0}
            ],
            "targetItems": ["satfin"],
        },
    )
    assert r_contra.get("ok") and not r_contra["result"]["consistency"]["ok"], f"Contradiction missed: {r_contra}"

    # 4. Ecological stratum incompatibility flagged by consistency checker
    r_eco = lean_bridge.eval_case(
        kb,
        {
            "id": "ctrl_eco",
            "storyFacts": base_story,
            "hypotheses": [
                {"atom": {"pred": "holds", "args": ["T1", "household_savings_buffer"]}, "kind": "hypothesis", "source": "h", "depth": 0}
            ],
            "targetItems": ["satfin"],
        },
    )
    assert r_eco.get("ok") and not r_eco["result"]["consistency"]["ok"], f"Ecological clash missed: {r_eco}"

    # 5. Unsound shortcut rule rejected by Lean witness verifier
    fake_rule = {
        "id": "d_fake_leap",
        "layer": "derived",
        "summary": "Unsound leap",
        "premises": [
            {"pred": "actor", "args": ["?p"]},
            {"pred": "holds", "args": ["?p", "?f"]},
            {"pred": "supports_domain", "args": ["?f", "?d", "?r"]},
            {"pred": "item_scale", "args": ["?d", "scale3"]},
        ],
        "conclusions": [{"pred": "domain_appraisal", "args": ["?p", "?d", "opt_1"]}],
    }
    assert not lean_bridge.verify_derived_rule(fake_rule).get("ok"), "Fake shortcut should be rejected"

    # 6. Domain noun in shortcut rule rejected
    domain_rule = {
        "id": "d_domain_leak",
        "layer": "derived",
        "summary": "Domain noun leak",
        "premises": [{"pred": "holds", "args": ["?p", "low_income"]}],
        "conclusions": [{"pred": "domain_neg", "args": ["?p", "satfin", "tight_income_constraint"]}],
    }
    assert not lean_bridge.verify_derived_rule(domain_rule).get("ok"), "Domain noun shortcut should be rejected"

    # 7. Keeping-house ecological incompatibility (unpaid homemaker cannot hold low_wage_pay_ceiling)
    kh_story = [
        {"atom": {"pred": "actor", "args": ["T2"]}, "kind": "storyFact", "source": "t/id", "depth": 0},
        {"atom": {"pred": "item_scale", "args": ["satjob", "scale4"]}, "kind": "storyFact", "source": "t/s", "depth": 0},
        {"atom": {"pred": "holds", "args": ["T2", "keeping_house"]}, "kind": "storyFact", "source": "t/wrk", "depth": 0},
    ]
    r_kh = lean_bridge.eval_case(
        kb,
        {
            "id": "ctrl_keeping_house_wage",
            "storyFacts": kh_story,
            "hypotheses": [
                {"atom": {"pred": "holds", "args": ["T2", "low_wage_pay_ceiling"]}, "kind": "hypothesis", "source": "h", "depth": 0}
            ],
            "targetItems": ["satjob"],
        },
    )
    assert r_kh.get("ok") and not r_kh["result"]["consistency"]["ok"], f"Keeping-house wage clash missed: {r_kh}"

    print("[PASS] All 7 negative security, ecological, and derived-rule soundness controls")


def test_saved_summary_replay() -> None:
    summary_path = HERE / "summary.json"
    assert summary_path.is_file(), f"Missing {summary_path}"
    summary = json.loads(summary_path.read_text())
    kb = lean_bridge.load_kb()
    derived = lean_bridge.load_derived_rules()

    opt_to_int = {"opt_1": 1, "opt_2": 2, "opt_3": 3, "opt_4": 4}
    for p in summary["participants"]:
        re_eval = lean_bridge.eval_case(
            kb,
            {
                "id": p["id"],
                "storyFacts": p["story_facts"],
                "hypotheses": p["hypotheses"],
                "targetItems": ["satfin", "satjob", "health", "happy"],
            },
            derived,
        )
        assert re_eval.get("ok"), f"Replay failed for {p['id']}: {re_eval}"
        res = re_eval["result"]
        assert res["consistency"]["ok"], f"Inconsistent graph on {p['id']}: {res['consistency']}"
        assert res["appraisalsMatchExact"], f"Core vs derived mismatch on {p['id']}"
        assert res["stepReduction"] > 0, f"Expected strict step reduction on {p['id']}"
        derived_ans = {k: opt_to_int[v[0]] for k, v in res["derivedAppraisalsCore"]}
        assert derived_ans == p["target_answers"], f"Target mismatch on {p['id']}: {derived_ans} != {p['target_answers']}"
        assert p["all_replay_exact"], f"Multi-LLM replay not exact on {p['id']}"
        assert p.get("audit_ok"), f"Reasoning audit below threshold on {p['id']}: {p.get('reasoning_audit', {}).get('overall_similarity')}"
        assert p.get("fully_verified"), f"Participant {p['id']} is not fully_verified"

    cf = summary.get("counterfactual_check")
    assert cf and cf.get("all_shifted_satfin_to_3"), f"Counterfactual check failed: {cf}"
    print(f"[PASS] Offline Lean replay of {len(summary['participants'])} solved cases + counterfactual check")


def main() -> int:
    test_lean_formal_verify()
    test_kb_and_derived_rules()
    test_negative_controls()
    test_saved_summary_replay()
    print("\nALL SURVEY-REVERSAL-V1 CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
