"""Local transcript review and expansion of compact turn references. No outcomes."""
import argparse
import csv
import re
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"persuasion-50"))
from screen import ASK, PAY, digest, sample, screen
import replay50 as prior

def batches(path,reserve):
    groups,manifest,selected=sample(path)
    split="reserve" if reserve else "development"
    order=sorted((k for k,v in manifest.items() if v[1]==split and k not in selected),key=lambda k:digest("PFG-"+k))
    hits,misses=[],[]
    for k in order:
        match=any(t["meta"]["role"]==0 and PAY.search(t["text"]) and ASK.search(t["text"]) for t in groups[k])
        (hits if match else misses).append(k)
    if not reserve:
        assert hits==[r["root"] for r in prior.read("queue.psv")]
    return groups,manifest,hits,misses

def show(turns,full=False):
    for i,t in enumerate(turns):
        v=" ".join(t["text"].split())
        if full:
            print(i,"R" if t["meta"]["role"] else "P",v)
            continue
        v=re.sub(r'save the children', 'STC',v,flags=re.I)
        v=re.sub(r'Your donation will be directly deducted from your task payment\.?', 'DEDUCT',v,flags=re.I)
        v=re.sub(r'You can choose any amount from \$0 to all of your payment\.?', 'ZERO',v,flags=re.I)
        if t["meta"]["role"]:
            print(i,v)
            if re.search(r"\b(i(?:'ll| will| can| would like to| am willing to| would be happy to| could| want to| cannot| won't| can't) (?:donate|give|contribute)|\d+ cents?\b|no thank|not interested|willing to donate)|\$\d|\b0\.\d",v,re.I):
                break
        elif re.search(r"DEDUCT|ZERO|pay|\bhit\b|bonus|task|reward|earn|survey|mturk|compensat",v,re.I):
            print(str(i)+"*",v)
        elif ASK.search(v) or ("?" in v and i>0):
            print(str(i)+"?",v[-36:])

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path)
    ap.add_argument("start",type=int)
    ap.add_argument("end",type=int)
    ap.add_argument("--full",action="store_true")
    ap.add_argument("--reserve",action="store_true")
    args=ap.parse_args()
    groups,manifest,hits,misses=batches(args.archive,args.reserve)
    for j,k in enumerate(hits+misses[:10],1):
        if args.start<=j<=args.end:
            print("#",j,k,"hit" if j<=len(hits) else "miss")
            show(groups[k],args.full)
