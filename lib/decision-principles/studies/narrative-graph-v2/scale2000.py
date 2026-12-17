#!/usr/bin/env python3
"""Read-only replay of the original roster with versioned, provenance-aware inputs.

The frozen projection and report are never replaced. For the original inputs
and source comparisons run ../narrative-graph-v2-1/replay.py.
"""
from fractions import Fraction
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parent
REVISION = STUDIES / "narrative-graph-v2-1"
sys.path.insert(0, str(REVISION))
from coding import check, index, node, observation, options, program, reviewed
from select_pilot import ROOT, rows

FROZEN = HERE / "cases_2000.jsonl.gz"
# Only direct mappings from stated ends. A cue or statistical association
# supplies no personal goal. A route is a proposed means in the coded program.
STATED = {
    "care": "help_others",
    "connection": "social_connection",
    "health": "health_wellbeing",
    "progress": "task_completion",
}
ROUTE = {
    "assistance": "altruistic_support",
    "contact": "direct_contact_channel",
    "finish": "task_execution",
    "organize": "task_execution",
    "create": "task_execution",
    "restore": "task_execution",
    "train": "task_execution",
}


def archive():
    with gzip.open(FROZEN, "rt") as f:
        return list(map(json.loads, f))


def coded(text):
    return [x.strip() for x in text.split(",") if x.strip() not in ("", "-", "?")]


def coded_case(
    key,
    dataset,
    batch,
    actor,
    menu,
    proposed,
    stated,
    cues,
    routes,
    reference,
    answer,
    after=False,
    audit=None,
    evidence=(),
):
    """Do not promote guessed motives, route utilities or pressure flags to evidence."""
    facts = ["g:" + STATED[s] if s in STATED else "s:stated_" + s for s in sorted(set(stated))]
    facts.extend("s:cue_" + cue for cue in sorted(set(cues)))
    # Earlier Properties observations are retained even when no v2 rule reads
    # their vocabulary. The raw codes remain inspectable as unused details.
    facts.extend("s:prior_" + e for e in sorted(set(evidence)))
    categories = sorted(
        {opt + ":" + ROUTE[route] for opt in menu for route in (routes.get(opt) or []) if route in ROUTE}
    )
    record = ["D:" + answer] if answer in menu else []
    if after:
        record.append("O:source_followup")
    story = program(key, dataset, batch, actor, menu, proposed, facts, categories, record, reference)
    return dict(
        story,
        options=menu,
        observed=observation(story),
        audit=dict(audit or {}, source=reference, proposed=proposed),
    )


def project_properties_v1():
    meta = index(rows(STUDIES / "properties-v1/cases.psv"), "case")
    menus = {}
    for name in ["standards-transfer", "priority-transfer", "narrative-pilot", "narrative-review"]:
        for row in rows(STUDIES / name / "cases.psv"):
            # Access and completeness are distinct. Keep uncertain pairs conditional.
            declared = row.get("menu") == "explicit" or row.get("access") == "confirmed"
            menus[row["key"]] = ("-" if declared else "pair", row["after"] not in ("", "-"), name)
    cases = []
    with gzip.open(STUDIES / "properties-v1/programs.jsonl.gz", "rt") as f:
        for entry in map(json.loads, f):
            key = entry["case"]
            row = meta[key]
            prog = entry["program"]
            view = prog["library"]["views"]["evidence"]
            keys = [o["key"] for o in prog["situation"]["options"]]
            routes = {o["key"]: o.get("routes") for o in view["options"]}
            check(set(keys) == set(routes), key + " inconsistent menu")
            if row["dataset"] == "PersuasionForGood":
                proposed, after, source = "pair", False, "donation field"
            else:
                proposed, after, source = menus[key]
            ref = "properties-v1/programs.jsonl.gz#" + key
            earlier = []
            for item in prog["situation"]["evidence"]:
                if isinstance(item, str):
                    earlier.append(item)
                elif item.get("phase", "earlier") == "earlier":
                    earlier.append(item["fact"])
            cases.append(
                coded_case(
                    key,
                    row["dataset"],
                    "properties-v1",
                    "actor",
                    keys,
                    proposed,
                    view["stated"],
                    view["cues"],
                    routes,
                    ref,
                    row["observed"],
                    after,
                    {"menuSource": source, "evidenceRef": view["evidenceRef"], "sourceId": view["source"]},
                    earlier,
                )
            )
    return cases


