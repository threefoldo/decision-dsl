"""Rebuild the unlabelled traces, check transfer and parity, then score the frozen predictions."""
import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path

import controls
import inputs_map
from runner import HERE, build, check, compact, compare, digest, forward, outputs, profile

PREVIOUS = HERE.parent / "repair-v1"
STAGES = ("translation", "events", "scope", "inquiries", "routes", "final")
FLIP = {"single": "contrary", "contrary": "single", "open": "open"}


def lines(path):
    with gzip.open(path, "rt") as stream:
        yield from map(json.loads, stream)


def examples():
    """Unscored demonstrations. All variants in a task use the same evidence and alternatives."""
    root = HERE / "examples"
    tasks = json.loads((root / "tests.json").read_text())
    runs = {}
    for name, variants in tasks.items():
        program = json.loads((root / (name + ".json")).read_text())
        programs = [dict(program, parameters=program.get("parameters", {}) | v) for v in variants]
        results = forward(programs)
        runs[name] = [dict(change=v, forecast=f) for v, f in zip(variants, results, strict=True)]
    return runs


def parity(forecasts):
    """Match directions, all rival reasons, admissible ordering edges and leaders, ignoring display order."""
    cases = {}
    total = 0
    for (key, f), old in zip(forecasts.items(), lines(PREVIOUS / "forecasts.jsonl.gz"), strict=True):
        check(key == old["case"], "misaligned historical run")
        check(old["translation"]["traces"] | old["routes"]["traces"] == f["views"], key + " CaseTrace drift")
        check(
            old["translation"]["tests"] == f["trace"]["library"]["standards"]
            and old["translation"]["chains"] == f["trace"]["library"]["chains"],
            key + " library drift",
        )
        event = "event." + old["events"]["details"]["revision"]["event"]

        def label(s):
            return event if s == "event" else s

        def pairs(attempt):
            for row in attempt["reasons"]:
                r, k = (row["name"], row["supports"]) if isinstance(row, dict) else row
                yield label(r), k

        trials = [t for stage in STAGES for t in old[stage]["attempts"]]
        current = outputs(f)
        check([t["name"] for t in trials] == list(current), key + " changed policy list")
        merged = []
        for previous in trials:
            n = previous["name"]
            actual = current[n]
            before, after = previous["result"], actual["result"]
            message = key + " " + n
            check(
                before["state"] == after["state"] and before["kept"] == after["kept"], message + " prediction"
            )
            check(sorted(previous.get("order", [])) == sorted(actual["order"]), message + " priorities")
            check(set(map(label, before["first"])) == set(after["first"]), message + " leaders")
            old_pairs = list(pairs(previous))
            new_pairs = list(pairs(actual))
            check(
                set(old_pairs) == set(new_pairs) and len(set(new_pairs)) == len(new_pairs),
                message + " reason drift",
            )
            if len(old_pairs) != len(new_pairs):
                check(
                    len(old_pairs) == len(new_pairs) + 1
                    and any(r == event and old_pairs.count((r, a)) == 2 for r, a in new_pairs),
                    message + " extra alias",
                )
                merged.append(n)
            total += 1
        cases[key] = dict(trials=len(trials), deduplicated=merged)
    return cases, dict(
        trials=total,
        aliases=sum(len(r["deduplicated"]) for r in cases.values()),
        aliasCases=sum(bool(r["deduplicated"]) for r in cases.values()),
    )


def score(forecasts):
    """Open the records only now. Reuse each frozen run for both targets and the changed-answer control."""
    old = {r["case"]: r for r in lines(PREVIOUS / "scores.jsonl.gz")}
    check(list(old) == list(forecasts), "misaligned records")
    pairs = {}
    for key, f in forecasts.items():
        row = old[key]
        if row["observed"] is not None:
            (rival,) = [x for x in f["keys"] if x != row["observed"]]
            pairs[key, "primary"] = f, row["observed"]
            pairs[key, "opposite"] = f, rival
        if row["position"] is not None:
            pairs[key, "chat"] = f, row["position"]
    results = dict(zip(pairs, compare(pairs.values()), strict=True))
    records = {}
    for key, f in forecasts.items():
        origin = old[key]
        row = {target: results.get((key, target)) for target in ("primary", "opposite", "chat")}
        for target in ("primary", "chat"):
            check((row[target] is None) == (origin[target] is None), key + " missing record")
            if row[target]:
                check(
                    all(origin[target][n] == v for n, v in row[target]["grades"].items()),
                    key + " grade drift",
                )
        if row["primary"]:
            check(
                {n: FLIP[v] for n, v in row["primary"]["grades"].items()} == row["opposite"]["grades"],
                key + " changed-answer failure",
            )
        records[key] = dict(forecastHash=f["forecastHash"], **row)
    return records


