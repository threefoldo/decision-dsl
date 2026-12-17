"""Replay the three narrative pilots offline. Verify predictions before opening answers."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

import audit
from inventory import HERE, ROOT, check, digest, file_hash
sys.path.insert(0, str(ROOT/"pages"))
import batch_runs
from case_runs import codes

ENGINE = ROOT/"releases/decision-principles/experimental-20261214"
SWAP = {"A":"B", "B":"A"}
FLIP = {"single":"contrary", "contrary":"single", "open":"open"}
OTHER = {"alignedOnly":"rivalOnly", "rivalOnly":"alignedOnly",
         "bothSides":"bothSides", "noAnchor":"noAnchor"}


def inputs(sample, f):
    """Only source locators and structured codes. No answer, status, reader or problem text."""
    source = sample["source"]
    order = [1,2] if int(digest(source),16)%2 == 0 else [2,1]
    labels = dict(zip("AB",order))
    routes = [codes(f["oneRoutes"]),codes(f["twoRoutes"])]
    options = [dict(key=k, routes=routes[p-1], pressure=None) for k,p in labels.items()]
    factors = dict(source=source, evidenceRef=source+"/lines/"+f["evidence"],
                   cues=codes(f["cues"]), stated=codes(f["stated"]), signal=None, basis="assumed",
                   signalRef="", pressureRef="", options=options)
    proposal = int(f["proposal"])
    plans = [dict(key=k, participates=p==proposal if proposal else None) for k,p in labels.items()]
    evidence = dict(signals=codes(f["signals"]), preferredShare=None, reportedShare=None)
    return labels, factors, dict(plans=plans, evidence=evidence)


def variants(f, p):
    opts, plans = f["options"], p["plans"]
    def rename(rows):
        return [dict(r, key=SWAP[r["key"]]) for r in rows]
    same = (None if any(o["routes"] is None for o in opts)
            else list(dict.fromkeys(x for o in opts for x in o["routes"])))
    return {
        "original": (f, p),
        "reverse": (dict(f, options=opts[::-1]), dict(p, plans=plans[::-1])),
        "rename": (dict(f, options=rename(opts)), dict(p, plans=rename(plans))),
        "equal": (dict(f, options=[dict(o,routes=same) for o in opts]),
                  dict(p, plans=[dict(q,participates=plans[0]["participates"]) for q in plans])),
        "empty": (dict(f, cues=[], stated=[]), dict(p, evidence=dict(p["evidence"],signals=[]))),
        "missing": (dict(f, options=[dict(opts[0],routes=None),opts[1]]),
                    dict(p, plans=[dict(plans[0],participates=None),plans[1]])),
        "withoutStated": (dict(f, stated=[]), p),
        "withoutCues": (dict(f, cues=[]), p),
    }


def trace(requests, mode, cache):
    out = []
    for r in batch_runs.run(requests, mode, cache=cache):
        check("result" in r, f"CaseTrace {mode} failed at line {r['line']}")
        out.append(r["result"])
    return out


def standards(requests, score=False):
    path = HERE.parent/"standards-transfer/Run.lean" if score else HERE/"Forward.lean"
    process = subprocess.run([batch_runs.LAKE,"env","lean","--run",str(path)], cwd=HERE.parents[1],
                             text=True, input="".join(json.dumps(x)+"\n" for x in requests),
                             stdout=subprocess.PIPE, check=True)
    results = [json.loads(line) for line in process.stdout.splitlines()]
    check(len(results) == len(requests), "standards output length")
    return results


def controls(k, tests):
    orig = tests["original"]
    for name in ("reverse","rename"):
        def mapped(keys):
            return [SWAP[v] for v in keys] if name=="rename" else keys[::-1]
        base, changed = orig["goals"], tests[name]["goals"]
        check(base["state"] == changed["state"] and mapped(base["kept"]) == changed["kept"], k+name)
        check([[g,mapped(xs)] for g,xs in base["goals"]] == changed["goals"], k+" goals")
        first, other = orig["standards"], tests[name]["standards"]
        ds = first["directions"]
        check(other["directions"] == (mapped(ds) if name=="rename" else ds), k+" directions")
        check([dict(t,kept=mapped(t["kept"])) for t in first["tests"]] == other["tests"], k+" paths")
    for name in ("equal","empty","missing"):
        x = tests[name]
        check(x["goals"]["state"] == "open" and x["goals"]["kept"] == ["A","B"]
              and not x["standards"]["directions"]
              and all(t["kept"] == ["A","B"] for t in x["standards"]["tests"]), k+name)


def predict(sample, factors, cache):
    forecast, run = {}, {}
    for k,f in factors.items():
        labels, x, p = inputs(sample[k],f)
        forecast[k] = dict(labels=labels, factors=x, problem=p, tests={})
        for name, pair in variants(x,p).items():
            run[k,name] = pair
    goals = trace([x for x,_ in run.values()], "forward", cache)
    paths = standards([p for _,p in run.values()])
    for (k,name), g, s in zip(run,goals,paths,strict=True):
        check(g["source"] == sample[k]["source"], k)
        forecast[k]["tests"][name] = dict(goals=g, standards=s)
    for k,r in forecast.items():
        controls(k,r["tests"])
    return forecast


def evaluate(forecast, answers, cache):
    # The swapped answer is a software check only. No new behavioral observation.
    trials = []
    for k,a in answers.items():
        r = forecast[k]
        obs = next(key for key,pos in r["labels"].items() if pos == int(a["position"]))
        trials.extend([(k,obs),(k,SWAP[obs])])
    g = trace([dict(factors=forecast[k]["factors"], observed=o) for k,o in trials],"score",cache)
    s = standards([dict(problem=forecast[k]["problem"], observed=o) for k,o in trials],score=True)
    scores = {}
    for i,(k,obs) in enumerate(trials):
        saved = forecast[k]["tests"]["original"]
        check(g[i]["forward"] == saved["goals"], k+" answer changed goals")
        check(all(s[i]["forward"][n] == v for n,v in saved["standards"].items()), k+" answer changed paths")
        if i%2 == 0:
            scores[k] = dict(observed=obs, fit=g[i]["fit"], grade=s[i]["grade"],
                             priority=s[i]["forward"]["first"], reversePriority=s[i]["forward"]["reverse"],
                             without=s[i]["forward"]["without"])
        else:
            check(s[i-1]["forward"] == s[i]["forward"] and g[i]["fit"] == FLIP[g[i-1]["fit"]]
                  and s[i]["grade"] == OTHER[s[i-1]["grade"]], k+" answer change")
            scores[k]["swappedCheck"] = dict(fit=g[i]["fit"], grade=s[i]["grade"])
    return scores


def summary(sample, review, cases, answers, forecast, scores):
    def count(keys):
        pairs = [k for k in keys if k in cases]
        done = [k for k in pairs if k in scores]
        def outcomes(part):
            return dict(n=len(part), goals=dict(Counter(scores[k]["fit"] for k in part)),
                        standards=dict(Counter(scores[k]["grade"] for k in part)),
                        position=dict(Counter(answers[k]["position"] for k in part)))
        return dict(n=len(keys), status=dict(Counter(review[k]["status"] for k in keys)),
                    comparisons=len(pairs), completed=outcomes(done),
                    confirmed=outcomes([k for k in done if cases[k]["access"]=="confirmed"]),
                    unknown=outcomes([k for k in done if cases[k]["access"]=="unknown"]),
                    goalStates=dict(Counter(forecast[k]["tests"]["original"]["goals"]["state"] for k in pairs)),
                    missingRoutes=sum(any(o["routes"] is None for o in forecast[k]["factors"]["options"])
                                      for k in pairs))
    return {prefix or "all":{stage:count([k for k,r in sample.items()
                                         if k.startswith(prefix) and stage in ("all",r["screen"])])
                             for stage in ("all","hit","miss")} for prefix in ("","E","R","A")}


def store(name, obj, create):
    path = HERE/name
    data = obj if isinstance(obj,bytes) else (json.dumps(obj,sort_keys=True,indent=2)+"\n").encode()
    if create:
        with path.open("xb") as f:
            f.write(data)
    check(path.read_bytes() == data, "frozen output differs in "+name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--corpus", type=Path, help="Also verify all indexed texts, grouping and search")
    p.add_argument("--case", help="Display one reviewed record after checking the whole pilot")
    p.add_argument("--cache",type=Path,help="Optional local CaseTrace checkpoints")
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--freeze-forward",action="store_true",help="Initial capture, no answer file read")
    choice.add_argument("--freeze-scores",action="store_true",help="Initial scoring after forward freeze")
    args = p.parse_args()
    audit.hashes(HERE/"protocol.sha256")
    for name in ("selection","coding","revision"):
        audit.hashes(HERE/(name+".sha256"))
    for line in (ENGINE/"sources.sha256").read_text().splitlines():
        sha,path = line.split()
        check(file_hash(ROOT/path)==sha, path)
    sample,cases,factors = map(audit.read,["sample","cases","factors"])
    audit.validate(sample,cases,factors)
    totals, splits, queue = audit.inventory(sample,args.corpus)
    forward = predict(sample, factors, args.cache)
    store("forward.json",forward,args.freeze_forward)
    if args.freeze_forward:
        print("Frozen before scoring", len(forward), file_hash(HERE/"forward.json"))
        return
    for name in ("forward","answers","translator"):
        audit.hashes(HERE/(name+".sha256"))
    review, answers = audit.read("review"), audit.read("choices")
    differences, readings = audit.readings(sample,cases,factors,review,answers)
    scores = evaluate(forward,answers,args.cache)
    result = dict(inventories=totals, splits=splits, readings=readings,
                  study=summary(sample,review,cases,answers,forward,scores))
    for name, data in [("scores.json",scores), ("summary.json",result), ("audit.json",differences), ("queue.psv",queue)]:
        store(name,data,args.freeze_scores)
    if not args.freeze_scores:
        audit.hashes(HERE/"results.sha256")
    if args.case:
        k = args.case
        if k not in sample:
            p.error("Unknown sample key")
        print(json.dumps(dict(source=sample[k],review=review[k],case=cases.get(k),forward=forward.get(k),
                              choice=answers.get(k),score=scores.get(k),audit=differences[k]),indent=2))
    else:
        print(json.dumps(result["study"]["all"]["all"],indent=2))
        print(sum(totals.values()),"inventory rows verified",len(forward),"forecasts",len(scores),"scores")


if __name__=="__main__":
    main()