def pressure_audit(row):
    # A fit flag is metadata about a test, never a physical property of an option.
    return {"pressureOrigin": row["origin"], "fits": row["fits"]}


def project_reconstruction_100():
    motives = index(rows(STUDIES / "motives-100/context.psv"), "id")
    source = index(rows(ROOT / "pages/problems.psv"), "id")
    cases = []
    for row in rows(STUDIES / "reconstruction-100/cases.psv"):
        k = row["id"]
        problem = source[k]
        dataset = "Wikipedia AfD" if problem["discussion"] else "HappyDB"
        cases.append(
            coded_case(
                "R100-" + k,
                dataset,
                "reconstruction-100",
                "writer",
                ["A", "B"],
                "B" if row["contrast"].startswith("?") else "-",
                coded(row["stated"]),
                coded(row["cues"]),
                {"A": coded(row["routes"]), "B": coded(row["contrast routes"])},
                "reconstruction-100/cases.psv#" + k,
                "A",
                bool(problem["after"]),
                pressure_audit(motives[k]),
            )
        )
    return cases


def project_interaction_new():
    return [
        coded_case(
            "INT-" + r["id"],
            "HappyDB",
            "interaction-new",
            "writer",
            ["A", "B"],
            "-" if r["named"] == "yes" else "B",
            coded(r["stated"]),
            coded(r["cues"]),
            {"A": coded(r["routesA"]), "B": coded(r["routesB"])},
            "interaction/new.psv#" + r["id"],
            "A",
            bool(r["after"]),
            pressure_audit(r),
        )
        for r in rows(STUDIES / "interaction/new.psv")
        if r["group"] != "control"
    ]


def trial_id(t, split):
    return f"FND-{split[:3]}-{t['family']}-{t['person']}-{t['trial']}"


def distribution_status(inputs):
    for side in ("left", "right"):
        if any(p is None for _, p in inputs[side]):
            return "incomplete"
    for side in ("left", "right"):
        ps = [Fraction(p) for _, p in inputs[side]]
        if any(p < 0 for p in ps) or sum(ps) != 1:
            return "inconsistent"
    return "valid"


def project_foundations_trial(trial, split):
    family = trial["family"]
    key = trial_id(trial, split)
    ref = f"foundations/{split}/trials.jsonl.gz#{key}"
    data, rules = trial["inputs"], trial["rules"]
    check(family == data["family"], key + " trial family")
    names = {"time": "Time Discounting", "risk": "Risk Lotteries", "explore": "Exploration / Bandits"}
    domain = names[family]
    s = program(
        key, "Foundations-" + family, "foundations-" + split, "person", ["L", "R"], "-", [], [], [], ref
    )
    s.update(
        domain=domain,
        options=["L", "R"],
        audit={"source": ref, "inputs": data, "keys": trial["keys"], "line": trial["line"]},
    )

    def setting(pred, first, second, basis):
        s["context"].append(node(pred, [first, second], ref + "/" + basis, "setting"))

    def feature(option, category, basis):
        if option in ("L", "R"):
            s["dots"].append(node("instance_of", [option, category], ref + "/" + basis))

    setting("has_goal", "person", "maximize_reward", "reward_policy")
    # Reuse the frozen Lean comparisons, including ties and unavailable scores.
    if family == "time":
        feature(rules["undiscounted"][2], "higher_reward", "rules/undiscounted")
        for side, other, opt in [("left", "right", "L"), ("right", "left", "R")]:
            amount, delay = map(Fraction, data[side])
            other_delay = Fraction(data[other][1])
            if (delay > other_delay and amount > 0) or (delay < other_delay and amount < 0):
                setting("has_property", opt, "time_opportunity_cost", "timing_policy")
    elif family == "risk":
        status = distribution_status(data)
        s["audit"]["distribution"] = status
        if status == "valid":
            feature(rules["expected"][2], "higher_reward", "rules/expected")
        if status != "inconsistent":
            upside = rules["maximax"][2]
            if upside in ("L", "R"):
                feature(upside, "higher_upside", "rules/maximax")
                setting("has_goal", "person", "seek_upside", "upside_policy")
            safer = rules["maximin"][2]
            if safer in ("L", "R"):
                setting(
                    "has_property", "R" if safer == "L" else "L", "collateral_harm_risk", "downside_policy"
                )
    else:
        feature(rules["sampleMean"][2], "higher_reward", "rules/sampleMean")
        sizes = [len(data[side]) for side in ("left", "right")]
        if sizes[0] != sizes[1]:
            less = "L" if sizes[0] < sizes[1] else "R"
            if data["long"]:
                setting("has_goal", "person", "information_gain", "exploration_policy")
                setting("instance_of", less, "novel_option", "novelty_proxy")
            else:
                setting("has_property", less, "collateral_harm_risk", "uncertainty_policy")
    check(trial["actual"] in s["options"], key + " invalid record")
    s["observed"] = trial["actual"]
    s["dots"].append(node("actual_action", ["person", trial["actual"]], ref + "/actual", phase="decision"))
    s["targets"] = ["actual_action"]
    return s


