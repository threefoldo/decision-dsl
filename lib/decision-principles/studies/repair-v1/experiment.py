"""Run the four CaseTrace translations and compare frozen and experimental rules in Lean."""
import json
import subprocess

from inputs import HERE, V1, check, engine

compact = engine.batch.compact
digest = engine.digest
POLICIES = (
    "original",
    "evidence",
    "routes",
    "revised",
    "existing",
    "unranked",
    "ordered",
    "scope",
    "context",
    "habit",
    "invitation",
    "reverse",
    "guarded",
    "situated",
    "broad",
)
CONTROLS = ("actual", "reverse", "rename", "noEvidence", "equal", "hideA", "hideB", "anonymous")


def run(rows, mode, script="Run.lean"):
    source = list(rows)
    result = subprocess.run(
        [engine.batch.LAKE, "env", "lean", "--run", str(HERE / script), "--" + mode],
        cwd=engine.batch.LIB,
        input="".join(compact(x) + "\n" for x in source),
        text=True,
        stdout=subprocess.PIPE,
        check=True,
    )
    out = [json.loads(s, object_pairs_hook=engine.batch.unique) for s in result.stdout.splitlines()]
    check(len(out) == len(source), "Missing Lean results")
    return out


def variant(p, name):
    if name == "actual":
        return p
    model_op = {"equal": "sameRoutes", "hideA": "missingFirst", "hideB": "missingSecond"}.get(name, name)
    models = {k: engine.variants(f)[model_op] for k, f in p["models"].items()}
    s = dict(p["supplement"])
    # Abduction requires fully specified routes. In the two incomplete controls
    # suppress its entire route vocabulary instead of assuming that a gap is a no.
    plans = s["plans"]
    story = s["situation"]
    if name in ("rename", "reverse"):

        def permute(seq):
            if name == "reverse":
                return seq[::-1]
            return [dict(x, key=y["key"]) for x, y in zip(seq, seq[::-1], strict=True)]

        s.update(plans=permute(plans))
        if name == "reverse":
            s.update(features=s["features"][::-1])
        if story is not None:
            s.update(situation=dict(story, menu=permute(story["menu"])))
    if name == "noEvidence":
        s.update(
            recipient=[],
            fundraiser=[],
            basis="none",
            claims=[],
            evidence=dict(signals=[], reportedShare=None, preferredShare=None),
        )
        if story is not None:
            s.update(situation=dict(story, facts=[]))
    if name == "equal":
        s.update(
            plans=[dict(a, participates=plans[0]["participates"]) for a in plans],
            features=[s["features"][0]] * 2,
        )
        if story is not None:
            shared = sorted({r for a in story["menu"] for r in a["routes"]})
            s.update(situation=dict(story, menu=[dict(a, routes=shared) for a in story["menu"]]))
    if name in ("hideA", "hideB"):
        j = int(name == "hideB")
        s.update(
            plans=[dict(a, participates=None) if n == j else a for n, a in enumerate(plans)],
            features=[("unknown" if n == j else state) for n, state in enumerate(s["features"])],
        )
        if story is not None:
            s.update(situation=dict(story, menu=[dict(a, routes=[]) for a in story["menu"]]))
    return dict(models=models, supplement=s)


def arguments(program, traces):
    readings = {k: {name: r[name] for name in ("goals", "motives")} for k, r in traces.items()}
    f = program["models"]["revised"]
    return dict(
        **readings,
        plans=[dict(key=a["key"], routes=a["routes"]) for a in f["options"]],
        stated=f["stated"],
        supplement=program["supplement"],
    )


def validate(f, traces, row):
    keys = engine.keys(f)
    check(tuple(t["name"] for t in row["attempts"]) == POLICIES, "Changed policies")
    for t in row["attempts"]:
        k, r = t["name"], t["result"]
        check(
            r["state"] in ("single", "noReason", "conflict") and r["kept"] in (keys, keys[:1], keys[1:]),
            k + " invalid menu",
        )
        if k in traces:
            original = traces[k]
            state = {"open": "noReason"}.get(original["state"], original["state"])
            check(state == r["state"] and r["kept"] == original["kept"], "CaseTrace " + k + " disagrees")
    return [(t["result"]["state"], t["result"]["kept"]) for t in row["attempts"]]


def predictions(payloads, controls=CONTROLS):
    # Deduplicate only identical requests, including source pointers.
    programs = {(k, name): variant(p, name) for k, p in payloads.items() for name in controls}
    requests = {compact(f): f for p in programs.values() for f in p["models"].values()}
    runs = dict(zip(requests, engine.trace(requests.values(), "forward"), strict=True))
    traces = {key: {k: runs[compact(f)] for k, f in p["models"].items()} for key, p in programs.items()}
    arguments_by_key = {key: arguments(p, traces[key]) for key, p in programs.items()}
    results = dict(zip(programs, run(arguments_by_key.values(), "forward"), strict=True))
    old = {x["factors"]["source"]: x for x in jsonlines(V1 / "forecasts.jsonl")}
    earlier = {x["case"]: x["tests"]["both"]["combined"] for x in jsonlines(V1 / "earlier.jsonl")}
    forecasts = {}
    for k, p in payloads.items():
        key = (k, "actual")
        row = results[key]
        v = traces[key]
        f = p["models"]["original"]
        archived = old[f["source"]]
        check(archived["factors"] == f and archived["baseline"] == v["original"], k + " frozen baseline")
        actual = validate(f, v, row)
        keys = engine.keys(f)
        if k in earlier:
            ds = earlier[k]
            state = ["noReason", "single", "conflict"][len(ds)]
            check(
                actual[POLICIES.index("existing")] == (state, [a for a in keys if not ds or a in ds]),
                k + " earlier reconstruction",
            )
        swap = dict(zip(keys, keys[::-1]))
        checks = {}
        for name in controls[1:]:
            ck = (k, name)
            other = validate(programs[ck]["models"]["original"], traces[ck], results[ck])
            if name == "anonymous":
                check(row == results[ck], k + " locator")
            elif name in ("reverse", "rename"):
                for (state, chosen), (state2, test) in zip(actual, other, strict=True):
                    mapped = chosen[::-1] if name == "reverse" else [swap[a] for a in chosen]
                    check(state == state2 and mapped == test, k + " " + name)
            else:
                check(all(state == "noReason" and kept == keys for state, kept in other), k + " " + name)
            checks[name] = digest(other)
        forecasts[k] = dict(case=k, program=digest(p), traces=v, **row, controls=checks)
    return forecasts


def jsonlines(path):
    with path.open() as f:
        for line in f:
            yield json.loads(line, object_pairs_hook=engine.batch.unique)


def score(traces, labels):
    check(labels.keys() <= traces.keys(), "Unknown label")
    rows = {}
    for k, answer in labels.items():
        row = traces[k]
        keys = engine.keys(row["program"]["models"]["original"])
        check(answer in keys, "Observation outside menu")
        rows[k] = dict(
            keys=keys, observed=answer, retained=[r["result"]["kept"] for r in row["run"]["attempts"]]
        )
    if not rows:
        return {}
    scores = {}
    for k, pairs in zip(rows, run(rows.values(), "score"), strict=True):
        names = [t["name"] for t in traces[k]["run"]["attempts"]]
        check(all(engine.FLIP[a] == b for a, b in pairs), k + " flipped score")
        scores[k] = dict(zip(names, [a for a, _ in pairs], strict=True))
    return scores
