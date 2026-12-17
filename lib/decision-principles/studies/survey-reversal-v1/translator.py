#!/usr/bin/env python3
"""Deterministic answer-blind GSS 2021 background encoder & NarrativeGraph renderer."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_DATA_DIR = Path(
    "/home/norman/work/paper-copilot/data/persona-questionnaire-v1/pilot/reverse-roundtrip-v1/inputs"
)

ITEM_SCALES = {
    "satfin": "scale3",
    "satjob": "scale4",
    "health": "scale4",
    "happy": "scale3",
}

OPT_TO_INT = {"opt_1": 1, "opt_2": 2, "opt_3": 3, "opt_4": 4}
INT_TO_OPT = {1: "opt_1", 2: "opt_2", 3: "opt_3", 4: "opt_4"}

# Neutral, answer-blind verbalization of reusable KB circumstances (zero Likert labels!)
CONCEPT_GLOSSARY: dict[str, str] = {
    "low_income": "low annual family income (under $25,000)",
    "mid_income": "middle-range annual family income ($25,000 to $89,999)",
    "high_income": "high annual family income ($90,000 or more)",
    "finances_improving": "household financial situation has been getting better over recent years",
    "finances_worsening": "household financial situation has been getting worse over recent years",
    "finances_same": "household financial situation has stayed about the same",
    "working_full_time": "working full time",
    "working_part_time": "working part time",
    "unemployed": "currently unemployed / temporarily laid off",
    "retired": "retired from paid employment",
    "keeping_house": "keeping house (unpaid full-time homemaking and household management)",
    "long_work_hours": "working long weekly hours (50+ hours/week)",
    "job_secure": "believes losing current job in the next 12 months is not likely",
    "job_insecure": "believes losing current job in the next 12 months is likely",
    "job_mobility_easy": "believes finding an equally good job would be easy",
    "job_mobility_hard": "believes finding an equally good job would not be easy",
    "married": "currently married",
    "unmarried": "not currently married (never married, divorced, separated, or widowed)",
    "has_children": "has one or more children",
    "no_children": "has no children",
    "infant_dependent": "has a baby / infant child in the household",
    "young_adult": "young adult (under 35)",
    "midlife_adult": "midlife adult (35 to 59)",
    "older_adult": "older adult (60 or older)",
    "frequent_friend_contact": "spends social evenings with friends regularly",
    "frequent_family_contact": "spends social evenings with relatives regularly",
    # Reusable latent circumstances (zero Likert/answer labels)
    "household_savings_buffer": "maintains a liquid household savings cushion for unexpected expenses",
    "manageable_living_costs": "local living expenses fit comfortably within household cash flow",
    "childcare_budget_squeeze": "childcare and dependent-care expenses significantly tighten monthly cash flow",
    "debt_or_bill_pressure": "recurring bills or debt payments consume most spare income",
    "fixed_retirement_budget": "lives on a fixed post-career budget with limited room for extra spending",
    "supportive_work_environment": "experiences supportive coworkers and a constructive workplace climate",
    "meaningful_work_autonomy": "has meaningful day-to-day autonomy and engagement in work tasks",
    "adequate_role_fit": "work routine is predictable and manageable without major workplace conflict",
    "low_wage_pay_ceiling": "hourly/annual compensation is low relative to full-time hours worked",
    "workplace_stress_or_friction": "faces recurring day-to-day stress or friction in workplace duties",
    "limited_career_advancement": "sees limited near-term pay growth or advancement in the current role",
    "toxic_or_burnout_workplace": "experiences severe workplace burnout or hostile conditions",
    "active_healthy_lifestyle": "maintains active fitness and preventive wellness routines",
    "good_healthcare_access": "has reliable insurance and timely access to medical care",
    "stable_physical_functioning": "experiences steady day-to-day physical energy and unimpaired functioning",
    "chronic_health_condition": "manages an ongoing physical health condition that noticeably affects daily comfort or stamina",
    "deferred_preventive_care": "has delayed routine or preventive medical care due to cost or time constraints",
    "sleep_and_stress_exhaustion": "experiences persistent sleep disruption and physical fatigue from daily demands",
    "age_related_wear": "notices gradual age-related physical wear and reduced stamina",
    "severe_limiting_illness": "deals with a severe health condition that substantially limits daily activities",
    "mild_managed_condition": "has a minor, well-managed health issue that keeps vitality short of peak condition",
    "strong_personal_purpose": "draws strong everyday meaning and fulfillment from personal roles and routines",
    "social_isolation_strain": "lacks close, dependable day-to-day emotional support",
    "solo_caregiving_load": "carries primary caregiving responsibilities without a live-in spouse",
    "daily_life_stress_overload": "faces sustained day-to-day pressure across finances, routines, and responsibilities",
    "bereavement_or_loss_grief": "carries ongoing emotional weight from a significant personal or relational loss",
}


def load_dataset(data_dir: Path = DEFAULT_DATA_DIR) -> dict[str, Any]:
    questions = json.loads((data_dir / "questions.json").read_text())
    review = json.loads((data_dir / "review-sample.json").read_text())
    stats = json.loads((data_dir / "target-statistics.json").read_text())

    def read_jsonl(p: Path) -> dict[str, dict[str, Any]]:
        rows = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
        return {r["id"]: r for r in rows}

    return {
        "questions": questions,
        "review_sample": review,
        "target_statistics": stats,
        "dev_bg": read_jsonl(data_dir / "development/recorded-background.jsonl"),
        "dev_tg": read_jsonl(data_dir / "development/construction-targets.jsonl"),
        "eval_bg": read_jsonl(data_dir / "evaluation/recorded-background.jsonl"),
        "eval_tg": read_jsonl(data_dir / "evaluation/construction-targets.jsonl"),
    }


def _mk_story_node(pred: str, args: list[str], source: str) -> dict[str, Any]:
    return {
        "atom": {"pred": pred, "args": args},
        "kind": "storyFact",
        "source": source,
        "depth": 0,
    }


def _rec(attrs: dict[str, Any], field: str) -> tuple[int | None, str | None]:
    entry = attrs.get(field)
    if not isinstance(entry, dict) or entry.get("status") != "recorded":
        return None, None
    return entry.get("raw_code"), entry.get("display_value")


def encode_background(bg_record: dict[str, Any]) -> list[dict[str, Any]]:
    """Deterministically translate recorded GSS background into Lean `storyFact` nodes.

    Missing fields are NEVER imputed. Target answers are NEVER read.
    """
    pid = bg_record["id"]
    attrs = bg_record["attributes"]
    nodes: list[dict[str, Any]] = [
        _mk_story_node("actor", [pid], f"{pid}/id"),
    ]
    for item, scale in ITEM_SCALES.items():
        nodes.append(_mk_story_node("item_scale", [item, scale], f"survey/{item}"))

    def add_holds(fact: str, field: str) -> None:
        if not any(n["atom"] == {"pred": "holds", "args": [pid, fact]} for n in nodes):
            nodes.append(_mk_story_node("holds", [pid, fact], f"{pid}/{field}"))

    # Income (GSS income16 raw codes: 1..14 => < $25k, 15..21 => $25k-$89,999, 22..26 => >= $90k)
    inc_code, _ = _rec(attrs, "income16")
    if inc_code is not None:
        if inc_code <= 14:
            add_holds("low_income", "income16")
        elif inc_code <= 21:
            add_holds("mid_income", "income16")
        else:
            add_holds("high_income", "income16")

    # Financial trajectory (finalter: 1=better, 2=worse, 3=same)
    fin_code, _ = _rec(attrs, "finalter")
    if fin_code == 1:
        add_holds("finances_improving", "finalter")
    elif fin_code == 2:
        add_holds("finances_worsening", "finalter")
    elif fin_code == 3:
        add_holds("finances_same", "finalter")

    # Work status (wrkstat: 1=full time, 2=part time, 4=unemployed, 5=retired, 7=keeping house)
    wrk_code, _ = _rec(attrs, "wrkstat")
    if wrk_code == 1:
        add_holds("working_full_time", "wrkstat")
    elif wrk_code == 2:
        add_holds("working_part_time", "wrkstat")
    elif wrk_code == 4:
        add_holds("unemployed", "wrkstat")
    elif wrk_code == 5:
        add_holds("retired", "wrkstat")
    elif wrk_code == 7:
        add_holds("keeping_house", "wrkstat")

    # Hours worked (hrs1)
    hrs_code, _ = _rec(attrs, "hrs1")
    if hrs_code is not None and hrs_code >= 50:
        add_holds("long_work_hours", "hrs1")

    # Job security belief (joblose: 1=very likely, 2=fairly likely, 3=not too likely, 4=not at all likely)
    jl_code, _ = _rec(attrs, "joblose")
    if jl_code in (1, 2):
        add_holds("job_insecure", "joblose")
    elif jl_code in (3, 4):
        add_holds("job_secure", "joblose")

    # Job mobility belief (jobfind: 1=very easy, 2=somewhat easy, 3=not easy at all)
    jf_code, _ = _rec(attrs, "jobfind")
    if jf_code in (1, 2):
        add_holds("job_mobility_easy", "jobfind")
    elif jf_code == 3:
        add_holds("job_mobility_hard", "jobfind")

    # Marital status (marital: 1=married, 2..5=unmarried)
    mar_code, _ = _rec(attrs, "marital")
    if mar_code == 1:
        add_holds("married", "marital")
    elif mar_code in (2, 3, 4, 5):
        add_holds("unmarried", "marital")

    # Children & babies
    ch_code, _ = _rec(attrs, "childs")
    if ch_code is not None:
        if ch_code == 0:
            add_holds("no_children", "childs")
        elif ch_code >= 1:
            add_holds("has_children", "childs")

    bab_code, _ = _rec(attrs, "babies")
    if bab_code is not None and bab_code >= 1:
        add_holds("infant_dependent", "babies")

    # Age band
    age_code, _ = _rec(attrs, "age")
    if age_code is not None:
        if age_code < 35:
            add_holds("young_adult", "age")
        elif age_code < 60:
            add_holds("midlife_adult", "age")
        else:
            add_holds("older_adult", "age")

    # Social contact (socfrend / socrel: 1=almost daily, 2=several/week, 3=several/month => frequent)
    sf_code, _ = _rec(attrs, "socfrend")
    if sf_code is not None and sf_code <= 3:
        add_holds("frequent_friend_contact", "socfrend")

    sr_code, _ = _rec(attrs, "socrel")
    if sr_code is not None and sr_code <= 3:
        add_holds("frequent_family_contact", "socrel")

    return nodes


def format_raw_background_table(bg_record: dict[str, Any]) -> str:
    lines = [f"Context: {bg_record.get('context', '')}"]
    for k, v in bg_record["attributes"].items():
        if v.get("status") == "recorded":
            lines.append(f"- {k}: {v['display_value']}")
        else:
            lines.append(f"- {k}: unknown ({v.get('missing_label') or 'missing'})")
    return "\n".join(lines)


def render_answer_blind_narrativegraph(
    bg_record: dict[str, Any],
    story_facts: list[dict[str, Any]],
    hypotheses: list[dict[str, Any]],
    world_kb: list[dict[str, Any]],
) -> str:
    """Render an answer-blind representation of the NarrativeGraph for multi-LLM replay.

    Strictly omits target answers, Likert option numbers/labels, and Lean's derived
    `domain_appraisal` conclusions. Exposes ONLY recorded background, accepted upstream
    latent life circumstances, and structural appraisal priorities/tradeoffs.
    """
    kb_reasons: dict[tuple[str, str], list[str]] = {}
    for entry in world_kb:
        atom = entry["atom"]
        pred, args = atom["pred"], atom["args"]
        if pred in ("supports_domain", "strains_domain", "severely_strains", "caps_domain"):
            kb_reasons.setdefault((args[0], pred), []).append(f"{args[1]} via {args[2]}")

    lines = [
        "### Recorded Survey Background (Hard Facts; Missing Fields Unknown)",
        format_raw_background_table(bg_record),
        "",
        "### Hypothesized Upstream Personal Circumstances (Ecological Context)",
    ]
    latent_holds = [h for h in hypotheses if h["atom"]["pred"] == "holds"]
    if not latent_holds:
        lines.append("- (none needed beyond recorded background)")
    else:
        for h in latent_holds:
            fact = h["atom"]["args"][1]
            desc = CONCEPT_GLOSSARY.get(fact, fact.replace("_", " "))
            lines.append(f"- `{fact}`: {desc}")

    lines.append("")
    lines.append("### Structural Appraisal Framing (How Competing Factors Weigh Together)")
    structural = [h for h in hypotheses if h["atom"]["pred"] != "holds"]
    if not structural:
        lines.append("- (no explicit tradeoff weights specified)")
    else:
        for h in structural:
            pred = h["atom"]["pred"]
            args = h["atom"]["args"]
            if pred == "balanced_tradeoff":
                _, dom, rp, rn = args
                lines.append(
                    f"- On `{dom}`: the positive factor (`{rp}`) and negative factor (`{rn}`) genuinely offset each other in balance, leaving the respondent in the middle rather than at either extreme."
                )
            elif pred == "outweighs":
                _, win, lose = args
                lines.append(
                    f"- Precedence: `{win}` carries more weight for this respondent than `{lose}`."
                )
            elif pred == "primary_driver":
                _, dom, r = args
                lines.append(
                    f"- On `{dom}`: `{r}` is the unopposed primary factor shaping their evaluation."
                )
            elif pred == "top_reachable":
                _, dom = args
                lines.append(
                    f"- On `{dom}`: no major unmentioned ceiling prevents them from viewing this domain in the highest tier."
                )

    return "\n".join(lines)


def render_lean_trace_for_audit(
    eval_result: dict[str, Any],
    story_facts: list[dict[str, Any]],
    hypotheses: list[dict[str, Any]],
) -> str:
    """Render Lean's structured derivation trace per item for reasoning-alignment audit."""
    lines = [
        f"Lean Core Rules: {eval_result['coreRuleCount']} | Verified Derived Rules: {eval_result['derivedRuleCount']}",
        f"Consistency OK: {eval_result['consistency']['ok']} | Core Steps: {eval_result['coreStepCount']} | Accelerated Steps: {eval_result['acceleratedStepCount']}",
        "",
        "Active Recorded Facts:",
        "  " + ", ".join(
            n["atom"]["args"][1] for n in story_facts if n["atom"]["pred"] == "holds"
        ),
        "Active Hypotheses:",
        "  " + ", ".join(
            f"{h['atom']['pred']}({', '.join(h['atom']['args'][1:])})" for h in hypotheses
        ),
        "",
    ]
    for it in eval_result["itemTraces"]:
        lines.append(f"Item `{it['item']}` -> derived {it['derivedOptions']}:")
        active = it.get("activeSignals") or []
        if active:
            sig_str = ", ".join(
                f"{a['pred']}({', '.join(a['args'][1:])})" for a in active
            )
            lines.append(f"  Active Lean signals/ceilings: {sig_str}")
        for st in it["stepsCore"]:
            prems = " ∧ ".join(
                f"{p['pred']}({', '.join(p['args'])})" for p in st["premises"]
            )
            c = st["conclusion"]
            conc = f"{c['pred']}({', '.join(c['args'])})"
            lines.append(f"  [{st['ruleId']}] {prems}  =>  {conc}")
    return "\n".join(lines)
