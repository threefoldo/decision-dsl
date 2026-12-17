"""Run structured evidence through CaseTrace and the shared Lean property model. Score separately."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import inputs_map
from profile_data import check, fields, name, names, natural, model, profile, settings, unique

HERE = Path(__file__).resolve().parent
PAGES = HERE.parents[3] / "pages"
sys.path.insert(0, str(PAGES))
import batch_runs as batch

VIEWS = ("original", "evidence", "routes", "revised", "broad", "precise", "shared")
compact = batch.compact


def digest(obj):
    return hashlib.sha256(compact(obj).encode()).hexdigest()


def keyed(rows, keys):
    check([x["key"] for x in rows] == keys, "unaligned options")


def validate_library(lib, keys):
    fields(lib, "views situation evidence")
    views = lib["views"]
    fields(views, " ".join(VIEWS))
    original = views["original"]
    for view in views.values():
        source, _ = batch.validate(view, "forward")
        keyed(view["options"], keys)
        check(source == original["source"], "unaligned sources")
    check(
        views["routes"] == dict(original, options=views["revised"]["options"])
        and views["revised"] == dict(views["evidence"], options=views["routes"]["options"]),
        "inconsistent evidence and route variants",
    )
    if lib["situation"] is not None:
        story = lib["situation"]
        fields(story, "menu facts")
        names(story["facts"])
        for option in story["menu"]:
            fields(option, "key routes")
            names(option["routes"])
        keyed(story["menu"], keys)
    fields(lib["evidence"], "preferredShare reportedShare signals")
    names(lib["evidence"]["signals"])
    for field in ("preferredShare", "reportedShare"):
        value = lib["evidence"][field]
        check(value is None or natural(value), "invalid share")


def metadata(lib):
    """Project the presence of source fields. These observations are never accepted as extra user facts."""
    facts = ["signal." + x for x in lib["evidence"]["signals"]]
    if lib["situation"] is not None:
        facts.append("offer")
        facts.extend("prior." + x for x in lib["situation"]["facts"])
    if all(o["routes"] is not None for o in lib["views"]["revised"]["options"]):
        facts.append("completeRoutes")
    original = lib["views"]["original"]
    for field, token, alias in (
        ("cues", "recipientNeed", "original.need"),
        ("cues", "recipientTaste", "original.taste"),
        ("stated", "care", "original.statedCare"),
    ):
        if token in original[field]:
            facts.append(alias)
    return facts


def prepare(p, body, defaults, comparison):
    fields(p, "profile situation", "parameters library claims")
    claims = p.get("claims", [])
    check(isinstance(claims, list), "expected claims")
    for c in claims:
        fields(c, "first second kind")
        for v in c.values():
            name(v)
        check(c["first"] != c["second"], "self comparison")

    s = p["situation"]
    fields(s, "options evidence")
    keys = names([o["key"] for o in s["options"]])
    check(len(keys) >= 2, "need rival option")
    options = []
    for row in s["options"]:
        fields(row, "key properties")
        flags, measures = [], []
        check(isinstance(row["properties"], dict), "expected option properties")
        for k, v in row["properties"].items():
            if k in body["flags"]:
                check(v is None or type(v) is bool, "expected boolean or null for " + k)
                flags.append([k, v])
            else:
                check(k in body["measures"] and (v is None or natural(v)), "bad numeric property " + k)
                measures.append([k, v])
        options.append(dict(key=row["key"], flags=sorted(flags), measures=sorted(measures)))
    check(isinstance(s["evidence"], list), "expected evidence list")
    evidence = []
    for item in s["evidence"]:
        obs = dict(fact=item, phase="earlier") if isinstance(item, str) else item
        fields(obs, "fact phase")
        fact = name(obs["fact"])
        check(fact in body["facts"], "unknown observation " + fact)
        check(obs["phase"] in ("earlier", "disclosure", "later", "hypothetical"), "unknown timing")
        if comparison:
            check(
                fact not in ("completeRoutes", "offer")
                and not fact.startswith(("prior.", "signal.", "original.")),
                "derived library field",
            )
        evidence.append(obs)
    if p["profile"] in ("shared", "comparison"):
        early = [v["fact"] for v in evidence if v["phase"] == "earlier"]
        for stem in (
            "scope.",
            "event.",
            "basis.",
            "attribute.",
            "topic.",
            "reply.",
            "reaction.",
            "question.",
            "information.",
        ):
            check(
                sum(f.startswith(stem) for f in early) <= 1, "conflicting or repeated " + stem + " evidence"
            )
        check(not {"cleared", "outstanding"} <= set(early), "inconsistent check status")
    lib = p.get("library")
    check(
        comparison == (lib is not None),
        "comparison requires factor views, other profiles take properties only",
    )
    if comparison:
        validate_library(lib, keys)
        if lib["situation"] is None:
            check(
                not any(
                    f.startswith(
                        (
                            "actor.",
                            "other.",
                            "topic.",
                            "question.",
                            "information.",
                            "scope.",
                            "reply.",
                            "reaction.",
                        )
                    )
                    or f == "partial"
                    for f in early
                ),
                "unscoped observations",
            )
        else:
            check(
                not any(f.startswith(("attribute.", "event.", "basis.")) for f in early), "mixed input roles"
            )
        evidence.extend(dict(fact=f, phase="earlier") for f in metadata(lib))
    return dict(
        situation=dict(options=options, evidence=evidence),
        claims=claims,
        settings=settings(defaults, p.get("parameters", {})),
        library=None,
    )


def projections(programs):
    factors = {compact(f): f for p in programs for f in p["library"]["views"].values()}
    rows = batch.run(factors.values(), "forward", size=2048)
    out = {}
    for key, row in zip(factors, rows, strict=True):
        check("result" in row, "CaseTrace rejected factor view")
        out[key] = row["result"]
    return out


def wire(program, request, cache):
    lib = program["library"]
    views = {}
    feed = []
    for label in VIEWS:
        f = lib["views"][label]
        row = views[label] = cache[compact(f)]
        feed.append(
            dict(name="view." + label, goals=row["goals"], motives=row["motives"], stated=f["stated"])
        )
    plans = [
        dict(key=o["key"], participates=o["properties"].get("participates"))
        for o in program["situation"]["options"]
    ]
    request["library"] = dict(views=feed, plans=plans, evidence=lib["evidence"], situation=lib["situation"])
    return views


def build():
    subprocess.run(
        [batch.LAKE, "build", "DecisionPrinciples.V1.Properties"],
        cwd=batch.LIB,
        stdout=sys.stderr,
        check=True,
    )


def invoke(mode, requests, body=None):
    lines = ([compact(body)] if body is not None else []) + [compact(row) for row in requests]
    job = subprocess.run(
        [batch.LAKE, "env", "lean", "--run", str(PAGES / "PropertyTrace.lean"), "--" + mode],
        cwd=batch.LIB,
        input="\n".join(lines) + "\n",
        text=True,
        capture_output=True,
    )
    if job.returncode:
        raise ValueError(job.stderr.strip() or "property evaluator failed")
    out = [json.loads(line) for line in job.stdout.splitlines()]
    check(len(out) == len(requests), "incomplete Lean run")
    return out


def forward(programs, *, short=False):
    """A homogeneous batch. There are no recorded choices or precomputed directions in this interface."""
    programs = list(programs)
    check(programs, "empty program list")
    label = programs[0]["profile"]
    check(all(p["profile"] == label for p in programs), "mixed profiles")
    body, defaults = model(label)
    requests = [prepare(p, body, defaults, label == "comparison") for p in programs]
    views = [None] * len(requests)
    if label == "comparison":
        cache = projections(programs)
        views = [wire(p, q, cache) for p, q in zip(programs, requests, strict=True)]
    results = invoke("short" if short else "forward", requests, body)
    if short:
        return [dict(row) for row in results]
    revision = digest([body, defaults])
    forecasts = []
    for program, request, trace, view in zip(programs, requests, results, views, strict=True):
        payload = dict(
            inputHash=digest(program),
            modelHash=revision,
            keys=[o["key"] for o in request["situation"]["options"]],
            settings=request["settings"],
            views=view,
            trace=trace,
        )
        forecasts.append(dict(forecastHash=digest(payload), **payload))
    return forecasts


def outputs(forecast):
    trace = forecast["trace"]
    stages = {x["name"]: x for x in trace["steps"]}
    return {n: stages[n] for n in trace["outputs"]}


def verify(forecast):
    fields(forecast, "forecastHash inputHash modelHash keys settings views trace")
    check(
        forecast["forecastHash"] == digest({k: v for k, v in forecast.items() if k != "forecastHash"}),
        "forecast changed before comparison",
    )


def compare(pairs):
    requests = []
    refs = []
    for forecast, observed in pairs:
        verify(forecast)
        rows = outputs(forecast)
        values = [{k: r["result"][k] for k in ("state", "kept")} for r in rows.values()]
        requests.append(dict(keys=forecast["keys"], retained=values, observed=observed))
        refs.append((forecast["forecastHash"], observed, list(rows)))
    return [
        dict(forecastHash=h, observed=key, grades=dict(zip(ns, row, strict=True)))
        for (h, key, ns), row in zip(refs, invoke("score", requests), strict=True)
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_mutually_exclusive_group(required=True)
    cmd.add_argument("--program", metavar="ID", help="print one answer-free input")
    cmd.add_argument("--model", choices=("shared", "comparison"), help="print the rule and parameter tables")
    cmd.add_argument("--forward", action="store_true", help="read one program from stdin")
    cmd.add_argument("--inspect", metavar="NAME", help="show one output from a sealed forecast on stdin")
    cmd.add_argument("--compare", metavar="KEY", help="read a sealed forecast from stdin and score it")
    parser.add_argument(
        "--set",
        metavar="NAME=VALUE",
        action="append",
        default=[],
        help="change a parameter on an exported --program copy",
    )
    args = parser.parse_args()
    try:
        check(not args.set or args.program, "use --set with --program")
        if args.program:
            value = inputs_map.load()[args.program]
            for option in args.set:
                field, separator, text = option.partition("=")
                check(separator and field not in value["parameters"], "expected a distinct NAME=VALUE")
                value["parameters"][field] = json.loads(text, object_pairs_hook=unique)
            settings(profile(value["profile"])["parameters"], value["parameters"])
        elif args.model:
            value = profile(args.model)
        else:
            item = json.load(sys.stdin, object_pairs_hook=unique)
            if args.inspect:
                verify(item)
                value = outputs(item)[args.inspect]
            else:
                build()
                value = forward([item])[0] if args.forward else compare([(item, args.compare)])[0]
        print(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False))
    except (TypeError, KeyError, ValueError, AttributeError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
