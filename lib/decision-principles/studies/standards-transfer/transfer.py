"""Compare the frozen five principles with CaseTrace evidence contrast."""
import argparse
import csv
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from select_cases import HERE, check, digest
from recheck import extend

LIB = HERE.parents[1]
PAGES = LIB.parents[1]/"pages"
PREVIOUS = HERE.parent/"persuasion-principles"
LAKE = shutil.which("lake") or str(Path.home()/".elan/bin/lake")
SWAP = {"A":"B","B":"A"}
GRADE = {"alignedOnly":"rivalOnly","rivalOnly":"alignedOnly","bothSides":"bothSides","noAnchor":"noAnchor"}
FIT = {"single":"contrary","contrary":"single","open":"open"}


def read(name):
    with (HERE/(name+".psv")).open() as f:
        rows = list(csv.DictReader(f,delimiter="|"))
    mapping = {row["key"]:row for row in rows}
    check(len(mapping)==len(rows) and all(None not in r and all(r.values()) for r in rows),name)
    return mapping


def verify():
    for base,file in [(PREVIOUS,"replay.sha256"),(HERE,"inputs.sha256")]:
        for line in (base/file).read_text().splitlines():
            sha,path=line.split()
            check(hashlib.sha256((base/path).read_bytes()).hexdigest()==sha,path)
    first,extra,cases,choices,excluded = map(read,["sample","extra","cases","choices","review"])
    check(not first.keys() & extra.keys(), "duplicate sample")
    samples = first | extra
    check(cases.keys()==choices.keys() and not cases.keys() & excluded.keys() and
          cases.keys() | excluded.keys()==samples.keys(),"incomplete review")
    seen = set()
    with gzip.open(HERE/"inventory.psv.gz","rt") as f:
        for row in csv.DictReader(f,delimiter="|"):
            k = row["key"]
            if k in samples:
                check(row["split"]=="development" and row["group"] not in seen,k)
                check(row["sample"]==(first[k]["sample"] if k in first else "-"),k+" source")
                seen.add(row["group"])
    check(len(seen)==len(samples),"missing group")
    return samples,cases,choices,excluded


def lean(file, requests, *args):
    run = subprocess.run([LAKE,"env","lean","--run",str(file),*args],cwd=LIB,
                         input="".join(json.dumps(r)+"\n" for r in requests),
                         text=True,stdout=subprocess.PIPE,check=True)
    outputs = [json.loads(line) for line in run.stdout.splitlines()]
    check(len(outputs)==len(requests),"missing trace")
    return outputs


def codes(s):
    return [] if s=="-" else s.split(",")


def forward(c):
    k = c["key"]
    check(c["menu"] in ("explicit","assumed") and c["act"]!=c["alternative"],k)
    # Stable option order has no dependence on the recorded answer.
    roles = ["act","alternative"]
    if int(digest(k),16)%2:
        roles.reverse()
    labels = dict(zip("AB",roles))
    plans = [dict(key=key,participates=role=="act") for key,role in labels.items()]
    evidence = dict(signals=codes(c["signals"]),preferredShare=None,reportedShare=None)
    options = [dict(key=key,routes=codes(c["actRoutes" if role=="act" else "otherRoutes"]),pressure=None)
               for key,role in labels.items()]
    factors = dict(source=k,evidenceRef=k+"/account",cues=codes(c["cues"]),stated=codes(c["stated"]),
                   signal=None,basis="assumed",signalRef="",pressureRef="",options=options)
    return labels,dict(plans=plans,evidence=evidence),factors


def variants(c,choice):
    roles,problem,factors = forward(c)
    observed = next(key for key,role in roles.items() if role==choice["observed"])
    def pair(p,f,answer=observed):
        return dict(problem=p,observed=answer),dict(factors=f,observed=answer)
    plans,options = problem["plans"],factors["options"]
    def rename(xs):
        return [dict(x,key=SWAP[x["key"]]) for x in xs]
    same = list(dict.fromkeys(route for o in options for route in o["routes"]))
    return [
        pair(problem,factors),
        pair(problem,factors,SWAP[observed]),
        pair(dict(problem,plans=plans[::-1]),dict(factors,options=options[::-1])),
        pair(dict(problem,plans=rename(plans)),dict(factors,options=rename(options)),SWAP[observed]),
        pair(dict(problem,plans=[dict(p,participates=True) for p in plans]),
             dict(factors,options=[dict(o,routes=same) for o in options])),
        pair(dict(problem,evidence=dict(problem["evidence"],signals=[])),dict(factors,cues=[],stated=[]))]


