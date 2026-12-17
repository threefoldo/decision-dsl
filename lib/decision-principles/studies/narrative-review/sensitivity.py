"""Challenge source-dependent codes on the eleven pilot cases. No model calls."""
import argparse
from collections import Counter
import csv
import json

from cohort import HERE, PREV, audit, capture, check, file_hash, read
import pilot


def revisions(rows):
    original = audit.read("factors")
    with (PREV/"reader-form.psv").open() as f:
        expected = [r["key"] for r in csv.DictReader(f,delimiter="|")]
    check(list(rows)==expected, "review selection")
    changes = {}
    for k,r in rows.items():
        base = original[k]
        changes[k,"original"] = base
        narrow = base.copy()
        for feature in pilot.codes(r["drop"]):
            field, _, value = feature.partition(".")
            check(field in ("cues","stated","signals","oneRoutes","twoRoutes"), k)
            if value:
                before = pilot.codes(narrow[field])
                check(value in before and len(before)>1,k)
                narrow[field] = ",".join(x for x in before if x!=value)
            else:
                narrow[field] = "?" if field.endswith("Routes") else "-"
                if field=="signals":
                    narrow["proposal"] = "0"
        changes[k,"narrow"] = narrow
        if r["add"] != "-":
            # Parallel challenge on the original coding. This possibility
            # is authored and never receives source evidence credit.
            field = {"1":"oneRoutes","2":"twoRoutes"}[r["option"]]
            other = "oneRoutes" if field=="twoRoutes" else "twoRoutes"
            before = pilot.codes(base[field])
            check(r["add"] in pilot.codes(base[other]) and r["add"] not in before,k)
            changes[k,"shared"] = dict(base, **{field:",".join(before+[r["add"]])})
    return changes


def run(create=False):
    audit.hashes(HERE/"sensitivity-inputs.sha256")
    for name in ("selection","results","coding","protocol","forward","answers"):
        audit.hashes(PREV/(name+".sha256"))
    for line in (pilot.ENGINE/"sources.sha256").read_text().splitlines():
        sha,name = line.split()
        check(file_hash(pilot.ROOT/name)==sha,name)
    rows = read("sensitivity")
    sample, cases = audit.read("sample"), audit.read("cases")
    for k,r in rows.items():
        avail = [audit.locations(r[col],int(sample[k]["lines"])) for col in ("accessOne","accessTwo")]
        check(all(avail)==(cases[k]["access"]=="confirmed"), k+" access")
    models = revisions(rows)
    names = {idx:"/".join(idx) for idx in models}
    inputs = {name:sample[idx[0]] for idx,name in names.items()}
    predictions = pilot.predict(inputs,{name:models[idx] for idx,name in names.items()},None)
    traces = {idx:predictions[name] for idx,name in names.items()}
    previous = json.loads((PREV/"forward.json").read_text())
    check(all(traces[k,"original"]==previous[k] for k in rows), "pilot prediction")
    # These development decisions were already public. The new forecast
    # still has no answer argument. The original score file opens only now.
    answers = audit.read("choices")
    checks = pilot.evaluate(predictions,{name:answers[idx[0]] for idx,name in names.items()},None)
    scores = {idx:checks[name] for idx,name in names.items()}
    old_scores = json.loads((PREV/"scores.json").read_text())
    check(all(scores[k,"original"]==old_scores[k] for k in rows), "pilot scores")
    out = {k:{} for k in rows}
    for idx,t in traces.items():
        k,version = idx
        out[k][version] = dict(factors=t["factors"], problem=t["problem"],
                               forecast=t["tests"]["original"], score=scores[idx])
    capture("sensitivity.json",(json.dumps(out,sort_keys=True,indent=2)+"\n").encode(),create)
    return out


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--create",action="store_true")
    p.add_argument("--case")
    args = p.parse_args()
    result = run(args.create)
    if args.case:
        print(json.dumps(result[args.case],indent=2))
    else:
        for name in ("original","narrow","shared"):
            print(name,Counter((r[name]["score"]["fit"],r[name]["score"]["grade"]) for r in result.values() if name in r))
