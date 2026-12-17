"""Read a story, inspect its executable comparisons, or export a request to Run.lean."""
import argparse
import json
from pathlib import Path

from cases import EXAMPLES, LIB, SOURCES, alternative, build, check, example, execute, request
from checks import signature
from show import fmt, join, show_step
from sources import table


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def source(w):
    s = w["story"]
    key = s["id"]
    r = SOURCES[key]
    (actor,) = [n["atom"]["args"][0] for n in s["dots"] if n["atom"]["pred"] == "actor"]
    if "episode" in r:
        menu = {k: r[k] for k in ("A", "B")}
        link = "../narrative-graph-v2-1/" + r["link"]
        question = "What could account for this decision?"
        decision = r["decision"]
    else:
        menu = r["menu"]
        link = r["source"]
        question = r["question"]
        if link.startswith("pages/"):
            decision = table(LIB.parents[1] / "pages/problems.psv", "id")[link.split("#")[1]]["decision"]
        else:
            decision = "Recorded action — " + menu[r["record"]] + "."
    print("\n##", key, "·", actor, "·", r.get("window", s.get("dataset", "")))
    print("Source", link)
    print(question)
    print("Problem statement")
    print(r["situation"], decision)
    for k, label in menu.items():
        origin = "proposed" if r["proposed"] in ("pair", k) else "source"
        print(" ", k, "—", label, "(" + origin + ")")
    print("Later", r["after"] if r["after"] != "-" else "No later event in this window.")
    if s["dataset"] == "narrative-source":
        print("Reviewed observations · release", s["batch"])
        for n in s["dots"]:
            if n["atom"]["pred"] not in ("actor", "option"):
                print(" ", n["phase"], fmt(n["atom"]), n["source"])
    return menu


def order(edges):
    return join(a + " > " + b for a, b in edges)


def decision(d, menu):
    r = d["result"]
    print(" ", r["state"], "· surviving options", join(k + " — " + menu[k] for k in r["kept"]))
    print("  Leading reasons", join(r["first"]), "· assumed access", join(d["assumedAccess"]))
    if d["leadingEvidence"]:
        print("  Reason evidence", join(k + " (" + status + ")" for k, status in d["leadingEvidence"]))


def show_forecast(req, forecast, menu, trace):
    print("Earlier program", req["window"]["access"], "· scope", req["window"]["scope"])
    # The library is identical across windows. --emit forward includes it inline.
    if trace:
        print(compact(req))
    else:
        print("  Library SHA-256", signature(req["library"]))
        s = req["window"]["story"]
        for n in s["dots"]:
            print(" ", n["kind"], fmt(n["atom"]), n["source"])
        if s["context"]:
            print("  Comparison assumptions and settings")
            for n in s["context"]:
                print(" ", n["kind"], fmt(n["atom"]), n["source"])
        for spec in req["library"]["defaults"]:
            print("  Default", compact(spec))
    v = forecast["view"]
    print("Lean comparisons before fitting")
    for step in v["steps"]:
        print(" ", show_step(step))
    for t in v["effects"]:
        print("  Effect test", compact(t))
    for t in v["properties"]:
        print(
            "  Property test",
            t["key"],
            t["rule"],
            "· missing",
            join(map(fmt, t["missing"])),
            "· exceptions",
            join(map(fmt, t["defeatedBy"])),
            "· supplied directly",
            t["supplied"],
        )
    print("  Comparison", compact(v["comparison"]))
    print("  Outside the reason paths", join(fmt(n["atom"]) for n in v["unused"]))
    decision(forecast["decision"], menu)


def show_events(a, trace):
    r = a["withPolicy"]
    print(
        "  Events",
        join(fmt(e["event"]["atom"]) + " (" + e["status"] + ")" for e in r["coverage"]["events"]),
    )
    print(
        "  Action selected with evidence",
        r["actionExplained"],
        "· all events explained",
        r["allEventsExplained"],
    )
    if trace:
        for st in r["eventSteps"]:
            print(" ", show_step(st))
        for e in r["coverage"]["events"]:
            print(" ", fmt(e["event"]["atom"]), "· unanswered", join(e["unanswered"]))
            for n in e["premises"]:
                print("    ", n["kind"], fmt(n["atom"]), n["source"])
    for extra in a["shifts"]:
        print(
            "  Separate hypothesis",
            join(fmt(n["atom"]) for n in extra["hypotheses"] if n["atom"]["pred"] == "salience_shift"),
            "· links",
            join(extra["coverage"]["connected"]),
            "· all explained",
            extra["allEventsExplained"],
        )
        if trace:
            for st in extra["eventSteps"]:
                if st not in r["eventSteps"]:
                    print(" ", show_step(st))
    for out in a["outcomes"]:
        print("  Outcome comparison", fmt(out["event"]["atom"]), out["status"])


