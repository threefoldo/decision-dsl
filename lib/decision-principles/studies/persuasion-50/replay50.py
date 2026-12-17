"""Recompute both tests, optionally checking timing and amounts against the local archive."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from screen import HERE, PILOT, screen
import replay as pilot
from replay import check

LAKE = shutil.which("lake") or str(Path.home()/".elan/bin/lake")
VARIANTS = ("original","reserveOnly","deliveryOnly","both","canSpare","needAll","alwaysUncertain","equalBenefit")


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f,delimiter="|"))


def verify(name):
    for line in (HERE/name).read_text().splitlines():
        sha,rel = line.split()
        check(hashlib.sha256((HERE/rel).read_bytes()).hexdigest()==sha,"Changed "+rel)


def audit(path,rows,queue):
    groups,leads = screen(path)
    check(queue==[{k:str(v) for k,v in l.items()} for l in leads],"Queue changed")
    for r in rows:
        root = r["root"]
        turns = {t["id"]:t for t in groups[root]}
        ids = list(turns)
        end = ids.index(r["through"])
        def role(i):
            return turns[i]["meta"]["role"]
        stop = r["stop"]
        check(end+1==(len(ids) if stop=="-" else ids.index(stop)),root+" cutoff")
        check(stop=="-" or role(stop)==1,root+" speaker")
        i = r["offer"]
        if r["menu"]=="control":
            check(i=="-",root+" timing")
        else:
            check(role(i)==0 and ids.index(i)<=end,root+" offer")
            zero = re.search(r"(?<![.\d])(?:0|zero),?\s*(?:-|to\b)",turns[i]["text"],re.I)
            check(("explicit" if zero else "request")==r["menu"],root+" menu")
        for key in ("cue","signal"):
            for refs in pilot.codes(r[key]).values():
                for i in refs:
                    check(role(i)==1 and ids.index(i)<=end,root+" evidence")
    return groups


def lean(file,items):
    proc = subprocess.run([LAKE,"env","lean","--run",str(HERE/file)],cwd=pilot.LIB,
        text=True,input="".join(json.dumps(item)+"\n" for item in items),
        stdout=subprocess.PIPE,check=True)
    return [json.loads(line) for line in proc.stdout.splitlines()]


def compare(predictions):
    inputs = []
    for p in predictions:
        f = p["factors"]
        data = {k:f[k] for k in ("source","cues","stated","signal")}
        data.update(spare=None,plans=[dict(key="G",cost=1,offers=True),dict(key="K",cost=0,offers=False)])
        inputs.extend([data,dict(data,plans=data["plans"][::-1]),dict(data,cues=[],stated=[],signal=None)])
    results = lean("Run.lean",inputs)
    check(len(results)==len(inputs),"Wrong number of Lean outputs")
    for i,p in enumerate(predictions):
        new,rev,empty = results[3*i:3*i+3]
        check(new["source"]==rev["source"]==empty["source"]==inputs[3*i]["source"],"Source changed")
        check(new["original"]==p["trace"]["kept"],"Baseline differs for "+new["source"])
        for v in VARIANTS:
            check(new[v] and new[v]==rev[v][::-1],"Menu order effect")
            check(empty[v]==["G","K"],"Winner without evidence")
        p.update(input=inputs[3*i],revised=new)
    return predictions


def grade(predictions,scores):
    trials = []
    for p,s in zip(predictions,scores,strict=True):
        check("PFG-"+s["root"]==p["input"]["source"],"Wrong score order")
        other = "K" if s["observed"]=="G" else "G"
        for v in VARIANTS:
            trials.extend(dict(kept=p["revised"][v],observed=o) for o in (s["observed"],other))
    fits = iter(lean("Score.lean",trials))
    for s in scores:
        s["tests"] = {v:dict(fit=next(fits),flipped=next(fits)) for v in VARIANTS}
        check(s["tests"]["original"]=={k:s[k] for k in ("fit","flipped")},"Scoring disagreement")
        for t in s["tests"].values():
            check((t["fit"],t["flipped"]) in {("open","open"),("single","contrary"),("contrary","single")},"Flip")
    check(next(fits,None) is None,"Extra score")
    return scores


def counts(rows,scores):
    result = {}
    for menu in ("explicit","request","control"):
        selected = [s for r,s in zip(rows,scores,strict=True) if r["menu"]==menu]
        stats = result[menu] = dict(n=len(selected))
        if menu=="control":
            continue
        stats["observed"] = dict(Counter(s["observed"] for s in selected))
        stats["changed"] = [s["root"] for s in selected if s["fit"]!=s["tests"]["both"]["fit"]]
        for v in VARIANTS:
            stats[v] = dict(Counter(s["tests"][v]["fit"] for s in selected))
    return result


def record(name,value,write):
    path = HERE/name
    if write:
        with path.open("x") as f:
            json.dump(value,f,indent=2,sort_keys=True)
            f.write("\n")
    else:
        check(json.loads(path.read_text())==value,"Replay differs for "+name)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive",type=Path)
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument("--freeze",action="store_true")
    mode.add_argument("--reveal",action="store_true")
    args=ap.parse_args()
    if (args.freeze or args.reveal) and not args.archive:
        ap.error("Recording requires --archive")
    pilot.lock("protocol.sha256")
    verify("protocol.sha256")
    if not args.freeze:
        verify("inputs.sha256")
    rows,queue=read("cases.psv"),read("queue.psv")
    check(len(rows)==50 and [r["root"] for r in rows]==[r["root"] for r in queue[:50]],"Sample drift")
    if args.archive:
        groups=audit(args.archive,rows,queue)
    subprocess.run([LAKE,"build","DecisionPrinciples.V1"],cwd=pilot.LIB,check=True)
    preds=compare(pilot.forward(rows))
    record("forward.json",preds,args.freeze)
    if args.freeze:
        print("50 forward comparisons saved. No outcomes read.")
        return
    amounts=(pilot.outcomes(args.archive,rows,groups) if args.archive
             else json.loads((HERE/"amounts.json").read_text()))
    record("amounts.json",amounts,args.reveal)
    scored=grade(preds,pilot.score(rows,preds,amounts))
    record("scores.json",scored,args.reveal)
    summary=counts(rows,scored)
    record("counts.json",summary,args.reveal)
    old=pilot.read("cases.psv")
    updates={r["root"]:r for r in pilot.read("eligibility.psv")}
    for row in old:
        row.update(updates.get(row["root"],{}))
    prior=compare(json.loads((PILOT/"forward.json").read_text()))
    priorScores=grade(prior,json.loads((PILOT/"scores.json").read_text()))
    record("pilot-comparison.json",dict(counts=counts(old,priorScores),
        results=[dict(root=s["root"],tests=p["revised"],fits=s["tests"]) for p,s in zip(prior,priorScores)]),args.reveal)
    print(summary)


if __name__=="__main__":
    main()
