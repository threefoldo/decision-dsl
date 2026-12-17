"""Replay effectiveness comparisons without passing choices into the reasoning rules."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"priority-transfer"
sys.path.insert(0,str(PREV))
import priority
from select_cases import check, digest, originals
from transfer import SWAP, LIB, LAKE, lean


def load(path):
    return json.loads(path.read_text())


def verify(root):
    for folder in (HERE,PREV):
        for line in (folder/"inputs.sha256").read_text().splitlines():
            sha,path = line.split()
            check(hashlib.sha256((folder/path).read_bytes()).hexdigest()==sha,path)
    earlier = load(PREV/"results.json")
    reviewed = {k for k,r in earlier.items() if r["run"]["forward"]["unranked"]["state"]=="conflict"}
    grid = defaultdict(dict)
    with (HERE/"effects.psv").open() as src:
        for row in csv.DictReader(src,delimiter="|"):
            k,g = row["key"],row["goal"]
            check(None not in row and all(row.values()) and g not in grid[k],k+" grid")
            grid[k][g] = row
    check(set(grid)==reviewed,"all pre-priority conflicts required")
    for k in grid:
        check(set(grid[k])=={g for g,_ in earlier[k]["input"]["problem"]["goals"]},k+" goals")
    if root:
        manifest = priority.read("sample") | priority.old.read("sample") | priority.old.read("extra")
        hashes = {k:digest(t) for k,t,*_ in originals(root) if k in reviewed}
        check(hashes=={k:manifest[k]["sha256"] for k in reviewed},"source drift")
    return earlier,grid


def request(row,base,grid):
    p = row["input"]["problem"]
    problem = {field:p[field] for field in ("plans","evidence","claims")}
    problem["goals"] = [g for g,_ in p["goals"]]
    routes = [[o["key"],o["routes"]] for o in base["base"]["factors"]["options"]]
    readings = [[dict(key=k,goal=g),grid[g][role]] for g in problem["goals"]
                for k,role in base["roles"].items()] if grid else None
    return dict(input=dict(problem=problem,routes=routes,readings=readings),observed=row["input"]["observed"])


def variants(t):
    i,obs = t["input"],t["observed"]
    p = i["problem"]
    plans = p["plans"]
    def update(problem=p,routes=i["routes"],readings=i["readings"],answer=obs):
        return dict(input=dict(problem=problem,routes=routes,readings=readings),observed=answer)
    rename = lambda x: dict(x,key=SWAP[x["key"]])
    shared = dict(p,plans=[dict(plan,participates=True) for plan in plans])
    empty = dict(p,goals=[],claims=[],evidence=dict(p["evidence"],signals=[]))
    reads = i["readings"]
    return [t,update(answer=SWAP[obs]),
            update(dict(p,plans=plans[::-1]),i["routes"][::-1],reads[::-1] if reads else None),
            update(dict(p,plans=list(map(rename,plans))),[[SWAP[k],rs] for k,rs in i["routes"]],
                   [[rename(l),b] for l,b in reads] if reads else None,SWAP[obs]),
            update(shared,[[k,i["routes"][0][1]] for k,_ in i["routes"]],
                   [[l,"planYes"] for l,_ in reads] if reads else None),
            update(empty,readings=[] if reads else None)]


def validate(k,runs,earlier):
    main,flip,reverse,rename,equal,empty = runs
    f = main["forward"]
    ref = f["reference"]
    check(ref["result"]==earlier["source"] and ref["reasons"]==earlier["reasons"]
          and ref["edges"]==earlier["edges"],k+" reference")
    check(len(f["changes"])==len(ref["effects"]),k+" sensitivity")
    check(f==flip["forward"] and flip["grade"]==dict(match="rival",rival="match",
          open="open",unreviewed="unreviewed")[main["grade"]],k+" answer")
    for changed,swap in [(reverse,False),(rename,True)]:
        other = changed["forward"]
        def keys(xs):
            return {SWAP[x] if swap else x for x in xs}
        check(changed["grade"]==main["grade"] and
              keys(ref["result"]["kept"])==set(other["reference"]["result"]["kept"]),k+" menu")
        for test in ("report","actorOnly"):
            if test in f:
                for field in ("possible","robust"):
                    check(keys(f[test][field])==set(other[test][field]),k+" "+test)
    for other in (equal,empty):
        g = other["forward"]
        check(g["reference"]["result"]["state"]=="noReason" and
              ("report" not in g or not g["report"]["robust"]),k+" controls")
    if "report" in f:
        for name in ("report","actorOnly"):
            test = f[name]
            check(test["worlds"] and (len(test["possible"])==1)==bool(test["robust"]),k+" worlds")
        check(set(f["report"]["possible"])<=set(f["actorOnly"]["possible"]),k+" subset")
        for key,sets in f["report"]["missing"]:
            for conditions in sets:
                results = [w["result"]["kept"] for w in f["report"]["worlds"]
                           if all(c in w["effects"] for c in conditions)]
                check(results and all(r==[key] for r in results),k+" witness")


def summarize(rows):
    totals = Counter()
    for k,row in rows.items():
        f = row["run"]["forward"]
        ref = f["reference"]["result"]
        totals["decisions"] += 1
        totals["testedLinks"] += len(f["changes"])
        totals["withGoals"] += bool(f["changes"])
        if ref["state"]=="single":
            changes = [w["result"]["kept"] for _,w in f["changes"] if w["result"]["kept"]!=ref["kept"]]
            totals["initialSingle"] += 1
            totals["noGoals" if not f["changes"] else "stable" if not changes else "reversed"
                   if any(len(x)==1 for x in changes) else "opens"] += 1
        if "report" in f:
            totals["reviewed"] += 1
            totals["worlds"] += len(f["report"]["worlds"])
            totals["actorOnlyRobust"] += bool(f["actorOnly"]["robust"])
            totals[row["run"]["grade"]] += 1
            totals["neitherCanWinAlone"] += not any(sets for _,sets in f["report"]["missing"])
    return dict(totals)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case")
    p.add_argument("--corpus",type=Path)
    p.add_argument("--save",action="store_true")
    args = p.parse_args()
    if args.save and (not args.corpus or args.case):
        p.error("Save only a complete source-checked run")
    earlier,grid = verify(args.corpus)
    cases,choices,claims,shared,selected = priority.inputs()
    keys = [k for k in earlier if not args.case or k==args.case]
    check(keys,"Unknown case")
    frozen = load(priority.OLD/"results.json")
    subprocess.run([LAKE,"build","DecisionPrinciples.V1"],cwd=LIB,check=True)
    subprocess.run([LAKE,"env","lean",str(HERE/"Check.lean")],cwd=LIB,check=True)
    previous = priority.replay(keys,cases,choices,claims,shared,selected,frozen)
    check(previous=={k:earlier[k] for k in keys},"earlier run drift")
    requests = [v for k in keys for v in variants(request(previous[k],frozen.get(k)
                or previous[k]["comparison"],grid.get(k)))]
    changes = [k for k in keys if k in shared]
    for k in changes:
        base = previous[k]["comparison"]
        requests.append(request(previous[k],dict(base,base=previous[k]["shared"]["base"]),None))
    runs = lean(HERE/"Run.lean",requests)
    rows = {}
    for i,k in enumerate(keys):
        j = 6*i
        validate(k,runs[j:j+6],previous[k]["run"]["forward"])
        rows[k] = dict(trial=requests[j],run=runs[j],criteria=grid.get(k,{}))
    for k,run in zip(changes,runs[6*len(keys):],strict=True):
        ref = run["forward"]["reference"]
        check(ref["result"]==previous[k]["shared"]["run"]["forward"]["source"],k+" shared route")
        check(any(ref==w for _,w in rows[k]["run"]["forward"]["changes"]),k+" changed link")
    if args.case:
        k = args.case
        check(rows[k]==load(HERE/"results.json")[k],"case drift")
        print(json.dumps(dict(problem=cases[k],priority=previous[k],effectiveness=rows[k]),indent=2))
        return
    report = summarize(rows)
    for name,obj in [("results",rows),("counts",report)]:
        path = HERE/(name+".json")
        if args.save:
            with path.open("x") as dest:
                json.dump(obj,dest,sort_keys=True,indent=2 if name=="counts" else None)
                dest.write("\n")
        check(obj==load(path),name+" drift")
    print(report)


if __name__=="__main__":
    main()
