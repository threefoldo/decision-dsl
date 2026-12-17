"""Challenge a single leading reason using only earlier Lean directions. See CHALLENGE.md."""
import argparse
from collections import Counter, defaultdict
import gzip
from itertools import product
import json
import sys

from inputs import HERE, engine, check
import archive
import experiment
import pipeline
import repair_program
import scope
import sensitivity
import sweep

digest = engine.digest


def rows(label):
    with gzip.open(HERE / (label + ".jsonl.gz"), "rt") as f:
        records = [json.loads(s, object_pairs_hook=engine.batch.unique) for s in f]
    values = {r["case"]: r for r in records}
    check(len(values) == len(records), "duplicate " + label)
    return values


def catalog():
    (original,) = experiment.run([{}], "catalog", "Challenge.lean")
    families = original["families"]
    roles = original["codes"]
    check(len({f["name"] for f in families}) == len(families) == 8, "family count")
    check(roles == ["".join(v) for v in product("012", repeat=len(families))], "incomplete assignments")
    return families, roles


def request(program, trials):
    check(tuple(t["name"] for t in trials) == pipeline.FIXED, "incorrect trial sequence")
    event = program["revisions"]["revision"]["event"]
    prior = trials[: -len(pipeline.ROUNDS[-1])]
    (main,) = [t for t in trials if t["name"] == pipeline.TRIAL]
    return dict(
        keys=program["revisions"]["keys"],
        incumbent=scope.directions(main),
        potential=sweep.named_reasons(prior, event),
    )


def variants(q):
    a, b = q["keys"]
    swap = {a: b, b: a}
    yield "original", q
    yield "reverse", dict(q, keys=[b, a])
    yield "rename", dict(
        keys=[b, a], **{n: [[v, swap[k]] for v, k in q[n]] for n in ("incumbent", "potential")}
    )
    yield "noEvidence", dict(keys=q["keys"], incumbent=[], potential=[])
    yield "same", dict(q, potential=q["potential"][::-1])


def validate(q, run, control):
    keys = q["keys"]
    swap = dict(zip(keys, keys[::-1]))

    def outcomes(t):
        return {x["code"]: x["result"]["kept"] for x in t["trials"]}

    actual = outcomes(run)
    check(
        list(actual) == ["".join(x) for x in product("012", repeat=len(run["groups"]))],
        "missing local combination",
    )
    for name, t in control.items():
        out = outcomes(t)
        if name == "noEvidence":
            check(out == {"": keys}, "empty case decided")
        else:
            check([n for n, _ in run["groups"]] == [n for n, _ in t["groups"]], "affected groups changed")
            expected = {
                n: v[::-1] if name == "reverse" else [swap[x] for x in v] if name == "rename" else v
                for n, v in actual.items()
            }
            check(out == expected, "changed outcome under " + name)


def forward(programs, trials):
    requests = {k: request(p, trials[k]) for k, p in programs.items()}
    exercises = {(k, n): v for k, q in requests.items() for n, v in variants(q)}
    results = sensitivity.driver(exercises, "Challenge")
    actual = {}
    for k, p in programs.items():
        run = results[k, "original"]
        validate(requests[k], run, {n: results[k, n] for n in ("reverse", "rename", "noEvidence", "same")})
        actual[k] = dict(program=digest(p), attempts=digest(trials[k]), keys=requests[k]["keys"], **run)
    return actual


def direct(programs):
    for p in programs.values():
        sensitivity.validate(p)
    return forward(programs, sensitivity.replay(programs))


def compare(runs, labels):
    requests = [
        dict(keys=runs[k]["keys"], observed=a, retained=[t["result"]["kept"] for t in runs[k]["trials"]])
        for k, a in labels.items()
    ]
    out = {}
    for k, pairs in zip(labels, experiment.run(requests, "score"), strict=True):
        check(all(engine.FLIP[a] == b for a, b in pairs), "changed record")
        out[k] = {t["code"]: a for t, (a, _) in zip(runs[k]["trials"], pairs, strict=True)}
    return out


