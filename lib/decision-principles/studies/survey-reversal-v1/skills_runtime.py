#!/usr/bin/env python3
"""Runtime adapters invoking project SKILL.md definitions via Ratchet `llm_query`."""
from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parents[4]
SKILLS_DIR = REPO_ROOT / ".claude/skills"

LLMCallable = Callable[..., Any]


def load_skill_doc(skill_name: str) -> str:
    p = SKILLS_DIR / skill_name / "SKILL.md"
    if not p.is_file():
        raise FileNotFoundError(f"Project skill not found: {p}")
    return p.read_text()


def extract_json_object(text: str) -> dict[str, Any]:
    """Robustly extract the first JSON object from an LLM response."""
    text = text.strip()
    # Try fenced ```json ... ``` blocks first
    for m in re.finditer(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.S):
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass
    # Fallback: scan balanced braces
    start = text.find("{")
    if start != -1:
        depth = 0
        for i in range(start, len(text)):
            ch = text[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start : i + 1])
                    except json.JSONDecodeError:
                        break
    raise ValueError(f"Could not parse JSON object from LLM reply:\n{text[:800]}")


def _kb_summary_for_prompt(world_kb: list[dict[str, Any]]) -> str:
    lines = []
    for entry in world_kb:
        a = entry["atom"]
        lines.append(f"{a['pred']}({', '.join(a['args'])})")
    return "\n".join(lines)


def invoke_propose_story(
    llm_fn: LLMCallable,
    bg_record: dict[str, Any],
    story_facts: list[dict[str, Any]],
    target_answers: dict[str, int],
    questions: list[dict[str, Any]],
    world_kb: list[dict[str, Any]],
    prior_diagnostics: list[str],
    backend: str = "agy",
) -> dict[str, Any]:
    """Invoke `.claude/skills/survey-story-propose/SKILL.md` to propose `H_latent`."""
    skill_doc = load_skill_doc("survey-story-propose")
    q_by_id = {q["id"]: q for q in questions}
    target_lines = []
    for item in ("satfin", "satjob", "health", "happy"):
        code = target_answers[item]
        label = q_by_id[item]["labels"][code - 1]
        target_lines.append(f"- {item}: opt_{code} (code={code}, label='{label}')")

    story_fact_lines = [
        f"{n['atom']['pred']}({', '.join(n['atom']['args'])})" for n in story_facts
    ]

    prompt = f"""Follow the skill specification below strictly and return ONLY one valid JSON object.

=== SKILL SPECIFICATION ===
{skill_doc}

=== PARTICIPANT {bg_record['id']} ===
Recorded storyFacts already in Lean:
{chr(10).join(story_fact_lines)}

Target recorded answers to derive jointly via Lean's coreRules:
{chr(10).join(target_lines)}

Available reusable world_kb.json facts:
{_kb_summary_for_prompt(world_kb)}

Important derivation mechanics in Lean coreRules:
- Each domain needs `domain_appraisal(actor, domain, opt_k)` derived for ALL 4 items: satfin, satjob, health, happy.
- 3-point scale (satfin, happy):
  * opt_1 <= net_positive + top_reachable (requires NO ceiling_blocked on that domain)
  * opt_2 <= (net_positive + ceiling_blocked) OR net_mixed (via domain_tension + balanced_tradeoff)
  * opt_3 <= net_negative (via domain_tension + outweighs(neg, pos) OR unopposed primary_driver) OR domain_severe
- 4-point scale (satjob, health):
  * opt_1 <= net_positive + top_reachable (requires NO ceiling_blocked)
  * opt_2 <= (net_positive + ceiling_blocked) OR net_mixed (via domain_tension + balanced_tradeoff)
  * opt_3 <= net_negative (via domain_tension + outweighs(neg, pos) OR unopposed primary_driver)
  * opt_4 <= domain_severe
- Note: if a domain has BOTH domain_pos and domain_neg, you CANNOT use primary_driver; you MUST use either balanced_tradeoff(actor, domain, pos_reason, neg_reason) or outweighs(actor, winner_reason, loser_reason).
- Remember cross-domain spillover! e.g. if health derives opt_3, `negative_spillover(health, opt_3, happy, impaired_health_wellbeing_drag)` automatically fires `domain_neg(actor, happy, impaired_health_wellbeing_drag)`.
- Check every `contradicts` and `incompatible_with` constraint in world_kb.json before proposing any `holds(actor, f)`.
- Do NOT propose `holds` facts that are already in storyFacts.

Prior iteration diagnostics to fix (if any):
{chr(10).join(prior_diagnostics) if prior_diagnostics else '(first attempt)'}

Return ONLY the JSON object with keys: `hypotheses`, `missing_kb_need`, `rationale`.
"""
    raw = llm_fn(prompt, backend=backend)
    return extract_json_object(str(raw))


