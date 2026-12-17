"""Post-comparison source checks. The primary scores and advancement criteria stay fixed."""
import argparse
from collections import Counter
import json

from cohort import HERE, audit, check, read
from forward import save
import pilot


def alignment(rows, comparisons, cases, choices):
    check(list(rows) == list(cases), "Coverage of action references")
    counts = {}
    for mode in ("original", "repeat"):
        for k, r in rows.items():
            output = comparisons[k]["1703"][mode]
            refs = output["refs"]
            if refs is None:
                allowed = {"invalid"}
            elif not refs[0]:
                allowed = {"none"}
            elif output["match"]["pair"]:
                allowed = {"exact"}
            else:
                allowed = {"covered", "part", "other"}
            check(r[mode] in allowed, k + " line inspection")
        parts = {}
        for name, keys in (("pairs", cases), ("reported", choices)):
            covered = [k for k in keys if rows[k][mode] in ("exact", "covered")]
            joint = [k for k in covered if all(comparisons[k]["1703"][mode]["match"][f]
                                             for f in ("completion", "purpose"))]
            parts[name] = dict(counts=dict(Counter(rows[k][mode] for k in keys)), both=covered,
                               alsoCompletionAndPurpose=joint)
        counts[mode] = parts
    return counts


def changes(data, factors, scored):
    cases = {k for k, v in scored.items()
             if v["fit"] != "open" or v["grade"] in ("alignedOnly", "rivalOnly")}
    check({r["key"] for r in data} == cases, "Cover every distinct direction on reported choices")
    variants = {k + "/original": factors[k] for k in sorted(cases)}
    for r in data:
        k, field, replacement = r["key"], r["field"], r["replacement"]
        name = k + "/" + r["id"]
        check(name not in variants and all(r.values()), name)
        old = factors[k][field]
        if r["kind"] == "assumed":
            check(field in ("oneRoutes", "twoRoutes"), name + " route")
            other = "twoRoutes" if field == "oneRoutes" else "oneRoutes"
            check(set(pilot.codes(replacement)) == set(pilot.codes(old) + pilot.codes(factors[k][other])),
                  name + " shared route")
        else:
            check(r["kind"] == "narrow" and
                  (field, old, replacement) in {("cues", "priorTaste", "-"), ("cues", "recipientTaste", "-"),
                                               ("oneRoutes", "tailoredOffer", "?"), ("signals", "routine", "priorAct")},
                  name + " single change")
        variants[name] = dict(factors[k], **{field: replacement})
    return variants


def run(create=False):
    import csv
    for name in ("inspection-inputs", "results", "forward", "coding", "answers"):
        audit.hashes(HERE / (name + ".sha256"))
    for line in (pilot.ENGINE / "sources.sha256").read_text().splitlines():
        sha, path = line.split()
        check(pilot.file_hash(pilot.ROOT / path) == sha, path)
    sample, cases, factors, answers = map(read, ("sample", "cases", "factors", "choices"))
    predictions, scores, comparisons = [json.loads((HERE / (n + ".json")).read_text())
                                       for n in ("forward", "scores", "comparisons")]
    audit_results = alignment(read("alignment"), comparisons, cases, answers)
    with (HERE / "challenges.psv").open() as f:
        rows = list(csv.DictReader(f, delimiter="|"))
    variants = changes(rows, factors, scores)
    keys = {name: name.split("/")[0] for name in variants}
    forecast = pilot.predict({name: sample[k] for name, k in keys.items()}, variants, None)
    fit = pilot.evaluate(forecast, {name: answers[k] for name, k in keys.items()}, None)
    output = {}
    for name, k in keys.items():
        _, label = name.split("/")
        v = forecast[name]
        if label == "original":
            check(v == predictions[k] and fit[name] == scores[k], k + " original")
        output.setdefault(k, {})[label] = dict(factors=v["factors"], problem=v["problem"],
                                                forecast=v["tests"]["original"], score=fit[name])
    result = dict(alignment=audit_results, tests=output)
    save("inspection", result, create)
    if not create:
        audit.hashes(HERE / "inspection.sha256")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create", action="store_true")
    parser.add_argument("--case")
    args = parser.parse_args()
    results = run(args.create)
    print(json.dumps(results["tests"][args.case] if args.case else results["alignment"], indent=2))
