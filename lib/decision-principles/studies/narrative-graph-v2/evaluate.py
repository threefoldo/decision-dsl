#!/usr/bin/env python3
"""DecisionDSL v2 (NarrativeGraph) evaluation, validation, and control harness.

Usage:
  python3 lib/decision-principles/studies/narrative-graph-v2/evaluate.py
  python3 lib/decision-principles/studies/narrative-graph-v2/evaluate.py --case HappyDB-78836
  python3 lib/decision-principles/studies/narrative-graph-v2/evaluate.py --validate < story.json
"""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1]
KB_PATH = HERE / "world_kb.json"
CASES_PATH = HERE / "cases.jsonl"
SUMMARY_PATH = HERE.parent / "narrative-graph-v2-1" / "curated_replay.json"
NATIVE_BIN = LIB / ".lake/build/bin/narrative-graph-v2"


def find_lake() -> str:
    lake = shutil.which("lake") or str(Path.home() / ".elan/bin/lake")
    if not Path(lake).is_file():
        raise RuntimeError("Install elan and the Lean toolchain pinned in lib/decision-principles/lean-toolchain.")
    return lake


@lru_cache(maxsize=1)
def ensure_built() -> str:
    """Check the source dependencies once per process, even if an old binary exists."""
    lake = find_lake()
    proc = subprocess.run([lake, "build", "narrative-graph-v2"], cwd=LIB, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"lake build narrative-graph-v2 failed:\n{proc.stdout}\n{proc.stderr}")
    return lake


