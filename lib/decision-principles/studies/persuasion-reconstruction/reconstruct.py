"""Replay explanation candidates against both records without training or model calls."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"persuasion-final"))
import finish
from translate import DESCRIPTIONS
from finish import pilot, prior, check

MENU = [dict(key="G", routes=["assistance", "participate"]),
        dict(key="K", routes=["reserve", "preserveOption", "screenClaims", "lowerExposure", "wait", "meetStandard"])]
DELIVERY = {"question":"allocationQuery", "doubt":"distrust", "confidence":"effective", "failure":"failure"}


def read(file):
    with (HERE/file).open() as src:
        return list(csv.DictReader(src, delimiter="|"))


def eligible():
    edits = {r["root"]:r for r in pilot.read("eligibility.psv")}
    first = [{**r, **edits.get(r["root"], {})} for r in pilot.read("cases.psv")]
    batches = [(pilot, first, None), (prior, prior.read("cases.psv"), "both"),
               (finish, finish.read("development.psv")+finish.read("reserve.psv"), "refined")]
    for study, batch, test in batches:
        scores = json.loads((study.HERE/"scores.json").read_text())
        for r, s in zip(batch, scores, strict=True):
            check(r["root"] == s["root"], "Misaligned scores")
            if r["menu"] != "control":
                yield r, s, s["tests"][test]["fit"] if test else s["fit"]


def evidence(row, earlier, reply):
    items = []
    def add(turn, facts, detail, at=False):
        check(bool(detail) and detail != "-", row["root"])
        items.append(dict(turn=turn, facts=facts.split(","), detail=detail, at=at))
    for code, refs in pilot.codes(row["cue"]).items():
        if code == "recipientNeed":
            for t in refs:
                add(t, "need", "They acknowledged a need or the importance of helping.")
        elif code == "sourceDoubt":
            if "evidence" not in row:
                for t in refs:
                    add(t, "allocationQuery", "They raised a question or concern about delivery or reliability.")
        else:
            raise ValueError(code)
    if row.get("deliveryRef", "-") != "-":
        key = row["evidence"]
        add(row["deliveryRef"], DELIVERY[key], DESCRIPTIONS[
            {"question":"q", "doubt":"d", "confidence":"t", "failure":"f"}[key]])
    for t in pilot.codes(row["signal"]).get("limitedFunds", []):
        add(t, "scarcity", "They described a personal budget constraint.")
    if row.get("floor") == "some":
        add(row["floorRef"], "room", "They said some amount was affordable.")
    for r in earlier:
        add(r["turn"], r["facts"], r["detail"])
    if reply and reply["facts"] != "-":
        add(row["stop"], reply["facts"], reply["detail"], True)
    return sorted(items, key=lambda item:int(item["turn"]))


def load_cases(archive):
    rows = list(eligible())
    roots = {r["root"] for r, _, _ in rows}
    replies = read("disclosure.psv")
    by_root = {r["root"]:r for r in replies}
    check(len(roots) == len(rows) == 285 and len(by_root) == len(replies) == 279, "Cohort")
    prior_rows, context = defaultdict(list), defaultdict(list)
    for index, file in [(prior_rows,"prior.psv"), (context,"context.psv")]:
        for r in read(file):
            check(r["root"] in roots, file)
            index[r["root"]].append(r)
    if archive:
        groups = prior.screen(archive)[0]
        amounts = pilot.outcomes(archive, [r for r, _, _ in rows], groups)
        stops = {r["root"]: r["stop"] for r, _, _ in rows}
        for g in read("gaps.psv"):
            check(int(g["turn"])<=int(stops[g["root"]]) and
                  any(t["id"]==g["turn"] and t["meta"]["role"]==1 for t in groups[g["root"]]), "Gap reference")
    for row, score, old in rows:
        k = row["root"]
        reply = by_root.get(k)
        check(bool(reply) == (row["stop"] != "-"), k+" disclosure")
        position = reply["position"] if reply else "?"
        check(position in ("?", "G", "K"), k)
        items = evidence(row, prior_rows[k], reply)
        for x in items:
            check(x["at"] or int(x["turn"]) <= int(row["through"]), k+" cutoff")
        if archive:
            speakers = {t["id"]:t["meta"]["role"] for t in groups[k]}
            turns = [x["turn"] for x in items+context[k]] + ([row["stop"]] if reply else [])
            check(all(speakers[t] == 1 for t in turns), k+" speaker")
            check(Decimal(amounts[k]) == Decimal(score["amount"]), k+" outcome")
        facts = list(dict.fromkeys(f for x in items for f in x["facts"]))
        yield dict(root=k, cohort=row.get("cohort","earlier"), old=old, stop=row["stop"],
                   items=items, context=context[k], request=dict(situation=dict(menu=MENU, facts=facts),
                   position=None if position=="?" else position, recorded=score["observed"]))


def variants(case):
    r = case["request"]
    facts = list(dict.fromkeys(f for x in case["items"] if not x["at"] for f in x["facts"]))
    swap = {"G":"K","K":"G",None:None}
    shared = [route for option in MENU for route in option["routes"]]
    def change(**data):
        return dict(r, situation={**r["situation"], **data})
    return [r, change(facts=facts), change(facts=[]), change(menu=MENU[::-1]),
            dict(r, recorded=swap[r["recorded"]], position=swap[r["position"]]),
            change(menu=[dict(o, routes=shared) for o in MENU]),
            change(menu=[dict(o, key=swap[o["key"]]) for o in MENU])]


def replay(cases):
    requests = [r for c in cases for r in variants(c)]
    runs = prior.lean(HERE/"Run.lean", requests)
    check(len(requests)==len(runs), "Missing traces")
    for i, c in enumerate(cases):
        full, before, empty, reverse, changed, equal, renamed = runs[7*i:7*i+7]
        k = c["root"]
        check(full == reverse, k+" order")
        check(full["chains"] == changed["chains"] and full["directions"] == changed["directions"], k+" label")
        opposite = {"noAnchor":"noAnchor","bothSides":"bothSides","alignedOnly":"rivalOnly",
                    "rivalOnly":"alignedOnly",None:None}
        for field in ("recorded", "position"):
            check(opposite[full[field]] == changed[field] == renamed[field], k+" audit")
        for a,b in zip(full["chains"], renamed["chains"], strict=True):
            check(dict(a, kept=[{"K":"G","G":"K"}[x] for x in a["kept"]]) == b, k+" renaming")
        check(not empty["directions"] and not equal["directions"], k+" unsupported")
        check(all(not x["kept"] or x["kept"]==["G","K"] for x in equal["chains"]), k+" tie")
        c.update(before=before, full=full)


def counts(cases):
    known = [c for c in cases if c["request"]["position"]]
    result = dict(n=len(cases), positions=len(known),
                  different=sum(c["request"]["position"]!=c["request"]["recorded"] for c in known),
                  old=dict(Counter(c["old"] for c in cases)))
    for key in ("before","full"):
        result[key] = dict(Counter(c[key]["recorded"] for c in cases))
    result["newAnchors"] = sum(not c["before"]["directions"] and bool(c["full"]["directions"]) for c in cases)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive", type=Path)
    ap.add_argument("--case", dest="root")
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args()
    if args.save and (args.root or not args.archive):
        ap.error("Save a complete archive-checked run")
    for name in ("protocol","inputs"):
        pilot.lock(name+".sha256")
        prior.verify(name+".sha256")
    for name in ("protocol","development","reserve","results"):
        finish.verify(name+".sha256")
    subprocess.run([prior.LAKE,"build","DecisionPrinciples.V1"],cwd=pilot.LIB,check=True)
    cases = [c for c in load_cases(args.archive) if not args.root or c["root"]==args.root]
    check(cases, "No eligible case")
    replay(cases)
    if args.root:
        check(cases[0] == json.loads((HERE/"results.json").read_text())[args.root], "Case drift")
        print(json.dumps(cases[0],indent=2))
        return
    reserve = [c for c in cases if c["cohort"]=="reserve"]
    expected = {c["root"] for c in reserve if c["old"]=="open" and c["full"]["recorded"]=="noAnchor"}
    gaps = read("gaps.psv")
    check({x["root"] for x in gaps} == expected and len(gaps)==len(expected), "Gap audit drift")
    report = {}
    for name, group in [("all", cases), ("reserve", reserve)]:
        report[name] = counts(group)
        report[name+"Open"] = counts([c for c in group if c["old"]=="open"])
    for name, data in [("results", {c["root"]:c for c in cases}), ("counts", report)]:
        path = HERE/(name+".json")
        if args.save:
            with path.open("x") as dst:
                json.dump(data, dst, separators=(",",":") if name=="results" else None, indent=None if name=="results" else 2)
                dst.write("\n")
        check(data == json.loads(path.read_text()), name+" drift")
    print(json.dumps(report, indent=2))


if __name__=="__main__":
    main()