def display(job, trace):
    ws, lib = job["windows"], job["library"]
    menus = [source(w) for w in ws]
    priors = [request(w, lib) for w in ws]
    forecasts = execute(priors)
    for i, (p, f, menu) in enumerate(zip(priors, forecasts, menus, strict=True), 1):
        print("\n## Window", i, "·", f["view"]["id"])
        show_forecast(p, f, menu, trace)
    (report,) = execute([job])
    policies = [None] + [sol["policy"] for sol in report["solutions"]]
    checks = iter(
        execute(
            [
                req
                for p in policies
                for w in ws
                for req in (request(w, lib, p, "explain"), request(alternative(w), lib, p, "assess"))
            ]
        )
    )
    print("\n## Compare with the record")
    for t, f, menu in zip(report["trials"], forecasts, menus, strict=True):
        a, rival = next(checks), next(checks)
        check(f == rival["forecast"] == a["assessment"]["forecast"], "record changed execution")
        check(f["view"] == t["view"] and t["unranked"] == f["decision"], "fit changed evaluation")
        k = t["recorded"]
        print(
            t["view"]["id"],
            "· recorded",
            k,
            "—",
            menu[k],
            "·",
            t["unrankedGrade"],
            "· rival record",
            rival["grade"],
        )
        print("  Local sufficient orders", join("[" + order(edges) + "]" for edges in t["localOrders"]))
        show_events(a, trace)
    r = report["search"]
    print("\n## Joint search")
    print(
        "Combinations examined",
        r["tried"],
        "· cyclic",
        r["cyclic"],
        "· replay failures",
        report["replayRejected"],
    )
    if r["exampleCycle"]:
        print("Rejected order", order(r["exampleCycle"]))
    if len(policies) == 1:
        print("No stable priority order selects every recorded action.")
    for i, p in enumerate(policies[1:], 1):
        print("Solution", i, "· fitted assumptions", order(p["order"]))
        for w, menu, d in zip(ws, menus, report["solutions"][i - 1]["decisions"], strict=True):
            a, rival = next(checks), next(checks)
            x = a["assessment"]
            check(x["forecast"] == rival["forecast"] and d == x["forecast"]["decision"], "frozen replay")
            print(w["story"]["id"], "·", x["grade"], "· rival record", rival["grade"])
            decision(d, menu)
            if p["order"]:
                show_events(a, trace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=[*EXAMPLES, "visit"])
    coding = parser.add_mutually_exclusive_group()
    coding.add_argument(
        "--source-only", action="store_true", help="reviewed observations without scenario or defaults"
    )
    coding.add_argument(
        "--old-coding", action="store_true", help="use the original v2.1 inputs and knowledge"
    )
    parser.add_argument("--no-default", action="store_true", help="omit the schedule default only")
    parser.add_argument("--strict", action="store_true", help="require explicit access for both options")
    parser.add_argument("--trace", action="store_true", help="print exact requests and event premises")
    parser.add_argument("--emit", choices=["fit", "validate", "forward", "assess", "explain", "policy"])
    parser.add_argument(
        "--episode", type=int, help="select one window to export after fitting the whole group"
    )
    pick = parser.add_mutually_exclusive_group()
    pick.add_argument("--solution", type=int, help="use a fitted policy for export, numbered from 1")
    pick.add_argument("--policy", type=Path, help="read a saved policy without fitting")
    args = parser.parse_args()
    try:
        job = example(args.case, revised=not args.old_coding, source_only=args.source_only)
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
    if args.strict:
        for w in job["windows"]:
            w["access"] = "requireKnown"
    if args.no_default:
        job["library"]["defaults"] = []
    if args.episode is not None and args.emit in (None, "fit", "policy"):
        parser.error("--episode requires a single-window export")
    if args.emit == "policy" and args.solution is None:
        parser.error("--emit policy requires --solution")
    if (args.solution is not None or args.policy is not None) and args.emit not in (
        "forward",
        "assess",
        "explain",
        "policy",
    ):
        parser.error("use a policy with a single run or export it with --emit policy")
    if args.trace and args.emit:
        parser.error("choose --trace or --emit")
    if args.emit is None:
        build()
        display(job, args.trace)
        return
    if args.emit == "fit":
        print(compact(job))
        return
    i = args.episode if args.episode is not None else 1
    if not 1 <= i <= len(job["windows"]):
        parser.error("no such episode")
    w = job["windows"][i - 1]
    p = None
    if args.policy is not None:
        from assemble import read

        try:
            p = read(args.policy)
            check(isinstance(p, dict), "expected a saved policy object")
        except (ValueError, OSError) as e:
            parser.error(str(e))
    if args.solution is not None:
        build()
        (report,) = execute([job])
        if not 1 <= args.solution <= len(report["solutions"]):
            parser.error("no such fitted solution")
        p = report["solutions"][args.solution - 1]["policy"]
    if args.emit == "policy":
        print(compact(p))
        return
    req = request(w, job["library"], p, args.emit)
    print(compact(req))


if __name__ == "__main__":
    main()
