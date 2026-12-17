"""Reproduce the 412 development leads. Read no donation fields."""
import argparse
import csv
from collections import Counter
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent/"persuasion-pilot"
sys.path.insert(0,str(PILOT))
from sample import digest, sample, SEEN
from rescreen import PAY, ASK

ZERO = re.compile(r"(?<![.\d])(?:0(?:\.00?)?|zero)\s*(?:-|–|to|through|up to|and)",re.I)
EARLY = re.compile(r"\b(?:i(?:'m| am| would|'d| will|'ll| can| could| might| won't| cannot| can't| do not| don't) (?:\w+ ){0,4}(?:donat\w*|give|contribute)|i (?:agree|refuse)|yes|no thanks|sure|decline|cents?)\b|\$\d",re.I)

def screen(path):
    groups,manifest,selection = sample(path)
    leads=[]
    for k in sorted(groups,key=lambda k:digest("PFG-"+k)):
        if k in selection or manifest[k][1]!="development":
            continue
        offers=[t for t in groups[k] if t["meta"]["role"]==0 and PAY.search(t["text"]) and ASK.search(t["text"])]
        if not offers:
            continue
        first=offers[0]["id"]
        early=any(t["meta"]["role"]==1 and int(t["id"])<int(first) and EARLY.search(t["text"]) for t in groups[k])
        zero=any(ZERO.search(t["text"]) for t in offers)
        leads.append(dict(root=k,component=manifest[k][0],earlierView=k in SEEN,firstHit=first,
                          zeroWording=zero,possibleEarlyReply=early,batch=1+len(leads)//50))
    if len(leads)!=412:
        raise ValueError("Candidate queue drift")
    return groups,leads

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    ap.add_argument("--save",action="store_true")
    ap.add_argument("--review",type=int,nargs=2,metavar=("START","END"))
    args=ap.parse_args()
    groups,leads=screen(args.archive)
    if args.save:
        with (HERE/"queue.psv").open("x") as f:
            w=csv.DictWriter(f,fieldnames=leads[0],delimiter="|",lineterminator="\n")
            w.writeheader()
            w.writerows(leads)
    print(Counter((x["zeroWording"],x["possibleEarlyReply"]) for x in leads))
    if args.review:
        a,b=args.review
        if not 1<=a<=b<=50:
            ap.error("Only the first 50 are in this review")
        for r in leads[a-1:b]:
            k=r["root"]
            print("PFG-"+k)
            for t in groups[k]:
                print(t["id"], "R" if t["meta"]["role"] else "P",t["text"])
