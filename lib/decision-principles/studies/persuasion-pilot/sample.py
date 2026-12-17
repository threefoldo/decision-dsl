"""Use the local archive to group dialogues and select complete transcripts without donation metadata."""
import argparse
import csv
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
BASE = "persuasionforgood_corpus/"
KNOWN = "415 497 1939 2244 2458 6219 8094 15413 18915".split()
# Other IDs printed during the exploratory search. Keep their groups in development.
SEEN = set(KNOWN + "0 21 41 163 183 245 309 330 518 599 682 765 908 1032 1072 1113 1195".split())
SHA = "8d400dcb57e3c45ee7553742562679614abbc197536e9ed57ff77def6e176621"

def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

def sample(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong PersuasionForGood archive")
    groups = defaultdict(list)
    with zipfile.ZipFile(path) as z:
        for line in z.open(BASE+"utterances.jsonl"):
            t = json.loads(line)
            groups[t["root"]].append(t)
    if len(groups) != 1017 or not SEEN <= groups.keys():
        raise ValueError("Missing conversations")
    # Join across both roles and duplicate transcripts. Never export participant IDs.
    parent = {k:k for k in groups}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    owner = {}
    for k, turns in groups.items():
        keys = {("user",t["user"]) for t in turns}
        keys.add(("text", digest(" ".join(" ".join(t["text"].lower().split()) for t in turns))))
        for key in keys:
            a,b = sorted([find(k),find(owner.setdefault(key,k))],key=int)
            parent[b] = a
    parts = defaultdict(list)
    for k in groups:
        parts[find(k)].append(k)
    manifest, fresh = {}, []
    for key in sorted(parts, key=lambda k:digest("PFG-"+k)):
        members = parts[key]
        seen = bool(SEEN.intersection(members))
        split = "reserve" if not seen and int(digest("PFG-"+key),16)%5==0 else "development"
        if not seen and split=="development" and len(fresh)<10:
            fresh.append(min(members,key=lambda k:digest("PFG-"+k)))
        for k in members:
            cohort = "known" if k in KNOWN else "additional" if k in fresh else "-"
            manifest[k] = (key,split,cohort)
    if len(fresh)!=10:
        raise ValueError("Insufficient independent development groups")
    return groups,manifest,KNOWN+fresh

def audit(manifest):
    print("Components",len({v[0] for v in manifest.values()}),"records",dict(Counter(v[1] for v in manifest.values())))
    print("Largest group",max(Counter(v[0] for v in manifest.values()).values()))
    print("Pilot groups",len({v[0] for v in manifest.values() if v[2] != "-"}))

if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    ap.add_argument("--inspect",nargs="+",default=[])
    ap.add_argument("--save",action="store_true")
    a = ap.parse_args()
    groups,manifest,selection=sample(a.archive)
    audit(manifest)
    print(*selection)
    if a.save:
        with (HERE/"split.psv").open("w") as f:
            w = csv.writer(f,delimiter="|",lineterminator="\n")
            w.writerow(["root","component","split","pilot"])
            for k in sorted(manifest,key=int):
                w.writerow([k,*manifest[k]])
    for k in a.inspect:
        if k not in selection:
            ap.error("Inspect only selected conversations")
        print("PFG-"+k)
        for t in groups[k]:
            print(t["id"],"R" if t["meta"]["role"]==1 else "P",t["text"])
