#!/usr/bin/env python3
"""gate_eval — the verdict layer's deterministic evaluator (framework/orchestrator; domain-blind).

Spec: factory-wide ``meta/verdict_layer.v1.md`` (two-part gate: binary VALIDITY FLOOR for evidence
admission + graded VERDICT LAYER of weighted, versioned rules). Per-line rules: ``meta/gate_rules.v<N>.md``
(export the yaml block to a machine file for file mode). Ledger: ``execution/beliefs/``
(claims + append-only evidence.jsonl; verdicts are RECOMPUTED VIEWS — this module materializes them).

What it computes, per claim:
  log-odds  λ = prior + Σ aggregated rule contributions over ADMITTED, reliability-discounted atoms
  band      REFUTED-STRONG (λ≤-3) < REFUTED-WEAK (λ≤-1) < UNRESOLVED < SUPPORTED-WEAK (λ≥+1) < SUPPORTED-STRONG (λ≥+3)
  flags     CONTESTED (Σ⁺≥+2 and Σ⁻≤-2) · STALE (band ≠ last human-reviewed band) · uncontested (V5 cap)
plus the progress block (resolved / flips / ΔH bits / coverage / top-VOI) and the negative-constraints view
(REFUTED*/CONTESTED claims — mandatory /polya-brief input).

Hard invariants implemented (verdict_layer V1–V6):
  V1  an atom is ADMITTED only if every recorded validity check == "pass"; no validity record → not admitted
      (an invalid measurement is not weak evidence — it is not evidence)
  V2  atoms are read-only inputs; this module never mutates the ledger, only emits views
  V3  rules are data (human-authored, versioned); three kinds: support/refute (claim log-odds),
      reliability (discount an admitted atom), informativeness (flatten evidence for a claim family — UNRESOLVED, not refuted)
  V4  bands ordinal; verdicts recomputed from ALL evidence under the CURRENT rules every run
  V5  λ≥+3 reports SUPPORTED-STRONG only if ≥1 positive aggregated contribution comes from an atom with
      ``adversarial_class`` set (a survived falsification attempt); else capped SUPPORTED-WEAK + flag "uncontested"
  V6  anti-Goodhart on the objective: per (rule, instrument-family, round) contributions aggregate by MAX
      (re-running an instrument never stacks log-odds); claims with status "candidate" are computed but
      EXCLUDED from progress/coverage/VOI until human-admitted (no claim-farming)
Claim merge (human-adjudicated): a claim with ``merged_into`` is an alias — its atoms count for the survivor
through resolution (family/round dedup still applies, so a merge can never stack log-odds).

Coupling clusters (``couples_with``) are REPORTED as groups; joint factor evaluation is deliberately NOT
implemented until a line declares a real coupling factor (MINIMIZE — see spec §2.3).

Rule predicate mini-language (deterministic; no eval()):
  clauses joined by " AND " or " OR " (one connective kind per expression);
  clause = <lhs> <op> <rhs>, op ∈ {>, >=, <, <=, ==, !=};
  lhs/rhs = dotted path into the atom (e.g. stat.effect, floors.null_p95, op.cell, adversarial_class)
            or a literal (number, 'quoted string', true/false);
  a missing path or type mismatch makes the clause False.

Usage:
  python3 gate_eval.py --selftest
  python3 gate_eval.py --claims beliefs/claims.yaml --evidence beliefs/evidence.jsonl \\
                       --rules beliefs/rules.compiled.yaml [--prev beliefs/gate_state.json] --out-dir beliefs/
Dependency-free (stdlib) except optional PyYAML for .yaml inputs (.json always works). Deterministic.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import math
import os
import sys

GATE_EVAL_VERSION = "1.1"
BAND_ORDER = ["REFUTED-STRONG", "REFUTED-WEAK", "UNRESOLVED", "SUPPORTED-WEAK", "SUPPORTED-STRONG"]


# ---------------------------------------------------------------- predicate mini-language
def _resolve(atom, path):
    """Dotted-path lookup into an atom dict. Returns (found, value)."""
    node = atom
    for part in path.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return False, None
    return True, node


def _term(atom, token):
    """A term is a quoted string, number, bool, or dotted path. Returns (ok, value)."""
    t = token.strip()
    if len(t) >= 2 and t[0] in "'\"" and t[-1] == t[0]:
        return True, t[1:-1]
    if t.lower() in ("true", "false"):
        return True, t.lower() == "true"
    try:
        return True, float(t)
    except ValueError:
        pass
    return _resolve(atom, t)


_OPS = [">=", "<=", "==", "!=", ">", "<"]  # two-char ops first


def _clause(atom, text):
    for op in _OPS:
        if op in text:
            lhs_t, rhs_t = text.split(op, 1)
            ok_l, lhs = _term(atom, lhs_t)
            ok_r, rhs = _term(atom, rhs_t)
            if not (ok_l and ok_r):
                return False
            try:
                if op == "==":
                    return lhs == rhs
                if op == "!=":
                    return lhs != rhs
                lhs, rhs = float(lhs), float(rhs)  # ordering ops are numeric-only
                return {">": lhs > rhs, ">=": lhs >= rhs, "<": lhs < rhs, "<=": lhs <= rhs}[op]
            except (TypeError, ValueError):
                return False
    return False


def predicate(atom, expr):
    """Evaluate the rule mini-language against one atom. Deterministic, eval()-free."""
    if " AND " in expr and " OR " in expr:
        raise ValueError(f"one connective kind per expression: {expr!r}")
    if " OR " in expr:
        return any(_clause(atom, c) for c in expr.split(" OR "))
    return all(_clause(atom, c) for c in expr.split(" AND "))


# ---------------------------------------------------------------- admission, reliability, families
def admitted(atom):
    """V1: every recorded validity check must be 'pass'; no validity record -> NOT admitted."""
    validity = atom.get("validity")
    if not isinstance(validity, dict) or not validity:
        return False
    return all(v == "pass" for v in validity.values())


def family_of(atom):
    """Instrument family for max-aggregation: explicit ``family`` else instrument up to '/'."""
    return atom.get("family") or str(atom.get("instrument", "unknown")).split("/")[0]


def _factor_from_then(then_text):
    """Parse 'reliability *= 0.1' / 'weight *= 0.0' -> float factor."""
    return float(str(then_text).split("*=")[-1].strip().split()[0])


def reliability_of(atom, rules):
    r = 1.0
    for rule in rules:
        if rule.get("kind") == "reliability" and predicate(atom, rule["if"]):
            r *= _factor_from_then(rule["then"])
    return r


def informativeness(atom, claim_id, rules):
    f = 1.0
    for rule in rules:
        if rule.get("kind") == "informativeness" and fnmatch.fnmatch(claim_id, rule.get("scope", "*")):
            if predicate(atom, rule["if"]):
                f *= _factor_from_then(rule["then"])
    return f


# ---------------------------------------------------------------- alias resolution (claim merge)
def alias_map(claims):
    """claim id -> surviving id (transitive, cycle-safe)."""
    direct = {c["id"]: c.get("merged_into") for c in claims if c.get("merged_into")}
    resolved = {}
    for cid in direct:
        seen, cur = {cid}, direct[cid]
        while cur in direct and cur not in seen:
            seen.add(cur)
            cur = direct[cur]
        resolved[cid] = cur
    return resolved


# ---------------------------------------------------------------- scoring
def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def entropy_bits(lam):
    p = sigmoid(lam)
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def band_of(lam):
    if lam >= 3:
        return "SUPPORTED-STRONG"
    if lam >= 1:
        return "SUPPORTED-WEAK"
    if lam > -1:
        return "UNRESOLVED"
    if lam > -3:
        return "REFUTED-WEAK"
    return "REFUTED-STRONG"


def score_claims(claims, atoms, rules):
    """Compute the verdict view. Returns {claim_id: record} (aliases get a stub record)."""
    aliases = alias_map(claims)
    sr_rules = [r for r in rules if r.get("kind") in ("support", "refute")]
    by_claim = {}
    n_admitted = n_rejected = 0
    admitted_atoms = []
    for atom in atoms:
        if admitted(atom):
            n_admitted += 1
            admitted_atoms.append(atom)
        else:
            n_rejected += 1
    for atom in admitted_atoms:
        for cid in atom.get("claims", []):
            by_claim.setdefault(aliases.get(cid, cid), []).append(atom)

    out = {}
    for claim in claims:
        cid = claim["id"]
        if cid in aliases:
            out[cid] = {"alias_of": aliases[cid]}
            continue
        contribs = {}  # (rule_id, family, round) -> (abs, signed, atom_id, adversarial)
        for atom in by_claim.get(cid, []):
            rel = reliability_of(atom, rules)
            info = informativeness(atom, cid, rules)
            for rule in sr_rules:
                if not fnmatch.fnmatch(cid, rule.get("scope", "*")):
                    continue
                if not predicate(atom, rule["if"]):
                    continue
                c = float(rule["then"]) * rel * info
                key = (rule["id"], family_of(atom), atom.get("round", "r?"))
                adv = bool(atom.get("adversarial_class"))
                # V6 tie-break (v1.1, adopted at elicitation R2 debrief 2026-07-20): on equal
                # magnitude, an adversarial_class atom wins — a survived falsification must not
                # be erased by arrival order (it gates V5).
                replace = (key not in contribs or abs(c) > contribs[key][0]
                           or (abs(c) == contribs[key][0] and adv and not contribs[key][3]))
                if replace:
                    contribs[key] = (abs(c), c, atom.get("id", "?"), adv)
        agg = list(contribs.values())
        pos = sum(c for _, c, _, _ in agg if c > 0)
        neg = sum(c for _, c, _, _ in agg if c < 0)
        lam = float(claim.get("prior", 0.0)) + pos + neg
        flags = []
        band = band_of(lam)
        if band == "SUPPORTED-STRONG" and not any(adv for _, c, _, adv in agg if c > 0):
            band, flags = "SUPPORTED-WEAK", flags + ["uncontested"]          # V5 cap
        if pos >= 2.0 and neg <= -2.0:
            flags.append("CONTESTED")
        reviewed = claim.get("last_reviewed_band")
        if reviewed and reviewed != band:
            flags.append("STALE")
        out[cid] = {
            "prop": claim.get("prop", ""),
            "status": claim.get("status", "admitted"),
            "log_odds": round(lam, 3),
            "band": band,
            "flags": flags,
            "H_bits": round(entropy_bits(lam), 4),
            "evidence": sorted({aid for _, _, aid, _ in agg}),
            "n_contributions": len(agg),
            "couples_with": claim.get("couples_with", []),
        }
    out["_meta"] = {"gate_eval": GATE_EVAL_VERSION, "n_atoms_admitted": n_admitted,
                    "n_atoms_rejected": n_rejected}
    return out


# ---------------------------------------------------------------- progress + views
def _real(state):
    return {k: v for k, v in state.items()
            if not k.startswith("_") and "alias_of" not in v and v.get("status") != "candidate"}


def voi(state, rules):
    """Value of information per admitted claim: H × Σ|w| of support/refute rules matching its id."""
    sr = [r for r in rules if r.get("kind") in ("support", "refute")]
    out = {}
    for cid, rec in _real(state).items():
        w = sum(abs(float(r["then"])) for r in sr if fnmatch.fnmatch(cid, r.get("scope", "*")))
        out[cid] = round(rec["H_bits"] * w, 4)
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def progress(state, prev_state, rules):
    """Belief delta vs the previous run's machine output (V6). Candidates excluded."""
    now = _real(state)
    prev = _real(prev_state) if prev_state else {}
    resolved = [c for c in now if c in prev
                and prev[c]["band"] == "UNRESOLVED" and now[c]["band"] != "UNRESOLVED"]
    flips = [c for c in now if c in prev and prev[c]["band"] != now[c]["band"]]
    dH = sum(prev[c]["H_bits"] - now[c]["H_bits"] for c in now if c in prev)
    covered = [c for c in now if now[c]["n_contributions"] > 0]
    return {
        "resolved": sorted(resolved), "flips": sorted(flips),
        "delta_H_bits": round(dH, 4),
        "coverage": f"{len(covered)}/{len(now)}",
        "stale_queue": sorted(c for c in now if "STALE" in now[c]["flags"]),
        "top_voi": list(voi(state, rules).items())[:3],
    }


