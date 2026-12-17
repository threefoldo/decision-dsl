"""Replay fixed inputs, then test explicit revisions separately. Never rewrite prior studies."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess

from assemble import SOURCE, read
from cases import (
    EXAMPLES,
    HERE,
    LIB,
    PROGRAMS,
    SOURCES,
    alternative,
    build,
    check,
    earlier,
    ev,
    example,
    execute,
    fit,
    frame,
    library,
    observation,
    omit,
    request,
    window,
)
from checks import checked, freeze_check, request as old_request, signature


def audit_policies(training, reports):
    probes = []
    expected = []
    for job, report in zip(training, reports, strict=True):
        for solution in report["solutions"]:
            for w, d in zip(job["windows"], solution["decisions"], strict=True):
                p = solution["policy"]
                lib = job["library"]
                if observation(w["story"]) is None:
                    continue
                probes += [
                    request(w, lib, p),
                    request(w, lib, p, "explain"),
                    request(alternative(w), lib, p, "assess"),
                ]
                expected.append(d)
    results = iter(execute(probes))
    actions, whole, shifted = set(), set(), set()
    for d in expected:
        initial, explanation, rival = next(results), next(results), next(results)
        actual = explanation["assessment"]
        key = initial["view"]["id"]
        if explanation["withPolicy"]["actionExplained"]:
            actions.add(key)
        if explanation["withPolicy"]["allEventsExplained"]:
            whole.add(key)
        if any(x["allEventsExplained"] for x in explanation["shifts"]):
            shifted.add(key)
        check(initial == actual["forecast"] == rival["forecast"], "Record changed the fitted execution")
        check(d == initial["decision"], "Public replay diverges from search")
        check(actual["grade"] == "matchRecord" and rival["grade"] == "contrary", "Rival grading")
    return dict(
        exactPolicyReplays=len(expected),
        distinctActionsWithEvidence=len(actions),
        distinctAllEvents=len(whole),
        additionalAllEventsWithShift=sorted(shifted - whole),
    )


def erasure(ws, lib):
    jobs = []
    for w in ws:
        if observation(w["story"]) is None:
            continue
        erased = frame(w)
        s = erased["story"]
        s["dots"].extend(n for n in w["story"]["dots"] if n["atom"]["pred"] == "actual_action")
        s["targets"] = ["actual_action"]
        jobs.extend(fit([x], lib) for x in (erased, alternative(erased)))
    erased = execute(jobs)
    for result in erased:
        (trial,) = result["trials"]
        check(
            trial["unranked"]["result"]["state"] == "noReason"
            and not trial["view"]["paths"]
            and not result["solutions"],
            "an action alone cannot explain itself",
        )
    return len(erased)


def baseline():
    lib = library()
    enriched = library(True)
    ws = [window(k, "episode", revised=False) for k in PROGRAMS]
    initial = checked([old_request(earlier(w)["story"], lib["worldKB"]) for w in ws])
    jobs = [fit([w], lib) for w in ws]
    # Freeze reports before joining the record. Assume offered and strict are separate runs.
    forecasts = execute(
        [
            req
            for w in ws
            for req in (request(w, lib), request(dict(w, access="requireKnown"), lib), request(w, enriched))
        ]
    )
    fits = execute(jobs)
    scores = execute(
        [
            req
            for w in ws
            for req in (
                request(w, lib, op="assess"),
                request(dict(w, access="requireKnown"), lib, op="assess"),
                request(alternative(w) if observation(w["story"]) is not None else w, lib, op="assess"),
            )
        ]
    )
    counts = defaultdict(Counter)
    diff = []
    originals_unchanged = 0
    for i, w in enumerate(ws):
        story = w["story"]
        key = story["id"]
        n = counts[story["batch"]]
        before, strict, with_default = forecasts[3 * i : 3 * i + 3]
        main, second, rival = scores[3 * i : 3 * i + 3]
        check(before == main["forecast"] == rival["forecast"], key + " record affected prior graph")
        check(strict == second["forecast"], key + " access replay")
        check(
            before["decision"] == with_default["decision"]
            and before["view"]["steps"] == with_default["view"]["steps"],
            key + " default interference",
        )
        originals_unchanged += 1
        (trial,) = fits[i]["trials"]
        check(
            trial["unranked"] == before["decision"] and trial["view"] == before["view"],
            key + " fit changed prior reasons",
        )
        old = sorted(initial[i]["coverage"]["unopposedOptions"])
        now = before["decision"]["result"]
        if (len(old) == 1 or now["state"] in ("single", "required")) and old != now["kept"]:
            diff.append(dict(id=key, oldUnopposed=old, new=now))
        n["all"] += 1
        n["unranked_" + main["grade"]] += 1
        n["strict_" + second["grade"]] += 1
        if observation(story) is not None:
            n["scored"] += 1
            n["rival_" + rival["grade"]] += 1
            n["state_" + now["state"]] += 1
        n["fitted"] += bool(fits[i]["solutions"])
        n["fitted_with_priority"] += any(x["policy"]["order"] for x in fits[i]["solutions"])
        n["fitted_orders"] += len(fits[i]["solutions"])
    return dict(
        groups=dict(counts),
        compared=len(ws),
        changesFromUnopposed=diff,
        unchangedWithDefault=originals_unchanged,
        erasures=erasure(ws, lib),
        fittedAudit=audit_policies(jobs, fits),
        inputs=signature(ws),
        forecasts=signature(forecasts),
        searches=signature(fits),
    )


def sensitivity():
    house = example("house")["windows"][0]
    load = example("theater")
    week, wed = load["windows"]
    local, pair = execute([fit([wed], load["library"]), load])
    (stable,) = pair["solutions"]
    p = stable["policy"]
    plain = library()
    try_ride = example("ride-try")["windows"][0]
    jobs = {
        "house": request(house, plain),
        "withoutRequirement": request(omit(house, "goal_requires"), plain),
        "unknownAlternative": request(omit(house, "leaves_unmet"), plain),
        "weekend": request(week, load["library"], p),
        "withoutFavor": request(omit(week, "has_goal"), load["library"], p),
        "wednesday": request(wed, load["library"], p),
        "withoutEarlyWork": request(
            omit(wed, "detail", "writer_and_mother", "early_work"), load["library"], p
        ),
        "withoutLateFinish": request(omit(wed, "has_property", "A", "late_finish"), load["library"], p),
        "withoutLongTravel": request(omit(wed, "has_property", "A", "long_travel"), load["library"], p),
        "withoutDefault": request(wed, plain, p),
        "tryForRide": request(try_ride, plain),
        "noChance": request(omit(try_ride, "may_establish"), plain),
        "noSetting": request(omit(try_ride, "pursue_chance"), plain),
        "unknownRival": request(omit(try_ride, "leaves_unmet"), plain),
    }
    results = execute(list(jobs.values()))
    probe = {k: r["decision"]["result"] for k, r in zip(jobs, results, strict=True)}
    check(
        [r["kept"] for r in probe.values()]
        == [
            ["A"],
            ["A", "B"],
            ["A", "B"],
            ["B"],
            ["A"],
            ["B"],
            ["A"],
            ["A"],
            ["A"],
            ["A"],
            ["B"],
            ["A", "B"],
            ["A", "B"],
            ["A", "B"],
        ],
        "Changed control",
    )
    old_sale = example("house", False)["windows"][0]
    old_wed = example("theater", False)["windows"][1]
    a, b, c, d = execute(
        [
            request(w, plain)
            for w in (
                old_sale,
                omit(old_sale, "detail"),
                old_wed,
                omit(old_wed, "detail", "writer_and_mother", "early_work"),
            )
        ]
    )
    check(
        a["view"]["steps"] == b["view"]["steps"] and c["view"]["steps"] == d["view"]["steps"],
        "Original labels no longer stand in for the dependency",
    )
    return dict(
        controls=probe,
        localWednesday=len(local["solutions"]),
        order=p,
        search=pair["search"],
        directLabelControlsUnchanged=2,
    )


def repeated_decisions():
    """Group only same-source, same-actor decisions. Never equate writers across stories."""
    lib = library()
    actors = defaultdict(list)
    for key, program in PROGRAMS.items():
        if program["batch"] in ("pilot", "stress") and observation(program) is not None:
            source = key.rsplit(".", 1)[0]
            actors[(source, SOURCES[key]["actor"])].append(window(key, source, False))
    groups = [
        sorted(ws, key=lambda w: int(w["story"]["id"].rsplit(".", 1)[1]))
        for ws in actors.values()
        if len(ws) > 1
    ]
    joint = execute([fit(ws, lib) for ws in groups])
    successful = [[t["view"]["id"] for t in r["trials"]] for r in joint if r["solutions"]]
    failed = Counter()
    for r in joint:
        if not r["solutions"]:
            missing = {
                t["unranked"]["result"]["state"] + "-" + t["unrankedGrade"]
                for t in r["trials"]
                if not t["localOrders"]
            }
            failed[",".join(sorted(missing)) or "noCommonOrder"] += 1
    # Fit the first record alone. Replay every such order on the next window
    # before asking Lean to compare the result with its own record.
    first = execute([fit(ws[:1], lib) for ws in groups])
    probes = [(ws[1], sol["policy"]) for ws, r in zip(groups, first, strict=True) for sol in r["solutions"]]
    blind = execute([request(w, lib, p) for w, p in probes])
    checks = execute([request(w, lib, p, "assess") for w, p in probes])
    transfer = []
    for (w, p), future, a in zip(probes, blind, checks, strict=True):
        check(future == a["forecast"], "next action affected the earlier run")
        transfer.append(
            dict(
                episode=w["story"]["id"],
                order=p["order"],
                result=future["decision"]["result"],
                grade=a["grade"],
            )
        )
    return dict(
        groups=len(groups),
        windows=sum(map(len, groups)),
        jointMatches=successful,
        failures=failed,
        firstUnfitted=sum(not r["solutions"] for r in first),
        firstToNext=transfer,
        inputHash=signature(groups),
        jointHash=signature(joint),
    )


def compare_bindings():
    """Isolate source revision, hypothetical premises and library changes."""
    keys = ("house", "ballot", "ride", "theater")
    original = [example(k, False) for k in keys]
    revised = [dict(example(k), library=library()) for k in keys]
    source_only = [example(k, source_only=True) for k in keys]
    for clean, scenario in zip(source_only, revised, strict=True):
        for a, b in zip(clean["windows"], scenario["windows"], strict=True):
            check(a["story"]["dots"] == b["story"]["dots"], "scenario edited source claims")
    enriched = [dict(job, library=library(True)) for job in revised]
    check([j["library"] for j in original] == [j["library"] for j in revised], "library drift")
    results = execute(original + source_only + revised + enriched)
    grouped = {}
    for i, name in enumerate(keys):
        changes = {}
        for stage, r in zip(
            ("oldCoding", "reviewedSource", "withScenario", "addScheduleDefault"),
            results[i :: len(keys)],
            strict=True,
        ):
            changes[stage] = dict(
                orders=len(r["solutions"]),
                grades=[t["unrankedGrade"] for t in r["trials"]],
                first=[t["unranked"]["result"]["first"] for t in r["trials"]],
            )
        grouped[name] = changes
    for name, counts in {
        "theater": [1, 0, 0, 1],
        "ride": [1, 0, 0, 0],
        "house": [1, 0, 1, 1],
        "ballot": [1, 0, 1, 1],
    }.items():
        check([x["orders"] for x in grouped[name].values()] == counts, f"changed dependency for {name}")
    return grouped


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--new-output", type=Path, help="write to an absent file instead of checking summary.json"
    )
    args = ap.parse_args()
    build()
    ev.ensure_built()
    freeze_check()
    proof = subprocess.run(
        [ev.find_lake(), "env", "lean", str(HERE / "Check.lean")],
        cwd=LIB,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    check("sorryAx" not in proof and "warning:" not in proof and "fit_replays" in proof, proof)
    for line in proof.splitlines():
        if "depends on axioms:" in line:
            check(
                set(line.split("[")[-1].rstrip("]").split(", "))
                <= {"propext", "Classical.choice", "Quot.sound"},
                "Unexpected proof dependency " + line,
            )
    base = baseline()
    jobs = [example(k) for k in EXAMPLES]
    reports = execute(jobs)
    cases = {
        k: dict(solutions=len(r["solutions"]), assessments=[x["unrankedGrade"] for x in r["trials"]])
        for k, r in zip(EXAMPLES, reports, strict=True)
    }
    summary = dict(
        fixed=base,
        examples=cases,
        exampleAudit=audit_policies(jobs, reports),
        pairedChanges=compare_bindings(),
        repeated=repeated_decisions(),
        sourceReview=signature(read(SOURCE / "review.json")),
        scenarios=signature(read(HERE / "scenarios.json")),
        exampleInputs=signature(jobs),
        exampleReports=signature(reports),
        probes=sensitivity(),
    )
    content = json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if args.new_output:
        with args.new_output.open("x") as output:
            output.write(content)
    else:
        check((HERE / "summary.json").read_text() == content, "Study output drift")
    print("Fixed episodes", base["compared"], "same with inactive default", base["unchangedWithDefault"])
    print("Exact fitted replays with rival controls", base["fittedAudit"], "+", summary["exampleAudit"])
    for k, stats in base["groups"].items():
        print(k, dict(stats))
    repeated = summary["repeated"]
    print(
        "Repeated actors in one account",
        repeated["groups"],
        "joint fits",
        len(repeated["jointMatches"]),
        "first to next",
        dict(Counter(x["grade"] for x in repeated["firstToNext"])),
    )
    print("Named examples and dependency controls verified.")


if __name__ == "__main__":
    main()