def invoke_kb_update(
    llm_fn: LLMCallable,
    missing_kb_need: str,
    world_kb: list[dict[str, Any]],
    backend: str = "agy",
) -> dict[str, Any]:
    """Invoke `.claude/skills/survey-kb-update/SKILL.md` to propose reusable KB additions."""
    skill_doc = load_skill_doc("survey-kb-update")
    prompt = f"""Follow the skill specification below strictly and return ONLY one valid JSON object.

=== SKILL SPECIFICATION ===
{skill_doc}

=== MISSING GENERAL MECHANISM REQUESTED ===
{missing_kb_need}

=== EXISTING world_kb.json ===
{_kb_summary_for_prompt(world_kb)}

Return ONLY the JSON object with keys: `additions`, `justification`.
"""
    raw = llm_fn(prompt, backend=backend)
    return extract_json_object(str(raw))


def invoke_derive_rules(
    llm_fn: LLMCallable,
    core_rules: list[dict[str, Any]],
    solved_traces: list[dict[str, Any]],
    existing_derived_ids: list[str],
    backend: str = "agy",
) -> dict[str, Any]:
    """Invoke `.claude/skills/survey-rule-derive/SKILL.md` to mine verified shortcut rules."""
    skill_doc = load_skill_doc("survey-rule-derive")
    core_summary = []
    for r in core_rules:
        ps = " ∧ ".join(f"{p['pred']}({', '.join(p['args'])})" for p in r["premises"])
        cs = " ∧ ".join(f"{c['pred']}({', '.join(c['args'])})" for c in r["conclusions"])
        core_summary.append(f"- {r['id']}: {ps} => {cs}")

    trace_snippets = []
    for tr in solved_traces:
        trace_snippets.append(f"Case {tr['id']}:")
        for it in tr["lean_eval"]["itemTraces"]:
            rules_seq = [s["ruleId"] for s in it["stepsCore"]]
            trace_snippets.append(
                f"  {it['item']} -> {it['derivedOptions']} via {len(it['stepsCore'])} steps: {rules_seq}"
            )

    prompt = f"""Follow the skill specification below strictly and return ONLY one valid JSON object.

=== SKILL SPECIFICATION ===
{skill_doc}

=== VERIFIED CORE RULES (25 rules) ===
{chr(10).join(core_summary)}

=== OBSERVED MULTI-STEP CORE TRACES ACROSS SOLVED CASES ===
{chr(10).join(trace_snippets)}

Existing derived rule IDs to avoid duplicating: {existing_derived_ids}

Propose 4 to 6 high-value, 100% domain-free shortcut rules (using ONLY `?var` arguments and structural constants `scale3`, `scale4`, `opt_1`, `opt_2`, `opt_3`, `opt_4`) that compress frequent 3-to-5-step core derivation chains directly to `domain_appraisal(?p, ?d, opt_k)` in 1 step.
Every single candidate will be machine-checked by Lean 4 (`synthesizeWitness` + `checkWitness`). Make sure every conclusion variable is bound in the premises, arities are exact, layer is `"derived"`, and rule IDs start with `"d_"`.

Return ONLY the JSON object with key `candidates`.
"""
    raw = llm_fn(prompt, backend=backend)
    return extract_json_object(str(raw))


def run_multi_llm_replay(
    llm_fn: LLMCallable,
    blind_story_text: str,
    questions: list[dict[str, Any]],
    backends: list[str],
    llm_batch_fn: LLMCallable | None = None,
) -> dict[str, Any]:
    """Replay the 4 survey questions answer-blind across multiple independent LLMs (parallel when `llm_batch_fn` is provided)."""
    q_block = []
    for q in questions:
        opts = ", ".join(f"{c}={lbl}" for c, lbl in zip(q["codes"], q["labels"]))
        q_block.append(f"- {q['id']}: \"{q['text']}\"\n  Options: {opts}")
    q_text = "\n".join(q_block)

    prompt = f"""You are answering a 4-item social survey on behalf of the respondent described below.
Base your answers strictly on the recorded background, hypothesized life circumstances, and structural appraisal framing provided. Do not invent contradictory facts.

{blind_story_text}

### Survey Questions
{q_text}

Return ONLY one JSON object with exact integer codes and brief 1-sentence reasons per item:
{{
  "answers": {{"satfin": 1, "satjob": 1, "health": 1, "happy": 1}},
  "brief_reasons": {{"satfin": "...", "satjob": "...", "health": "...", "happy": "..."}}
}}
"""
    if llm_batch_fn is not None:
        metas = llm_batch_fn(
            [{"prompt": prompt, "backend": b} for b in backends],
            max_concurrency=len(backends),
            return_meta=True,
        )
    else:
        metas = [llm_fn(prompt, backend=b, return_meta=True) for b in backends]

    per_model: dict[str, Any] = {}
    for b, meta in zip(backends, metas):
        if not meta.get("ok"):
            per_model[b] = {"ok": False, "error": meta.get("error"), "answers": None}
            continue
        try:
            parsed = extract_json_object(str(meta.get("answer", "")))
            ans = {k: int(parsed["answers"][k]) for k in ("satfin", "satjob", "health", "happy")}
            per_model[b] = {
                "ok": True,
                "model": meta.get("model", b),
                "seconds": round(float(meta.get("seconds", 0.0)), 2),
                "answers": ans,
                "brief_reasons": parsed.get("brief_reasons", {}),
            }
        except Exception as e:
            per_model[b] = {
                "ok": False,
                "error": f"parse error: {e}",
                "raw": str(meta.get("answer", ""))[:300],
                "answers": None,
            }
    return per_model


