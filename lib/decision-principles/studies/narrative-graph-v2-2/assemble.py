"""Convert a reviewed record to a NarrativeGraph input. No raw reader, model or guessing."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from data_processing.narrative_extraction.record import (
    EVENTS,
    fields,
    read,
    require,
    require_reviewed,
    symbol,
)

SOURCE = ROOT / "data_processing/narrative_extraction/v1"
PREDICATE = {
    "circumstance": "detail",
    "occasion": "occasion",
    "occasion_category": "instance_of",
    "meets_expectation": "fulfills",
    "goal": "has_goal",
    "goal_condition": "goal_requires",
    "requirement": "requires_before",
    "missing": "unmet",
    "satisfied": "met",
    "option_feature": "has_property",
    "option_category": "instance_of",
    "available": "feasible",
    "unavailable": "blocked",
    "effect": "establishes",
    "possible_effect": "may_establish",
    "negative_effect": "leaves_unmet",
    "plan": "initial_plan",
    "revision": "changed_mind",
    "choice": "actual_action",
    "disclosure": "at_decision",
    "feeling": "later_feeling",
    "outcome": "later_outcome",
}
# Scenarios are a separate experiment. No patch operation or source-node constructor is accepted.
SCENARIO = {
    "assumption": {
        "goal_requires",
        "unmet",
        "met",
        "establishes",
        "may_establish",
        "leaves_unmet",
        "has_property",
        "fulfills",
    },
    "setting": {"pursue_chance"},
}


def node(pred, args, ref, kind="storyFact", phase="before"):
    return dict(atom=dict(pred=pred, args=args), source=ref, kind=kind, phase=phase, depth=0)


def project(row, review):
    """One source claim gives one observation. Never rebuild a missing event from the inventory."""
    receipt = require_reviewed(row, review)
    actor = row["actor"]
    ref = row["source"]
    keys = [m["key"] for m in row["menu"]]
    require(len(keys) == 2, "program requires a binary menu")
    proposed = any(m["origin"] == "proposed" for m in row["menu"])
    dots = [node("actor", [actor], ref + "/actor")]
    context = []
    for key in keys:
        if proposed:
            context.append(node("option", [key], ref + "/comparison", "assumption"))
        else:
            dots.append(node("option", [key], ref + "/menu"))
    for x, y in (keys, keys[::-1]):
        context.append(
            node("avoids", [x, y], "comparison/exclusive-actions", "assumption" if proposed else "setting")
        )
    targets = []
    for item in row["claims"]:
        tag = item["field"]
        args = [item["subject"], *item["values"]]
        if tag in ("occasion", "occasion_category"):
            # The actor is the enclosing window's actor. Occasion predicates
            # themselves take the occasion and, if supplied, its category.
            args = item["values"].copy()
        elif tag == "requirement":
            args.insert(0, actor)
        a, b = item["span"]
        dots.append(
            node(
                PREDICATE[tag], args, f"{ref}/chars/{a}-{b}/reporter/{row['reporter']}", phase=item["time"]
            )
        )
        if tag in EVENTS:
            targets.append(PREDICATE[tag])
    inventory = [dict(pred=PREDICATE[tag], args=values[:-2]) for tag, *values in receipt["events"]]
    return dict(
        id=row["episode"],
        dataset="narrative-source",
        domain="",
        batch=review["version"],
        title="",
        dots=dots,
        targets=targets,
        inventory=inventory,
        context=context,
        bridges=[],
    )


def assemble(row, review, scope, access="requireKnown", scenario=None, variant=None):
    story = project(row, review)
    require(symbol(scope) and access in ("requireKnown", "assumeOffered"), "invalid execution setting")
    if scenario is not None:
        fields(scenario, "recordSha256 premises variants")
        require(
            scenario["recordSha256"] == review["records"][row["episode"]]["recordSha256"],
            "assumptions belong to a different revision",
        )
        require(
            isinstance(scenario["variants"], dict) and isinstance(scenario["premises"], list),
            "invalid scenario format",
        )
        extra = [] if variant is None else scenario["variants"][variant]
        require(isinstance(extra, list), "invalid variant")
        for spec in scenario["premises"] + extra:
            require(isinstance(spec, list) and len(spec) >= 4, "invalid scenario premise")
            kind, source, pred, *args = spec
            require(
                kind in SCENARIO
                and pred in SCENARIO[kind]
                and isinstance(source, str)
                and source.strip()
                and all(symbol(v) for v in args),
                "invalid scenario premise",
            )
            story["context"].append(node(pred, args, source, kind))
    else:
        require(variant is None, "no variant without a scenario")
    return dict(story=story, scope=scope, access=access)


def reviewed_window(episode, scope, access, variant=None, *, source_only=False):
    """The examples require their declared record. Missing data is a hard error."""
    row = read(SOURCE / "records" / (episode + ".json"))
    require(row["episode"] == episode, "source identifier changed")
    scenarios = {} if source_only else read(HERE / "scenarios.json")
    return assemble(row, read(SOURCE / "review.json"), scope, access, scenarios.get(episode), variant)


def earlier(w):
    s = w["story"]
    return dict(
        w,
        story=dict(
            s, dots=[n for n in s["dots"] if n["phase"] == "before"], targets=[], bridges=[], inventory=None
        ),
    )


def policy(w, order=()):
    (actor,) = [n["atom"]["args"][0] for n in w["story"]["dots"] if n["atom"]["pred"] == "actor"]
    return dict(actor=actor, scope=w["scope"], order=list(order))


def fit(ws, lib):
    return dict(op="fit", windows=ws, library=lib)


def request(w, lib, p=None, op="forward"):
    if op == "validate":
        return dict(op=op, library=lib, window=w)
    return dict(
        op=op,
        library=lib,
        window=earlier(w) if op == "forward" else w,
        policy=policy(w) if p is None else p,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("record", nargs="+", type=Path, help="one record, or an ordered group for fit")
    p.add_argument("--review", type=Path, default=SOURCE / "review.json")
    p.add_argument(
        "--scenarios", type=Path, help="explicit assumptions and settings bound to the reviewed version"
    )
    p.add_argument("--scope", required=True)
    p.add_argument("--assume-offered", action="store_true")
    p.add_argument("--op", choices=["validate", "fit", "forward", "assess", "explain"], default="validate")
    p.add_argument("--policy", type=Path, help="saved actor, scope and priorities for execution")
    p.add_argument("--defaults", type=Path, help="optional background defaults")
    args = p.parse_args()
    try:
        require(args.op == "fit" or len(args.record) == 1, "only fit accepts several records")
        require(not args.policy or args.op in ("forward", "assess", "explain"), "unexpected policy")
        review = read(args.review)
        scenarios = read(args.scenarios) if args.scenarios else None
        access = "assumeOffered" if args.assume_offered else "requireKnown"
        ws = []
        for path in args.record:
            row = read(path)
            scenario = None if scenarios is None else scenarios[row["episode"]]
            ws.append(assemble(row, review, args.scope, access, scenario))
        lib = dict(
            worldKB=read(HERE.parent / "narrative-graph-v2/world_kb.json"),
            defaults=read(args.defaults) if args.defaults else [],
        )
        if args.op == "fit":
            job = fit(ws, lib)
        else:
            saved = read(args.policy) if args.policy else None
            require(not args.policy or isinstance(saved, dict), "expected a saved policy object")
            job = request(ws[0], lib, saved, args.op)
        print(json.dumps(job, ensure_ascii=False, separators=(",", ":")))
    except (OSError, ValueError, KeyError, TypeError) as error:
        p.error(str(error))


if __name__ == "__main__":
    main()
