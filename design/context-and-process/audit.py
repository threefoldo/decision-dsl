"""Read-only audit of recorded Lean runs. Run from the root with Python 3.10+."""
import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

STUDIES = Path(__file__).resolve().parents[2] / "lib/decision-principles/studies"
PROPERTIES = STUDIES / "properties-v1"
sys.path.insert(0, str(PROPERTIES))
from controls import control
from inputs_map import encode
from runner import check, compact, digest, model, outputs, profile, verify


def load(study, name, key=None):
    data = {}
    with gzip.open(STUDIES / study / f"{name}.jsonl.gz", "rt") as rows:
        for row in map(json.loads, rows):
            check(row["case"] not in data, "duplicate case")
            data[row["case"]] = row[key] if key else row
    return data


def forward_key(f):
    """Compare every computation, including intermediate and rejected reasons."""
    views = {label: {k: v for k, v in view.items() if k != "source"}
             for label, view in f["views"].items()}
    return f["modelHash"], f["settings"], f["keys"], views, f["trace"]


def group_counts(groups, records):
    total = mixed = lower_bound = 0
    grades = Counter()
    for group in groups.values():
        counts = Counter(records[k]["observed"] for k in group)
        if counts["G"] and counts["K"]:
            mixed += 1
            total += len(group)
            lower_bound += min(counts.values())
            grades.update(records[k]["grade"] for k in group)
    return dict(distinct=len(groups), mixed=mixed, inMixedGroups=total,
                minimumWrongOrOpen=lower_bound, boundedInMixedGroups=grades)


def checked_records(forecasts):
    scores = load("properties-v1", "scores")
    records = {}
    with (PROPERTIES / "cases.psv").open() as stream:
        for r in csv.DictReader(stream, delimiter="|"):
            k = r["case"]
            check(k not in records, k + " duplicate record")
            records[k] = r
    check(records.keys() == forecasts.keys() == scores.keys(), "record list changed")
    for k, r in records.items():
        f, score = forecasts[k], scores[k]
        check(score["forecastHash"] == f["forecastHash"], k + " wrong forecast")
        result = outputs(f)["bounded"]["result"]
        check(r["state"] == result["state"] and r["default"] == ",".join(result["kept"]),
              k + " result changed")
        for target, label, grade, absent in (("primary", "observed", "grade", "unscored"),
                                             ("chat", "chat", "chatGrade", "-")):
            entry = score[target]
            if entry is None:
                check(r[label] == "-" and r[grade] == absent, k + " expected no record")
            else:
                check(entry["forecastHash"] == f["forecastHash"] and entry["observed"] == r[label]
                      and entry["grades"]["bounded"] == r[grade], k + " score changed")
    return records


def audit():
    programs = load("properties-v1", "programs", "program")
    forecasts = load("properties-v1", "forecasts", "forecast")
    source = load("repair-v1", "programs", "program")
    check(programs.keys() == forecasts.keys() == source.keys(), "case lists differ")
    spec = profile("comparison")
    model_hash = digest(model("comparison"))
    features = Counter()
    anonymous = {}
    for k, program in programs.items():
        forecast = forecasts[k]
        verify(forecast)
        check(encode(source[k]) == program and forecast["inputHash"] == digest(program),
              k + " input changed")
        check(forecast["modelHash"] == model_hash and list(outputs(forecast)) == spec["outputs"],
              k + " model changed")
        features.update(source[k]["early"]["supplement"]["features"])
        anonymous[k] = compact(control(program, "anonymous"))

    # Use the original option meanings and menu provenance for grouping only.
    # Program identity and all Lean forecasts have already been fixed.
    inputs, with_menu = defaultdict(list), defaultdict(list)
    with (STUDIES / "verification-v1/comparisons.jsonl").open() as rows:
        for r in map(json.loads, rows):
            if r["dataset"] != "PersuasionForGood":
                continue  # Other A/B labels have different meanings across episodes.
            k = r["case"]
            check(r["actions"] == {"G": "Give", "K": "Keep"}, "action meanings changed")
            check(r["menu"] in ("explicit", "request"), k + " unknown menu")
            inputs[anonymous[k]].append(k)
            with_menu[anonymous[k], r["menu"]].append(k)
    for group in inputs.values():
        first = forward_key(forecasts[group[0]])
        check(all(forward_key(forecasts[k]) == first for k in group), "different traces")

    records = checked_records(forecasts)
    donations = [k for group in inputs.values() for k in group]
    check(sorted(donations) == sorted(k for k, r in records.items()
                                      if r["dataset"] == "PersuasionForGood"), "donations differ")
    check(all(records[k]["observed"] in ("G", "K") for k in donations), "missing donation")
    chats = [records[k] for k in donations if records[k]["chat"] in ("G", "K")]
    recorded = [r for r in records.values() if r["observed"] in r["keys"].split(",")]
    return dict(
        programs=len(programs), policies=len(spec["outputs"]), steps=len(spec["steps"]),
        operations=Counter(s["op"] for s in spec["steps"]), facts=len(spec["facts"]),
        definitions=len(spec["definitions"]), parameters=len(spec["parameters"]),
        rules=len(spec["rules"]), families=len(spec["families"]),
        bindings=sum(len(f["bindings"]) for f in spec["families"]),
        featureCodes=features, programsWithPriorityClaims=sum(bool(p["claims"]) for p in programs.values()),
        boundedGrades=Counter(r["grade"] for r in records.values()),
        recordedStates=Counter(r["state"] for r in recorded),
        donations=len(donations), chatPositions=len(chats),
        chatDiffersFromDonation=sum(r["chat"] != r["observed"] for r in chats),
        programOnly=group_counts(inputs, records),
        alsoKeepMenuOrigin=group_counts(with_menu, records),
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
