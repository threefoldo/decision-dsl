#!/usr/bin/env python3
"""Build DecisionDSL's project-owned Console pages from workspace records and experiments.

Pure static HTML + CSS + inline SVG + nav.json (zero JavaScript, zero forms, no network calls).
Writes atomically into pages/own/site/ so worker.py can upload via pages.set / pages.file.
"""
from __future__ import annotations

from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import yaml

import research

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "pages" / "own" / "site"
CSS_SRC = ROOT / "pages" / "style.css"
PROJECT_NAME = "decision-dsl"
CONSOLE_BASE = f"/projects/{PROJECT_NAME}"

NAV = [
    {"path": "index.html", "title": "Overview"},
    {"path": "experiments.html", "title": "Experiments & Runs"},
    {"path": "guide.html", "title": "Read a run"},
    {"path": "cases.html", "title": "Case index"},
    {"path": "plan.html", "title": "Knowledge library plan"},
    {"path": "workflow.html", "title": "Workflow & Problems"},
    {"path": "library.html", "title": "Skills & Runtimes"},
    {"path": "corpus.html", "title": "Corpora & Literature"},
    {"path": "structure.html", "title": "Workspace & History"},
]


def e(val) -> str:
    if val is None:
        return ""
    return escape(str(val), quote=True)


def read_text(rel: str) -> str:
    p = ROOT / rel
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def load_yaml(rel: str) -> dict:
    raw = read_text(rel)
    if not raw:
        return {}
    data = yaml.safe_load(raw)
    return data if isinstance(data, dict) else {}


def load_json(path: Path) -> dict | list | None:
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return None


def latest_glob(pattern: str) -> Path | None:
    matches = sorted(ROOT.glob(pattern))
    return matches[-1] if matches else None


def read_events() -> list[dict]:
    p = ROOT / "log" / "events.jsonl"
    if not p.is_file():
        return []
    rows = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                rows.append(obj)
        except ValueError:
            continue
    return rows


def parse_problem_map(text: str) -> tuple[str, dict[str, list[str]], list[dict]]:
    lines = text.splitlines()
    summary = ""
    boundary: dict[str, list[str]] = {"Given": [], "Outside": []}
    problems: list[dict] = []
    section = None
    sub = None
    cur: dict | None = None

    for line in lines:
        s = line.strip()
        if s.startswith("# "):
            continue
        if s == "## Boundary":
            section, sub = "boundary", None
            continue
        if s == "## Problems":
            section, sub = "problems", None
            continue
        if section is None and s and not summary:
            summary = s
            continue
        if section == "boundary":
            if s.startswith("### "):
                sub = s[4:].strip()
                boundary.setdefault(sub, [])
            elif s.startswith("- ") and sub:
                boundary[sub].append(s[2:].strip())
        elif section == "problems":
            if s.startswith("### "):
                cur = {"name": s[4:].strip(), "fields": {}}
                problems.append(cur)
            elif s.startswith("- **") and cur is not None:
                m = re.match(r"-\s+\*\*([^:*]+):?\*\*:?\s*(.*)", s)
                if m:
                    cur["fields"][m.group(1).strip()] = m.group(2).strip()
    return summary, boundary, problems


