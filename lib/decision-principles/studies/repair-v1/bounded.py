"""Run the last fixed policies on the full pool, then check that every vote was already present."""
from inputs import engine, check
from scope import directions
import experiment

POLICIES = (
    "bounded",
    "wideCheck",
    "partialFirst",
    "partialLast",
    "oneWay",
    "oneWayLast",
    "weaker",
    "weakThenPartial",
    "pooled",
)
FIELDS = ("incumbent", "narrow", "potential", "fallback", "flexible")


def programs(payloads, scope, focus, expanded, sweep):
    out = {}
    for k, p in payloads.items():
        f = p["models"]["revised"]
        trials = {x["name"]: directions(x) for x in focus[k]["attempts"] + expanded[k]["attempts"]}
        out[k] = dict(
            keys=engine.keys(f),
            incumbent=trials["opportunity"],
            narrow=trials["narrow"],
            potential=sweep[k]["reasons"],
            fallback=trials["fallback"],
            flexible=focus[k]["evidence"]["flexible"],
            available=all(a["routes"] is not None for a in f["options"]),
            personal=bool(scope[k]["signals"]["practical"]),
        )
    return out


def variants(p):
    yield "actual", p
    yield "empty", dict(p, **{n: [] for n in FIELDS}, available=False, personal=False)
    yield "unknown", dict(p, available=False)
    yield "unordered", dict(p, **{n: p[n][::-1] for n in FIELDS})
    swap = dict(zip(p["keys"], p["keys"][::-1]))
    yield "reverse", dict(p, keys=p["keys"][::-1])
    yield "rename", dict(p, keys=p["keys"][::-1], **{n: [[r, swap[x]] for r, x in p[n]] for n in FIELDS})


def forward(payloads, scope, focus, expanded, sweep):
    inputs = programs(payloads, scope, focus, expanded, sweep)
    queries = {(k, n): q for k, p in inputs.items() for n, q in variants(p)}
    rows = dict(zip(queries, experiment.run(queries.values(), "forward", "Bounded.lean"), strict=True))

    def output(row):
        check(tuple(v["name"] for v in row["attempts"]) == POLICIES, "changed final policies")
        return {v["name"]: v["result"]["kept"] for v in row["attempts"]}

    reports = {}
    for k, p in inputs.items():
        row = rows[k, "actual"]
        keys = p["keys"]
        swap = dict(zip(keys, keys[::-1]))
        reference = output(row)
        check(reference["pooled"] == sweep[k]["all"], k + " total union disagreement")
        for t in row["attempts"]:
            check(
                all(v in p["potential"] for v in t["reasons"])
                and (len(t["result"]["kept"]) == 2 or t["result"]["kept"][0] in sweep[k]["possible"]),
                k + " unsupported selection",
            )
        for name, _ in variants(p):
            other = rows[k, name]
            if name == "unknown":
                check(not other["eligible"], k + " missing route")
                continue
            for label, keep in output(other).items():
                actual = reference[label]
                wanted = (
                    actual[::-1]
                    if name == "reverse"
                    else [swap[x] for x in actual]
                    if name == "rename"
                    else keys
                    if name == "empty"
                    else actual
                )
                check(keep == wanted, k + " " + name + " " + label)
        reports[k] = dict(
            case=k,
            available=p["available"],
            personal=p["personal"],
            **row,
            unknown=output(rows[k, "unknown"])["bounded"],
        )
    return reports
