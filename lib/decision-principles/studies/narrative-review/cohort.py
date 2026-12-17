"""Derive the next development round from the frozen queue without resampling."""
import argparse
from collections import Counter
import csv
import gzip
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"narrative-pilot"
sys.path.insert(0, str(PREV))
import audit
import inventory as inv
from inventory import check, digest, encode, file_hash


def read(name):
    with (HERE/(name+".psv")).open() as f:
        rows = list(csv.DictReader(f,delimiter="|"))
    out = {r["key"]:r for r in rows}
    check(len(rows)==len(out) and all(None not in r and all(r.values()) for r in rows),name)
    return out


def capture(name, data, create):
    path = HERE/name
    if create:
        with path.open("xb") as f:
            f.write(data)
    check(path.read_bytes()==data, "Frozen file differs in "+name)


def selected():
    with (PREV/"queue.psv").open() as f:
        queue = [r for r in csv.DictReader(f,delimiter="|") if r["disposition"]=="queued"]
    with gzip.open(PREV/"inventory.psv.gz","rt") as f:
        index = {r["source"]:r for r in csv.DictReader(f,delimiter="|")}
    old = {s["group"] for s in audit.read("sample").values()}
    groups = {r["group"] for r in queue}
    check(len(groups)==len(queue)==1328 and not groups & old,"duplicate or reviewed group")
    sample, remaining = {}, []
    for family,(prefix,*_) in inv.SOURCES.items():
        rows = [r for r in queue if r["family"]==family]
        check(rows==sorted(rows,key=lambda r:digest(r["source"])),family+" order")
        for i,r in enumerate(rows):
            origin = index[r["source"]]
            check(origin["group"]==r["group"] and origin["family"]==family and
                  origin["split"]=="development" and origin["sample"]=="-",r["source"])
            if i < 50:
                sample[f"{prefix}{31+i}"] = r
            else:
                remaining.append([r[name] for name in ("source","group","family","screen","disposition")])
    check(Counter(k[0] for k in sample)=={"E":50,"R":50,"A":23} and len(remaining)==1205, "round size")
    return sample, encode("source|group|family|screen|disposition",remaining)


def verify(base=None, create=False):
    for manifest in ("selection","results","protocol","coding","answers","forward","translator","revision"):
        audit.hashes(PREV/(manifest+".sha256"))
    sample, remaining = selected()
    capture("remaining.psv",remaining,create)
    texts = {}
    if base:
        keys = {r["source"]:key for key,r in sample.items()}
        candidates = {keys[k]:row for k,row,*_ in inv.originals(base.resolve()) if k in keys}
        rows = []
        for key,r in sample.items():
            row = candidates[key]
            refs = row["source_locator"]
            lines = inv.spans(row)
            texts[key] = lines
            rows.append([key,r["source"],r["group"],r["screen"],len(lines),digest("\n".join(lines)),
                         refs.get("content_license") or "-",refs["url"] if key.startswith("E") else "-"])
        capture("sample.psv",encode("key|source|group|screen|lines|sha256|license|url",rows),create)
    actual = read("sample")
    check(list(actual)==list(sample) and all(all(actual[k][n]==r[n] for n in ("source","group","screen"))
          for k,r in sample.items()), "sample order or metadata")
    return actual,texts


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("corpus",type=Path)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--create",action="store_true")
    g.add_argument("--read",nargs="+")
    args = p.parse_args()
    records,texts = verify(args.corpus,args.create)
    print(len(records),"development groups",Counter(k[0] for k in texts))
    for k in args.read or []:
        check(k in texts, "outside this development round")
        for i,line in enumerate(texts[k],1):
            print(k,i,line)
