"""Replay the frozen CaSiNo study against a local upstream casino.json."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

STUDY = Path(__file__).resolve().parent
ROOT = STUDY.parents[1]
SOURCE_SHA = "4f2c4560a0070906ed018c3f0766e35f8f8f31b36274ebf35b608621915744ab"
ISSUES = ("Food", "Water", "Firewood")
ACTORS = ("mturk_agent_1", "mturk_agent_2")
WORDS = {"Food": r"\bfood\b", "Water": r"\bwaters?\b", "Firewood": r"\b(?:firewoods?|wood)\b"}
# Only causal attributions of a concession, not a bare willingness to trade.
CUE = re.compile(r"\b(?:since|because|as) (you|i) (?:already |kindly )?"
                 r"(?:gave (?:me|you)|let (?:me|you) (?:have|take)|compromised on|"
                 r"agreed to (?:give|let)|yielded|gave up)\b", re.I)
THANKS = re.compile(r"\b(?:appreciate|thanks? for) your (?:generosity|compromise|concession)\b", re.I)


def hash_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rank_code(info):
    order = info["value2issue"]
    if set(order) != {"High", "Medium", "Low"} or set(order.values()) != set(ISSUES):
        raise ValueError("invalid priority permutation")
    return "".join(next(key[0] for key in order if order[key] == issue) for issue in ISSUES)


def concession_cues(turns, shared):
    """Attribute the giver from a reason about a DIFFERENT good. No quantities are read."""
    cues = []
    for i, turn in enumerate(turns):
        text = turn["text"]
        for match in [*CUE.finditer(text), *THANKS.finditer(text)]:
            clause = re.split(r"[.!?,;]", text[match.end():], maxsplit=1)[0]
            named = [x for x in ISSUES if re.search(WORDS[x], clause, re.I)]
            if not named or shared in named:
                continue
            # Link the residual issue to this turn or the preceding question.
            context = text[:match.start()] + " " + (turns[i-1]["text"] if i else "")
            if not re.search(WORDS[shared], context, re.I):
                continue
            speaker = ACTORS.index(turn["id"])+1
            other_gave = match.re == THANKS or match[1].lower() == "you"
            giver = 3-speaker if other_gave else speaker
            cues.append({"turn": i+1, "giver": giver, "reason": text[match.start():match.end()]+clause})
    return cues


def prediction_table():
    run = subprocess.run(["lake", "env", "lean", "--run", "studies/casino/Predict.lean"],
                         cwd=ROOT, check=True, capture_output=True, text=True)
    table = {}
    for line in run.stdout.splitlines():
        a, b, giver, *outputs = line.split("\t")
        table[a,b,giver] = [s.split(",") if s else [] for s in outputs]
    if len(table) != 108:
        raise ValueError("incomplete Lean decision table")
    return table


def analyze(record, table):
    cid = record["dialogue_id"]
    log = record["chat_logs"]
    i = next((j for j,t in enumerate(log) if t["text"] == "Submit-Deal"), None)
    if i is None:
        return {"id": cid, "status": "no formal proposal"}
    priorities = [rank_code(record["participant_info"][actor]) for actor in ACTORS]
    a, b = priorities
    # No formal offer payload, response, score or later utterance enters prediction.
    cues = []
    if sorted(zip(a,b)) == [("H","L"),("L","H"),("M","M")]:
        cues = concession_cues(log[:i], ISSUES[a.index("M")])
    givers = {str(c["giver"]) for c in cues}
    giver = next(iter(givers)) if len(givers) == 1 else "?"
    trade, balanced, repaid = table[a,b,giver]
    restricted = trade if len(trade) < 64 else []
    candidates = repaid or balanced or restricted
    # Score only after the full candidate set has been selected.
    offer = log[i]
    x = offer["task_data"]["issue2youget"]
    y = offer["task_data"]["issue2theyget"]
    if set(x) != set(ISSUES) or set(y) != set(ISSUES):
        raise ValueError(f"{cid}: incomplete submission")
    if any(not 0 <= int(x[k]) <= 3 or not 0 <= int(y[k]) <= 3 or int(x[k])+int(y[k]) != 3 for k in ISSUES):
        return {"id": cid, "status": "outside three-unit full allocation"}
    if offer["id"] not in ACTORS:
        raise ValueError("invalid actor")
    first = x if offer["id"] == ACTORS[0] else y
    actual = "".join(str(int(first[k])) for k in ISSUES)
    return {"id": cid, "status": "scored", "turn": i+1, "ranks": priorities,
            "giver": giver, "cues": cues, "actual": actual, "candidates": candidates,
            "stage_sizes": list(map(len,[restricted,balanced,repaid])),
            "stage_hits": [actual in choices for choices in (restricted,balanced,repaid)]}


def summarize(rows):
    scored = [r for r in rows if r["status"]=="scored"]
    stages = {}
    for j,name in enumerate(["priority", "priority_and_balance", "with_reciprocity"]):
        used = [r for r in scored if r["stage_sizes"][j]]
        stages[name] = {"applicable": len(used), "contains_actual": sum(r["stage_hits"][j] for r in used),
                        "candidate_counts": dict(Counter(r["stage_sizes"][j] for r in used))}
    return {"dialogues":len(rows), "dispositions":dict(Counter(r["status"] for r in rows)),
            "stages":stages, "abstained_on_scored":sum(not r["candidates"] for r in scored),
            "any_chain_contains_actual":sum(r["actual"] in r["candidates"] for r in scored),
            "unique_correct":sum(r["candidates"]==[r["actual"]] for r in scored),
            "unique_incorrect":sum(len(r["candidates"])==1 and r["actual"] not in r["candidates"] for r in scored)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("split", choices=["development","check"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    freeze = json.loads((STUDY/"freeze.json").read_text()) if args.split=="check" else None
    if freeze:
        for filename, expected in freeze["files"].items():
            if hash_file(ROOT/filename) != expected:
                raise ValueError(f"frozen file changed: {filename}")
    if hash_file(args.source) != SOURCE_SHA:
        raise ValueError("unexpected corpus revision")
    records = json.loads(args.source.read_text())
    if sorted(r["dialogue_id"] for r in records) != list(range(1030)):
        raise ValueError("missing or duplicate dialogue ID")
    table = prediction_table()
    rows = [analyze(r, table) for r in records if (r["dialogue_id"]<150)==(args.split=="development")]
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output/"trials.tsv").open("w") as f:
        cols = ["id","status","turn","ranks","giver","actual","candidates","stage_sizes","stage_hits","cues"]
        writer = csv.DictWriter(f,cols,delimiter="\t",lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({k:json.dumps(v,separators=(",",":")) if isinstance(v,list) else v for k,v in r.items()})
    summary = summarize(rows)
    (args.output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))


if __name__ == "__main__":
    main()
