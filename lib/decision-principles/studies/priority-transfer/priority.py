"""Replay both independent Lean tests and pass their factors to the priority comparison."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

from select_priority import HERE, OLD, check, sample
import transfer as old


def read(name):
    with (HERE/(name+".psv")).open() as src:
        rows = list(csv.DictReader(src,delimiter="|"))
    out = {r["key"]:r for r in rows}
    check(len(rows)==len(out) and all(None not in r and all(r.values()) for r in rows),name)
    return out


def inputs():
    earlier,cases,choices,_ = old.verify()
    selected,added,answers,omitted,claims,shared = map(read,
        ["sample","cases","choices","review","claims","shared"])
    check(added.keys()==answers.keys() and not added.keys() & omitted.keys() and
          added.keys() | omitted.keys()==selected.keys(),"incomplete review")
    check(claims.keys() <= added.keys() and shared.keys() <= added.keys(),"unlinked evidence")
    with gzip.open(OLD/"inventory.psv.gz","rt") as src:
        inv = {r["key"]:r for r in csv.DictReader(src,delimiter="|") if r["key"] in earlier or r["key"] in selected}
    groups = set()
    for key in [*earlier,*selected]:
        row = inv[key]
        check(row["group"] not in groups and row["split"]=="development",key+" overlap")
        if key in selected:
            check(row["group"]==selected[key]["group"],key+" group")
        groups.add(row["group"])
    return cases|added,choices|answers,claims,shared,selected


def shared_pair(case,choice,change):
    field = {"act":"actRoutes","alternative":"otherRoutes"}[change["role"]]
    check(change["route"] not in old.codes(case[field]),case["key"]+" duplicate route")
    return old.variants(dict(case,**{field:case[field]+","+change["route"]}),choice)[0]


def request(pair,base,claim):
    trial,factors = pair
    claims = [{x:claim[x] for x in ("kind","first","second")}] if claim else []
    p = dict(trial["problem"],stated=factors["factors"]["stated"],
             goals=base["forward"]["goals"],claims=claims)
    return dict(problem=p,observed=trial["observed"])


def validate(k,runs):
    row,flip,reverse,rename,equal,empty = runs
    f = row["forward"]
    check(flip["forward"]==f and flip["grade"]=={"open":"open","match":"rival","rival":"match",
          "invalid":"invalid"}[row["grade"]],k+" answer")
    check(reverse["grade"]==rename["grade"]==row["grade"],k+" grade")
    for test in ("unranked","source","reverse","statedFirst","routineFirst"):
        original = f[test]
        for changed,swap in [(reverse,False),(rename,True)]:
            altered = changed["forward"][test]
            expected = [old.SWAP[x] if swap else x for x in original["kept"]]
            check(set(expected)==set(altered["kept"]) and altered["state"]==original["state"]
                  and set(altered["first"])==set(original["first"]),k+" "+test)
    for control in (equal,empty):
        check(control["forward"]["source"]["state"]=="noReason" and control["grade"]=="open",k+" control")


def summarize(rows):
    def stats(keys):
        return dict(n=len(keys),grade=dict(Counter(rows[k]["run"]["grade"] for k in keys)),
            **{field:dict(Counter(rows[k]["run"]["forward"][field]["state"] for k in keys))
               for field in ("unranked","source")},
            changes=[k for k in keys if rows[k]["run"]["forward"]["edges"]])
    return {s:stats([k for k,row in rows.items() if row["cohort"]==s]) for s in ("earlier","new")}


def replay(keys,cases,choices,claims,shared,selected,previous):
    pairs = [v for k in keys for v in old.variants(cases[k],choices[k])]
    changes = [k for k in keys if k in shared]
    pairs.extend(shared_pair(cases[k],choices[k],shared[k]) for k in changes)
    tests = old.lean(OLD/"Run.lean",[t for t,b in pairs])
    bases = old.lean(old.PAGES/"CaseTrace.lean",[b for t,b in pairs],"--score")
    requests = [request(p,b,claims.get(p[1]["factors"]["source"])) for p,b in zip(pairs,bases,strict=True)]
    runs = old.lean(HERE/"Run.lean",requests)
    results = {}
    for i,k in enumerate(keys):
        j = 6*i
        old.validate(k,tests[j:j+6],bases[j:j+6])
        validate(k,runs[j:j+6])
        trial,base = pairs[j]
        comparison = dict(key=k,menu=cases[k]["menu"],roles=old.forward(cases[k])[0],
                          trial=trial,base=base,baseline=bases[j],result=tests[j])
        if k in previous:
            check(previous[k]==dict(previous[k],**comparison),k+" frozen result changed")
        else:
            comparison.update(stage="priority",topic=selected[k]["topic"])
        row = dict(cohort="earlier" if k in previous else "new",input=requests[j],run=runs[j],
                   claim=claims.get(k))
        if k not in previous:
            row["comparison"] = comparison
        if k in shared:
            a = len(keys)*6+changes.index(k)
            row["shared"] = dict(change=shared[k],base=pairs[a][1],baseline=bases[a],input=requests[a],run=runs[a])
        results[k] = row
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case")
    p.add_argument("--save",action="store_true")
    p.add_argument("--corpus",type=Path)
    args = p.parse_args()
    if args.save and (not args.corpus or args.case):
        p.error("Save only a complete source-checked run")
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        sha,path = line.split()
        check(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==sha,path)
    cases,choices,claims,shared,selected = inputs()
    if args.corpus:
        sample(args.corpus)
    previous = json.loads((OLD/"results.json").read_text())
    check(set(previous)==cases.keys()-selected.keys(),"previous keys")
    keys = [k for k in cases if not args.case or args.case==k]
    check(keys,"Unknown case")
    subprocess.run([old.LAKE,"build","DecisionPrinciples.V1"],cwd=old.LIB,check=True)
    rows = replay(keys,cases,choices,claims,shared,selected,previous)
    if args.case:
        k = args.case
        check(rows[k]==json.loads((HERE/"results.json").read_text())[k],"case drift")
        print(json.dumps(dict(problem=cases[k],previous=previous.get(k),priority=rows[k]),indent=2))
        return
    report = summarize(rows)
    for name,obj in [("results",rows),("counts",report)]:
        path = HERE/(name+".json")
        if args.save:
            with path.open("x") as dest:
                json.dump(obj,dest,sort_keys=True,indent=2 if name=="counts" else None)
                dest.write("\n")
        check(obj==json.loads(path.read_text()),name+" drift")
    print(report)


if __name__=="__main__":
    main()
