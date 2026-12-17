"""One exploratory revision for development data. No access to recorded donations."""
import argparse
import csv
import re
from pathlib import Path
from sample import HERE, KNOWN, sample

# Widen beyond literal zero-to-two ranges. Require the fundraiser to mention
# a task payment and a contribution in the same turn. Check timing in review.
PAY = re.compile(r"\b(?:task\s+(?:payment|pay|reward|earnings)|your\s+(?:pay|earnings|compensation|payment|reward|bonus)|(?:survey|HIT|MTurk)\s+(?:payment|pay|reward|earnings|bonus))\b",re.I)
ASK = re.compile(r"\b(?:donat\w*|giv\w*|contribut\w*)\b",re.I)

def rescreen(path):
    dialogues,manifest,selection = sample(path)
    added = {}
    for root,turns in dialogues.items():
        if manifest[root][1]!="development" or root in KNOWN:
            continue
        for t in turns:
            if t["meta"]["role"]==0 and PAY.search(t["text"]) and ASK.search(t["text"]):
                added[root] = t["id"]
                break
    with (HERE/"cases.psv").open() as f:
        requests = {r["root"]:r["through"] for r in csv.DictReader(f,delimiter="|") if r["menu"]=="request"}
    recovered = [k for k,end in requests.items() if k in added and int(added[k])<=int(end)]
    print("New development leads",len(added),"outside pilot",len(set(added)-set(selection)))
    print("Pilot requests found within cutoff",sorted(recovered,key=int))
    print("Additional controls flagged",len((set(added)&set(selection))-requests.keys()))
    return added

if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    ap.add_argument("--ids",action="store_true")
    args=ap.parse_args()
    leads=rescreen(args.archive)
    if args.ids:
        for k,i in sorted(leads.items(),key=lambda x:int(x[0])):
            print(k,i)
