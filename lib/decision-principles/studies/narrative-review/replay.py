"""Replay the frozen development round, including the line test and pilot sensitivity checks."""
import argparse
from collections import Counter
import csv
from datetime import datetime
import json
from pathlib import Path

from cohort import HERE, audit, check, read
import comparison
import forward
import pilot
import sensitivity


def inspect_rows(sample, review, cases, access, answers):
    check(list(review) == list(sample), "Review coverage")
    check(list(cases) == [k for k, r in review.items() if r["status"] in ("reported", "pending")],
          "Pair coverage")
    check(list(answers) == [k for k, r in review.items() if r["status"] == "reported"], "Answer coverage")
    for k, r in review.items():
        lines = audit.locations(r["lines"], int(sample[k]["lines"]))
        check(lines and r["status"] in ("reported", "pending", "noActor", "noPair", "otherActor",
                                       "forced", "many"), k + " review")
        if k in cases:
            check({int(cases[k][f]) for f in ("first", "second")} <= set(lines), k + " action lines")
        if k in answers:
            a = answers[k]
            check(a["position"] in ("1", "2") and int(a["line"]) in lines, k + " answer")
            field = "accessOne" if a["position"] == "1" else "accessTwo"
            check(access[k][field] != "-", k + " no reference for taken option")


def durations():
    with (HERE / "time.psv").open() as f:
        timings = list(csv.DictReader(f, delimiter="|"))
    check([r["prefix"] for r in timings] == list("ERA"), "Missing time interval")
    out = {}
    end = None
    for r in timings:
        start, stop = [datetime.strptime(r[name], "%Y-%m-%dT%H:%M:%SZ") for name in ("startUTC", "endUTC")]
        check(stop > start and (end is None or end <= start), "Invalid or overlapping time interval")
        out[r["prefix"]] = int((stop - start).total_seconds())
        end = stop
    return out


def unique_sets(keys, answers, scores):
    # Compare mention order on exactly the rows on which each test points one way.
    out = {}
    for method, field, hit, miss in (("goals", "fit", "single", "contrary"),
                                      ("standards", "grade", "alignedOnly", "rivalOnly")):
        subset = [k for k in keys if k in scores and scores[k][field] in (hit, miss)]
        first = sum(answers[k]["position"] == "1" for k in subset)
        out[method] = dict(keys=subset, n=len(subset), matches=sum(scores[k][field] == hit for k in subset),
                           first=first, second=len(subset) - first)
    return out


def study_summary(sample, review, cases, answers, predictions, scores):
    scope = read("scope")
    check(scope.keys() <= answers.keys(), "Scope exclusion outside reported choices")
    groups = {"all": list(sample)}
    groups.update({p: [k for k in sample if k.startswith(p)] for p in "ERA"})
    for screen in ("original", "added"):
        groups[screen] = [k for k in sample if (sample[k]["screen"] == "original") == (screen == "original")]
    groups["withoutRatings"] = [k for k in sample if k not in scope or scope[k]["class"] != "rating"]
    groups["withoutOmission"] = [k for k in sample if k not in scope or scope[k]["class"] != "omission"]
    groups["withoutBoth"] = [k for k in sample if k not in scope]
    result = {}
    for name, keys in groups.items():
        sub = {k: sample[k] for k in keys}
        counts = pilot.summary(sub, review, cases, answers, predictions, scores)["all"]["all"]
        counts["excluded"] = len(keys) - counts["comparisons"]
        counts["unique"] = unique_sets(keys, answers, scores)
        for access in ("confirmed", "unknown"):
            subset = [k for k in keys if k in answers and cases[k]["access"] == access]
            part = counts[access]
            part["unique"] = unique_sets(subset, answers, scores)
            part["withoutGoal"] = sum(not predictions[k]["tests"]["original"]["goals"]["goals"]
                                      for k in subset)
        pending = [k for k in keys if k in cases and k not in answers]
        counts["pending"] = dict(n=len(pending),
                                 goalSingle=[k for k in pending if len(predictions[k]["tests"]["original"]
                                                                       ["goals"]["kept"]) == 1],
                                 standardSingle=[k for k in pending if len(predictions[k]["tests"]["original"]
                                                                           ["standards"]["directions"]) == 1])
        check(counts["completed"]["n"] + len(pending) + counts["excluded"] == len(keys), "Denominator")
        result[name] = counts
    return result


def run(corpus=None, create=False):
    audit.hashes(HERE / "protocol.sha256")
    sample, texts, cases, factors, access, predictions = forward.run(corpus)
    for name in ("forward", "answers", "sensitivity"):
        audit.hashes(HERE / (name + ".sha256"))
    # The same verified forecasts serve the actual answers and the changed-answer control.
    review, answers = read("review"), read("choices")
    inspect_rows(sample, review, cases, access, answers)
    scores = pilot.evaluate(predictions, answers, None)
    check(list(scores) == list(answers), "Unobserved or missing score")
    by_key, readings = comparison.compare(sample, cases, factors, answers, texts)
    sensitivity.run()
    with (HERE / "remaining.psv").open() as f:
        queue = Counter(r["family"] for r in csv.DictReader(f, delimiter="|"))
    summary = dict(study=study_summary(sample, review, cases, answers, predictions, scores),
                   primarySeconds=durations(), readings=readings, remaining=dict(queue))
    forward.save("scores", scores, create)
    forward.save("comparisons", by_key, create)
    forward.save("summary", summary, create)
    if not create:
        audit.hashes(HERE / "results.sha256")
    records = {k: dict(source=sample[k], review=review[k], case=cases.get(k), access=access.get(k),
                       forward=predictions.get(k), choice=answers.get(k), score=scores.get(k),
                       references=by_key[k]) for k in sample}
    return records, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", help="Display one record after verifying all cases")
    parser.add_argument("--corpus", type=Path, help="Also check the local sources and prompt hashes")
    parser.add_argument("--create", action="store_true", help="Initial scoring only, refuses overwrite")
    args = parser.parse_args()
    records, summary = run(args.corpus, args.create)
    if args.case:
        if args.case not in records:
            parser.error("Unknown development key")
        print(json.dumps(records[args.case], indent=2))
    else:
        print(json.dumps(summary["study"]["all"], indent=2))
        print("Reader change qualifies for further testing:", summary["readings"]["candidate"])
        print(len(records), "records checked including the unscored cases")


if __name__ == "__main__":
    main()