def negative_constraints(state):
    """The mandatory /polya-brief input: what is already dead or contested, with rationale."""
    rows = []
    for cid, rec in sorted(_real(state).items()):
        if rec["band"].startswith("REFUTED") or "CONTESTED" in rec["flags"]:
            rows.append({"claim": cid, "band": rec["band"], "flags": rec["flags"],
                         "rationale": rec["prop"], "evidence": rec["evidence"]})
    return rows


def render_verdicts_md(state, prog, rules_version="v?"):
    meta = state["_meta"]
    lines = [
        f"# verdicts — GENERATED VIEW (gate_eval v{meta['gate_eval']}, rules {rules_version}, "
        f"atoms {meta['n_atoms_admitted']} admitted / {meta['n_atoms_rejected']} rejected). Do not edit.",
        "", "| claim | band | log-odds | H(bits) | flags | evidence |", "|---|---|---|---|---|---|",
    ]
    for cid, rec in sorted(state.items()):
        if cid.startswith("_"):
            continue
        if "alias_of" in rec:
            lines.append(f"| {cid} | → merged into `{rec['alias_of']}` | | | | |")
            continue
        cand = " (candidate)" if rec.get("status") == "candidate" else ""
        lines.append(f"| {cid}{cand} | {rec['band']} | {rec['log_odds']:+.2f} | {rec['H_bits']:.2f} "
                     f"| {','.join(rec['flags']) or '—'} | {','.join(rec['evidence']) or '—'} |")
    lines += ["", "## Negative constraints (mandatory next-brief input)"]
    ncs = negative_constraints(state)
    lines += [f"- **{r['claim']}** [{r['band']}{' +' + ','.join(f for f in r['flags'] if f != 'STALE') if r['flags'] else ''}] — {r['rationale']}"
              for r in ncs] or ["- (none)"]
    if prog is not None:
        lines += ["", "## Belief delta",
                  f"- resolved: {prog['resolved'] or '—'}  · flips: {prog['flips'] or '—'}",
                  f"- ΔH: {prog['delta_H_bits']} bits · coverage: {prog['coverage']} "
                  f"· STALE queue: {prog['stale_queue'] or '—'}",
                  f"- top VOI: {prog['top_voi']}"]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- planted self-test (the §5a framework gate)
