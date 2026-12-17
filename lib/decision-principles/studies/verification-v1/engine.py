"""Run any binary CaseTrace program, freeze its trace, then compare separately supplied records."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "pages"))
import batch_runs as batch

FLIP = {"single": "contrary", "contrary": "single", "open": "open"}


def require(ok, what):
    if not ok:
        raise ValueError(what)


def digest(value):
    return hashlib.sha256(batch.compact(value).encode()).hexdigest()


def neutral(f):
    """Keep the presence of evidence, while hiding source and locator identities."""
    return dict(f, source="case", **{k: "ref" if f[k].strip() else ""
                                     for k in ("evidenceRef", "signalRef", "pressureRef")})


def keys(f):
    return [o["key"] for o in f["options"]]


def variants(f):
    a, b = f["options"]
    shared = (None if a["routes"] is None or b["routes"] is None
              else list(dict.fromkeys(a["routes"] + b["routes"])))
    return {
        "original": f,
        "anonymous": neutral(f),
        "reverse": dict(f, options=[b, a]),
        "rename": dict(f, options=[dict(a, key=b["key"]), dict(b, key=a["key"])]),
        "noEvidence": dict(f, evidenceRef="", cues=[], stated=[], signal=None, signalRef="", basis="assumed"),
        "sameRoutes": dict(f, options=[dict(a, routes=shared), dict(b, routes=shared)]),
        "missingFirst": dict(f, options=[dict(a, routes=None), b]),
        "missingSecond": dict(f, options=[a, dict(b, routes=None)]),
    }


def trace(rows, mode):
    for row in batch.run(rows, mode, size=2048):
        require("result" in row, f"Invalid CaseTrace {mode} input at row {row['line']}")
        yield row["result"]


def trial(requests, mode):
    proc = subprocess.run([batch.LAKE, "env", "lean", "--run", str(HERE / "Trial.lean"), "--" + mode],
                          input="".join(batch.compact(r) + "\n" for r in requests),
                          cwd=batch.LIB, text=True, stdout=subprocess.PIPE, check=True)
    return [json.loads(line) for line in proc.stdout.splitlines()]


def check_variants(f, runs):
    original = runs["original"]
    anon = runs["anonymous"]
    require(dict(anon["baseline"], source=f["source"]) == original["baseline"]
            and anon["candidate"] == original["candidate"], "Locator changed a prediction")
    ids = keys(f)
    swap = dict(zip(ids, reversed(ids)))
    for op in ("rename", "reverse"):
        def mapped(actions):
            return [swap[k] for k in actions] if op == "rename" else actions[::-1]
        for policy in ("baseline", "candidate"):
            x, y = original[policy], runs[op][policy]
            require(y["state"] == x["state"] and y["kept"] == mapped(x["kept"]), op + " " + policy)
        for field in ("goals", "motives"):
            expected = [[name, mapped(kept)] for name, kept in original["baseline"][field]]
            require(expected == runs[op]["baseline"][field], op + " " + field)
    for name in ("noEvidence", "sameRoutes", "missingFirst", "missingSecond"):
        for policy in ("baseline", "candidate"):
            out = runs[name][policy]
            require(out["state"] == "open" and out["kept"] == ids, name + " " + policy)


def forward(programs):
    """No observation or reviewer verdict is accepted here, even inside an option."""
    programs = list(programs)
    require(programs, "No programs")
    sources = [batch.validate(f, "forward")[0] for f in programs]
    require(len(sources) == len(set(sources)), "Repeated source")
    tests = {(i, name): x for i, f in enumerate(programs) for name, x in variants(f).items()}
    results = list(trace(tests.values(), "forward"))
    requests = [dict(keys=keys(f), cues=f["cues"], stated=f["stated"], goals=g["goals"], motives=g["motives"])
                for f, g in zip(tests.values(), results, strict=True)]
    runs = [{} for _ in programs]
    for (i, name), g, change in zip(tests, results, trial(requests, "forward"), strict=True):
        require(change.pop("original") == dict(state=g["state"], kept=g["kept"]), "Different vote rule")
        runs[i][name] = dict(baseline=g, **change)
    forecasts = {}
    for f, tests in zip(programs, runs, strict=True):
        check_variants(f, tests)
        controls = {k: {policy: r[policy]["kept"] for policy in ("baseline", "candidate")}
                    for k, r in tests.items() if k != "original"}
        forecasts[f["source"]] = dict(factors=f, **tests["original"], controls=controls)
    return forecasts


def compare(forecasts, observations):
    """Only this stage supplies a recorded answer. Missing answers stay unscored."""
    require(observations.keys() <= forecasts.keys(), "Observation without a forecast")
    requests, replays = [], []
    for source, answer in observations.items():
        p = forecasts[source]
        f, ids = p["factors"], keys(p["factors"])
        require(source == f["source"] and answer in ids, "Unknown observed key")
        requests.append(dict(keys=ids, observed=answer, original=p["baseline"]["kept"],
                             candidate=p["candidate"]["kept"]))
        replays.extend(dict(factors=f, observed=key) for key in (answer, next(k for k in ids if k != answer)))
    if not requests:
        return {}
    checked = iter(trace(replays, "score"))
    scores = {}
    for source, grade in zip(observations, trial(requests, "score"), strict=True):
        actual, changed = next(checked), next(checked)
        require(actual["forward"] == changed["forward"] == forecasts[source]["baseline"], "Answer changed trace")
        require(actual["fit"] == grade["fit"] and changed["fit"] == grade["flipped"] == FLIP[grade["fit"]]
                and grade["candidateFlipped"] == FLIP[grade["candidateFit"]], "Score mismatch")
        scores[source] = dict(observed=observations[source], **grade)
    return scores


def read(stream):
    """Read JSONL or a single formatted program copied from the case reader."""
    lines = [line.decode("utf-8") if isinstance(line, bytes) else line for line in stream if line.strip()]
    if lines and lines[0].strip() == "{":
        lines = ["\n".join(lines)]
    return [json.loads(line, object_pairs_hook=batch.unique) for line in lines]


def answers(rows):
    result = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"source", "observed"}
                and all(isinstance(v, str) and v.strip() for v in row.values()), "Invalid observation")
        require(row["source"] not in result, "Repeated observation")
        result[row["source"]] = row["observed"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--forward", action="store_true", help="Read one JSON program or a JSONL batch and emit forecasts")
    modes.add_argument("--compare", type=Path, metavar="ANSWERS", help="Read saved forecasts on stdin and score")
    args = parser.parse_args()
    rows = read(sys.stdin.buffer)
    if args.forward:
        for r in forward(rows).values():
            print(batch.compact(r))
        return
    require(all(isinstance(r, dict) and "factors" in r for r in rows), "Expected saved forecasts")
    forecasts = forward([r["factors"] for r in rows])
    require(batch.compact(rows) == batch.compact(list(forecasts.values())), "Saved forecasts do not replay")
    with args.compare.open("rb") as fp:
        scores = compare(forecasts, answers(read(fp)))
    for source, f in forecasts.items():
        print(batch.compact(dict(source=source, forecast=digest(f), score=scores.get(source))))


if __name__ == "__main__":
    main()