def lean_run(flag: str, stdin_text: str = "") -> str:
    ensure_built()
    proc = subprocess.run(
        [str(NATIVE_BIN), flag], cwd=LIB, input=stdin_text, capture_output=True, text=True
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Lean runner failed ({flag}):\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout


def load_kb() -> list:
    return json.loads(KB_PATH.read_text())


def load_cases() -> list:
    return [json.loads(line) for line in CASES_PATH.read_text().splitlines() if line.strip()]


def run_batch(requests: list) -> list:
    payload = "\n".join(json.dumps(r) for r in requests) + "\n"
    raw = lean_run("--batch", payload)
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    if len(rows) != len(requests):
        raise RuntimeError(f"Expected {len(requests)} responses, got {len(rows)}")
    return rows


def atom_sig(node: dict) -> tuple:
    a = node["atom"]
    return (a["pred"], tuple(a["args"]), node["kind"], node["phase"])


def before_sigs(res: dict) -> set:
    return {atom_sig(n) for n in res["materialized"] if n["phase"] == "before"}


def all_sigs(res: dict) -> set:
    return {atom_sig(n) for n in res["materialized"]}


def adversarial_kb_noise() -> list:
    return [
        {"atom": {"pred": "instance_of", "args": ["UnrelatedFestival", "major_family_holiday"]}, "kind": "worldKnowledge", "phase": "before", "source": "adv/noise1", "depth": 0},
        {"atom": {"pred": "norm_of", "args": ["synthetic_ritual", "synthetic_obligation"]}, "kind": "worldKnowledge", "phase": "before", "source": "adv/noise2", "depth": 0},
        {"atom": {"pred": "promotes", "args": ["synthetic_action_cat", "synthetic_goal"]}, "kind": "worldKnowledge", "phase": "before", "source": "adv/noise3", "depth": 0},
        {"atom": {"pred": "harms", "args": ["synthetic_bad_cat", "synthetic_goal"]}, "kind": "worldKnowledge", "phase": "before", "source": "adv/noise4", "depth": 0},
        {"atom": {"pred": "imposes_cost", "args": ["synthetic_prop", "synthetic_cost"]}, "kind": "worldKnowledge", "phase": "before", "source": "adv/noise5", "depth": 0},
        {"atom": {"pred": "instance_of", "args": ["synthetic_joy", "positive_feeling"]}, "kind": "worldKnowledge", "phase": "after", "source": "adv/noise6", "depth": 0},
    ]


def verify_library(kb: list | None = None) -> dict:
    """Verify universalRules and world_kb.json directly in Lean 4 before running cases."""
    kb_data = load_kb() if kb is None else kb
    rules_raw = lean_run("--rules")
    r_check = json.loads(lean_run("--verify-rules", rules_raw))
    kb_check = json.loads(lean_run("--verify-kb", json.dumps(kb_data)))
    if not r_check.get("ok"):
        raise RuntimeError(f"Lean rule library verification failed: {r_check.get('error')}")
    if not kb_check.get("ok"):
        raise RuntimeError(f"Lean world KB verification failed: {kb_check.get('error')}")
    return {"rules": r_check, "kb": kb_check}


def run_experiment(write_summary: bool = False) -> dict:
    kb = load_kb()
    verify_library(kb)
    cases = load_cases()
    noise_kb = kb + adversarial_kb_noise()

    # Six controls per case (120 total)
    # 0: 0-hyp, 1: +bridge, 2: no .after, 3: .before only, 4: adversarial KB, 5: reversed dots
    requests = []
    for c in cases:
        c_no_after = deepcopy(c)
        c_no_after["dots"] = [d for d in c["dots"] if d["phase"] != "after"]
        c_before = deepcopy(c)
        c_before["dots"] = [d for d in c["dots"] if d["phase"] == "before"]
        c_rev = deepcopy(c)
        c_rev["dots"] = list(reversed(c["dots"]))

        requests.extend([
            {"worldKB": kb, "story": c, "useBridges": False},
            {"worldKB": kb, "story": c, "useBridges": True},
            {"worldKB": kb, "story": c_no_after, "useBridges": False},
            {"worldKB": kb, "story": c_before, "useBridges": False},
            {"worldKB": noise_kb, "story": c, "useBridges": False},
            {"worldKB": kb, "story": c_rev, "useBridges": False},
        ])

    responses = run_batch(requests)
    rules_list = json.loads(lean_run("--rules"))
    rule_ids = [r["id"] for r in rules_list]

    controls = Counter()
    rule_reuse_0 = defaultdict(list)
    rule_reuse_1 = defaultdict(list)
    kb_key = lambda a: f"{a['pred']}({', '.join(a['args'])})"
    kb_atom_set = {kb_key(n["atom"]) for n in kb}
    kb_reuse = {k: [] for k in sorted(kb_atom_set)}
    max_depths = []
    by_dataset = defaultdict(lambda: {"cases": 0, "zero_hyp_closed": 0, "tension": 0, "null_open": 0, "bridged_closed": 0})
    by_batch = defaultdict(lambda: {"cases": 0, "zero_hyp_closed": 0, "tension": 0, "null_open": 0, "bridged_closed": 0})
    case_rows = []

    for i, c in enumerate(cases):
        chunk = responses[i * 6 : (i + 1) * 6]
        for j, env in enumerate(chunk):
            if not env.get("ok"):
                raise RuntimeError(f"Case {c['id']} run {j} failed: {env.get('error')}")
        r0, r1, r_no_after, r_before, r_adv, r_rev = [x["result"] for x in chunk]

        # Controls
        if r0["coverage"]["hypothesisCount"] != 0:
            controls["silent_hypothesis_fail"] += 1
        if before_sigs(r0) != before_sigs(r_no_after):
            controls["post_outcome_isolation_fail"] += 1
        if before_sigs(r0) != before_sigs(r_before):
            controls["decision_blindness_fail"] += 1
        if all_sigs(r0) != all_sigs(r_adv):
            controls["adversarial_kb_fail"] += 1
        if all_sigs(r0) != all_sigs(r_rev):
            controls["order_invariance_fail"] += 1

        for rid in r0["rulesFired"]:
            rule_reuse_0[rid].append(c["id"])
        for rid in r1["rulesFired"]:
            rule_reuse_1[rid].append(c["id"])

        used_kb_here = set()
        for st in r1["steps"]:
            for prem in st["premises"]:
                pk = kb_key(prem)
                if pk in kb_atom_set:
                    used_kb_here.add(pk)
        for pk in used_kb_here:
            kb_reuse[pk].append(c["id"])
        if r1["materialized"]:
            max_depths.append(max(n["depth"] for n in r1["materialized"]))

        c0 = r0["coverage"]
        c1 = r1["coverage"]
        is_null = (c0["materializedCount"] == 0 and len(c0["unconnected"]) > 0)
        closed0 = (len(c0["unconnected"]) == 0)
        closed1 = (len(c1["unconnected"]) == 0)

        for bucket in (by_dataset[c["dataset"]], by_batch[c["batch"]]):
            bucket["cases"] += 1
            if closed0:
                bucket["zero_hyp_closed"] += 1
            if c0["hasTension"]:
                bucket["tension"] += 1
            if is_null:
                bucket["null_open"] += 1
            if closed1:
                bucket["bridged_closed"] += 1

        case_rows.append({
            "id": c["id"],
            "dataset": c["dataset"],
            "domain": c["domain"],
            "batch": c["batch"],
            "visible": c0["visibleCount"],
            "materialized_0hyp": c0["materializedCount"],
            "connected_0hyp": c0["connected"],
            "open_0hyp": c0["unconnected"],
            "unopposed": c0["unopposedAction"],
            "has_tension": c0["hasTension"],
            "has_substitute": c0["hasSubstitute"],
            "bridges": c1["hypothesisCount"],
            "open_bridged": c1["unconnected"],
            "rules_fired_0hyp": r0["rulesFired"],
            "rules_fired_bridged": r1["rulesFired"],
        })

    kb_used = {k: v for k, v in kb_reuse.items() if v}
    kb_reused_2plus = [k for k, v in kb_used.items() if len(v) >= 2]
    single_use_kb = [k for k, v in kb_used.items() if len(v) == 1]
    mean_kb_reuse = round(sum(len(v) for v in kb_used.values()) / max(1, len(kb_used)), 2)
    mean_depth = round(sum(max_depths) / max(1, len(max_depths)), 2)

    summary = {
        "version": "DecisionDSL v2 (DecisionPrinciples.V2.NarrativeGraph)",
        "universal_rule_count": len(rule_ids),
        "world_kb_fact_count": len(kb),
        "total_cases": len(cases),
        "total_lean_evaluations": len(requests),
        "compression": {
            "cases_per_universal_rule": round(len(cases) / len(rule_ids), 2),
            "cases_per_kb_fact": round(len(cases) / max(1, len(kb)), 2),
            "kb_facts_used": len(kb_used),
            "kb_facts_reused_2plus_cases": len(kb_reused_2plus),
            "mean_cases_per_used_kb_fact": mean_kb_reuse,
            "single_use_kb_facts": single_use_kb,
            "mean_max_derivation_depth": mean_depth,
            "kb_reuse_detail": kb_reuse,
        },
        "control_failures": {
            "silent_hypothesis": controls["silent_hypothesis_fail"],
            "post_outcome_isolation": controls["post_outcome_isolation_fail"],
            "decision_blindness": controls["decision_blindness_fail"],
            "adversarial_kb_non_interference": controls["adversarial_kb_fail"],
            "story_dot_order_invariance": controls["order_invariance_fail"],
        },
        "by_batch": dict(by_batch),
        "by_dataset": dict(by_dataset),
        "rule_reuse_bridged": {rid: rule_reuse_1[rid] for rid in rule_ids},
        "rules_reused_2plus_cases": sum(1 for rid in rule_ids if len(rule_reuse_1[rid]) >= 2),
        "cases": case_rows,
    }
    if write_summary:
        SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def print_summary(summary: dict) -> None:
    print(f"=== {summary['version']} ===")
    print(f"Universal rules: {summary['universal_rule_count']} (fixed O(1)) | "
          f"Shared KB facts: {summary['world_kb_fact_count']} | "
          f"Cases: {summary['total_cases']} | Lean evaluations: {summary['total_lean_evaluations']}")
    print("Control failures:", summary["control_failures"])
    print("\nBy Batch (Batch 1 = 8 core; Batch 2 = 12 fresh cross-domain, +0 rules):")
    for b, stats in summary["by_batch"].items():
        print(f"  {b:8s}: cases={stats['cases']:2d} | 0-hyp closed={stats['zero_hyp_closed']:2d} | "
              f"tension={stats['tension']:2d} | null-open={stats['null_open']} | +bridge closed={stats['bridged_closed']:2d}")
    print("\nBy Dataset (all 6 repository datasets):")
    for ds, stats in summary["by_dataset"].items():
        print(f"  {ds:18s}: cases={stats['cases']:2d} | 0-hyp closed={stats['zero_hyp_closed']:2d} | "
              f"tension={stats['tension']:2d} | null-open={stats['null_open']} | +bridge closed={stats['bridged_closed']:2d}")
    print(f"\nRule reuse: {summary['rules_reused_2plus_cases']}/{summary['universal_rule_count']} universal rules fire across >=2 cases.")
    for rid, cids in summary["rule_reuse_bridged"].items():
        print(f"  {rid:28s}: {len(cids):2d}/{summary['total_cases']} cases")
    comp = summary["compression"]
    print(f"\nCompression audit:")
    print(f"  KB facts: {summary['world_kb_fact_count']} total | {comp['kb_facts_used']} used | "
          f"{comp['kb_facts_reused_2plus_cases']}/{comp['kb_facts_used']} reused >=2 cases "
          f"(mean {comp['mean_cases_per_used_kb_fact']} cases/fact)")
    print(f"  Mean max derivation depth (non-null cases): {comp['mean_max_derivation_depth']}")
    if comp["single_use_kb_facts"]:
        print(f"  Single-use KB facts (monitor for compression): {comp['single_use_kb_facts']}")


def print_compression(summary: dict) -> None:
    comp = summary["compression"]
    print(f"=== DecisionDSL v2 Compression Audit ({summary['total_cases']} cases) ===")
    print(f"Universal rules: {summary['universal_rule_count']} (cases/rule = {comp['cases_per_universal_rule']}; "
          f"{summary['rules_reused_2plus_cases']}/{summary['universal_rule_count']} reused >=2 cases)")
    print(f"World KB facts:  {summary['world_kb_fact_count']} (cases/fact = {comp['cases_per_kb_fact']}; "
          f"{comp['kb_facts_reused_2plus_cases']}/{comp['kb_facts_used']} used facts reused >=2 cases; "
          f"mean = {comp['mean_cases_per_used_kb_fact']} cases/fact)")
    print(f"Mean max derivation depth: {comp['mean_max_derivation_depth']} hops")
    print("\nKB fact usage across cases:")
    for fact, cids in sorted(comp["kb_reuse_detail"].items(), key=lambda kv: (-len(kv[1]), kv[0])):
        flag = "  [single-use]" if len(cids) == 1 else ""
        print(f"  {len(cids):2d}/{summary['total_cases']}  {fact}{flag}")


def inspect_one(case_id: str, use_bridges: bool) -> None:
    kb = load_kb()
    cases = {c["id"]: c for c in load_cases()}
    if case_id not in cases:
        raise SystemExit(f"Unknown case ID: {case_id}")
    req = {"worldKB": kb, "story": cases[case_id], "useBridges": use_bridges}
    env = json.loads(lean_run("--eval", json.dumps(req)))
    if not env.get("ok"):
        raise SystemExit(f"Error: {env.get('error')}")
    res = env["result"]
    cov = res["coverage"]
    print(f"=== {res['id']} ({res['dataset']} / {res['domain']}) | useBridges={use_bridges} ===")
    print(f"Coverage: visible={cov['visibleCount']} materialized={cov['materializedCount']} "
          f"hyps={cov['hypothesisCount']} connected={cov['connected']} open={cov['unconnected']}")
    print("Materialized invisible dots:")
    for n in res["materialized"]:
        a = n["atom"]
        args = ", ".join(a["args"])
        print(f"  d={n['depth']} [{n['kind']} | {n['phase']}] {a['pred']}({args})  (via {n['source']})")
    print("Derivation steps:")
    for st in res["steps"]:
        prems = " & ".join(f"{p['pred']}({', '.join(p['args'])})" for p in st["premises"])
        c = st["conclusion"]
        print(f"  [{st['ruleId']}] {prems} ==> {c['pred']}({', '.join(c['args'])})")


def validate_stdin() -> int:
    kb = load_kb()
    raw = sys.stdin.read().strip()
    story = json.loads(raw)
    req = {"worldKB": kb, "story": story, "useBridges": False}
    out = json.loads(lean_run("--validate", json.dumps(req)))
    print(json.dumps(out))
    return 0 if out.get("ok") else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true", help="Validate one StoryPayload JSON from stdin")
    ap.add_argument("--verify-library", action="store_true", help="Verify universalRules and world_kb.json directly in Lean 4")
    ap.add_argument("--compression", action="store_true", help="Print detailed rule and world-KB compression audit")
    ap.add_argument("--case", type=str, help="Inspect one case ID in detail")
    ap.add_argument("--bridges", action="store_true", help="Include bridges when using --case")
    args = ap.parse_args()
    if args.validate:
        return validate_stdin()
    if args.verify_library:
        res = verify_library()
        print(json.dumps(res, indent=2))
        return 0
    if args.case:
        inspect_one(args.case, args.bridges)
        return 0
    summary = run_experiment()
    if args.compression:
        print_compression(summary)
    else:
        print_summary(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
