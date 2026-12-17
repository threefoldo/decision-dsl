"""Run the displayed program directly. No source table, forecast or recorded choice is needed for --forward."""
import argparse
import gzip
import json
import sys
from collections import Counter

from inputs import HERE, engine, check
import archive
import experiment as ex
import followup
import scope
import focus
import bridge
import sweep
import bounded
import pipeline
import repair_program

compact = ex.compact
digest = ex.digest
REMOVALS = ("revision", "context", "event", "timing", "exchange", "attribute", "method", "expanded")
CONTROLS = ("noEvidence", "anonymous", "reverse", "rename", "equal", "hideA", "hideB")


def fields(x, names):
    check(isinstance(x, dict) and x.keys() == set(names.split()), "expected exactly " + names)


def validate(p):
    """Reject extra data before any projection or counterfactual can drop it."""
    fields(p, "early additions method revisions expanded")
    fields(p["early"], "models supplement")
    m, sup = p["early"]["models"], p["early"]["supplement"]
    fields(m, "original revised evidence routes")
    fields(p["expanded"], "broad precise shared")
    fields(p["additions"], "inquiry exchange contrast")
    rev = p["revisions"]
    fields(rev, "keys revision invitation rating")
    keys = rev["keys"]
    fields(rev["revision"], "event values")
    fields(sup, "basis claims evidence features fundraiser plans recipient situation")
    fields(sup["evidence"], "preferredShare reportedShare signals")
    for claim in sup["claims"]:
        fields(claim, "first kind second")
    for plan in sup["plans"]:
        fields(plan, "key participates")
    check([v["key"] for v in sup["plans"]] == keys, "plan order differs")
    for data, schema in (
        (rev["rating"], "defect merit reputation stars"),
        (rev["invitation"], "earlier gives norms own partialOffer"),
        (p["method"], "information question"),
        (p["additions"]["contrast"], "features kind"),
        (p["additions"]["exchange"], "answer reaction topic"),
        (p["additions"]["inquiry"], "scope outstanding"),
    ):
        if data is not None:
            fields(data, schema)
    if sup["situation"] is not None:
        fields(sup["situation"], "facts menu")
        for plan in sup["situation"]["menu"]:
            fields(plan, "key routes")
        check([v["key"] for v in sup["situation"]["menu"]] == keys, "situation menu differs")
    for f in list(m.values()) + list(p["expanded"].values()):
        engine.batch.validate(f, "forward")
        check(engine.keys(f) == keys and m["original"]["source"] == f["source"], "misaligned comparison")
    check(
        m["routes"] == dict(m["original"], options=m["revised"]["options"])
        and m["revised"] == dict(m["evidence"], options=m["routes"]["options"]),
        "uncrossed translation",
    )
    check(sup["basis"] not in ("atGoal", "atFear", "atAvoid"), "disclosure outside cutoff")
    a = rev["invitation"]
    if a is not None:
        check(
            sup["situation"] is not None
            and a["gives"] == [v["participates"] for v in sup["plans"]]
            and a["own"] == sup["recipient"]
            and a["earlier"] == sup["situation"]["facts"]
            and a["norms"] == sup["evidence"]["signals"],
            "inconsistent invitation",
        )
    else:
        check(
            sup["situation"] is None
            and p["method"] is None
            and p["additions"]["inquiry"] is p["additions"]["exchange"] is None,
            "missing invitation",
        )


def without(p, name):
    z = p["early"]
    base = z["models"]["original"]
    rev = p["revisions"]
    a = rev["invitation"]
    if name == "revision":
        return dict(p, early=dict(z, models={k: base for k in z["models"]}))
    if name == "context":
        sup = dict(z["supplement"], recipient=[], fundraiser=[], features=["unknown"] * 2, basis="none")
        return dict(
            p, early=dict(z, supplement=sup), revisions=dict(rev, invitation=dict(a, own=[]) if a else None)
        )
    if name == "event":
        return dict(
            p,
            revisions=dict(
                rev,
                revision=dict(event="absent", values=[None, None]),
                rating=None,
                invitation=dict(a, partialOffer=False) if a else None,
            ),
        )
    if name == "expanded":
        return dict(p, expanded={n: z["models"]["revised"] for n in bridge.STYLES})
    if name == "method":
        return dict(p, method=None)
    field = {"timing": "inquiry", "exchange": "exchange", "attribute": "contrast"}[name]
    return dict(p, additions=dict(p["additions"], **{field: None}))


