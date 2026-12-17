"""Propose and test one knowledge change on fixed, earlier-only inputs."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from cases import PROGRAMS, build, check, earlier, example, execute, library, node, omit, request, window
from assemble import read
from checks import signature

FRAME = {"actor", "option", "avoids"}


def knowledge_job():
    """Only the observed circumstances and option properties are needed to test a schedule default."""
    w = earlier(example("theater")["windows"][1])
    raw = [
        n
        for n in w["story"]["dots"] + w["story"]["context"]
        if n["atom"]["pred"] in ("has_property", "detail")
    ]
    return dict(
        job="propose a guarded cost default",
        earlier=[
            dict(
                pred=n["atom"]["pred"],
                args=n["atom"]["args"][1:] if n["atom"]["pred"] == "detail" else n["atom"]["args"],
                kind=n["kind"],
            )
            for n in raw
        ],
        existingCosts=[
            n["atom"]["args"] for n in library()["worldKB"] if n["atom"]["pred"] == "imposes_cost"
        ],
        output=["id", "source", "circumstances", "properties", "exceptions", "property"],
        fixed=["input facts", "cost vocabulary", "program", "frozen decisions kept outside this job"],
    )


def check_default(candidate):
    """A schedule challenge. Keep the action and all order hypotheses out of both inputs."""
    check(isinstance(candidate, list) and len(candidate) == 1, "expected one default")
    base = library()
    revised = dict(base, defaults=candidate)
    week, wed = example("theater")["windows"]

    def exception(key):
        result = deepcopy(wed)
        result["story"]["dots"].append(node("has_property", [key, "protected_recovery_time"], "control"))
        return result

    # Same typed situation for another actor and renamed options. The
    # workload and the purpose of the trip are irrelevant to this default.
    transfer = deepcopy(earlier(wed))
    s = transfer["story"]
    s["id"] = "control/offsite"
    rename = {"A": "attend", "B": "decline", "writer_and_mother": "delegate"}
    for field in ("dots", "context"):
        s[field] = [
            n
            for n in s[field]
            if n["atom"]["pred"] in FRAME | {"detail", "has_property"}
            and "heavy_workload" not in n["atom"]["args"]
        ]
        for n in s[field]:
            n["source"] = "control/offsite"
            n["atom"]["args"] = [rename.get(x, x) for x in n["atom"]["args"]]
    checks = [
        week,
        wed,
        omit(wed, "detail", "writer_and_mother", "early_work"),
        omit(wed, "has_property", "A", "long_travel"),
        omit(wed, "has_property", "A", "late_finish"),
        exception("A"),
        exception("B"),
        transfer,
    ]
    # Test all previously coded cases, including those outside the proposed scope.
    old = [window(k, "compatibility", revised=False) for k in PROGRAMS]
    inputs = [earlier(w) for w in checks + old]
    outputs = execute([request(w, lib) for w in inputs for lib in (base, revised)])
    pairs = list(zip(outputs[::2], outputs[1::2], strict=True))
    fired = [
        [
            step["conclusion"]["args"]
            for step in after["view"]["steps"]
            if step["ruleId"] == "u_joint_property"
        ]
        for _, after in pairs[: len(checks)]
    ]
    expected = [["A", "time_opportunity_cost"]]
    check(
        fired == [[], expected, [], [], [], [], expected, [["attend", "time_opportunity_cost"]]],
        "schedule or exception control failed",
    )
    changes = [
        b["view"]["id"]
        for a, b in pairs[len(checks) :]
        if a["decision"] != b["decision"] or a["view"]["steps"] != b["view"]["steps"]
    ]
    return dict(
        inputHash=signature(inputs),
        proposalHash=signature(candidate),
        scheduleControls=len(checks),
        changedPreviouslyCoded=changes,
        compared=len(old),
        requiresDomainReview=True,
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--knowledge-job", action="store_true")
    mode.add_argument("--check-default", type=Path)
    args = ap.parse_args()
    try:
        if args.knowledge_job:
            report = knowledge_job()
        else:
            build()
            report = check_default(read(args.check_default))
        print(json.dumps(report, indent=2, ensure_ascii=False))
    except (ValueError, TypeError, KeyError, OSError) as error:
        ap.error(str(error))


if __name__ == "__main__":
    main()
