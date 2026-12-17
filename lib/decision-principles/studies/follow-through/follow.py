"""Replay later choices with unchanged rules and separate answer streams."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
FOUND = HERE.parent/"foundations"
OLD = HERE.parent/"standards-transfer"
RUN = HERE/"Run.lean"
sys.path.insert(0,str(OLD))
from transfer import check, lean, PAGES, LIB, LAKE, codes
from select_cases import originals, digest


def read(path):
    with path.open() as f:
        rows = list(csv.DictReader(f,delimiter="|"))
    check(all(None not in r and all(r.values()) for r in rows),str(path))
    return rows


def indexed(name):
    rows = read(HERE/(name+".psv"))
    by_key = {r["key"]:r for r in rows}
    check(len(rows)==len(by_key),name)
    return by_key


def verify(root):
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        sha,path = line.split()
        check(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==sha,path)
    manifest, cases, audit = map(indexed,("sources","cases","audit"))
    check(manifest.keys()==cases.keys()|audit.keys() and not cases.keys() & audit.keys(),"manifest")
    with gzip.open(OLD/"inventory.psv.gz","rt") as f:
        inv = {r["key"]:r for r in csv.DictReader(f,delimiter="|")}
    old = {r["source"] for r in read(HERE.parent/"rival-motives/sources.psv")}
    earlier = {r["key"] for r in read(OLD/"extra.psv")+read(HERE.parent/"priority-transfer/sample.psv")}
    used = {r["group"] for k,r in inv.items() if r["sample"]!="-" or k in earlier|old}
    for k,r in manifest.items():
        check(inv[k]["split"]==r["split"],k)
        if k in old:
            check(k in audit,k+" repeated")
        else:
            group = inv[k]["group"]
            check(r["split"]=="development" and group not in used,k+" split or duplicate")
            used.add(group)
    if root:
        hashes = {k:digest(t) for k,t,*_ in originals(root) if k in manifest}
        check(hashes=={k:r["sha256"] for k,r in manifest.items()},"changed source")


def plan(row):
    flags = {f:{"1":True,"0":False,"?":None}[row[f]]
             for f in ("available","alone","focal","pause","promise","social","outing")}
    return dict(key=row["id"],channel=None if row["channel"]=="?" else row["channel"],
                across=None,candid=None,**flags)


def baseline(k,clue,pair):
    return dict(source=k,evidenceRef=k+"/account",cues=codes(clue["cue"]),stated=codes(clue["stated"]),
                signal=None,basis="assumed",signalRef="",pressureRef="",
                options=[dict(key=p["id"],routes=codes(p["routes"]),pressure=None) for p in pair])


def social():
    cases,first,scope = map(indexed,("cases","initial","scope"))
    check(cases.keys()==first.keys()==scope.keys(),"case alignment")
    choices = defaultdict(list)
    for p in read(HERE/"options.psv"):
        choices[p["key"],p["round"]].append(p)
    ids = [(k,i) for k in cases for i in ("1","2")]
    check(set(ids)==choices.keys(),"menus")
    frames,controls,pairs = [],[],[]
    for k,i in ids:
        rows = choices[k,i]
        clue = first[k]
        plans = [plan(r) for r in rows]
        frames.append(dict(plans=plans,clues=[dict(fact=clue["fact"],basis=clue["basis"])] if i=="1" else []))
        controls.append(dict(plans=[dict(p,key="_"+p["key"]) for p in reversed(plans)],clues=[]))
        pairs.extend(((k,i),baseline(k,clue,pair)) for pair in combinations(rows,2))
    n = len(ids)
    out = lean(RUN,frames+controls,"--social")
    episodes = {}
    for key,frame,v,ctrl in zip(ids,frames,out[:n],out[n:]):
        original = {p["rule"]:set(p["kept"]) for p in v["menu"]["predictions"]}
        altered = {p["rule"]:{x[1:] for x in p["kept"]} for p in ctrl["menu"]["predictions"]}
        check(original==altered and not ctrl["supported"],str(key)+" order, labels or missing evidence")
        episodes[key] = dict(options=choices[key],input=frame,forward=v,baseline=[])
    for (key,b),v in zip(pairs,lean(PAGES/"CaseTrace.lean",[b for _,b in pairs],"--forward")):
        episodes[key]["baseline"].append(dict(input=b,forward=v))
    later = indexed("outcomes")
    check(later.keys()==cases.keys(),"outcomes")
    data = {}
    for k,c in cases.items():
        rounds = [episodes[k,i] for i in ("1","2")]
        kind = scope[k]["kind"]
        access = all(r["forward"]["available"] for r in rounds)
        check(kind in ("accessUnknown","revision","newChoice","initiative") and access==(kind!="accessUnknown"),k)
        data[k] = dict(case=c,kind=kind,clue=first[k],rounds=rounds,
                       request=dict(menus=[r["forward"]["menu"] for r in rounds],
                                    answers=[first[k]["observed"],later[k]["observed"]],
                                    comparable=access and kind in ("newChoice","initiative")))
    return data


def trials(split):
    with gzip.open(FOUND/split/"trials.jsonl.gz","rt") as f:
        return [v for v in map(json.loads,f) if v["family"]=="time"]


def timing(raw):
    rows = trials("check")
    if raw:
        sys.path.insert(0,str(FOUND))
        import study
        with study.CORPUS.open("rb") as f:
            check(hashlib.file_digest(f,"sha256").hexdigest()==study.SOURCE_SHA,"Psych-101 source")
        frames,answers,_ = study.extract("check")
        check([dict(a,inputs=f) for f,a in zip(frames,answers) if a["family"]=="time"]==
              [{k:v for k,v in r.items() if k!="rules"} for r in rows],"time transcript")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"menus.jsonl"
        path.write_text("".join(json.dumps(r["inputs"])+"\n" for r in rows))
        proc = subprocess.run([LAKE,"env","lean","--run",str(FOUND/"Predict.lean"),str(path)],
                              cwd=LIB,text=True,stdout=subprocess.PIPE,check=True)
    predictions = list(map(json.loads,proc.stdout.splitlines()))
    check(predictions==[r["rules"] for r in rows],"changed time prediction")
    data = {}
    for r,p in zip(rows,predictions):
        trial = data.setdefault(str(r["person"]),dict(rounds=[],request=dict(menus=[],answers=[],comparable=True)))
        prior = trial["rounds"]
        check(not prior or (prior[-1]["line"]==r["line"] and prior[-1]["trial"]<r["trial"]),"order")
        prior.append(r)
        rules = [dict(rule=name,kept=["L","R"] if choice in ("=","?") else [choice])
                 for name,(_,_,choice) in p.items()]
        trial["request"]["menus"].append(dict(keys=["L","R"],predictions=rules))
        trial["request"]["answers"].append(r["actual"])
    return data


def replay(records):
    reqs = [r["request"] for r in records]
    controls = []
    for req in reqs:
        ans = req["answers"]
        other = next(x for x in req["menus"][-1]["keys"] if x!=ans[-1])
        controls.append(dict(req,answers=ans[:-1]+[other]))
    n = len(records)
    results = lean(RUN,reqs+controls)
    for record,run,control in zip(records,results[:n],results[n:]):
        for mode in ("strict","includingTies"):
            real,changed = run[mode],control[mode]
            a,b = real["steps"],changed["steps"]
            check(real["initial"]==changed["initial"] and a[:-1]==b[:-1] and
                  all(a[-1][k]==b[-1][k] for k in ("before","predictions","separates")),"future answer leakage")
            check(all(set(s["remaining"])<=set(s["before"]) for s in a),"reinstated rule")
        record["result"] = run


def counts(data):
    series = [v for v in data.values() if v["result"]["comparable"]]
    runs = [v["result"]["strict"] for v in series]
    def sizes(field):
        return dict(Counter(("none","one","many")[min(2,len(r[field]))] for r in runs))
    return dict(total=len(data),included=len(series),initial=sizes("initial"),final=sizes("finalRules"),
                separate=sum(any(s["separates"] for s in r["steps"]) for r in runs),
                lost=sum(r["initial"]!=r["finalRules"] for r in runs),
                lostSole=sum(any(len(s["before"])==1 and s["removed"]!=[] for s in r["steps"]) for r in runs))


def time_counts(data):
    dev = Counter(r["actual"] for r in trials("development"))
    position = dev.most_common(1)[0][0]
    next_test,first_split,after_split = Counter(),Counter(),Counter()
    answers, repeats, forecast = Counter(), Counter(), Counter()
    for v in data.values():
        answers.update(v["request"]["answers"])
        # Descriptive audit added after the first replay. Ignore the printed response keys.
        repeated = [(a,b) for a,b in combinations(v["rounds"],2) if a["inputs"]==b["inputs"]]
        repeats["people"]+=int(bool(repeated))
        repeats["changed"]+=int(any(a["actual"]!=b["actual"] for a,b in repeated))
        steps = v["result"]["strict"]["steps"]
        split = next((i for i,s in enumerate(steps) if s["separates"]),None)
        if split is not None:
            first_split[str(len(steps[split]["remaining"]))]+=1
        sole = next((i for i,s in enumerate(steps) if len(s["before"])==1),None)
        if sole is not None:
            s = steps[sole]
            grade = "open" if len(s["predictions"][0]["kept"])>1 else "wrong" if s["removed"] else "match"
            forecast[" or ".join(s["predictions"][0]["kept"])]+=1
            next_test[grade]+=1
            next_test["baseline"]+=int(v["request"]["answers"][sole+1]==position)
            if split is not None and split+1==sole:
                after_split[grade]+=1
    return dict(**counts(data),development=dev,answers=answers,position=position,firstSplit=first_split,
                repeats=repeats,forecast=forecast,nextTest=next_test,immediatelyAfterSplit=after_split)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--case")
    group.add_argument("--person")
    group.add_argument("--save",action="store_true")
    parser.add_argument("--corpus",type=Path)
    args = parser.parse_args()
    verify(args.corpus)
    subprocess.run([LAKE,"env","lean",str(HERE/"Check.lean")],cwd=LIB,check=True)
    pairs = social()
    time = timing(args.corpus)
    replay([*pairs.values(),*time.values()])
    renewed = {k:v for k,v in pairs.items() if v["kind"]=="newChoice"}
    totals = dict(social=counts(pairs),renewed=counts(renewed),timing=time_counts(time))
    for filename,obj in [("social.json",pairs),("timing.json.gz",time),("counts.json",totals)]:
        path = HERE/filename
        compressed = path.suffix==".gz"
        if args.save:
            raw = (json.dumps(obj,sort_keys=True,indent=None if compressed else 2)+"\n").encode()
            with path.open("xb") as f:
                f.write(gzip.compress(raw,mtime=0) if compressed else raw)
        else:
            with (gzip.open if compressed else open)(path,"rt") as f:
                check(json.load(f)==obj,filename+" drift")
    print(json.dumps(pairs[args.case] if args.case else time[args.person] if args.person else totals,indent=2))


if __name__=="__main__":
    main()