def report(runs, grades, reference, families, codes):
    indices = {r["name"]: i for i, r in enumerate(families)}
    # Group identical rows for aggregation only. All outcomes and grades came from Lean.
    patterns = Counter()
    for k, g in grades.items():
        positions = tuple(indices[n] for n, _ in runs[k]["groups"])
        original = reference[k]["primary"]["bounded"]
        check(original == g["0" * len(positions)], k + " wrong incumbent")
        check(original != "open" or set(g.values()) == {"open"}, k + " changed an undecided case")
        patterns[positions, original, tuple(g.items())] += 1
    shared = [
        (locations, before, dict(result), count) for (locations, before, result), count in patterns.items()
    ]
    table = []
    for code in codes:
        counts = Counter()
        for positions, before, outcomes, n in shared:
            local = "".join(code[j] for j in positions)
            counts[before, outcomes[local]] += n
        match = counts["single", "single"] + counts["contrary", "single"]
        mismatch = counts["single", "contrary"] + counts["contrary", "contrary"]
        table.append(
            dict(
                code=code,
                match=match,
                mismatch=mismatch,
                undecided=len(grades) - match - mismatch,
                corrected=counts["contrary", "single"],
                reversed=counts["single", "contrary"],
                withdrawn=counts["single", "open"],
                reopened=counts["contrary", "open"],
            )
        )

    def size(t):
        return (-t["code"].count("0"), t["code"])

    by_position = defaultdict(list)
    for r in table:
        by_position[r["match"], r["mismatch"]].append(r)
    frontier = []
    for (a, b), items in sorted(by_position.items(), reverse=True):
        if not any(c >= a and d <= b and (c > a or d < b) for c, d in by_position):
            frontier.append(dict(**min(items, key=size), assignments=len(items)))
    preserved = [r for r in table if r["reversed"] == 0 and r["withdrawn"] == 0]
    best = min(preserved, key=lambda t: (-t["match"], t["mismatch"], size(t)))
    single = [r for r in table if r["code"].count("0") == len(families) - 1]
    return (
        dict(
            total=len(table),
            families=families,
            baseline=table[0],
            single=single,
            frontier=frontier,
            assignments=[
                dict(match=a, mismatch=b, count=len(v)) for (a, b), v in sorted(by_position.items())
            ],
            preserved=len(preserved),
            bestPreserved=best,
            improved=sum(r["corrected"] > 0 for r in preserved),
            changed=sum(bool(r["groups"]) for r in runs.values()),
        ),
        table,
    )


def study(create=False):
    families, codes = catalog()
    programs = {k: r["program"] for k, r in rows("programs").items()}
    original = rows("forecasts")
    candidates = forward(programs, {k: pipeline.trials(r) for k, r in original.items()})
    for k, r in candidates.items():
        check(
            r["program"] == original[k]["program"]
            and r["trials"][0]["result"] == original[k]["final"]["attempts"][0]["result"],
            k + " incumbent changed",
        )
        check(
            all(v in original[k]["priority"]["reasons"] for _, vs in r["groups"] for v in vs),
            k + " new evidence",
        )
        for t in r["trials"]:
            kept = t["result"]["kept"]
            check(len(kept) != 1 or kept[0] in original[k]["priority"]["possible"], k + " new direction")
    archive.record(
        "challenge-forward.jsonl.gz", archive.lines(dict(case=k, **v) for k, v in candidates.items()), create
    )
    # No comparison files are opened before the above byte check.
    reference = rows("scores")
    check(reference.keys() == programs.keys(), "record set")
    labels = {k: s["observed"] for k, s in reference.items() if s["primary"]}
    positions = {k: s["position"] for k, s in reference.items() if s["chat"]}
    grades = compare(candidates, labels)
    chat = compare(candidates, positions)
    comparison = [
        dict(case=k, forecast=digest(r), primary=grades.get(k), chat=chat.get(k))
        for k, r in candidates.items()
    ]
    archive.record("challenge-scores.jsonl.gz", archive.lines(comparison), create)
    result, table = report(candidates, grades, reference, families, codes)
    archive.record("challenge.json", json.dumps(result, sort_keys=True, indent=2) + "\n", create)
    fields = tuple(table[0])
    archive.record("assignments.psv", archive.table(fields, ([r[n] for n in fields] for r in table)), create)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--create", action="store_true", help="Capture the new challenge files once")
    actions.add_argument(
        "--forward", action="store_true", help="Read a displayed program, print all distinct local tests"
    )
    actions.add_argument("--compare", help="Score a prior challenge output against one separate action key")
    args = parser.parse_args()
    if args.forward or args.compare:
        data = json.load(sys.stdin, object_pairs_hook=engine.batch.unique)
        if args.forward:
            result = direct({0: repair_program.decode(data)})[0]
        else:
            sensitivity.fields(data, "program attempts keys groups trials")
            result = dict(
                forecast=digest(data), observed=args.compare, grades=compare({0: data}, {0: args.compare})[0]
            )
        print(json.dumps(result, indent=2))
    else:
        result = study(args.create)
        for k in ("total", "changed", "baseline", "bestPreserved", "preserved", "improved", "frontier"):
            print(k, result[k])


if __name__ == "__main__":
    main()
