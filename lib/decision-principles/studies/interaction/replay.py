"""Compare fresh Lean output against frozen 1.6 predictions and the 1.7 study."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1]
sys.path.insert(0, str((LIB if (LIB/"pages").exists() else LIB.parents[1]) / "pages"))
import case_runs
from select_cases import select


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",",":")).encode()).hexdigest()


def summarize(rows):
    traces = [row["interaction"] for row in rows if row["interaction"]]
    totals = dict(cases=len(rows), applied=len(traces), skipped=len(rows)-len(traces),
                  access=Counter(t["state"] for t in traces), connection=Counter(t["basis"] for t in traces),
                  before_multiple=sum(len(t["before"])>1 for t in traces),
                  changed_if_available=sum(any(a["possible"] != b["possible"]
                      for a,b in zip(t["after"]["results"], t["ifAvailable"]["results"], strict=True))
                      for t in traces))
    for branch, key in [("after","actualAccess"),("ifAvailable","ifAvailable")]:
        totals[branch] = {}
        for row in rows:
            t = row["interaction"]
            if t is None:
                continue
            contact = t[branch]["results"][0]["possible"]
            for result, score in zip(t[branch]["results"],row["interactionScores"][key], strict=True):
                p = result["priority"]
                if p != score["priority"]:
                    raise ValueError("Comparison order changed")
                c = totals[branch].setdefault(p,Counter())
                options = result["possible"]
                c["multiple"] += len(options)>1
                c["excludes_record"] += "A" not in options
                c["changed_vs_old"] += options != t["before"]
                c["changed_vs_contact"] += options != contact
                c["contrast"] += score["distinguishes"]
                c["only_record_with_choice"] += score["distinguishes"] and score["fit"] == "single"
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Recompute the sample from original_hm.csv")
    parser.add_argument("--write", action="store_true", help="Save the new study outputs")
    args = parser.parse_args()
    for line in (HERE/"locks.sha256").read_text().splitlines():
        sha, name = line.split()
        if hashlib.sha256((LIB/name).read_bytes()).hexdigest() != sha:
            raise ValueError(f"Frozen file changed: {name}")
    cases = list(case_runs.cases(include_new=True))
    baseline = json.loads((HERE/"baseline.json").read_text())
    extra = case_runs.records(HERE/"new.psv")
    fresh = [(v[0],i) for i,v in extra.items() if v[0] != "control"]
    if len(baseline)!=100 or len(extra)!=22 or Counter(g for g,_ in fresh) != dict.fromkeys(["work","visit","event","call"],5):
        raise ValueError("Cohort changed")
    if args.csv and fresh != [(g,i) for g,i,_ in select(args.csv)]:
        raise ValueError("Sample mismatch")
    outputs = case_runs.run(c["request"] for c in cases)
    cohorts = {"original":[], "control":[], "fresh":[]}
    traces = []
    for case,row in zip(cases,outputs, strict=True):
        ident = row["source"]
        group = case["group"]
        if group == "original":
            old = {k:v for k,v in row.items() if k not in ("interaction","interactionScores")}
            if digest(old) != baseline.pop(ident):
                raise ValueError(f"Changed historical output: {ident}")
        cohorts[group if group in cohorts else "fresh"].append(row)
        if row["interaction"]:
            traces.append(dict(group=group, id=ident, trace=row["interaction"], scores=row["interactionScores"]))
    if baseline or len(traces)!=29:
        raise ValueError("Incomplete replay")
    totals = {k:summarize(rows) for k,rows in cohorts.items()}
    for name, content in [
        ("counts.json", json.dumps(totals,indent=2,sort_keys=True)+"\n"),
        ("traces.jsonl", "".join(json.dumps(t,sort_keys=True,separators=(",",":"))+"\n" for t in traces))
    ]:
        if args.write:
            (HERE/name).write_text(content)
        elif (HERE/name).read_text() != content:
            raise ValueError(f"Output differs from {name}")
    print("100 historical results identical. Checked 7 historical menus, 2 controls and 20 fresh cases.")


if __name__ == "__main__":
    main()