def _selftest():
    rules = [
        {"id": "G-SUP", "kind": "support", "scope": "sig.*",
         "if": "stat.effect > floors.null_p95", "then": "+2.0"},
        {"id": "G-SUP-ADV", "kind": "support", "scope": "sig.*",
         "if": "adversarial_class == 'planted_null_battery' AND stat.effect > floors.null_p95", "then": "+1.5"},
        {"id": "G-REF", "kind": "refute", "scope": "sig.*",
         "if": "stat.effect < floors.null_p05", "then": "-2.0"},
        {"id": "G-INFO-SAT", "kind": "informativeness", "scope": "sig.*",
         "if": "floors.null_sat >= 0.75", "then": "weight *= 0.0"},
        {"id": "G-REL-DEGEN", "kind": "reliability", "scope": "evidence",
         "if": "op.cell == 'degenerate'", "then": "reliability *= 0.1"},
    ]
    V = {"leakage": "pass", "null_calibrated": "pass"}

    def atom(aid, cid, effect, *, rnd="r1", fam="famA", sat=0.0, adv=None, cell="clean", validity=V):
        a = {"id": aid, "claims": [cid], "round": rnd, "instrument": f"{fam}/inst",
             "stat": {"name": "effect", "value": 0, "effect": effect},
             "floors": {"null_p95": 0.6, "null_p05": 0.3, "null_sat": sat},
             "op": {"cell": cell}, "validity": validity}
        a["stat"]["effect"] = effect
        if adv:
            a["adversarial_class"] = adv
        return a

    claims = [
        {"id": "sig.A", "prop": "planted true signal A"},
        {"id": "sig.B", "prop": "signal under a saturated null"},
        {"id": "sig.C", "prop": "signal first seen through a degenerate cell",
         "last_reviewed_band": "REFUTED-WEAK"},
        {"id": "sig.D", "prop": "two-sided evidence"},
        {"id": "sig.E", "prop": "planted null (below noise floor)"},
        {"id": "sig.F", "prop": "mid-run candidate claim", "status": "candidate"},
        {"id": "sig.G", "prop": "duplicate phrasing of A", "merged_into": "sig.A"},
        {"id": "sig.H", "prop": "sub-noise margin"},
        {"id": "sig.I", "prop": "strong but never adversarially tested"},
    ]
    atoms = [
        atom("A1", "sig.A", 0.9, adv="planted_null_battery"),
        atom("A2", "sig.A", 0.95),                          # same family+round as A1 -> must NOT stack
        atom("A3", "sig.G", 0.9),                            # alias -> counts for A, same family -> no stack
        atom("AX", "sig.A", 0.99, validity={"leakage": "fail"}),   # V1: rejected outright
        atom("B1", "sig.B", 0.9, sat=0.8),                   # informativeness -> flattened
        atom("C1", "sig.C", 0.9, cell="degenerate"),         # discounted to 0.2
        atom("C2", "sig.C", 0.9, rnd="r2", fam="famB"),      # clean later evidence
        atom("D1", "sig.D", 0.9, fam="famA"),
        atom("D2", "sig.D", 0.1, fam="famB"),                # refute leg
        atom("E1", "sig.E", 0.1),
        atom("F1", "sig.F", 0.9),
        atom("H1", "sig.H", 0.55),                           # between null_p05 and null_p95 -> no rule fires
        atom("I1", "sig.I", 0.9, fam="famA"),
        atom("I2", "sig.I", 0.9, fam="famB"),
        atom("I3", "sig.I", 0.9, fam="famC"),                # λ=6 but no adversarial atom -> V5 cap
    ]
    st = score_claims(claims, atoms, rules)

    # 1. planted signal: support + adversarial support, no stacking from A2/A3/AX
    assert st["sig.A"]["log_odds"] == 3.5 and st["sig.A"]["band"] == "SUPPORTED-STRONG", st["sig.A"]
    assert st["_meta"]["n_atoms_rejected"] == 1, st["_meta"]              # V1 admission
    # 2. saturated null -> UNRESOLVED, never REFUTED
    assert st["sig.B"]["band"] == "UNRESOLVED" and st["sig.B"]["log_odds"] == 0.0, st["sig.B"]
    # 3. artifact discount + later clean evidence -> SUPPORTED-WEAK; human-reviewed old band -> STALE
    assert st["sig.C"]["band"] == "SUPPORTED-WEAK" and "STALE" in st["sig.C"]["flags"], st["sig.C"]
    assert abs(st["sig.C"]["log_odds"] - 2.2) < 1e-9, st["sig.C"]
    # 4. CONTESTED on strong two-sided evidence
    assert "CONTESTED" in st["sig.D"]["flags"] and st["sig.D"]["band"] == "UNRESOLVED", st["sig.D"]
    # 5. planted null refuted -> feeds negative constraints
    assert st["sig.E"]["band"] == "REFUTED-WEAK", st["sig.E"]
    ncs = {r["claim"] for r in negative_constraints(st)}
    assert ncs == {"sig.D", "sig.E"}, ncs
    # 6. sub-noise margin contributes nothing
    assert st["sig.H"]["band"] == "UNRESOLVED" and st["sig.H"]["n_contributions"] == 0, st["sig.H"]
    # 7. V5 cap: strong λ without a survived adversarial atom reports WEAK + uncontested
    assert st["sig.I"]["band"] == "SUPPORTED-WEAK" and "uncontested" in st["sig.I"]["flags"], st["sig.I"]
    # 8. merge alias: no own verdict, no double counting (checked via sig.A above)
    assert st["sig.G"] == {"alias_of": "sig.A"}, st["sig.G"]
    # 9. candidate computed but excluded from objective aggregates
    assert st["sig.F"]["band"] == "SUPPORTED-WEAK" and st["sig.F"]["status"] == "candidate", st["sig.F"]
    prev = {cid: {"band": "UNRESOLVED", "H_bits": 1.0, "n_contributions": 0, "status": "admitted"}
            for cid in ("sig.A", "sig.B", "sig.C", "sig.D", "sig.E", "sig.H", "sig.I")}
    prog = progress(st, prev, rules)
    assert set(prog["resolved"]) == {"sig.A", "sig.C", "sig.E", "sig.I"}, prog["resolved"]
    assert "sig.F" not in dict(prog["top_voi"]) and all(c != "sig.F" for c in prog["flips"]), prog
    assert prog["delta_H_bits"] > 0, prog
    assert prog["stale_queue"] == ["sig.C"], prog
    # 10. VOI ranks unresolved claims first (H=1 there), descending
    voi_list = prog["top_voi"]
    assert voi_list and voi_list == sorted(voi_list, key=lambda kv: -kv[1]), voi_list
    assert dict(voi_list).keys() <= {"sig.B", "sig.D", "sig.H"}, voi_list
    # 11. the view renders and carries the negative-constraints + delta blocks
    md = render_verdicts_md(st, prog, rules_version="selftest")
    assert "GENERATED VIEW" in md and "sig.E" in md and "Negative constraints" in md and "ΔH" in md

    print("gate_eval selftest PASS — 11 planted cases (V1 admission, no-stacking, saturated-null→UNRESOLVED,")
    print("  artifact-discount+STALE, CONTESTED, refuted→negative-constraints, sub-noise→0, V5 cap,")
    print("  merge-alias, candidate-exclusion, ΔH/VOI/view)")
    print(f"  e.g. sig.A λ=+3.5 SUPPORTED-STRONG · sig.B UNRESOLVED (sat null) · sig.C SUPPORTED-WEAK+STALE "
          f"· ΔH={prog['delta_H_bits']} bits · top VOI {prog['top_voi'][:2]}")