def project_foundations(need):
    """Never draw extra check subjects. Fail on a shortfall, even for an empty inventory."""
    if need < 0:
        raise ValueError("Trial count must be nonnegative")
    if not need:
        return []
    with gzip.open(STUDIES / "foundations/development/trials.jsonl.gz", "rt") as f:
        selected = [(r, "development") for r in map(json.loads, f)]
    if need > len(selected):
        allowed = [r["id"] for r in archive() if r["batch"] == "foundations-check"]
        if need > len(selected) + len(allowed):
            raise ValueError(
                f"Requested {need} trials, eligible {len(selected) + len(allowed)}, "
                f"short {need - len(selected) - len(allowed)}"
            )
        wanted = allowed[: need - len(selected)]
        found = {}
        with gzip.open(STUDIES / "foundations/check/trials.jsonl.gz", "rt") as f:
            for t in map(json.loads, f):
                key = trial_id(t, "check")
                if key in wanted:
                    found[key] = t
                    if len(found) == len(wanted):
                        break
        if len(found) != len(wanted):
            raise ValueError(f"Missing previously exposed trials, short {len(wanted) - len(found)}")
        selected.extend((found[k], "check") for k in wanted)
    return [project_foundations_trial(*args) for args in selected[:need]]


def build_2000_cases():
    narratives = project_properties_v1() + project_reconstruction_100() + project_interaction_new()
    old = archive()
    reviewed_data = reviewed()
    overlap = {r["scale"]: r["episode"] for r in rows(REVISION / "reviewed.psv") if r["scale"] != "-"}
    result = []
    for c in narratives:
        if c["id"] in overlap:
            episode = overlap[c["id"]]
            shared = reviewed_data[episode]
            check(
                (c["options"], c["observed"], c["dataset"])
                == (options(shared), observation(shared), shared["dataset"]),
                "Mismatched " + episode,
            )
            c = dict(
                c,
                **{k: shared[k] for k in ("dots", "context", "targets", "bridges", "inventory")},
                reviewedEpisode=episode,
            )
        result.append(c)
    result.extend(project_foundations(len(old) - len(result)))
    check(len(old) == len(index(result, "id")) == 2000, "Scale roster size")
    for a, b in zip(old, result, strict=True):
        check(all(a[k] == b[k] for k in ("id", "observed", "options")), a["id"] + " changed record")
    check(sum("reviewedEpisode" in c for c in result) == len(overlap) == 17, "Matched roster")
    return result


def run_scale_experiment():
    from replay import measure

    return measure(build_2000_cases(), by_source=True)


if __name__ == "__main__":
    print(json.dumps(run_scale_experiment(), indent=2, sort_keys=True))
