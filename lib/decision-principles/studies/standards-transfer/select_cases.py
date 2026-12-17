"""Select development cases and save a text-free manifest. Read the two local originals only."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile
from collections import Counter

HERE = Path(__file__).resolve().parent
SEARCH = HERE.parents[3]/"data_processing/experiments/local-choice-search"
sys.path.insert(0,str(SEARCH))
from scan import old_writers, rows, check, MENU, WHY

TOPICS = {
    "history": r"\bi (?:usually|normally|always|regularly|traditionally|typically)\b",
    "social": r"\b(?:asked .{0,34}(?:advice|recommend|what (?:i|we) should)|(?:on|took|followed) .{0,22}(?:advice|recommendation)|recommended (?:me|that i|i)|suggested (?:that )?i)\b",
    "fairness": r"\b(?:fair share|everyone (?:else )?(?:paid|pays|pitched in|contributed)|split .{0,25}(?:equally|evenly)|only fair|share the (?:cost|burden))\b",
    "cost": r"\b(?:cheap enough|could afford|affordable|inexpensive|within (?:my|our) budget|only cost|good deal|low price)\b",
    "trust": r"\b(?:until .{0,16}(?:confirmed|checked|verified)|before .{0,25}(?:confirm|check|verify)|make sure .{0,35}before|proof (?:of|that)|double.check(?:ed)?|background check)\b",
}
FILTERS = {k:re.compile(r,re.I) for k,r in TOPICS.items()}


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def originals(root):
    for line in (SEARCH/"sources.sha256").read_text().splitlines():
        sha,filename = line.split()
        if filename.startswith(("personal-happydb","ethical-scruples")):
            check(hashlib.sha256((root/filename).read_bytes()).hexdigest()==sha,filename)
    happy,seen = old_writers(root)
    for k,r in happy.items():
        yield "H"+k,r["hm"],r["hm"],r["wid"],r["wid"] in seen
    with tarfile.open(root/"ethical-scruples/anecdotes-v1.0.tar.gz") as archive:
        for item in archive:
            if not item.name.endswith(".jsonl"):
                continue
            for line in archive.extractfile(item):
                r = json.loads(line)
                yield "S"+r["post_id"],r["title"]+" "+r["text"],r["text"],None,False


def select(root):
    known = {r["original_id"] for r in rows("accounts.psv")}
    parent, owner, texts, flags = {}, {}, {}, {}
    def find(k):
        while parent[k]!=k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    for key, text, body, writer, seen in originals(root):
        check(key not in parent, key)
        parent[key]=key
        norm = " ".join(body.lower().split())
        for token in ([("writer",writer)] if writer else [])+([(key[0],digest(norm))] if norm else []):
            a,b = find(key),find(owner.setdefault(token,key))
            parent[max(a,b)]=min(a,b)
        texts[key]=text
        flags[key]=(seen, key[1:] in known, bool(not seen and MENU.search(text) and WHY.search(text)))
    used = {find(k) for k,(seen,old,_) in flags.items() if seen or old}
    selected, manifest = {}, {}
    for k in sorted(flags,key=digest):
        g = find(k)
        seen,_,hit = flags[k]
        split = "seen" if g in used else "reserve" if int(digest(g),16)%5==0 else "development"
        manifest[k]=[g,split,"hit" if hit else "miss","-"]
    for family, size, hits in (("H",101094,206),("S",32766,6460)):
        pool = [k for k in manifest if k.startswith(family)]
        check(len(pool)==size and sum(flags[k][2] for k in pool)==hits,(family,len(pool),sum(flags[k][2] for k in pool)))
        for stage,count in [("hit",20),("miss",10)]+[(topic,3) for topic in TOPICS]:
            for k in pool:
                g,split,screen,_ = manifest[k]
                if split!="development" or g in used:
                    continue
                if not (FILTERS[stage].search(texts[k]) if stage in TOPICS else screen==stage):
                    continue
                used.add(g)
                selected[k]=stage
                manifest[k][-1]=stage
                count-=1
                if not count:
                    break
    return manifest,selected,texts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--save",action="store_true")
    p.add_argument("--read",choices=["H","S"])
    args=p.parse_args()
    manifest,selected,texts=select(args.root)
    inventory="key|group|split|screen|sample\n"+"".join("|".join([k,*r])+"\n" for k,r in manifest.items())
    sample="key|sample|sha256\n"+"".join(f"{k}|{topic}|{digest(texts[k])}\n" for k,topic in selected.items())
    if args.save:
        with (HERE/"inventory.psv.gz").open("xb") as dest:
            dest.write(gzip.compress(inventory.encode(),mtime=0))
        with (HERE/"sample.psv").open("x") as dest:
            dest.write(sample)
    check(gzip.decompress((HERE/"inventory.psv.gz").read_bytes()).decode()==inventory,"manifest")
    check((HERE/"sample.psv").read_text()==sample,"sample")
    for family in ("H","S"):
        print(family, Counter(r[1] for k,r in manifest.items() if k[0]==family),
              Counter(v for k,v in selected.items() if k[0]==family),file=sys.stderr)
    if args.read:
        for k,stage in selected.items():
            if k.startswith(args.read):
                print(k,stage," ".join(texts[k].split()))


if __name__=="__main__":
    main()