def report(forecasts, scores, changes, checks):
    with (PREVIOUS / "cases.psv").open() as stream:
        sources = {r["case"]: r for r in csv.DictReader(stream, delimiter="|")}
    check(sources.keys() == forecasts.keys(), "missing problem statement")
    archive = ["case|problem|dataset|keys|default|state|observed|grade|chat|chatGrade|changedSettings"]
    domains = {}
    tally = Counter()
    chat = Counter()
    states = Counter()
    for key, f in forecasts.items():
        source = sources[key]
        primary = scores[key]["primary"]
        other = scores[key]["chat"]
        result = outputs(f)[controls.PRIMARY]["result"]
        intervention = [s for s, test in changes[key].items() if controls.PRIMARY in test["choices"]]
        grade = primary["grades"][controls.PRIMARY] if primary else "unscored"
        observed = primary["observed"] if primary else "-"
        check(observed == source["record"], "inconsistent record " + key)
        second = other["grades"][controls.PRIMARY] if other else "-"
        archive.append(
            "|".join(
                [
                    key,
                    source["problem"],
                    source["dataset"],
                    ",".join(f["keys"]),
                    ",".join(result["kept"]),
                    result["state"],
                    observed,
                    grade,
                    other["observed"] if other else "-",
                    second,
                    ",".join(intervention) or "-",
                ]
            )
        )
        domain = domains.setdefault(source["dataset"], Counter())
        domain[grade] += 1
        tally[grade] += 1
        if primary:
            states[result["state"]] += 1
        if other:
            chat[second] += 1
        domain["changed"] += int(bool(intervention))
    model = profile("comparison")
    result = dict(
        cases=len(forecasts),
        policies=len(model["outputs"]),
        primary=controls.PRIMARY,
        grades=tally,
        chat=chat,
        states=states,
        datasets=domains,
        changed=sum(x["changed"] for x in domains.values()),
        rules=len(model["rules"]),
        families=len(model["families"]),
        bindings=sum(len(f["bindings"]) for f in model["families"]),
        **checks,
    )
    return result, "\n".join(archive) + "\n"


def replay(directory, create=False):
    def save(file, data):
        path = directory / file
        raw = data.encode("utf-8")
        if create:
            with path.open("xb") as f:
                if file.endswith(".gz"):
                    with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as z:
                        z.write(raw)
                else:
                    f.write(raw)
        stored = path.read_bytes()
        check(
            (gzip.decompress(stored) if file.endswith(".gz") else stored) == raw, "replay differs in " + file
        )

    def archive(name, rows):
        save(name + ".jsonl.gz", "".join(compact(dict(case=k, **r)) + "\n" for k, r in rows.items()))

    programs = inputs_map.load()
    check(len(programs) == 406, "incomplete input manifest")
    archive("programs", {k: dict(program=p) for k, p in programs.items()})
    build()
    forecasts = dict(zip(programs, forward(programs.values()), strict=True))
    archive("forecasts", {k: dict(forecast=f) for k, f in forecasts.items()})
    frozen = digest(forecasts)
    print("Sealed", len(forecasts), "forward runs", flush=True)
    save("examples.json", compact(examples()) + "\n")
    changes, tests = controls.evaluate(programs, forecasts)
    archive("changes", changes)
    archive("contrasts", controls.contrasts(programs, forecasts, changes))
    print(
        "Checked every policy under",
        len(tests["controls"]),
        "controls and",
        len(tests["variations"]),
        "settings",
        flush=True,
    )
    rows, parity_counts = parity(forecasts)
    archive("parity", rows)
    grades = score(forecasts)
    check(digest(forecasts) == frozen, "forecast changed during scoring")
    archive("scores", grades)
    summary, register = report(forecasts, grades, changes, dict(parity=parity_counts, **tests))
    save("cases.psv", register)
    save("summary.json", json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print("Prior policy comparisons", parity_counts)
    print(
        "Regression scores", dict(summary["grades"]), "changed with at least one setting", summary["changed"]
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--create", action="store_true", help="write a new run, refuse to replace any existing artifact"
    )
    p.add_argument("--directory", type=Path, default=HERE)
    args = p.parse_args()
    replay(args.directory, args.create)
