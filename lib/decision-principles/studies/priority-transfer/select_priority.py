"""Priority language locates passages for review, never an automatic verdict."""
import argparse
import csv
import gzip
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"standards-transfer"
sys.path.insert(0,str(OLD))
from select_cases import originals, digest, check

TOPICS = {
    "comparison": (12,r"more important (?:to me )?than|more to me than|matters? more than|higher priority than|takes? precedence over|care(?:d)? more about .{1,70} than|valu(?:e|ed) .{1,60} more than"),
    "priority": (6,r"\b(?:my (?:first|main|biggest|primary|top) (?:concern|goal|priority|reason)|most important (?:thing )?(?:to|for) me|my priority|my (?:number one|#1) priority|comes? first|takes? priority)\b"),
    "practice": (6,r"\bi (?:normally|usually|always).{0,125}\bbut\b"),
}


def sample(root,save=False,display=False):
    with gzip.open(OLD/"inventory.psv.gz","rt") as f:
        inv = list(csv.DictReader(f,delimiter="|"))
    with (OLD/"extra.psv").open() as f:
        extra = {r["key"] for r in csv.DictReader(f,delimiter="|")}
    used = {r["group"] for r in inv if r["sample"]!="-" or r["key"] in extra}
    groups = {r["key"]:r["group"] for r in inv if r["split"]=="development" and r["group"] not in used}
    docs = {k:t for k,t,*_ in originals(root) if k in groups}
    queue = "key|topic\n"
    review = "key|topic|group|sha256\n"
    for name,(size,pattern) in TOPICS.items():
        rx=re.compile(pattern, re.I|re.S)
        counts = dict(H=0,S=0)
        for k in sorted(groups,key=digest):
            m=rx.search(docs[k])
            if not m:
                continue
            queue+=k+"|"+name+"\n"
            g=groups[k]
            if g in used or counts[k[0]]>=size:
                continue
            used.add(g)
            counts[k[0]]+=1
            review+=f"{k}|{name}|{g}|{digest(docs[k])}\n"
            if display:
                print(k,name,m.start(),m.end()," ".join(docs[k].split()))
    for filename, data in [("queue.psv",queue),("sample.psv",review)]:
        if save:
            with (HERE/filename).open("x") as f:
                f.write(data)
        check((HERE/filename).read_text()==data,filename+" drift")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--save",action="store_true")
    p.add_argument("--read",action="store_true")
    args=p.parse_args()
    sample(args.root,args.save,args.read)