def control(p, op):
    early = ex.variant(p["early"], op)
    rev = p["revisions"]
    fields0 = p["additions"]
    empty = op == "noEvidence"
    keys = engine.keys(early["models"]["original"])

    def change(vs):
        if op == "reverse":
            return vs[::-1]
        if op == "equal":
            return [vs[0]] * 2
        if op in ("hideA", "hideB"):
            return [None if j == int(op == "hideB") else x for j, x in enumerate(vs)]
        return vs

    a = rev["invitation"]
    if a:
        s = early["supplement"]
        a = dict(
            a,
            gives=change(a["gives"]),
            own=s["recipient"],
            earlier=s["situation"]["facts"],
            norms=s["evidence"]["signals"],
        )
    rating = rev["rating"]
    if rating:
        rating = (
            None if op in ("noEvidence", "hideA", "hideB") else dict(rating, stars=change(rating["stars"]))
        )
    event = rev["revision"]
    event = (
        dict(event="absent", values=[None, None]) if empty else dict(event, values=change(event["values"]))
    )
    c = fields0["contrast"]
    if c:
        fields0 = dict(fields0, contrast=dict(c, features=change(c["features"])))
    key = {"equal": "sameRoutes", "hideA": "missingFirst", "hideB": "missingSecond"}.get(op, op)
    expanded = {name: engine.variants(x)[key] for name, x in p["expanded"].items()}
    return dict(
        early=early,
        revisions=dict(keys=keys, revision=event, invitation=a, rating=rating),
        additions={n: None for n in fields0} if empty else fields0,
        method=None if empty else p["method"],
        expanded=expanded,
    )


def batch(requests, run):
    ids = {k: compact(q) for k, q in requests.items()}
    distinct = {ids[k]: q for k, q in requests.items()}
    results = dict(zip(distinct, run(distinct.values()), strict=True))
    return {k: results[key] for k, key in ids.items()}


def driver(requests, name):
    return batch(requests, lambda rows: ex.run(rows, "forward", name + ".lean"))


def replay(programs):
    # The same executable path is used for the displayed program and all controls.
    models = {k: p["early"] for k, p in programs.items()}
    raw = {
        (k, name): x
        for k, p in programs.items()
        for name, x in (p["early"]["models"] | p["expanded"]).items()
    }
    traces = batch(raw, lambda rows: engine.trace(rows, "forward"))

    def readings(k):
        return {name: traces[k, name] for name in models[k]["models"]}

    first = driver({k: ex.arguments(v, readings(k)) for k, v in models.items()}, "Run")
    for k, row in first.items():
        ex.validate(raw[k, "original"], readings(k), row)
    second_inputs = {k: dict(p["revisions"], **followup.leaders(first[k])) for k, p in programs.items()}
    second = driver(second_inputs, "Refine")
    for k, row in second.items():
        row["details"] = second_inputs[k]
    third = driver(scope.prepare(first, second, {k: p["additions"] for k, p in programs.items()}), "Scope")
    fourth = driver(focus.prepare(second, third, {k: p["method"] for k, p in programs.items()}), "Focus")
    earlier = {}
    for k in programs:
        f, r = raw[k, "original"], traces[k, "original"]
        earlier[k] = dict(
            keys=engine.keys(f), cues=f["cues"], stated=f["stated"], goals=r["goals"], motives=r["motives"]
        )
    hold = batch(earlier, lambda rows: engine.trial(list(rows), "forward"))
    extra = {}
    for k in programs:
        (incumbent,) = [scope.directions(v) for v in fourth[k]["attempts"] if v["name"] == sweep.REFERENCE]
        moves = {
            n: {key: traces[k, n][key] for key in ("goals", "motives")} for n in ("original", *bridge.STYLES)
        }
        extra[k] = dict(
            keys=earlier[k]["keys"], incumbent=incumbent, withheld=hold[k]["withheldCare"], **moves
        )
    fifth = driver(extra, "Bridge")
    pool, _ = sweep.pool((first, second, third, fourth, fifth))
    final = driver(bounded.programs(models, third, fourth, fifth, pool), "Bounded")
    stages = (first, second, third, fourth, fifth, final)
    return {k: [v for stage in stages for v in stage[k]["attempts"]] for k in programs}


