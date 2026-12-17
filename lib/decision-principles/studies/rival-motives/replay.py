"""Compare rival aims on local decisions and on separate hypothetical menus."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"standards-transfer"
sys.path.insert(0,str(OLD))
from transfer import check, lean, PAGES, LIB, LAKE, SWAP, codes
from select_cases import originals, digest


def read(name):
    with (HERE/(name+".psv")).open() as src:
        rows = list(csv.DictReader(src,delimiter="|"))
    check(all(None not in r and all(r.values()) for r in rows),name)
    return rows


def unique(name,field="key"):
    rows = read(name)
    indexed = {r[field]:r for r in rows}
    check(len(indexed)==len(rows),name+" duplicate")
    return indexed


def verify(cases,root):
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        sha,path = line.split()
        check(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==sha,path)
    excluded = set(unique("review","source"))
    selected = {r["source"] for r in cases.values()}
    manifest = unique("sources","source")
    check(selected|excluded==set(manifest) and not selected & excluded,"source coverage")
    with gzip.open(OLD/"inventory.psv.gz","rt") as f:
        inv = {r["key"]:r for r in csv.DictReader(f,delimiter="|")}
    used = {r["group"] for r in inv.values() if r["sample"]!="-"}
    for p in [OLD/"extra.psv",HERE.parent/"priority-transfer/sample.psv"]:
        with p.open() as src:
            used.update(inv[r["key"]]["group"] for r in csv.DictReader(src,delimiter="|"))
    groups = set()
    for k,r in manifest.items():
        entry = inv[k]
        check(r["split"]==entry["split"] and entry["split"] in ("seen","development"),k+" split")
        check(entry["group"] not in (used|groups),k+" used group")
        groups.add(entry["group"])
    if root:
        fatigue = re.compile(r"\b(tired|exhausted|fatigued|worn out|drained)\b",re.I)
        outing = re.compile(r"\b(?:stay(?:ed|ing)? (?:at )?home|go(?:ing)? out|go(?:ing)? to (?:a |the )?party|went home|invited|didn.t (?:want to )?go|cancel(?:l?ed)?)\b",re.I)
        hits,seen = set(),set()
        for k,text,*_ in originals(root):
            if k in manifest:
                check(digest(text)==manifest[k]["sha256"],k+" source")
                seen.add(k)
            if (k.startswith("H") and inv[k]["split"]=="development" and inv[k]["group"] not in used
                    and fatigue.search(text) and outing.search(text)):
                hits.add(k)
        check(seen==set(manifest) and hits=={k for k,r in manifest.items() if k.startswith("H")
              and r["split"]=="development"},"selection drift")


def plan(row,key,suffix=""):
    flag = lambda s: {"?":None,"1":True,"0":False}[row.get(s+suffix,"?")]
    ch = row["channel"+suffix]
    return dict(key=key,available=True if suffix else flag("available"),
                channel=None if ch=="?" else ch,
                **{f:flag(f) for f in ("alone","focal","pause","promise","across","candid")})


def baseline(c,ps,answer):
    k = c["key"]
    old = [dict(key=p["key"],channel=p["channel"],available=p["available"],
                minutes=None,effort=None,distanceKm=None) for p in ps]
    opts = [dict(key=p["key"],routes=codes(c["routes"+p["key"]]),pressure=None) for p in ps]
    factors = dict(source=k,evidenceRef=c["source"]+"/account",cues=codes(c["cues"]),stated=codes(c["stated"]),
                   signal=None,basis="assumed",signalRef="",pressureRef="",options=opts,
                   interaction=dict(activity="noTask",limitMinutes=None,limitKm=None,plans=old))
    return dict(factors=factors,observed=answer)


def variants(plans,cs,answer):
    def trial(ps,clues=cs,obs=answer):
        return dict(problem=dict(plans=ps,clues=clues),observed=obs)
    return [trial(plans),trial(plans,obs=SWAP[answer]),trial(plans[::-1]),
            trial([dict(p,key=SWAP[p["key"]]) for p in plans],obs=SWAP[answer]),
            trial([dict(plans[0],key=p["key"],available=True) for p in plans]),
            trial(plans,[]),trial(plans,[dict(c,basis="later") for c in cs]),
            trial([dict(plans[0],available=False),plans[1]])]


def validate(k,runs):
    orig,flip,rev,rename,same,empty,late,blocked = runs
    f = orig["forward"]
    check(f==flip["forward"],k+" leakage")
    for name in ("grade","ifAvailable","contextOnly"):
        check(flip[name]=={"match":"rival","rival":"match","open":"open"}[orig[name]],k+" score")
        check(rev[name]==rename[name]==orig[name],k+" menu")
    rows = lambda x: x["forward"]["analysis"]["predictions"]
    for r,s,t,u,v in zip(*map(rows,[orig,rev,rename,same,empty]),strict=True):
        check(r["kept"][::-1]==s["kept"] and [SWAP[x] for x in r["kept"]]==t["kept"],k+" ordering")
        check(u["kept"]==["A","B"] and v["kept"]==r["kept"],k+" control")
    check(all(r["ifAvailable"]=="open" and r["grade"]=="open" for r in (empty,late,blocked,same)),k+" evidence")


def summarize(rows,probes):
    core = probes["core"]
    return dict(n=len(rows),states=dict(Counter(r["run"]["forward"]["analysis"]["evidence"]["state"] for r in rows.values())),
        **{name:dict(Counter(r["run"][name] for r in rows.values())) for name in ("grade","contextOnly","ifAvailable")},
        sameChoice=sum(len(dict(r["run"]["forward"]["sameChoice"])[r["trial"]["observed"]])>1 for r in rows.values()),
        opposite=sum(bool(p["opposite"]) for p in core),
        oneSided=sum(not p["opposite"] and bool(p["oneSided"]) for p in core))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--corpus",type=Path)
    p.add_argument("--case")
    p.add_argument("--save",action="store_true")
    args = p.parse_args()
    if args.save and (not args.corpus or args.case):
        p.error("Save a complete source-checked run")
    cases,answers = unique("cases"),unique("answers")
    verify(cases,args.corpus)
    plans,clues = defaultdict(list),defaultdict(list)
    for r in read("plans"):
        plans[r["key"]].append(plan(r,r["option"]))
    for r in read("clues"):
        clues[r["key"]].append(r)
    check(cases.keys()==plans.keys()==answers.keys()==clues.keys(),"case drift")
    keys = [k for k in cases if not args.case or k==args.case]
    check(keys,"Unknown case")
    subprocess.run([LAKE,"build","DecisionPrinciples.V1"],cwd=LIB,check=True)
    subprocess.run([LAKE,"env","lean",str(HERE/"Check.lean")],cwd=LIB,check=True)
    base,tests = [],[]
    for k in keys:
        check([x["key"] for x in plans[k]]==["A","B"],k+" options")
        answer = answers[k]["observed"]
        cs = [dict(fact=c["fact"],basis=c["basis"]) for c in clues[k]]
        base.append(baseline(cases[k],plans[k],answer))
        tests.extend(variants(plans[k],cs,answer))
    goals = lean(PAGES/"CaseTrace.lean",base,"--score")
    channels = lean(PAGES/"CaseTrace.lean",base)
    runs = lean(HERE/"Run.lean",tests)
    catalog = unique("probes","id")
    menus = [dict(name=key,plans=[plan(row,x,x) for x in "XY"]) for key,row in catalog.items()]
    probe = lean(HERE/"Run.lean",[menus],"--probes")[0]
    results = {}
    for i,k in enumerate(keys):
        j = 8*i
        validate(k,runs[j:j+8])
        results[k] = dict(case=cases[k],clues=clues[k],base=base[i],goals=goals[i],channel=channels[i]["interaction"],
                          trial=tests[j],run=runs[j])
    if args.case:
        check(results[args.case]==json.loads((HERE/"results.json").read_text())[args.case],"case drift")
        check(probe==json.loads((HERE/"diagnostics.json").read_text()),"probe drift")
        print(json.dumps(dict(case=results[args.case],probes=probe),indent=2))
        return
    report = summarize(results,probe)
    for name,obj in [("results",results),("diagnostics",probe),("counts",report)]:
        path = HERE/(name+".json")
        if args.save:
            with path.open("x") as f:
                json.dump(obj,f,sort_keys=True,indent=2 if name=="counts" else None)
                f.write("\n")
        check(obj==json.loads(path.read_text()),name+" drift")
    print(report)


if __name__=="__main__":
    main()
