"""Hold the donation rules fixed and remove earlier budget and peer evidence independently."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
import csv
import json

from engine import digest, require
from programs import STUDIES, donation_cases, load
from verify import frozen, lines
from pfg_trace import lean, request
from reconstruct import evidence, MENU

PEER = {"peerAsked", "peerActs", "peerDeclines"}
TESTS = ("neither", "room", "peer", "both")


def earlier():
    """Reconstruct the earlier inputs directly from codes. Never read the disclosure or scores."""
    prior, notes = defaultdict(list), defaultdict(list)
    for grouped, path in ((prior, "persuasion-reconstruction/prior.psv"),
                          (notes, "persuasion-principles/observations.psv")):
        with (STUDIES / path).open() as stream:
            for r in csv.DictReader(stream, delimiter="|"):
                grouped[r["root"]].append(r)
    for _, key, c in donation_cases():
        cutoff = int(c["through"])
        items = evidence(c, prior[key], None)
        require(all(not x["at"] and int(x["turn"]) <= cutoff for x in items), key + " later fact")
        extra = [dict(x, at=False) for x in sorted(notes[key], key=lambda r: int(r["turn"]))
                 if int(x["turn"]) <= cutoff]
        case = dict(items=items, request=dict(situation=dict(menu=MENU)))
        program = request(case, extra, earlier=True)
        require(set(program) == {"situation", "plans", "evidence"}, key + " unexpected input")
        refs = [(x["turn"], "R", "room") for x in items if "room" in x["facts"]]
        refs += [(x["turn"], x["speaker"], x["signal"]) for x in extra if x["signal"] in PEER]
        yield key, program, sorted(refs, key=lambda v: int(v[0]))


def variants(p):
    s, e = p["situation"], p["evidence"]
    for test in TESTS:
        keep_room = test in ("room", "both")
        keep_peer = test in ("peer", "both")
        yield test, dict(p, situation=dict(s, facts=[x for x in s["facts"] if keep_room or x != "room"]),
                         evidence=dict(e, signals=[x for x in e["signals"] if keep_peer or x not in PEER]))


def forward():
    refs, inputs = {}, {}
    for k, p, locations in earlier():
        refs[k] = locations
        for name, program in variants(p):
            inputs[k, name] = program
    results = dict(zip(inputs, lean(inputs.values()), strict=True))
    for key, run in results.items():
        k, _ = key
        if inputs[key] == inputs[k, "both"]:
            require(run == results[k, "both"], k + " inconsistent predictions")
    forecasts = {}
    for k, locations in refs.items():
        tests = {t: {f: results[k, t][f] for f in ("baseline", "additional", "combined")} for t in TESTS}
        forecasts[k] = dict(case="PFG-" + k, tests=tests,
                            trace=digest([[inputs[k, t], results[k, t]] for t in TESTS]))
        if locations:
            forecasts[k].update(program=inputs[k, "both"], references=locations)
    return forecasts, inputs, results


def score(forecasts, results):
    stored = load("persuasion-principles", "results")
    amounts = {}
    records = {}
    for study, k, _ in donation_cases():
        if study not in amounts:
            amounts[study] = load(study, "amounts")
        records[k] = "G" if Decimal(amounts[study][k]) > 0 else "K"
    requests = []
    for (k, _), output in results.items():
        direction = dict(keys=output["keys"], combined=output["combined"])
        rival, = [a for a in output["keys"] if a != records[k]]
        requests.extend(dict(result=direction, position=None, recorded=a) for a in (records[k], rival))
    trials = lean(requests, "--score")
    grades = dict(zip(results, trials[::2], strict=True))
    flip = {"alignedOnly": "rivalOnly", "rivalOnly": "alignedOnly", "bothSides": "bothSides", "noAnchor": "noAnchor"}
    for actual, other in zip(grades.values(), trials[1::2], strict=True):
        require(flip[actual["recorded"]] == other["recorded"], "Changed answer check")
    scores = {}
    for k in forecasts:
        old = stored[k]["early"]
        require(all(results[k, "both"][f] == old[f] for f in ("baseline", "signals", "tests", "additional", "combined"))
                and grades[k, "both"]["recorded"] == old["recorded"], k + " archived reconstruction")
        scores[k] = dict(observed=records[k], tests={t: grades[k, t]["recorded"] for t in TESTS})
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create", action="store_true", help="First capture only")
    parser.add_argument("--case", help="Inspect a donation input and all four runs by source key")
    args = parser.parse_args()
    forecasts, inputs, results = forward()
    frozen("earlier.jsonl", lines(forecasts.values()), args.create)
    scores = score(forecasts, results)
    frozen("earlier-scores.jsonl", lines(dict(case="PFG-" + k, **s) for k, s in scores.items()), args.create)
    if args.case:
        k = args.case.removeprefix("PFG-")
        if k not in forecasts:
            parser.error("unknown development donation")
        print(json.dumps(dict(problem=f"pages/own/site/case-pfg-{k}.html#problem",
                              programs={t: inputs[k, t] for t in TESTS}, runs={t: results[k, t] for t in TESTS},
                              scores=scores[k]), indent=2))
    else:
        for t in TESTS:
            print(t, dict(Counter(r["tests"][t] for r in scores.values())))
        print(len(forecasts), "earlier programs", sum("program" in f for f in forecasts.values()), "with either clue")


if __name__ == "__main__":
    main()