def invoke_explain_answers(
    llm_fn: LLMCallable,
    bg_record: dict[str, Any],
    blind_story_text: str,
    target_answers: dict[str, int],
    questions: list[dict[str, Any]],
    backend: str = "agy",
) -> dict[str, Any]:
    """Ask the coding agent (`agy`) to explain the natural-language reason behind each answer."""
    q_by_id = {q["id"]: q for q in questions}
    ans_lines = []
    for item in ("satfin", "satjob", "health", "happy"):
        c = target_answers[item]
        lbl = q_by_id[item]["labels"][c - 1]
        ans_lines.append(f"- {item}: {c} ({lbl}) — \"{q_by_id[item]['text']}\"")

    prompt = f"""As the coding agent analyzing respondent {bg_record['id']}, explain clearly in natural language the concrete reasoning behind EACH of the 4 recorded survey answers grounded strictly in the respondent's active life circumstances, hypothesized ecological context, and structural appraisal framing below.
Stick faithfully to the active positive/negative drivers, structural caps, tradeoffs, and cross-domain spillovers actually present in the profile—do not invent extra unstated mechanisms or unrelated background factors.

{blind_story_text}

### Recorded Answers to Explain
{chr(10).join(ans_lines)}

Return ONLY one JSON object mapping each item id to a concise 2-3 sentence explanation:
{{
  "explanations": {{
    "satfin": "...",
    "satjob": "...",
    "health": "...",
    "happy": "..."
  }}
}}
"""
    raw = llm_fn(prompt, backend=backend)
    return extract_json_object(str(raw))


def _deterministic_concept_overlap(
    explanations: dict[str, str],
    lean_eval: dict[str, Any],
) -> dict[str, float]:
    """Compute lexical/concept overlap between Lean trace atoms and prose explanations."""
    stop = {"the", "and", "for", "with", "that", "from", "into", "this", "opt", "scale3", "scale4"}
    scores: dict[str, float] = {}
    for it in lean_eval["itemTraces"]:
        item = it["item"]
        prose_tokens = set(re.findall(r"[a-z]{3,}", explanations.get(item, "").lower()))
        code_tokens: set[str] = set()
        for st in it["stepsCore"]:
            for atom in st["premises"] + [st["conclusion"]]:
                if atom["pred"] in ("holds", "supports_domain", "strains_domain", "severely_strains",
                                    "compound_strain", "compound_severe", "caps_domain",
                                    "negative_spillover", "positive_spillover", "severe_spillover",
                                    "outweighs", "balanced_tradeoff", "primary_driver"):
                    for arg in atom["args"][1:]:
                        for tok in re.findall(r"[a-z]{3,}", arg.lower()):
                            if tok not in stop and not tok.startswith("p0"):
                                code_tokens.add(tok)
        if not code_tokens:
            scores[item] = 0.0
        else:
            hits = sum(1 for tok in code_tokens if any(tok[:4] in pt for pt in prose_tokens))
            scores[item] = round(hits / len(code_tokens), 3)
    return scores


def invoke_reasoning_audit(
    llm_fn: LLMCallable,
    bg_record: dict[str, Any],
    target_answers: dict[str, int],
    agent_explanations: dict[str, str],
    lean_trace_text: str,
    lean_eval: dict[str, Any],
    reviewer_backend: str = "claude-code",
) -> dict[str, Any]:
    """Compare the coding agent's prose explanations against the Lean reasoning code."""
    skill_doc = load_skill_doc("survey-reasoning-audit")
    prompt = f"""Follow the skill specification below strictly and return ONLY one valid JSON object.

=== SKILL SPECIFICATION ===
{skill_doc}

=== PARTICIPANT {bg_record['id']} RECORDED ANSWERS ===
{json.dumps(target_answers)}

=== CODING AGENT (agy) NATURAL-LANGUAGE EXPLANATIONS ===
{json.dumps(agent_explanations, indent=2)}

=== LEAN 4 FORMAL DERIVATION REPRESENTATION IN CODE ===
{lean_trace_text}

Evaluate strictly whether the coding agent's explanation and the Lean code representation rely on the same upstream causal factors, polarities, ceilings, tradeoffs, and cross-domain spillovers.
Return ONLY the JSON object matching the skill output contract.
"""
    raw = llm_fn(prompt, backend=reviewer_backend)
    audit = extract_json_object(str(raw))
    audit["deterministic_concept_overlap"] = _deterministic_concept_overlap(
        agent_explanations, lean_eval
    )
    audit["reviewer_backend"] = reviewer_backend
    return audit
