"""Follow later consequences of the immediate effects reviewed in run 4."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"effectiveness"
sys.path.insert(0,str(PREV))
import replay as prior
from transfer import LAKE, LIB, SWAP, check, lean


def verify():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        sha,path = line.split()
        check(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==sha,path)
    old = prior.load(PREV/"results.json")
    rows = {k:r for k,r in old.items() if r["criteria"]}
    eligible = {(k,l["goal"]) for k,r in rows.items() for l,b in r["trial"]["input"]["readings"]
                if b in {"planYes","planNo","expectsYes","expectsNo"}}
    with (HERE/"tests.psv").open() as src:
        tests = list(csv.DictReader(src,delimiter="|"))
    check(len(eligible)==len(tests) and eligible=={(r["key"],r["goal"]) for r in tests},"eligibility drift")
    check(all(None not in row and all(row.values()) for row in tests),"missing criterion")
    return rows,tests


def requests(base,test):
    spec = {k:test[k] for k in ("goal","start","target")}
    for trial in prior.variants(base)[:4]:
        x = trial["input"]
        yield dict(input=dict(problem=x["problem"],readings=x["readings"],test=spec),observed=trial["observed"])
    x = base["input"]
    p = dict(x["problem"],evidence=dict(x["problem"]["evidence"],signals=[]),claims=[])
    equal = dict(p,plans=[dict(plan,participates=True) for plan in p["plans"]])
    for basis in ("planYes","unknown"):
        readings = [[l,basis] for l,b in x["readings"]]
        yield dict(input=dict(problem=equal,readings=readings,test=spec),observed=base["observed"])


def validate(k,batch,reference):
    main,flip,reverse,rename,equal,unknown = batch
    f = main["forward"]
    check(f==flip["forward"] and flip["grade"]==dict(open="open",match="rival",rival="match")[main["grade"]],k+" choice")
    check(f["direct"]["possible"]==reference["possible"] and f["direct"]["robust"]==reference["robust"],k+" identity")
    check(len(f["steps"])==len(f["broken"])>=2,k+" path")
    check(set(f["direct"]["possible"])<=set(f["routeOnly"]["possible"])<=set(f["full"]["possible"]),k+" monotonicity")
    for alt,swap in ((reverse,False),(rename,True)):
        check(main["grade"]==alt["grade"] and alt["forward"]["steps"]==f["steps"],k+" rename")
        for field in ("direct","routeOnly","full"):
            for measure in ("possible","exclusive","robust"):
                expected = {SWAP[key] if swap else key for key in f[field][measure]}
                check(expected==set(alt["forward"][field][measure]),k+" order")
    check(not equal["forward"]["routeOnly"]["exclusive"],k+" identical actions")
    check(all(v["grade"]=="open" for v in (unknown,equal)),k+" controls")
    check({a for a,w in f["missing"] if w}==set(f["full"]["exclusive"]),k+" missing")
    for _,sets in f["via"]:
        for conditions in sets:
            check({l["bridge"]["condition"] for l,b in conditions if b and "bridge" in l}==
                  {step["requires"] for step in f["steps"]},k+" missing step")


def run(rows,tests):
    trials = [v for t in tests for v in requests(rows[t["key"]]["trial"],t)]
    outputs = lean(HERE/"Run.lean",trials)
    result = {k:[] for k in rows}
    for i,test in enumerate(tests):
        k,j = test["key"],6*i
        validate(k,outputs[j:j+6],rows[k]["run"]["forward"]["report"])
        result[k].append(dict(criterion=test["criterion"],trial=trials[j],run=outputs[j]))
    return result


def counts(results):
    rows = [r for tests in results.values() for r in tests]
    traces = [r["run"]["forward"] for r in rows]
    return dict(screened=len(results),cases=sum(bool(v) for v in results.values()),tests=len(rows),
                steps=sum(len(f["steps"]) for f in traces),
                reuse=dict(Counter(s["requires"] for f in traces for s in f["steps"])),
                combinations=sum(2**len(f["unknown"]) for f in traces),
                directRobust=sum(bool(f["direct"]["robust"]) for f in traces),
                routeRobust=sum(bool(f["routeOnly"]["robust"]) for f in traces),
                fullRobust=sum(bool(f["full"]["robust"]) for f in traces),
                via=dict(Counter("both" if len(keys)==2 else "neither" if not keys else
                    "recorded" if r["trial"]["observed"] in keys else "rival"
                    for r in rows for keys in [[key for key,sets in r["run"]["forward"]["via"] if sets]])),
                grade=dict(Counter(r["run"]["grade"] for r in rows)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case")
    p.add_argument("--corpus",type=Path)
    p.add_argument("--save",action="store_true")
    args = p.parse_args()
    if args.save and (not args.corpus or args.case):
        p.error("Save only a complete source-checked run")
    old,tests = verify()
    if args.case:
        check(args.case in old,"Select a case from the eleven detailed reviews")
        old = {args.case:old[args.case]}
        tests = [t for t in tests if t["key"]==args.case]
    cmd = [sys.executable,str(PREV/"replay.py")]
    if args.corpus:
        cmd.extend(["--corpus",str(args.corpus)])
    if args.case:
        cmd.extend(["--case",args.case])
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
    subprocess.run([LAKE,"env","lean",str(HERE/"Check.lean")],cwd=LIB,check=True)
    results = run(old,tests)
    if args.case:
        k = args.case
        check(results[k]==prior.load(HERE/"results.json")[k],"case drift")
        print(json.dumps(dict(problem=prior.priority.inputs()[0][k],immediate=old[k],tests=results[k]),indent=2))
        return
    report = counts(results)
    for name,obj in [("results",results),("counts",report)]:
        path = HERE/(name+".json")
        if args.save:
            with path.open("x") as dest:
                json.dump(obj,dest,sort_keys=True,indent=2 if name=="counts" else None)
                dest.write("\n")
        check(obj==prior.load(path),name+" drift")
    print(report)


if __name__=="__main__":
    main()