def validate(k,trial,base):
    run,flip,reverse,rename,equal,empty = trial
    trace = run["forward"]
    ds = trace["directions"]
    check(flip["forward"]==trace and flip["grade"]==GRADE[run["grade"]],k+" answer")
    check(reverse["grade"]==rename["grade"]==run["grade"],k+" option score")
    check(reverse["forward"]["directions"]==ds and rename["forward"]["directions"]==[SWAP[d] for d in ds],k+" directions")
    for a,b,d in zip(trace["tests"],reverse["forward"]["tests"],rename["forward"]["tests"],strict=True):
        check(dict(a,kept=a["kept"][::-1])==b and dict(a,kept=[SWAP[v] for v in a["kept"]])==d,k+" paths")
    check(not equal["forward"]["directions"] and not empty["forward"]["directions"],k+" controls")
    check(all(t["kept"]==["A","B"] for t in equal["forward"]["tests"]),k+" shared options")
    a,b,d,e,f,g = base
    check(a["forward"]==b["forward"] and b["fit"]==FIT[a["fit"]],k+" baseline answer")
    check(d["fit"]==e["fit"]==a["fit"] and f["fit"]==g["fit"]=="open",k+" baseline controls")
    check(set(d["forward"]["kept"])==set(a["forward"]["kept"]) and
          e["forward"]["kept"]==[SWAP[z] for z in a["forward"]["kept"]],k+" baseline order")


def counts(rows):
    return dict(n=len(rows),base=dict(Counter(r["baseline"]["fit"] for r in rows)),
                grade=dict(Counter(r["result"]["grade"] for r in rows)),
                triggered=sum(bool(r["result"]["forward"]["tests"]) for r in rows),
                newlyAligned=[r["key"] for r in rows if r["baseline"]["fit"]=="open" and r["result"]["grade"]=="alignedOnly"])


def summarize(results,sample):
    out = {"all":counts(list(results.values()))}
    for family in "HS":
        subset = [r for k,r in results.items() if k.startswith(family)]
        out[family]=dict(reviewed=sum(k.startswith(family) for k in sample),all=counts(subset))
        for menu in ["explicit","assumed"]:
            out[family][menu]=counts([r for r in subset if r["menu"]==menu])
        for stage in ("hit","miss","focused","revision"):
            out[family][stage]=counts([r for r in subset if r["stage"]==stage])
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--corpus",type=Path)
    p.add_argument("--case")
    p.add_argument("--save",action="store_true")
    args = p.parse_args()
    if args.save and (not args.corpus or args.case):
        p.error("Save a complete source-checked run")
    if args.corpus:
        subprocess.run([sys.executable,str(HERE/"select_cases.py"),str(args.corpus)],check=True)
        extend(args.corpus)
    sample,cases,choices,excluded = verify()
    keys = [k for k in sample if k in cases and (not args.case or k==args.case)]
    check(keys,"No eligible case")
    subprocess.run([LAKE,"build","DecisionPrinciples.V1"],cwd=LIB,check=True)
    inputs = [pair for k in keys for pair in variants(cases[k],choices[k])]
    trials = lean(HERE/"Run.lean",[a for a,b in inputs])
    baseline = lean(PAGES/"CaseTrace.lean",[b for a,b in inputs],"--score")
    results = {}
    for i,k in enumerate(keys):
        j=i*6
        validate(k,trials[j:j+6],baseline[j:j+6])
        trial,base = inputs[j]
        topic = sample[k]["sample"]
        stage = topic if topic in ("hit","miss") else "revision" if topic.endswith("2") else "focused"
        results[k]=dict(key=k,menu=cases[k]["menu"],stage=stage,topic=topic,roles=forward(cases[k])[0],
                        trial=trial,base=base,baseline=baseline[j],result=trials[j])
    if args.case:
        check(json.loads((HERE/"results.json").read_text())[args.case]==results[args.case],"case drift")
        print(json.dumps(dict(problem=cases[args.case],run=results[args.case]),indent=2))
        return
    report = summarize(results,sample)
    for name,obj in [("results",results),("counts",report)]:
        path=HERE/(name+".json")
        if args.save:
            with path.open("x") as f:
                json.dump(obj,f,sort_keys=True,indent=2 if name=="counts" else None)
                f.write("\n")
        check(obj==json.loads(path.read_text()),name+" drift")
    print(len(excluded),"excluded")
    for k,v in report.items():
        print(k,v if k=="all" else v["all"])


if __name__=="__main__":
    main()
