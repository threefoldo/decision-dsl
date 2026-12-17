"""Replay all newly reviewed decisions, without the archive unless requested."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess

from translate import HERE, collect, inventory, prior, check
from replay50 import pilot

EXTRA=("refined","strict","equal")
STAGES=("development","reserve")


def verify(name):
    for line in (HERE/name).read_text().splitlines():
        sha,rel=line.split()
        check(hashlib.sha256((HERE/rel).read_bytes()).hexdigest()==sha,"Changed "+rel)


def record(name,value,save=False):
    if name.endswith(".psv"):
        f=io.StringIO()
        writer=csv.DictWriter(f,fieldnames=list(value[0]),delimiter="|",lineterminator="\n")
        writer.writeheader()
        writer.writerows(value)
        text=f.getvalue()
    else:
        text=json.dumps(value,sort_keys=True,separators=(",",":"))+"\n"
    if save:
        with (HERE/name).open("x") as f:
            f.write(text)
    else:
        check(text==(HERE/name).read_text(),"Replay differs for "+name)


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f,delimiter="|"))


def forward(rows):
    predictions=prior.compare(pilot.forward(rows))
    inputs=[]
    for row,p in zip(rows,predictions,strict=True):
        data=dict(p["input"],evidence=row["evidence"],spare={"some":True,"all":False,"unknown":None}[row["floor"]])
        inputs.extend([data,dict(data,plans=data["plans"][::-1]),
                       dict(data,cues=[],stated=[],signal=None,evidence="unspecified",spare=None)])
    outputs=prior.lean(HERE/"Delivery.lean",inputs)
    check(len(inputs)==len(outputs),"Missing results")
    for i,p in enumerate(predictions):
        result,rev,empty=outputs[i*3:i*3+3]
        check(result["source"]==rev["source"]==empty["source"]==p["factors"]["source"],"Source mismatch")
        for key in EXTRA:
            check(result[key] and result[key]==rev[key][::-1],"Order effect")
            check(empty[key]==["G","K"],"Winner without evidence")
        p.update(deliveryInput=inputs[i*3],delivery=result)
    return predictions


def score(rows,preds,amounts):
    scores=prior.grade(preds,pilot.score(rows,preds,amounts))
    tests=[]
    for p,s in zip(preds,scores,strict=True):
        keys=[s["observed"],"K" if s["observed"]=="G" else "G"]
        tests.extend(dict(kept=p["delivery"][v],observed=k) for v in EXTRA for k in keys)
    fits=iter(prior.lean("Score.lean",tests))
    for s in scores:
        for key in EXTRA:
            fit,flip=next(fits),next(fits)
            check((fit,flip) in {("single","contrary"),("contrary","single"),("open","open")},"Scoring")
            s["tests"][key]=dict(fit=fit,flipped=flip)
    check(next(fits,None) is None,"Extra score")
    return scores


def summarize(rows,scores,preds):
    results={}
    for cohort in ("development","development-miss","reserve","reserve-miss"):
        selected=[(r,s,p) for r,s,p in zip(rows,scores,preds,strict=True) if r["cohort"]==cohort]
        out=results[cohort]={"total":len(selected)}
        for kind in ("explicit","request","control","eligible"):
            group=[(r,s,p) for r,s,p in selected if (r["menu"]!="control" if kind=="eligible" else r["menu"]==kind)]
            stats=out[kind]=dict(n=len(group))
            if kind=="control":
                continue
            stats["observed"]=dict(Counter(s["observed"] for r,s,p in group))
            stats["delivery"]=dict(Counter(r["evidence"] for r,s,p in group))
            stats["minimum"]=dict(Counter(r["floor"] for r,s,p in group))
            stats["budget"]=sum(bool(p["factors"]["signal"]) for r,s,p in group)
            stats["care"]=sum(p["delivery"]["assumptions"]["seekBenefit"] for r,s,p in group)
            stats["conflicting"]=sum(p["delivery"]["assumptions"]["seekBenefit"] and
                p["delivery"]["assumptions"]["protectReserve"] for r,s,p in group)
            stats["noContrast"]=sum(not p["delivery"]["assumptions"]["seekBenefit"] and
                not p["delivery"]["assumptions"]["protectReserve"] for r,s,p in group)
            for v in (*prior.VARIANTS,*EXTRA):
                stats[v]=dict(Counter(s["tests"][v]["fit"] for r,s,p in group))
            stats["lostToRival"]=[r["root"] for r,s,p in group if len(p["delivery"]["refined"])==1
                and len(p["delivery"]["equal"])==2]
            stats["changed"]=[r["root"] for r,s,p in group if p["revised"]["both"]!=p["delivery"]["refined"]]
            stats["unitUnclear"]=[r["root"] for r,s,p in group if float(s["amount"])>2]
    return results


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive",type=Path)
    ap.add_argument("--stage",choices=(*STAGES,"reveal"))
    args=ap.parse_args()
    if args.stage and not args.archive:
        ap.error("Recording requires --archive")
    pilot.lock("protocol.sha256")
    prior.verify("protocol.sha256")
    prior.verify("inputs.sha256")
    verify("protocol.sha256")
    subprocess.run([prior.LAKE,"build","DecisionPrinciples.V1"],cwd=pilot.LIB,check=True)
    rows,preds=[],[]
    for split in STAGES:
        save=args.stage==split
        if not save:
            verify(split+".sha256")
        batch=read(split+".psv") if not args.archive else collect(args.archive,split=="reserve")[1]
        record(split+".psv",batch,save)
        outputs=forward(batch)
        record(split+"-forward.json",outputs,save)
        print(split,len(outputs),"predictions checked")
        if save:
            return
        rows.extend(batch)
        preds.extend(outputs)
    save=args.stage=="reveal"
    if not save:
        verify("results.sha256")
    inv=inventory(args.archive,rows) if args.archive else read("inventory.psv")
    check(len(set(r["root"] for r in inv))==len(inv)==1017,"Inventory")
    check(not ({r["component"] for r in inv if r["split"]=="reserve"} &
               {r["component"] for r in inv if r["split"]=="development"}),"Split leak")
    record("inventory.psv",inv,save)
    if args.archive:
        groups=prior.screen(args.archive)[0]
        amounts=pilot.outcomes(args.archive,rows,groups)
    else:
        amounts=json.loads((HERE/"amounts.json").read_text())
    record("amounts.json",amounts,save)
    scores=score(rows,preds,amounts)
    record("scores.json",scores,save)
    counts=summarize(rows,scores,preds)
    record("counts.json",counts,save)
    for name,stats in counts.items():
        t=stats["eligible"]
        print(name,stats["total"],t["n"],t["original"],t["both"],t["refined"])


if __name__=="__main__":
    main()
