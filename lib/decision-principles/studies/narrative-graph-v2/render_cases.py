#!/usr/bin/env python3
"""Render minimal human-verifiable narrative graphs (Problem + Complete Narrative Graphs) from Lean.

Every graph is computed by Lean 4 (`Run.lean`) using the kernel-verified 18 universal
rules (`universalRules_wellFormed`) and Lean-verified world KB (`kbWellFormed`).

Usage:
  python3 lib/decision-principles/studies/narrative-graph-v2/render_cases.py
  python3 lib/decision-principles/studies/narrative-graph-v2/render_cases.py --case HappyDB-78836
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CASES_MD = HERE / "CASES.md"
sys.path.insert(0, str(HERE))
import evaluate as ev

# Concise source-grounded problem statements for all 20 real repository cases
PROBLEMS = {
    "HappyDB-78836": "Visiting family for Easter meant driving six hours there and six hours back. The length of the trip had led the writer to plan to stay away. **Decision:** Changed their mind, drove home, and spent Easter with family (reason unstated). **After:** Reported no regrets.",
    "HappyDB-75932": "Eating out with a friend one morning. The writer usually ordered soda and was trying to get healthy again. **Decision:** Asked for water instead of their usual soda. **After:** Felt good about the change.",
    "HappyDB-114065": "A washer and dryer were due for delivery. The writer also generally enjoyed working at home and avoiding the commute. **Decision:** Worked from home to receive the appliances.",
    "HappyDB-110046": "The writer missed their girlfriend, who lived two hours away, and could not meet in person that weeknight. **Decision:** Talked by video. **After:** Felt valued and more settled.",
    "PFG-15830": "Parent of two young children expresses concern for hungry children and already gives small amounts to organizations they trust. Offered to donate from task pay to Save the Children; unfamiliar with it and wants to learn more. **Decision:** Declined today (kept payment).",
    "Scruples-Sad7s15": "After a stressful trip, the writer planned a day or two of rest. On arrival, family invited them to a large party the same day, and the father asked them to reconsider because the host made a special effort. **Decision:** Stayed home for the planned rest.",
    "HappyDB-78466": "The writer was ill on a workday. Going in would have meant forcing themselves to work while sick. **Decision:** Called in sick.",
    "HappyDB-80675": "Going from work to a Chinese class about two miles away; taking the Metro was an option. **Decision:** Walked to class. **After:** Found that the fresh air helped clear their mind.",
    "PFG-971": "Single mother of three facing tight bills and saving survey earnings for her 3-year-old daughter's birthday cake; calls Save the Children wonderful when asked for 5 cents. **Decision:** Declined (kept payment).",
    "Scruples-Satp2to": "At the start of a relationship the other person was still getting divorced; the writer required finalization before dating. **Decision:** Waited for finalization.",
    "Scruples-Sb6qtzb": "A couple had agreed to keep costumes out of family and friend gatherings; a partner wanted to wear one to dinner and the writer anticipated awkward explanations. **Decision:** Objected to the proposed outfit.",
    "Scruples-Sb3spbj": "A sibling requested support for a difficult family disclosure. The writer wanted to support the sibling but feared strained relations with the parents would divert attention and worsen things. **Decision:** Declined to attend.",
    "Scruples-Saiy2tk": "The writer repeatedly initiated contact with a friend who rarely replied and never initiated; the imbalance was hurtful. **Decision:** Stopped initiating contact.",
    "SE-E06": "On a narrow descent with poor curve visibility, a cyclist was close behind and the driver worried about a collision. A stretch with a better view appeared. **Decision:** Slowed and pulled right for a pass on the left.",
    "SE-E08": "A software team had scheduled weekly reflection time to improve how it worked, while facing delivery pressure on current tasks. **Decision:** Skimmed the review and returned to current work.",
    "SHP-R06": "After a recent service, a car owner noticed a warning light and worsening noise; another dealership was the closest and most convenient. **Decision:** Arranged a visit at the closer dealership.",
    "SHP-R10": "On a day off with existing plans away from home, a supervisor asked an hourly worker to be on standby unpaid to help a coworker. **Decision:** Kept existing plans and declined standby.",
    "AMZ-A02": "A printer had an out-of-warranty fault; a replacement component had a high quoted cost including shipping, which the reviewer objected to. **Decision:** Tried to repair the component personally.",
    "AMZ-A08": "A listener tried a free month of a premium music service, noticed little difference from the included service, and considered the monthly fee high. **Decision:** Cancelled the premium service.",
    "SHP-R03": "After a traffic incident, the other person stopped, gave a name, and offered to hug the pedestrian. **Decision:** Declined the hug (no reason stated in the account).",
}


def dot(pred, args, phase="before", src=""):
    return {"atom": {"pred": pred, "args": args}, "kind": "storyFact", "phase": phase, "source": src, "depth": 0}


def hyp(pred, args, src):
    return {"atom": {"pred": pred, "args": args}, "kind": "hypothesis", "phase": "before", "source": src, "depth": 0}


def interpretations_for(case: dict) -> list:
    """Return the list of (label, story_payload, use_bridges) interpretations for one case."""
    cid = case["id"]
    if cid == "HappyDB-78836":
        # Rival interpretation: Family Connection (goal-driven) instead of Holiday Tradition (norm-driven)
        rival = deepcopy(case)
        rival["dots"] = [d for d in case["dots"] if d["atom"]["pred"] not in ("occasion", "fulfills")] + [
            dot("has_goal", ["writer", "social_connection"], "before", "78836/rival_connection"),
            dot("instance_of", ["drive_home", "direct_contact_channel"], "before", "78836/rival_connection"),
        ]
        rival["bridges"] = [
            hyp("outweighs", ["writer", "social_connection", "travel_burden"], "bridge/connection_over_travel"),
            hyp("salience_shift", ["writer", "social_connection"], "bridge/connection_salience"),
        ]
        return [
            ("Interpretation 1 · Holiday Tradition + Salience Reversal (2 hypotheses)", case, True),
            ("Interpretation 2 · Family Connection Rival (2 hypotheses)", rival, True),
            ("Baseline · 0 Hypotheses (shows open gaps before choosing a bridge)", case, False),
        ]
    if case["bridges"]:
        return [
            (f"Interpretation 1 · Precedence Bridge ({len(case['bridges'])} hypothesis)", case, True),
            ("Baseline · 0 Hypotheses (tension exposed, action open)", case, False),
        ]
    if cid == "SHP-R03":
        return [("Interpretation 1 · 0 Hypotheses (no reason stated → open)", case, False)]
    return [("Interpretation 1 · 0 Hypotheses (complete without bridges)", case, False)]


def atom_str(a: dict) -> str:
    args = ", ".join(a["args"])
    return f"{a['pred']}({args})" if args else a["pred"]


def short_kind(k: str) -> str:
    return {
        "storyFact": "Story",
        "worldKnowledge": "KB",
        "commonSense": "Derived",
        "derived": "Derived",
        "hypothesis": "Hyp",
    }[k]


def collect_active_nodes(story: dict, kb: list, res: dict, use_bridges: bool) -> dict:
    """Collect the exact nodes participating in derivation steps (plus targets / unconnected visible facts)."""
    node_meta = {}
    for n in kb:
        node_meta[atom_str(n["atom"])] = n["kind"]
    for n in story["dots"]:
        node_meta[atom_str(n["atom"])] = n["kind"]
    if use_bridges:
        for n in story["bridges"]:
            node_meta[atom_str(n["atom"])] = n["kind"]
    for n in res["materialized"]:
        node_meta[atom_str(n["atom"])] = n["kind"]

    active = []
    seen = set()

    def add(label: str):
        if label not in seen:
            seen.add(label)
            active.append(label)

    for st in res["steps"]:
        for p in st["premises"]:
            add(atom_str(p))
        add(atom_str(st["conclusion"]))

    # Include visible decision/outcome facts if not yet referenced (e.g. null control or unopposed actual_action)
    for n in story["dots"]:
        if n["phase"] in ("decision", "after") or not res["steps"]:
            add(atom_str(n["atom"]))

    return {lbl: node_meta.get(lbl, "derived") for lbl in active}


def render_mermaid(active_nodes: dict, steps: list, unopposed_action: str | None) -> str:
    ids = {lbl: f"n{i}" for i, lbl in enumerate(active_nodes, 1)}
    lines = ["```mermaid", "flowchart LR"]
    for lbl, kind in active_nodes.items():
        nid = ids[lbl]
        tag = short_kind(kind)
        safe = lbl.replace('"', "'")
        lines.append(f'  {nid}["[{tag}] {safe}"]')

    edge_seen = set()
    for st in steps:
        c_lbl = atom_str(st["conclusion"])
        rid = st["ruleId"]
        for p in st["premises"]:
            p_lbl = atom_str(p)
            key = (ids[p_lbl], rid, ids[c_lbl])
            if key not in edge_seen:
                edge_seen.add(key)
                lines.append(f'  {ids[p_lbl]} -->|"{rid}"| {ids[c_lbl]}')

    if unopposed_action and unopposed_action in ids:
        # Show direct link from every pro_reason on actual_action to actual_action via Lean's isUnopposedAction
        act_name = unopposed_action.split(", ")[-1].rstrip(")")
        for lbl in active_nodes:
            if lbl.startswith("pro_reason(") and f", {act_name}, " in lbl:
                lines.append(f'  {ids[lbl]} -.->|"isUnopposedAction"| {ids[unopposed_action]}')

    lines.append("```")
    return "\n".join(lines)


def render_graph_block(label: str, story: dict, kb: list, res: dict, use_bridges: bool, plain: bool = False) -> str:
    cov = res["coverage"]
    active_nodes = collect_active_nodes(story, kb, res, use_bridges)
    unopp_node = None
    if cov["unopposedAction"] and "actual_action" in cov["connected"]:
        # Only mark unopposed link if not already connected by an explicit `explains(actual_action, ...)` edge
        has_expl = any(st["conclusion"]["pred"] == "explains" and st["conclusion"]["args"][:1] == ["actual_action"]
                       for st in res["steps"])
        if not has_expl:
            for d in story["dots"]:
                if d["atom"]["pred"] == "actual_action":
                    unopp_node = atom_str(d["atom"])

    status = f"connected={cov['connected']} | open={cov['unconnected']}"
    out = [f"### {label}", f"*Status:* `{status}` · *Rules fired:* `{len(res['rulesFired'])}`", ""]

    if not plain:
        out.append(render_mermaid(active_nodes, res["steps"], unopp_node))
        out.append("")

    if res["steps"]:
        out.append("**Edges (Lean-verified rules):**")
        for st in res["steps"]:
            prems = " ∧ ".join(f"`{atom_str(p)}`" for p in st["premises"])
            conc = f"`{atom_str(st['conclusion'])}`"
            out.append(f"- {prems} —**`{st['ruleId']}`**→ {conc}")
        if unopp_node:
            out.append(f"- Unopposed `pro_reason` on `{unopp_node}` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `{unopp_node}`")
    else:
        out.append("**Edges (Lean-verified rules):** *(none — no rule fires on these visible facts)*")
        vis = ", ".join(f"`{atom_str(d['atom'])}`" for d in story["dots"])
        out.append(f"**Visible facts only:** {vis}")
    return "\n".join(out)


def build_cases_markdown() -> str:
    kb = ev.load_kb()
    ver = ev.verify_library(kb)
    cases = ev.load_cases()

    plan = []
    requests = []
    for c in cases:
        for label, payload, use_b in interpretations_for(c):
            plan.append((c, label, payload, use_b))
            requests.append({"worldKB": kb, "story": payload, "useBridges": use_b})

    responses = ev.run_batch(requests)
    rules_set = {r["id"] for r in json.loads(ev.lean_run("--rules"))}

    sections = [
        "# DecisionDSL v2 · Minimal Case Verification Sheet (20 Real Cases)",
        "",
        f"Every graph below is computed by Lean 4 (`Run.lean`) from the **Lean-verified rule library** "
        f"(`universalRules_wellFormed`: {ver['rules']['ruleCount']} rules) and **Lean-verified world KB** "
        f"(`kbWellFormed`: {ver['kb']['kbFacts']} facts). "
        "Nodes are facts (`[Story]`, `[KB]`, `[Derived]`, `[Hyp]`); edges are Lean-verified rules.",
        "",
    ]

    grouped = {}
    for (c, label, payload, use_b), env in zip(plan, responses):
        if not env.get("ok"):
            raise RuntimeError(f"Lean failed on {c['id']} / {label}: {env.get('error')}")
        res = env["result"]
        for st in res["steps"]:
            if st["ruleId"] not in rules_set:
                raise RuntimeError(f"Unverified rule edge: {st['ruleId']}")
        grouped.setdefault(c["id"], []).append((c, label, payload, use_b, res))

    for c in cases:
        cid = c["id"]
        sections.append(f"## {cid} · {c['dataset']} ({c['domain']})")
        sections.append("")
        sections.append(f"**Problem:** {PROBLEMS[cid]}")
        sections.append("")
        for _, label, payload, use_b, res in grouped[cid]:
            sections.append(render_graph_block(label, payload, kb, res, use_b, plain=False))
            sections.append("")
        sections.append("---")
        sections.append("")

    return "\n".join(sections).rstrip() + "\n"


def show_single_case(case_id: str) -> None:
    kb = ev.load_kb()
    ev.verify_library(kb)
    cases = {c["id"]: c for c in ev.load_cases()}
    if case_id not in cases:
        raise SystemExit(f"Unknown case ID: {case_id}")
    c = cases[case_id]
    interps = interpretations_for(c)
    reqs = [{"worldKB": kb, "story": p, "useBridges": ub} for _, p, ub in interps]
    resps = ev.run_batch(reqs)
    print(f"## {c['id']} · {c['dataset']} ({c['domain']})\n")
    print(f"Problem: {PROBLEMS[c['id']]}\n")
    for (label, payload, use_b), env in zip(interps, resps):
        if not env.get("ok"):
            raise SystemExit(f"Lean error: {env.get('error')}")
        print(render_graph_block(label, payload, kb, env["result"], use_b, plain=True))
        print()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=str, help="Print one case cleanly to stdout")
    args = ap.parse_args()
    if args.case:
        show_single_case(args.case)
        return 0
    md = build_cases_markdown()
    if CASES_MD.read_text() != md:
        raise SystemExit("Archived cases differ. Save revised results in a separate version.")
    print(f"Matched {CASES_MD} ({len(md)} characters, 20 cases verified by Lean).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