def parse_skill_frontmatter(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    try:
        data = yaml.safe_load(m.group(1))
        if isinstance(data, dict):
            return {str(k): str(v) for k, v in data.items() if v is not None}
    except yaml.YAMLError:
        pass
    return {}


def status_pill(status: str) -> str:
    low = (status or "").strip().lower()
    cls = "mute"
    if any(k in low for k in ("pass", "complete", "in use", "active", "verified")):
        cls = "ok"
    elif any(k in low for k in ("fail", "error", "refused")):
        cls = "bad"
    elif any(k in low for k in ("in progress", "unresolved", "partial", "unknown", "wait")):
        cls = "wait"
    return f'<span class="pill {cls}">{e(status)}</span>'


def collect_experiments() -> tuple[list[dict], list[dict]]:
    data_root = ROOT / "learning" / "notebooks" / "decision-dsl" / "functional-v0.6" / "data"
    structured: list[dict] = []
    other: list[dict] = []
    if not data_root.is_dir():
        return structured, other

    for d in sorted(data_root.iterdir()):
        if not d.is_dir() or d.name.startswith("."):
            continue
        res_file = d / "results.json"
        res = load_json(res_file) if res_file.is_file() else None
        if isinstance(res, dict):
            structured.append({"dir": d.name, "path": str(res_file.relative_to(ROOT)), "data": res})
        else:
            files = [p for p in d.rglob("*") if p.is_file()]
            readme = d / "README.md"
            summary_txt = ""
            if readme.is_file():
                for ln in readme.read_text(encoding="utf-8", errors="replace").splitlines():
                    ln = ln.strip()
                    if ln and not ln.startswith("#"):
                        summary_txt = ln[:220]
                        break
            other.append({
                "dir": d.name,
                "files": len(files),
                "has_summary": (d / "summary.json").is_file(),
                "summary": summary_txt,
            })
    structured.sort(key=lambda x: (str(x["data"].get("date") or ""), x["dir"]), reverse=True)
    return structured, other


def collect_v06_notebooks() -> list[dict]:
    nb_dir = ROOT / "learning" / "notebooks" / "decision-dsl" / "functional-v0.6"
    rows = []
    if not nb_dir.is_dir():
        return rows
    for p in sorted(nb_dir.glob("*.ipynb")):
        nb = load_json(p)
        title = p.stem.replace("_", " ")
        cells = 0
        if isinstance(nb, dict):
            clist = nb.get("cells") or []
            cells = len(clist)
            for c in clist:
                if c.get("cell_type") == "markdown":
                    src = "".join(c.get("source") or [])
                    for ln in src.splitlines():
                        if ln.strip().startswith("#"):
                            title = ln.strip().lstrip("#").strip()
                            break
                    break
        rows.append({"name": p.name, "title": title, "cells": cells, "size_kb": round(p.stat().st_size / 1024, 1)})
    return rows


def count_files(rel: str, suffix: str | None = None) -> int:
    p = ROOT / rel
    if not p.exists():
        return 0
    if p.is_file():
        return 1
    total = 0
    for f in p.rglob("*"):
        if ".ipynb_checkpoints" in f.parts or "__pycache__" in f.parts:
            continue
        if f.is_file() and (suffix is None or f.suffix.lower() == suffix):
            total += 1
    return total


def two_loop_svg() -> str:
    return """<div class="diagram-box">
<svg class="flow" viewBox="0 0 980 235" role="img" aria-label="DecisionDSL two-loop discovery workflow">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="currentColor" opacity="0.65"/>
    </marker>
  </defs>
  <!-- Forward boxes -->
  <rect class="box store" x="12" y="74" width="116" height="58"/>
  <text class="lbl" x="70" y="99" text-anchor="middle">Source Case</text>
  <text class="sub" x="70" y="116" text-anchor="middle">Frozen evidence</text>

  <rect class="box stage" x="156" y="74" width="128" height="58"/>
  <text class="lbl" x="220" y="99" text-anchor="middle">Observation</text>
  <text class="sub" x="220" y="116" text-anchor="middle">Spans &amp; unknowns</text>

  <rect class="box stage" x="312" y="74" width="136" height="58"/>
  <text class="lbl" x="380" y="99" text-anchor="middle">Concept Synthesis</text>
  <text class="sub" x="380" y="116" text-anchor="middle">Typed enumeration</text>

  <rect class="box gate" x="476" y="68" width="144" height="70"/>
  <text class="lbl" x="548" y="95" text-anchor="middle">Representation Gate</text>
  <text class="sub" x="548" y="112" text-anchor="middle">4 independent checks</text>
  <text class="sub" x="548" y="126" text-anchor="middle">Proposal split only</text>

  <rect class="box stage" x="654" y="74" width="134" height="58"/>
  <text class="lbl" x="721" y="99" text-anchor="middle">Rule &amp; Search</text>
  <text class="sub" x="721" y="116" text-anchor="middle">Proof DAGs &amp; rivals</text>

  <rect class="box gate" x="816" y="68" width="150" height="70"/>
  <text class="lbl" x="891" y="95" text-anchor="middle">Explanation Gate</text>
  <text class="sub" x="891" y="112" text-anchor="middle">5 independent checks</text>
  <text class="sub" x="891" y="126" text-anchor="middle">Theory admission</text>

  <!-- Forward arrows -->
  <path class="edge" d="M 128 103 L 154 103" marker-end="url(#arr)"/>
  <path class="edge" d="M 284 103 L 310 103" marker-end="url(#arr)"/>
  <path class="edge" d="M 448 103 L 474 103" marker-end="url(#arr)"/>
  <path class="edge pass" d="M 620 103 L 652 103" marker-end="url(#arr)"/>
  <text class="tag ok" x="636" y="95" text-anchor="middle">Pass</text>
  <path class="edge" d="M 788 103 L 814 103" marker-end="url(#arr)"/>

  <!-- Loop 1 feedback (top) -->
  <path class="edge back" d="M 526 68 L 526 36 L 380 36 L 380 72" marker-end="url(#arr)"/>
  <text class="tag" x="453" y="29" text-anchor="middle">Concept defect</text>

  <path class="edge back" d="M 548 68 L 548 16 L 220 16 L 220 72" marker-end="url(#arr)"/>
  <text class="tag" x="340" y="12" text-anchor="middle">Source fidelity / uncertainty defect</text>

  <!-- Loop 2 feedback (bottom) -->
  <path class="edge back" d="M 868 138 L 868 176 L 721 176 L 721 134" marker-end="url(#arr)"/>
  <text class="tag" x="795" y="191" text-anchor="middle">Rule / composition defect (reuses representation)</text>

  <path class="edge back" d="M 894 138 L 894 212 L 380 212 L 380 134" marker-end="url(#arr)"/>
  <text class="tag" x="636" y="226" text-anchor="middle">Missing distinction → re-enter Representation Loop</text>
</svg>
</div>"""


def page_shell(title: str, active_path: str, body: str, built_at: str, last_event_id: str) -> str:
    active = ("experiments.html" if active_path.startswith(("run-", "trials-")) else
              "cases.html" if active_path.startswith("case-") else active_path)
    navigation = "".join(
        '<a href="{}"{}>{}</a>'.format(e(item["path"]),
            ' aria-current="page"' if active == item["path"] else "", e(item["title"]))
        for item in NAV[:5])
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{e(title)} · DecisionDSL</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <div class="wrap">
    <nav class="mast" aria-label="Project"><a class="brand" href="index.html">DecisionDSL</a>
      <div>{navigation}</div></nav>
    <main>{body}</main>
    <div class="archive">{research.bar([(n["path"], n["title"]) for n in NAV[5:]])}</div>
    <footer>
      <span>DecisionDSL · Ratchet 5.4 project pages (built from workspace records, last log event <code>{e(last_event_id)}</code>)</span>
      <span>Built {e(built_at)} · <a href="{CONSOLE_BASE}/log" target="_top">Console Log</a> · <a href="{CONSOLE_BASE}/sources" target="_top">Sources</a> · <a href="/notebooks" target="_top">Notebooks</a></span>
    </footer>
  </div>
</body>
</html>
"""


def build() -> None:
    cfg = load_yaml("pages/project.yaml")
    lib_file = latest_glob("library/index.v*.yaml")
    lib_data = load_yaml(str(lib_file.relative_to(ROOT))) if lib_file else {}
    types_file = latest_glob("releases/types.v*.yaml")
    types_data = load_yaml(str(types_file.relative_to(ROOT))) if types_file else {}
    map_text = read_text("releases/r1/map.md")
    map_summary, boundary, problems = parse_problem_map(map_text)
    events = read_events()
    last_event_id = events[-1].get("id", "none") if events else "none"
    built_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    entries = lib_data.get("entries") or []
    domain_entries = [x for x in entries if not str(x.get("file") or "").startswith("skills/")]
    domain_skills = [x for x in domain_entries if x.get("kind") == "skill" and str(x.get("file", "")).endswith(".md")]
    domain_scripts = [x for x in domain_entries if x.get("kind") == "skill" and not str(x.get("file", "")).endswith(".md")]
    domain_checks = [x for x in domain_entries if x.get("kind") == "check"]
    domain_models = [x for x in domain_entries if x.get("kind") == "process-model"]

    all_types = types_data.get("types") or []
    domain_types = [t for t in all_types if not str((t.get("defined_in") or {}).get("file", "")).startswith("skills/")]

    structured_exps, other_exps = collect_experiments()
    v06_notebooks = collect_v06_notebooks()
    total_notebooks = count_files("learning/notebooks", ".ipynb")
    total_survey = count_files("corpus/decision-v0.2/survey", ".dsl")
    total_controls = count_files("corpus/decision-v0.2/controls", ".dsl")
    total_racket = count_files("lib/representation", ".rkt")

    # ---------------- 1. OVERVIEW (index.html) ----------------
    latest_cards = []
    for exp in structured_exps[:4]:
        d = exp["data"]
        term = d.get("terminal") if isinstance(d.get("terminal"), dict) else {}
        t_status = term.get("status") or d.get("status") or "recorded"
        t_reason = term.get("reason") or d.get("scope") or ""
        gates = d.get("gates") if isinstance(d.get("gates"), list) else []
        gate_pills = []
        for g in gates:
            if not isinstance(g, dict):
                continue
            phase = g.get("phase", "gate")
            checks = g.get("checks") if isinstance(g.get("checks"), dict) else {}
            passed = sum(1 for v in checks.values() if v == "pass")
            total = len(checks)
            cls = "ok" if total and passed == total else "wait"
            gate_pills.append(f'<span class="pill {cls}">{e(phase)}: {passed}/{total} pass</span>')
        metrics = d.get("metrics") if isinstance(d.get("metrics"), dict) else {}
        meta_bits = []
        if d.get("date"):
            meta_bits.append(f"Date: {d['date']}")
        if d.get("case_id"):
            meta_bits.append(f"Case: {d['case_id']}")
        if d.get("observations") is not None:
            meta_bits.append(f"Obs: {d['observations']}")
        if d.get("response_conclusions") is not None:
            meta_bits.append(f"Conclusions: {d['response_conclusions']}")
        if metrics.get("worker_calls") is not None:
            meta_bits.append(f"Worker calls: {metrics['worker_calls']}")
        latest_cards.append(
            f'<div class="card">'
            f'<div class="card-head"><h3><a href="experiments.html#{e(exp["dir"])}">{e(exp["dir"])}</a></h3>{status_pill(str(t_status))}</div>'
            f'<p class="note">{" · ".join(e(b) for b in meta_bits)}</p>'
            f'<div class="checks-row">{"".join(gate_pills)}</div>'
            f'<p>{e(t_reason[:220])}</p>'
            f'</div>'
        )

    problem_rows = []
    for p in problems:
        f = p["fields"]
        problem_rows.append(
            f'<tr>'
            f'<td class="mono"><a href="workflow.html#{e(p["name"])}">{e(p["name"])}</a></td>'
            f'<td>{e(f.get("Objective", ""))}</td>'
            f'<td class="mono">{e(f.get("Depends on", "none"))}</td>'
            f'<td>{status_pill(f.get("State", "unknown").split("(")[0].strip())}</td>'
            f'</tr>'
        )

    workspace_body = f"""
    <div class="hero">
      <div class="card-head">
        <h2>Earlier project records</h2>
      </div>
      <p>These records describe the functional-v0.6 workflow and Ratchet adoption. <a href="experiments.html">Open the current Lean experiments</a>.</p>
      <div class="hero-meta">
        <span>Owner: <strong>{e(cfg.get("owner", "Norman"))}</strong></span>
        <span>Earlier process: <code>process-two-loop-discovery</code></span>
        <span>Workspace: <code>/home/norman/work/decision-dsl</code></span>
      </div>
      <div class="jump-bar">
        <a href="workflow.html">Problems &amp; Process</a>
        <a href="experiments.html">Experiments</a>
        <a href="library.html">Skills &amp; Runtimes</a>
        <a href="corpus.html">Corpora &amp; Literature</a>
        <a href="structure.html">Workspace &amp; History</a>
        <span>·</span>
        <a href="{CONSOLE_BASE}/process" target="_top">Console Process Models ↗</a>
        <a href="{CONSOLE_BASE}/skills" target="_top">Skill Library ↗</a>
        <a href="{CONSOLE_BASE}/artifacts" target="_top">Artifact Graph ↗</a>
        <a href="/notebooks" target="_top">Console Notebooks ↗</a>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi prc"><span class="k">Problems</span><span class="v">{len(problems)}</span><span class="s">Defined in releases/r1/map.md</span></div>
      <div class="kpi skl"><span class="k">Domain Skills</span><span class="v">{len(domain_skills)}</span><span class="s">{len(domain_scripts)} scripts · {len(domain_models)} process model</span></div>
      <div class="kpi art"><span class="k">Artifact Types</span><span class="v">{len(domain_types)}</span><span class="s">Domain types (+{len(all_types) - len(domain_types)} general)</span></div>
      <div class="kpi"><span class="k">Registered test suites</span><span class="v">{len(domain_checks)}</span><span class="s">Lean cases and pages</span></div>
      <div class="kpi"><span class="k">v0.6 Experiments</span><span class="v">{len(structured_exps) + len(other_exps)}</span><span class="s">{len(v06_notebooks)} v0.6 notebooks ({total_notebooks} total)</span></div>
      <div class="kpi"><span class="k">Racket &amp; Corpus</span><span class="v">{total_racket}</span><span class="s">.rkt modules · {total_survey} survey + {total_controls} controls</span></div>
    </div>

    <section>
      <h2>Latest Functional-v0.6 Discovery Runs</h2>
      <div class="card-grid">{"".join(latest_cards) or '<p class="note">No structured results.json runs found.</p>'}</div>
    </section>

    <section>
      <h2>Problem Map Summary</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Problem</th><th>Objective</th><th>Depends on</th><th>State</th></tr></thead>
          <tbody>{"".join(problem_rows)}</tbody>
        </table>
      </div>
    </section>
    """

    # ---------------- 2. WORKFLOW & PROBLEMS (workflow.html) ----------------
    boundary_html = "".join(
        f'<div class="card"><h3>{e(k)}</h3><ul class="plain">'
        + "".join(f"<li>{e(item)}</li>" for item in items)
        + "</ul></div>"
        for k, items in boundary.items() if items
    )

    prob_cards = []
    for p in problems:
        f = p["fields"]
        prob_cards.append(
            f'<div class="card" id="{e(p["name"])}">'
            f'<div class="card-head"><h3><code>{e(p["name"])}</code></h3>{status_pill(f.get("State", "unknown").split("(")[0].strip())}</div>'
            f'<p><strong>Objective:</strong> {e(f.get("Objective", ""))}</p>'
            f'<p><strong>Boundary:</strong> {e(f.get("Boundary", ""))}</p>'
            f'<p><strong>Success criteria:</strong> {e(f.get("Success criteria", ""))}</p>'
            f'<p><strong>Feedback loop:</strong> {e(f.get("Feedback loop", ""))}</p>'
            f'<p class="note"><strong>Depends on:</strong> {e(f.get("Depends on", "none"))} · <strong>Full state:</strong> {e(f.get("State", ""))}</p>'
            f'</div>'
        )

    art_rows = []
    for t in domain_types:
        defn = t.get("defined_in") or {}
        art_rows.append(
            f'<tr>'
            f'<td class="mono">{e(t.get("id"))}</td>'
            f'<td class="mono">{e(t.get("problem", "—"))}</td>'
            f'<td class="mono">{e(defn.get("requirements", "—"))}</td>'
            f'<td>{e(t.get("what", ""))}</td>'
            f'<td class="mono">{e(defn.get("file", ""))}</td>'
            f'</tr>'
        )

    workflow_body = f"""
    <div class="hero">
      <h1>Workflow, Problems &amp; Artifact Graph</h1>
      <p><a href="guide.html">Read the current Lean workflow</a>. Earlier project documents include the Ratchet 5.4 Problem Map (<code>releases/r1/map.md</code>), Two-Loop Process Model (<code>library/processes/two-loop-discovery.v1.md</code>), and Release r1 Artifact Types (<code>releases/types.v1.yaml</code>).</p>
    </div>

    <section>
      <h2>Historical two-loop process and gates</h2>
      {two_loop_svg()}
      <div class="card-grid">
        <div class="card">
          <h3>Loop 1 · Representation Gate (before rules)</h3>
          <p class="note">Invoked in a fresh context on proposal evidence only; blocks rule search unless all 4 checks pass.</p>
          <ul class="plain">
            <li><strong>source_fidelity</strong> — observations accurately reflect original spans without fabrication.</li>
            <li><strong>semantic_coverage</strong> — decision-relevant entities, options, constraints, and times are represented.</li>
            <li><strong>concept_meaning</strong> — each synthesized concept's executable semantics matches its operational claim.</li>
            <li><strong>uncertainty</strong> — absent facts remain explicit unknowns rather than zeros or denials.</li>
          </ul>
        </div>
        <div class="card">
          <h3>Loop 2 · Explanation Gate (after rule search)</h3>
          <p class="note">Holds the reviewed representation fixed; matching a choice alone never passes unsupported intermediate reasoning.</p>
          <ul class="plain">
            <li><strong>intermediate_grounding</strong> — every proof step traces back to source-grounded facts or concepts.</li>
            <li><strong>executable_validity</strong> — candidate rules execute cleanly within declared bounds without target leakage.</li>
            <li><strong>applicability</strong> — rule conditions match the case scope and argument kinds.</li>
            <li><strong>reconstruction</strong> — forward execution reaches the observed choice (or records honest unresolved gaps).</li>
            <li><strong>counterexamples</strong> — rival paths and boundary failures are checked and retained.</li>
          </ul>
        </div>
      </div>
    </section>

    <section>
      <h2>Project Boundary</h2>
      <div class="card-grid">{boundary_html}</div>
    </section>

    <section>
      <h2>Problems ({len(problems)})</h2>
      <div class="card-grid">{"".join(prob_cards)}</div>
    </section>

    <section>
      <h2>Domain Artifact Types ({len(domain_types)})</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Type</th><th>Problem</th><th>Req ID</th><th>Meaning</th><th>Spec File</th></tr></thead>
          <tbody>{"".join(art_rows)}</tbody>
        </table>
      </div>
    </section>
    """

    # ---------------- 3. EXPERIMENTS & RUNS (experiments.html) ----------------
    exp_cards = []
    for exp in structured_exps:
        d = exp["data"]
        term = d.get("terminal") if isinstance(d.get("terminal"), dict) else {}
        t_status = term.get("status") or d.get("status") or "recorded"
        t_reason = term.get("reason") or ""
        metrics = d.get("metrics") if isinstance(d.get("metrics"), dict) else {}
        gates = d.get("gates") if isinstance(d.get("gates"), list) else []
        gate_blocks = []
        for g in gates:
            if not isinstance(g, dict):
                continue
            checks = g.get("checks") if isinstance(g.get("checks"), dict) else {}
            pills = "".join(f'{status_pill(f"{k}: {v}")}' for k, v in checks.items())
            gate_blocks.append(
                f'<div style="border-top:1px solid var(--line);padding-top:8px;">'
                f'<strong>{e(str(g.get("phase", "gate")).capitalize())} review</strong> '
                f'<span class="note">({e(g.get("reviewer", ""))})</span>'
                f'<div class="checks-row" style="margin:6px 0;">{pills}</div>'
                f'<p class="note">{e(g.get("summary", ""))}</p>'
                f'</div>'
            )
        limits = d.get("remaining_limits") if isinstance(d.get("remaining_limits"), list) else []
        limits_html = ""
        if limits:
            limits_html = (
                "<details><summary>Remaining limits (" + str(len(limits)) + ")</summary><div class=\"pad\"><ul class=\"plain\">"
                + "".join(f"<li>{e(x)}</li>" for x in limits)
                + "</ul></div></details>"
            )
        facts = []
        for k, lbl in (("date", "Date"), ("case_id", "Case"), ("constructor", "Constructor"),
                       ("observations", "Observations"), ("response_conclusions", "Response conclusions"),
                       ("derived_response_conclusions", "Derived conclusions"), ("validation", "Validation")):
            if d.get(k) is not None:
                facts.append(f"<span><strong>{lbl}:</strong> {e(d[k])}</span>")
        if metrics:
            facts.append(f"<span><strong>Worker calls:</strong> {e(metrics.get('worker_calls'))} ({round(float(metrics.get('worker_seconds') or 0), 3)}s)</span>")
        exp_cards.append(
            f'<div class="card" id="{e(exp["dir"])}">'
            f'<div class="card-head"><h3><code>{e(exp["dir"])}</code></h3>{status_pill(str(t_status))}</div>'
            f'{research.historical(exp["dir"], d)}'
            f'<p>{e(t_reason or d.get("scope", ""))}</p>'
            f'<div class="hero-meta">{"".join(facts)}</div>'
            f'{"".join(gate_blocks)}'
            f'{limits_html}'
            f'<p class="note">Source: <code>{e(exp["path"])}</code></p>'
            f'{research.details("Inspect the saved run record", research.code(json.dumps(d, indent=2, ensure_ascii=False)))}'
            f'</div>'
        )

    other_rows = "".join(
        f'<tr><td class="mono">{e(o["dir"])}</td><td class="num">{o["files"]}</td>'
        f'<td>{"Yes" if o["has_summary"] else "—"}</td><td>{e(o["summary"] or "Historical v0.6 run artifacts")}</td></tr>'
        for o in other_exps
    )
    nb_rows = "".join(
        f'<tr><td class="mono">{e(n["name"])}</td><td>{e(n["title"])}</td>'
        f'<td class="num">{n["cells"]}</td><td class="num">{n["size_kb"]} KB</td></tr>'
        for n in v06_notebooks
    )

    experiments_body = f"""
    <div class="hero">
      <h2 id="legacy">Earlier Racket experiments</h2>
      <p>These functional-v0.6 records predate the Lean studies. The Racket workflow checked whether a dialogue was represented faithfully before testing possible explanations. Entries below preserve the original run identifiers (<code>learning/notebooks/decision-dsl/functional-v0.6/data/</code>) and their recorded gate verdicts, metrics, and notebooks.</p>
    </div>

    <section>
      <h2>Structured Two-Loop Runs ({len(structured_exps)})</h2>
      {"".join(exp_cards) or '<p class="note">No structured results.json runs found.</p>'}
    </section>

    <section>
      <h2>Functional-v0.6 Research Notebooks ({len(v06_notebooks)})</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Notebook</th><th>Title</th><th>Cells</th><th>Size</th></tr></thead>
          <tbody>{nb_rows}</tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>Additional Historical v0.6 Data Folders ({len(other_exps)})</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Folder</th><th>Files</th><th>summary.json</th><th>Notes</th></tr></thead>
          <tbody>{other_rows}</tbody>
        </table>
      </div>
    </section>
    """

    # ---------------- 4. SKILLS & RUNTIMES (library.html) ----------------
    skill_rows = []
    for sk in domain_skills:
        p = ROOT / str(sk.get("file", ""))
        fm = parse_skill_frontmatter(p)
        desc = fm.get("description") or "DecisionDSL input translation"
        skill_rows.append(
            f'<tr>'
            f'<td class="mono">{e(sk.get("id"))}</td>'
            f'<td class="num">{e(sk.get("version"))}</td>'
            f'<td>{status_pill(str(sk.get("status", "")))}</td>'
            f'<td>{e(desc)}</td>'
            f'<td class="mono">{e(sk.get("file"))}</td>'
            f'</tr>'
        )

    script_rows = []
    for sc in domain_scripts + domain_checks:
        p = ROOT / str(sc.get("file", ""))
        sz = f"{round(p.stat().st_size / 1024, 1)} KB" if p.is_file() else "missing"
        script_rows.append(
            f'<tr>'
            f'<td class="mono">{e(sc.get("id"))}</td>'
            f'<td><span class="pill {"art" if sc.get("kind") == "check" else "acc"}">{e("check" if sc.get("kind") == "check" else "script")}</span></td>'
            f'<td class="num">{e(sc.get("version"))}</td>'
            f'<td class="num">{sz}</td>'
            f'<td>{e(sc.get("latest_test") or sc.get("status", ""))}</td>'
            f'<td class="mono">{e(sc.get("file"))}</td>'
            f'</tr>'
        )

    rep_root = ROOT / "lib" / "representation"
    runtime_rows = []
    if rep_root.is_dir():
        for d in sorted(rep_root.iterdir()):
            if not d.is_dir() or d.name in ("compiled", "__pycache__"):
                continue
            rkt = count_files(str(d.relative_to(ROOT)), ".rkt")
            py = count_files(str(d.relative_to(ROOT)), ".py")
            md = count_files(str(d.relative_to(ROOT)), ".md")
            role = "Historical v0.6 Racket search backend" if d.name == "functional-v0.6" else (
                "Historical DSL v0.2 unified grammar runtime" if d.name == "decision-v0.2" else (
                "Historical conceptual spaces runtime" if d.name == "concepts-v0.2" else "Historical snapshot"))
            runtime_rows.append(
                f'<tr><td class="mono">{e(d.name)}</td><td class="num">{rkt}</td><td class="num">{py}</td><td class="num">{md}</td><td>{e(role)}</td></tr>'
            )

    library_body = f"""
    <div class="hero">
      <h1>Lean library, skills and runtimes</h1>
      <p>The current decision rules live in <code>lib/decision-principles/</code>. Use <code>import DecisionPrinciples.V1</code> to access the version 1 API. <a href="guide.html">Read a Lean example</a> or <a href="experiments.html">open the studies</a>.</p>
      <p>The project skill translates source material into structured inputs. Lean runs the rules and scores the recorded choice. Saved cases replay without a model call.</p>
    </div>

    <section>
      <h2>Translation skills ({len(domain_skills)})</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Skill ID</th><th>Version</th><th>Status</th><th>Description</th><th>File</th></tr></thead>
          <tbody>{"".join(skill_rows)}</tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>Deterministic Scripts &amp; Automated Checks ({len(domain_scripts) + len(domain_checks)})</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>ID</th><th>Kind</th><th>Version</th><th>Size</th><th>Status / Last Test</th><th>File</th></tr></thead>
          <tbody>{"".join(script_rows)}</tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>Racket DSL Implementations (<code>lib/representation/</code>)</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Version Folder</th><th>.rkt</th><th>.py</th><th>.md</th><th>Role</th></tr></thead>
          <tbody>{"".join(runtime_rows)}</tbody>
        </table>
      </div>
    </section>
    """

    # ---------------- 5. CORPORA & LITERATURE (corpus.html) ----------------
    psych_count = 0
    psych_csv = ROOT / "corpus" / "psych-101" / "experiments.csv"
    if psych_csv.is_file():
        psych_count = max(0, len(psych_csv.read_text(encoding="utf-8", errors="replace").splitlines()) - 1)

    ref_items = []
    ref_root = ROOT / "learning" / "reference"
    if ref_root.is_dir():
        for p in sorted(ref_root.iterdir()):
            if p.name.startswith("."):
                continue
            kind = "Folder" if p.is_dir() else p.suffix.lstrip(".").upper() or "File"
            cnt = count_files(str(p.relative_to(ROOT))) if p.is_dir() else 1
            ref_items.append(f'<tr><td class="mono">{e(p.name)}</td><td>{e(kind)}</td><td class="num">{cnt}</td></tr>')

    corpus_body = f"""
    <div class="hero">
      <h1>Corpora, Reference Literature &amp; Auxiliary Designs</h1>
      <p>Versioned empirical datasets, theoretical decision literature (<code>local-literature-v1</code>), and archived domain designs available to discovery runs.</p>
    </div>

    <section>
      <h2>Data in the Lean studies</h2>
      <p><a href="cases.html">HappyDB and Wikipedia</a> supply 100 original decisions, 20 new accounts and two interaction controls. The <a href="run-persuasion.html">PersuasionForGood pilot</a> adds 19 donation conversations. A <a href="run-persuasion50.html">follow-up on 50 more conversations</a> tests what a small gift leaves and whether it helps. The <a href="run-persuasionfinal.html">final 438 cases</a> complete the <a href="pfg-inventory.html">1,017-record inventory</a>. The <a href="run-transfer.html">transfer test</a> compares 57 decisions in HappyDB and Scruples. The <a href="run-priority.html">priority study</a> revisits these and adds 10 decisions. The <a href="run-effectiveness.html">effectiveness study</a> tests 130 assumptions about what the actions can achieve. The <a href="run-consequences.html">consequences study</a> follows ten possible chains beyond the immediate decision. The <a href="run-rivals.html">rival motives study</a> compares 13 decisions and seven hypothetical menus. The <a href="run-follow.html">follow-up study</a> checks later decisions in eight accounts and 183 timing sequences. The <a href="run-narrative.html">three-source pilot</a> checks 90 accounts and retains 43 comparisons. <a href="run-masked.html">A separate vote study</a> used masked rationales. Psych-101 provides <a href="run-risk.html">gambling</a>, <a href="run-time.html">timing</a>, <a href="run-explore.html">exploration</a> and <a href="run-pilot.html">rating</a> trials. <a href="run-casino.html">CaSiNo</a> records proposals and priorities. Each experiment includes the location of the saved record.</p>
      <h2>Source Corpora (<code>corpus/</code>)</h2>
      <div class="card-grid">
        <div class="card">
          <div class="card-head"><h3><code>corpus/decision-v0.2</code></h3><span class="pill ok">Migrated v0.2</span></div>
          <p>{total_survey} audited GSS survey profiles, {count_files("corpus/decision-v0.2/concepts", ".dsl")} concept examples, and {total_controls} authored decision controls with full source coding and missingness preserved.</p>
        </div>
        <div class="card">
          <div class="card-head"><h3><code>corpus/psych-101</code></h3><span class="pill acc">{psych_count} experiments</span></div>
          <p>Behavioral repeated-decision experiments metadata, validation index, and raw transcripts for cross-trial evaluation against declared baselines.</p>
        </div>
        <div class="card">
          <div class="card-head"><h3><code>corpus/R01</code></h3><span class="pill mute">Frozen R01</span></div>
          <p>Original Round-01 survey cases ({count_files("corpus/R01")} files) preserved untouched under their original answer-blind synthesis contract.</p>
        </div>
        <div class="card">
          <div class="card-head"><h3><code>archive/decision_patterns</code></h3><span class="pill art">May 2026 Design</span></div>
          <p>E-commerce decision-patterns blueprint (F→A→B→C→D pipeline architecture, artifact schemas, and domain taxonomy) preserved for cross-domain schema reference.</p>
        </div>
      </div>
    </section>

    <section>
      <h2>Reference Library (<code>learning/reference/</code>)</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Resource</th><th>Kind</th><th>Files</th></tr></thead>
          <tbody>{"".join(ref_items)}</tbody>
        </table>
      </div>
    </section>
    """

    # ---------------- 6. WORKSPACE & HISTORY (structure.html) ----------------
    top_dirs = [
        ("pages/", "Ratchet project.yaml + Console pages generator (pages/build_pages.py -> pages/own/site/)", "Ratchet"),
        ("log/", "Append-only Ratchet event journal (events.jsonl)", "Ratchet"),
        ("inbox/", "Owner answers and instructions delivered by ratchetd", "Ratchet"),
        ("library/", "Ratchet Skill Library index (index.v1.yaml), catalog, and Process Models", "Ratchet"),
        ("releases/", "Ratchet Artifact Graph types (types.v1.yaml), problem map (r1/map.md), requirements", "Ratchet"),
        ("nbs/", "Active Ratchet Console notebooks workspace directory (/notebooks)", "Ratchet"),
        ("runs/", "Active Ratchet execution runs and long-run logs", "Ratchet"),
        (".claude/", "Input translation skill and a pinned offline pilot dependency", "Active DSL"),
        ("design/", "Knowledge library plan and historical workflow designs", "Active DSL"),
        ("lib/", "Lean decision-principles library and earlier executable Racket DSL runtimes", "Active DSL"),
        ("corpus/", "Source datasets (decision-v0.2, psych-101, R01)", "Data"),
        ("data_processing/", "Data preparation and historical notebook builder scripts", "Data"),
        ("learning/", "Historical research notebooks and local-literature-v1 reference library", "Research"),
        ("docs/", "Archived Foundation snapshots (v1.0–v2.4) and historical reviews", "History"),
        ("archive/", "Archived decision_patterns, omega-factory, and learning-try materials", "Archive"),
    ]
    dir_rows = []
    for dname, role, group in top_dirs:
        cnt = count_files(dname.rstrip("/"))
        pill_cls = {"Ratchet": "proc", "Active DSL": "ok", "Data": "acc", "Research": "art"}.get(group, "mute")
        dir_rows.append(
            f'<tr><td class="mono">{e(dname)}</td><td><span class="pill {pill_cls}">{e(group)}</span></td>'
            f'<td class="num">{cnt}</td><td>{e(role)}</td></tr>'
        )

    event_rows = []
    for ev in reversed(events[-30:]):
        ev_summary = ev.get("summary") or ev.get("note") or (
            f"Adopted workspace {ev.get('root', '')}" if ev.get("type") == "project.initialized" else ""
        )
        event_rows.append(
            f'<tr>'
            f'<td class="mono">{e(ev.get("id"))}</td>'
            f'<td class="mono">{e(ev.get("at"))}</td>'
            f'<td class="mono">{e(ev.get("type"))}</td>'
            f'<td>{e(ev.get("by"))}</td>'
            f'<td>{e(ev_summary)}</td>'
            f'</tr>'
        )

    foundation_files = sorted((ROOT / "docs" / "foundation").glob("FOUNDATION-v*.md")) if (ROOT / "docs" / "foundation").is_dir() else []
    found_rows = []
    for f in foundation_files:
        heading = ""
        for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if ln.strip().startswith("# "):
                heading = ln.strip()[2:].strip()
                break
        found_rows.append(f'<tr><td class="mono">docs/foundation/{e(f.name)}</td><td>{e(heading)}</td></tr>')

    structure_body = f"""
    <div class="hero">
      <h1>Workspace Structure &amp; Project History</h1>
      <p>Reorganized on 10 Dec 2026 from <code>paper-copilot/decision-dsl</code> (branch <code>foundation-v2.4</code>) and <code>decision_patterns</code> into a standalone Ratchet 5.4 workspace.</p>
    </div>

    <section>
      <h2>Reorganized Directory Layout</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Directory</th><th>Layer</th><th>Files</th><th>Purpose</th></tr></thead>
          <tbody>{"".join(dir_rows)}</tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>Ratchet Event Log (latest {len(event_rows)} of {len(events)})</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Event ID</th><th>Time</th><th>Type</th><th>By</th><th>Summary</th></tr></thead>
          <tbody>{"".join(event_rows) or '<tr><td colspan="5" class="note">No events logged yet.</td></tr>'}</tbody>
        </table>
      </div>
    </section>

    <section>
      <h2>Foundation Evolution (<code>docs/foundation/</code>)</h2>
      <div class="scroll">
        <table>
          <thead><tr><th>Snapshot</th><th>Title</th></tr></thead>
          <tbody>{"".join(found_rows)}</tbody>
        </table>
      </div>
    </section>
    """

    overview_body = research.overview()
    studies = research.generate()
    experiments_body = research.study_index(research.case_count(studies)) + experiments_body
    structure_body += workspace_body
    pages = {
        "index.html": page_shell("Overview", "index.html", overview_body, built_at, last_event_id),
        "workflow.html": page_shell("Workflow & Problems", "workflow.html", workflow_body, built_at, last_event_id),
        "experiments.html": page_shell("Experiments & Runs", "experiments.html", experiments_body, built_at, last_event_id),
        "library.html": page_shell("Skills & Runtimes", "library.html", library_body, built_at, last_event_id),
        "corpus.html": page_shell("Corpora & Literature", "corpus.html", corpus_body, built_at, last_event_id),
        "structure.html": page_shell("Workspace & History", "structure.html", structure_body, built_at, last_event_id),
    }

    for name, (title, body) in studies.items():
        pages[name] = page_shell(title, name, body, built_at, last_event_id)

    OUT_DIR.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".site-stage-", dir=OUT_DIR.parent))
    try:
        shutil.copyfile(CSS_SRC, stage / "style.css")
        (stage / "nav.json").write_text(json.dumps(NAV, indent=2) + "\n", encoding="utf-8")
        for name, html in pages.items():
            # Guard against accidental script tags in project-owned pages.
            if "<script" in html.lower():
                raise ValueError(f"{name}: scripts are forbidden in Console project pages")
            (stage / name).write_text(html, encoding="utf-8")
        if OUT_DIR.exists():
            shutil.rmtree(OUT_DIR)
        os.replace(stage, OUT_DIR)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise

    print(f"Built {len(pages)} pages + style.css + nav.json in {OUT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
