"""Replay the PersuasionForGood pilot offline. Only --archive requires original data."""
import argparse
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1]
PAGES = LIB.parents[1] / "pages"
sys.path.insert(0,str(PAGES))
import case_runs
import sample


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f, delimiter="|"))


def codes(value):
    if value == "-":
        return {}
    return {s.split("@")[0]:s.split("@")[1].split(",") for s in value.split(";")}


def factors(row):
    cue, signal = codes(row["cue"]), codes(row["signal"])
    ident = "PFG-" + row["root"]
    check(set(cue) <= {"recipientNeed","sourceDoubt","care"} and set(signal) <= {"limitedFunds"},ident)
    return dict(source=ident, evidenceRef=ident+"/"+row["cue"], cues=[c for c in cue if c!="care"],
                stated=["care"] if "care" in cue else [], signal=next(iter(signal),None),
                basis="additional" if signal else "assumed", signalRef=ident+"/"+row["signal"] if signal else "",
                pressureRef="",options=[dict(key="G",routes=["assistance"],pressure=None),
                                        dict(key="K",routes=["reserve"],pressure=None)])


def variants(f):
    g,k = f["options"]
    return {"base":f, "reverse":dict(f,options=[k,g]),
            "noEvidence":dict(f,cues=[],stated=[],signal=None,basis="assumed",signalRef="",evidenceRef=""),
            "bothAssist":dict(f,options=[g,dict(k,routes=["reserve","assistance"])]),
            "bothReserve":dict(f,options=[dict(g,routes=["assistance","reserve"]),k]),
            "dropAssistance":dict(f,options=[dict(g,routes=[]),k])}


def lean(items, mode):
    lake = shutil.which("lake") or str(Path.home()/".elan/bin/lake")
    result = subprocess.run([lake,"env","lean","--run",str(PAGES/"CaseTrace.lean"),mode],
        cwd=LIB,text=True,input="".join(json.dumps(item)+"\n" for item in items),
        stdout=subprocess.PIPE,check=True)
    return [json.loads(line) for line in result.stdout.splitlines()]


def forward(rows):
    fs = [factors(r) for r in rows]
    for f in fs:
        case_runs.translated_request(f,"G")
    traces = iter(lean([v for f in fs for v in variants(f).values()],"--forward"))
    result = []
    for f in fs:
        vv = {k:next(traces) for k in variants(f)}
        base = vv["base"]
        check(all(v["source"]==f["source"] for v in vv.values()),f["source"])
        check(set(base["kept"])==set(vv["reverse"]["kept"]) and base["state"]==vv["reverse"]["state"],"Order effect")
        check(vv["noEvidence"]["kept"]==["G","K"],"Missing facts produced a winner")
        result.append(dict(factors=f,trace=base,tests={k:v["kept"] for k,v in vv.items() if k!="base"}))
    check(next(traces,None) is None,"Extra Lean output")
    return result


def validate_archive(path,rows,split):
    groups,manifest,selection = sample.sample(path)
    check(selection==[r["root"] for r in rows],"Different pilot")
    check(manifest==split,"Changed group membership")
    for r in rows:
        root = r["root"]
        turns = {t["id"]:t for t in groups[root]}
        ids = list(turns)
        end = ids.index(r["through"])
        if r["stop"]=="-":
            check(end==len(ids)-1,root)
        else:
            check(end<ids.index(r["stop"]) and turns[r["stop"]]["meta"]["role"]==1,root)
        if r["offer"]!="-":
            check(ids.index(r["offer"])<=end and turns[r["offer"]]["meta"]["role"]==0,root)
        else:
            check(r["menu"]=="control",root)
        for column in ("cue","signal"):
            for refs in codes(r[column]).values():
                for i in refs:
                    check(ids.index(i)<=end and turns[i]["meta"]["role"]==1,root+" evidence outside prefix")
    return groups


def outcomes(path,rows,groups):
    with zipfile.ZipFile(path) as z:
        meta = json.load(z.open(sample.BASE+"conversations.json"),parse_float=Decimal)
    values = {}
    for row in rows:
        key = row["root"]
        m = meta[key]
        check({t["user"] for t in groups[key] if t["meta"]["role"]==1}=={m["user_ee"]},key)
        value = Decimal(m["donation_ee"])
        check(value>=0 and value.is_finite(),key)
        values[key] = str(value)
    return values


def score(rows, predictions, amounts):
    requests = []
    for r,p in zip(rows,predictions,strict=True):
        observed = "G" if Decimal(amounts[r["root"]])>0 else "K"
        for key in [observed,"G" if observed=="K" else "K"]:
            requests.append(case_runs.translated_request(p["factors"],key))
    scored = lean(requests,"--score")
    result = []
    for i,(r,p) in enumerate(zip(rows,predictions,strict=True)):
        actual,other = scored[2*i:2*i+2]
        check(actual["forward"]==other["forward"]==p["trace"],"Observed key affected prediction")
        result.append(dict(root=r["root"],observed=requests[2*i]["observed"],
                           amount=amounts[r["root"]],fit=actual["fit"],flipped=other["fit"]))
    return result


def lock(name):
    for line in (HERE/name).read_text().splitlines():
        sha,rel = line.split()
        check(hashlib.sha256((HERE/rel).read_bytes()).hexdigest()==sha,f"Changed frozen file {rel}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive",type=Path)
    ap.add_argument("--freeze",action="store_true")
    ap.add_argument("--reveal",action="store_true")
    args=ap.parse_args()
    lock("protocol.sha256")
    rows = read("cases.psv")
    split = {r["root"]:(r["component"],r["split"],r["pilot"]) for r in read("split.psv")}
    check(len(rows)==19 and len(split)==1017 and {r["root"] for r in rows}=={k for k,v in split.items() if v[2]!="-"},"Bad sample")
    if args.archive:
        groups=validate_archive(args.archive,rows,split)
    subprocess.run([shutil.which("lake") or str(Path.home()/".elan/bin/lake"),"build","DecisionPrinciples.V1"],cwd=LIB,check=True)
    pred=forward(rows)
    blob=json.dumps(pred,indent=2,sort_keys=True)+"\n"
    if args.freeze:
        check(args.archive and not args.reveal,"Validate against transcripts first")
        with (HERE/"forward.json").open("x") as dst:
            dst.write(blob)
        for r,p in zip(rows,pred):
            print(r["root"],r["menu"],p["trace"]["kept"])
        return
    lock("inputs.sha256")
    check(blob==(HERE/"forward.json").read_text(),"Prediction drift")
    if args.reveal:
        check(args.archive,"Need archive for first scoring")
        with (HERE/"amounts.json").open("x") as dst:
            json.dump(outcomes(args.archive,rows,groups),dst,indent=2)
            dst.write("\n")
    amounts=json.loads((HERE/"amounts.json").read_text())
    if args.archive:
        check(amounts==outcomes(args.archive,rows,groups),"Outcome mismatch")
    results=score(rows,pred,amounts)
    payload=json.dumps(results,indent=2)+"\n"
    if args.reveal:
        with (HERE/"scores.json").open("x") as dst:
            dst.write(payload)
    check(payload==(HERE/"scores.json").read_text(),"Scoring drift")
    for r,s,p in zip(rows,results,pred,strict=True):
        print(r["root"],r["menu"],p["trace"]["kept"],s["amount"],s["fit"])


if __name__=="__main__":
    main()
