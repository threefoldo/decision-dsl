"""Unscored interventions. All changes are to evidence, roles, or one task setting at a time."""
from copy import deepcopy
import json

from runner import HERE, check, forward, outputs, profile

CONTROLS = ("anonymous", "reverse", "rename", "noEvidence", "equal", "hideFirst", "hideSecond")
VARIATIONS = json.loads((HERE / "variations.json").read_text())
PRIMARY = "bounded"


def control(program, op):
    check(op in CONTROLS, "unrecognized control")
    p = deepcopy(program)
    s, lib = p["situation"], p["library"]
    views = lib["views"]
    story = lib["situation"]
    if op == "anonymous":
        for view in views.values():
            view["source"] = "case"
            for field in ("evidenceRef", "signalRef", "pressureRef"):
                view[field] = "ref" if view[field] else ""
    elif op == "noEvidence":
        p["claims"] = []
        s["evidence"] = []
        for view in views.values():
            view.update(cues=[], stated=[], signal=None, signalRef="", basis="assumed", evidenceRef="")
        lib["evidence"] = dict(signals=[], preferredShare=None, reportedShare=None)
        if story:
            story["facts"] = []
    elif op == "equal":
        s["options"][1]["properties"] = s["options"][0]["properties"]
        for view in views.values():
            view["options"][1]["routes"] = view["options"][0]["routes"]
        if story:
            story["menu"][1]["routes"] = story["menu"][0]["routes"]
    elif op in ("hideFirst", "hideSecond"):
        index = int(op == "hideSecond")
        s["options"][index]["properties"] = {}
        for view in views.values():
            view["options"][index]["routes"] = None
        if story:
            # This older module accepts only complete route sets. Withhold the contrast on both sides.
            for row in story["menu"]:
                row["routes"] = []
    else:
        menus = [s["options"]] + [v["options"] for v in views.values()]
        if story:
            menus.append(story["menu"])
        for menu in menus:
            if op == "reverse":
                menu.reverse()
            else:
                a, b = menu
                a["key"], b["key"] = b["key"], a["key"]
    return p


def verify_control(programs, reference, op):
    timed = forward([control(p, op) for p in programs.values()], short=True)
    for (k, base), changed in zip(reference.items(), timed, strict=True):
        check(changed.keys() == base.keys(), "missing control")
        for name, orig in base.items():
            result = changed[name]
            keys = [o["key"] for o in programs[k]["situation"]["options"]]
            keep = orig["kept"]
            if op == "anonymous":
                expected = orig
            elif op == "reverse":
                expected = dict(orig, kept=keep[::-1])
            elif op == "rename":
                expected = dict(orig, kept=[keys[1 - keys.index(v)] for v in keep])
            else:
                expected = dict(state="noReason", first=[], kept=keys)
            check(expected == result, f"control {op} changed {k} {name} to {result}")
    return sum(len(row) for row in timed)


def evaluate(programs, forecasts):
    check(list(programs) == list(forecasts), "missing forecast")
    ref = {k: {n: t["result"] for n, t in outputs(f).items()} for k, f in forecasts.items()}
    totals = {op: verify_control(programs, ref, op) for op in CONTROLS}
    defaults = profile("comparison")["parameters"]
    changes = {k: {} for k in programs}
    tests = {}
    for setting in VARIATIONS:
        switch = {setting: not defaults[setting]}
        variants = [dict(p, parameters=p["parameters"] | switch) for p in programs.values()]
        results = forward(variants, short=True)
        counts = dict(value=switch[setting], reasoning=0, choices=0, primaryReasons=0, primaryChoices=0)
        for (k, base), row in zip(ref.items(), results, strict=True):
            check(row.keys() == base.keys(), "missing output")
            reasons = [n for n in row if base[n] != row[n]]
            moved = [n for n in reasons if row[n]["kept"] != base[n]["kept"]]
            counts["reasoning"] += len(reasons)
            counts["choices"] += len(moved)
            counts["primaryReasons"] += int(PRIMARY in reasons)
            counts["primaryChoices"] += int(PRIMARY in moved)
            if reasons:
                changes[k][setting] = dict(reasons=reasons, choices=moved, result=row[PRIMARY])
        tests[setting] = counts
    return changes, dict(controls=totals, variations=tests)


def contrasts(programs, forecasts, changes):
    """Save full Lean traces where a switch changed the main leaders or survivors."""
    defaults = profile("comparison")["parameters"]
    variants = {
        (k, name): dict(p, parameters=p["parameters"] | {name: not defaults[name]})
        for k, p in programs.items()
        for name in VARIATIONS
        if name in changes[k] and PRIMARY in changes[k][name]["reasons"]
    }
    grouped = {k: {} for k in programs}
    if not variants:
        return grouped
    for (key, name), f in zip(variants, forward(variants.values()), strict=True):
        base = forecasts[key]
        check(
            f["views"] == base["views"]
            and f["modelHash"] == base["modelHash"]
            and f["keys"] == base["keys"]
            and f["trace"]["library"] == base["trace"]["library"],
            "a task change affected earlier library projections",
        )
        check(outputs(f)[PRIMARY]["result"] == changes[key][name]["result"], "inconsistent full trace")
        grouped[key][name] = f
    return grouped