# ---------------------------------------------------------------- file mode
def _load(path):
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml  # optional dependency; .json inputs never need it
        except ImportError:
            sys.exit(f"PyYAML not available — provide {path} as .json instead")
        with open(path) as f:
            return yaml.safe_load(f)
    with open(path) as f:
        if path.endswith(".jsonl"):
            return [json.loads(line) for line in f if line.strip()]
        return json.load(f)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--claims"); ap.add_argument("--evidence"); ap.add_argument("--rules")
    ap.add_argument("--prev", default=None, help="previous gate_state.json (for the belief delta)")
    ap.add_argument("--rules-version", default="v?")
    ap.add_argument("--out-dir", default=".")
    a = ap.parse_args()
    if a.selftest:
        _selftest()
        return
    if not (a.claims and a.evidence and a.rules):
        ap.error("file mode needs --claims --evidence --rules (or run --selftest)")
    claims, atoms = _load(a.claims), _load(a.evidence)
    rules = _load(a.rules)
    rules = rules.get("rules", rules) if isinstance(rules, dict) else rules
    prev = _load(a.prev) if a.prev and os.path.exists(a.prev) else None
    state = score_claims(claims, atoms, rules)
    prog = progress(state, (prev or {}).get("claims"), rules)
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "gate_state.json"), "w") as f:
        json.dump({"claims": state, "progress": prog,
                   "negative_constraints": negative_constraints(state)}, f, indent=1)
    with open(os.path.join(a.out_dir, "verdicts.md"), "w") as f:
        f.write(render_verdicts_md(state, prog, rules_version=a.rules_version))
    print(f"[gate_eval v{GATE_EVAL_VERSION}] wrote {a.out_dir}/gate_state.json + verdicts.md "
          f"({state['_meta']['n_atoms_admitted']} atoms admitted, "
          f"{state['_meta']['n_atoms_rejected']} rejected)")


if __name__ == "__main__":
    main()