def forward(programs, controls=True):
    queries = {}
    for k, p in programs.items():
        validate(p)
        queries[k, "full"] = p
        for name in REMOVALS:
            queries[k, name] = without(p, name)
        if controls:
            for name in CONTROLS:
                queries[k, name] = control(p, name)
    predictions = batch(queries, replay_values)
    out = {}
    for k, p in programs.items():
        keys = p["revisions"]["keys"]
        trials = predictions[k, "full"]
        check(tuple(t["name"] for t in trials) == pipeline.FIXED, "incomplete direct replay")

        def result(name):
            (trial,) = [t for t in predictions[k, name] if t["name"] == pipeline.TRIAL]
            return trial

        base = result("full")
        swap = dict(zip(keys, keys[::-1]))
        if controls:
            for name in CONTROLS:
                test = result(name)
                v = base["result"]["kept"]
                want = (
                    v[::-1]
                    if name == "reverse"
                    else [swap[x] for x in v]
                    if name == "rename"
                    else v
                    if name == "anonymous"
                    else keys
                )
                check(test["result"]["kept"] == want, str(k) + " final policy " + name)
                if name == "anonymous":
                    check(predictions[k, name] == trials, "source changed a result")
                if name in ("noEvidence", "hideA", "hideB", "equal"):
                    check(
                        all(x["result"]["state"] == "noReason" for x in predictions[k, name]),
                        name + " leaked vote",
                    )
        out[k] = dict(
            program=digest(p),
            keys=keys,
            full=base,
            attempts=digest(trials),
            without={n: result(n) for n in REMOVALS},
        )
    return out


def replay_values(rows):
    return replay(dict(enumerate(rows))).values()


def grade(row, observed):
    retained = [v["result"]["kept"] for v in [row["full"], *row["without"].values()]]
    request = dict(keys=row["keys"], observed=observed, retained=retained)
    return request


def compare(runs, labels):
    requests = {k: grade(runs[k], v) for k, v in labels.items()}
    values = ex.run(requests.values(), "score")
    out = {}
    for k, result in zip(labels, values, strict=True):
        names = ["full", *runs[k]["without"]]
        check(all(engine.FLIP[a] == b for a, b in result), "opposite answer")
        out[k] = {name: score for name, (score, _) in zip(names, result, strict=True)}
    return out


def study(create=False):
    def read(name):
        with gzip.open(HERE / (name + ".jsonl.gz"), "rt") as f:
            return {r["case"]: r for r in map(json.loads, f)}

    inputs = {k: v["program"] for k, v in read("programs").items()}
    results = forward(inputs)
    original = read("forecasts")
    for k, row in results.items():
        check(
            row["program"] == original[k]["program"]
            and row["attempts"] == digest(pipeline.trials(original[k])),
            k + " direct replay changed",
        )
    archive.record(
        "sensitivity.jsonl.gz", archive.lines(dict(case=k, **v) for k, v in results.items()), create
    )
    labels = {k: r["observed"] for k, r in read("scores").items() if r["primary"]}
    scores = compare(results, labels)
    review = read("review")
    for k, r in scores.items():
        expected = review[k]["after"]
        check(r["full"] == ("open" if expected == "conflict" else expected), k + " different score")
    out = {}
    for n in REMOVALS:
        out[n] = dict(
            changed=sum(
                row["without"][n]["result"]["kept"] != row["full"]["result"]["kept"]
                for k, row in results.items()
                if k in labels
            ),
            lost=sum(r["full"] == "single" and r[n] != "single" for r in scores.values()),
            gained=sum(r["full"] != "single" and r[n] == "single" for r in scores.values()),
            uncovered=[
                k
                for k, r in scores.items()
                if r[n] == "single" and review[k]["diagnostic"] in ("onlyRival", "noDirection")
            ],
            totals=dict(Counter(r[n] for r in scores.values())),
        )
    archive.record("sensitivity.json", json.dumps(out, sort_keys=True, indent=2) + "\n", create)
    return out


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    mode = arg.add_mutually_exclusive_group()
    mode.add_argument(
        "--forward", action="store_true", help="Read an earlier input program on standard input"
    )
    mode.add_argument("--compare", help="Score a prior --forward output against a separate key")
    mode.add_argument("--create", action="store_true", help="Capture new results only")
    args = arg.parse_args()
    if args.forward:
        value = json.load(sys.stdin, object_pairs_hook=engine.batch.unique)
        result = forward({0: repair_program.decode(value)})[0]
        print(json.dumps(result, indent=2))
    elif args.compare:
        value = json.load(sys.stdin, object_pairs_hook=engine.batch.unique)
        fields(value, "program keys full attempts without")
        check(set(value["without"]) == set(REMOVALS), "missing removal")
        print(
            json.dumps(
                dict(
                    forecast=digest(value),
                    observed=args.compare,
                    grades=compare({0: value}, {0: args.compare})[0],
                ),
                indent=2,
            )
        )
    else:
        for key, row in study(args.create).items():
            print(key, row)


if __name__ == "__main__":
    main()
