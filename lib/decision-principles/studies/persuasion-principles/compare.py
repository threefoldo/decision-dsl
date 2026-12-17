"""Verify both reconstruction versions on the same eligible menus."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from screen_topics import candidates

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent/"persuasion-reconstruction"
sys.path.insert(0,str(FIRST))
from reconstruct import eligible, prior, pilot, check

PLANS = [dict(key="G",participates=True),dict(key="K",participates=False)]
OPPOSITE = {"G":"K","K":"G",None:None}
SCORES = {"rivalOnly":"alignedOnly","alignedOnly":"rivalOnly","bothSides":"bothSides","noAnchor":"noAnchor",None:None}


def load(archive):
    for line in (FIRST/"replay.sha256").read_text().splitlines():
        digest, filename = line.split()
        check(hashlib.sha256((FIRST/filename).read_bytes()).hexdigest()==digest, filename)
    cases = json.loads((FIRST/"results.json").read_text())
    menus = {r["root"]:r for r,_,_ in eligible()}
    check(cases.keys()==menus.keys() and len(cases)==285, "cohort")
    observations = defaultdict(list)
    if archive:
        groups = prior.screen(archive)[0]
        hits = list(candidates(groups, menus))
        print(len(hits), "candidate turns from",len({k for k,*_ in hits}),"conversations")
    with (HERE/"observations.psv").open() as src:
        for row in csv.DictReader(src,delimiter="|"):
            k, t, role = row["root"], row["turn"], row["speaker"]
            row["at"] = t==cases[k]["stop"]
            check(role in ("R","P") and (int(t)<=int(menus[k]["through"]) or row["at"] and role=="R"),k+" timing")
            check(row["detail"] and row not in observations[k], k+" duplicate or missing detail")
            if archive:
                check(any(u["id"]==t and u["meta"]["role"]==int(role=="R") for u in groups[k]), k+" speaker")
            observations[k].append(row)
    for k,case in cases.items():
        extra = sorted(observations[k],key=lambda x:int(x["turn"]))
        # A reference supplied by a speaker is scoped to the same conversation.
        for ask, answer in [("peerAsked","peerActs"),("peerAsked","peerDeclines"),
                            ("adviceAsked","advice"),("adviceAsked","adviceAgainst")]:
            queries = [int(x["turn"]) for x in extra if x["signal"]==ask]
            responses = [int(x["turn"]) for x in extra if x["signal"]==answer]
            if queries and responses:
                check(min(queries)<max(responses),k+" sequence")
        yield k,case,extra


def request(case, extra, earlier=False):
    r = case["request"]
    facts = list(dict.fromkeys(f for x in case["items"] if not (earlier and x["at"]) for f in x["facts"]))
    evidence = dict(signals=[], reportedShare=None, preferredShare=None)
    for x in extra:
        if earlier and x["at"]:
            continue
        key, _, number = x["signal"].partition("=")
        if number:
            check(key in ("preferredShare","reportedShare") and evidence[key] is None and 0<=int(number)<=100,key)
            evidence[key] = int(number)
        elif key not in evidence["signals"]:
            evidence["signals"].append(key)
    return dict(r,situation=dict(r["situation"],facts=facts),plans=PLANS,evidence=evidence)


def variants(case, extra):
    r = request(case,extra)
    s = r["situation"]
    yield r
    yield request(case,extra,True)
    yield dict(r, position=OPPOSITE[r["position"]],recorded=OPPOSITE[r["recorded"]])
    yield dict(r, plans=PLANS[::-1],situation=dict(s,menu=s["menu"][::-1]))
    def rename(opts):
        return [dict(o,key=OPPOSITE[o["key"]]) for o in opts]
    yield dict(r,plans=rename(PLANS),situation=dict(s,menu=rename(s["menu"])))
    yield dict(r,plans=[dict(p,participates=True) for p in PLANS],
               situation=dict(s,menu=[dict(o,routes=s["menu"][0]["routes"]) for o in s["menu"]]))
    yield dict(r,situation=dict(s,facts=[]),evidence=dict(signals=[],reportedShare=None,preferredShare=None))


def validate(k,case,batch):
    full,early,flip,reverse,rename,equal,empty = batch
    check(full["baseline"]==case["full"]["directions"] and early["baseline"]==case["before"]["directions"],k+" original")
    for field in ("recorded","position"):
        check(flip[field]==rename[field]==SCORES[full[field]],k+" label audit")
    check(dict(flip,recorded=full["recorded"],position=full["position"])==full,k+" changed reasoning")
    for item in reverse["tests"]:
        item["kept"].reverse()
    check(reverse==full,k+" order")
    for field in ("combined","additional","baseline"):
        check([OPPOSITE[a] for a in full[field]]==rename[field],k+" keys")
    for (signal,ds),(renamed,alts) in zip(full["without"],rename["without"],strict=True):
        check(signal==renamed and [OPPOSITE[d] for d in ds]==alts,k+" signal removal")
    for a,b in zip(full["tests"],rename["tests"],strict=True):
        check(dict(a,kept=[OPPOSITE[x] for x in a["kept"]])==b,k+" test labels")
    check(not equal["combined"] and not empty["combined"] and not empty["tests"],k+" controls")
    check(all(t["kept"]==["G","K"] for t in equal["tests"]),k+" equal")


def summarize(rows):
    result = {"n":len(rows)}
    for phase in ("original","early","full"):
        result[phase] = dict(Counter(c[phase]["recorded"] for c in rows))
    result["first"] = [c["root"] for c in rows if not c["full"]["baseline"] and c["full"]["combined"]]
    result["rival"] = [c["root"] for c in rows if len(c["full"]["baseline"])==1 and len(c["full"]["combined"])==2]
    result["tested"] = sum(bool(c["full"]["tests"]) for c in rows)
    result["rules"] = {name:dict(Counter(t for c in rows for t in {r["status"] for r in c["full"]["tests"] if r["rule"]==name}))
                       for name in sorted({r["rule"] for c in rows for r in c["full"]["tests"]})}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path)
    parser.add_argument("--case")
    parser.add_argument("--save",action="store_true")
    args = parser.parse_args()
    if args.save and (args.case or not args.archive):
        parser.error("Save only a complete audited run")
    source = [(k,c,x) for k,c,x in load(args.archive) if not args.case or k==args.case]
    check(source, "No eligible case")
    subprocess.run([prior.LAKE,"build","DecisionPrinciples.V1"],cwd=pilot.LIB,check=True)
    runs = prior.lean(HERE/"Run.lean", [r for _,c,x in source for r in variants(c,x)])
    check(len(runs)==len(source)*7,"run count")
    results = {}
    for i,(k,c,x) in enumerate(source):
        batch = runs[i*7:i*7+7]
        validate(k,c,batch)
        results[k] = dict(root=k,cohort=c["cohort"],observations=x,request=request(c,x),
                          original={key:c["full"][key] for key in ("recorded","position")},
                          full=batch[0],early=batch[1])
    if args.case:
        check(results[args.case]==json.loads((HERE/"results.json").read_text())[args.case],"trace drift")
        print(json.dumps(results[args.case],indent=2))
        return
    gaps = [r for r in results.values() if r["cohort"]=="reserve" and r["original"]["recorded"]=="noAnchor"]
    check(len(gaps)==16,"gap count")
    report = dict(all=summarize(list(results.values())),gaps=summarize(gaps))
    for name, payload in [("results",results),("counts",report)]:
        target = HERE/(name+".json")
        if args.save:
            with target.open("x") as out:
                json.dump(payload,out,sort_keys=True,indent=2 if name=="counts" else None,separators=None if name=="counts" else (",",":"))
                out.write("\n")
        check(payload==json.loads(target.read_text()), name+" drift")
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
