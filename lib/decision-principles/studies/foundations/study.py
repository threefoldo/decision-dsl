"""Paired, answer-blind replay of prospect, discounting and exploration rules."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1]
CORPUS = LIB.parents[1]/"corpus/psych-101/raw/train/prompts_training.jsonl"
SOURCE_SHA = "7a370a94084acd6f73f20d6559214683cfadcab8a1f69e369df285ba75ccef01"
FAMILIES = {"peterson2021using/exp1.csv": "risk", "ruggeri2022globalizability/exp1.csv": "time",
            "wilson2014humans/exp1.csv": "explore"}
NUM = r"-?[0-9]+(?:\.[0-9]+)?"
ATOM = re.compile(rf"({NUM}) points with (unknown|{NUM}%)(?: chance| probability)")
DELAY = {"immediately": 0, "in one year": 1, "in two years": 2}
OPTION = re.compile(rf"(receiving|paying|receive) ({NUM})\$ (immediately|in one year|in two years) \(press (\w+)\)")


def parse_lottery(line):
    head = re.fullmatch(r"Option (\w+) delivers (?:either )?(.*)\.", line)
    if not head:
        return None
    body = head[2]
    # Every character must belong to a recognized outcome or its separator.
    tail = 0
    entries = []
    for m in ATOM.finditer(body):
        if body[tail:m.start()] not in ({""} if not entries else {", ", ", or ", " or "}):
            return None
        p = None if m[2] == "unknown" else str(Fraction(m[2][:-1])/100)
        entries.append([str(Fraction(m[1])), p])
        tail = m.end()
    return (head[1], entries) if entries and tail == len(body) else None


def tasks(record, family, dispositions):
    text = record["text"]
    if family == "risk":
        blocks = [b for b in text.split("\n\n") if b.startswith("Option ")][:4]
        for i, block in enumerate(blocks, 1):
            lines = block.splitlines()
            a, b = map(parse_lottery, lines[:2])
            picked = re.match(r"You press <<(\w+)>>", lines[2])
            if a is None or b is None or not picked:
                dispositions["unparsed risk block"] += 1
                continue
            yield i, {"left": a[1], "right": b[1]}, [a[0], b[0]], picked[1]
    elif family == "time":
        for i, line in enumerate(l for l in text.splitlines() if "You have the choice" in l):
            body, sep, response = line.partition(". You press ")
            if not sep: raise ValueError(line)
            offers = [OPTION.fullmatch(s) for s in body.removeprefix("You have the choice between ").split(" or ")]
            if len(offers) != 2 or not all(offers):
                dispositions["unparsed time wording"] += 1
                continue
            sides = [[str(Fraction(m[2]) * (-1 if m[1]=="paying" else 1)), DELAY[m[3]]] for m in offers]
            yield i+1, {"left":sides[0],"right":sides[1]}, [m[4] for m in offers], re.fullmatch(r"<<(\w+)>>\.", response)[1]
    else:
        label = re.search(r"labeled (\w+) and (\w+)\.", text)
        labels = list(label.groups())
        games = re.split(r"\n\n(?=Game \d+\.)", text)[1:13]
        for i, game in enumerate(games,1):
            first, sep, rest = game.partition("You press <<")
            horizon = re.search(r"There are (5|10) trials", first)
            forced = re.findall(r"You are instructed to press (\w+) and get (-?\d+) points", first)
            if not sep or not horizon or len(forced)!=4 or set(a for a,v in forced)!=set(labels):
                dispositions["unparsed forced trials"] += 1
                continue
            samples = [[v for a,v in forced if a==label] for label in labels]
            yield i, {"left": samples[0], "right":samples[1], "long":horizon[1]=="10"}, labels, rest.split(">>")[0]


def extract(split):
    frames, answers, dropped = [], [], Counter()
    with CORPUS.open("rb") as stream:
        for line_no, raw in enumerate(stream, 1):
            if not any(exp.encode() in raw[-200:] for exp in FAMILIES):
                continue
            rec = json.loads(raw)
            fam = FAMILIES[rec["experiment"]]
            pid = int(rec["participant"])
            # Participant 97 (previously illustrated) is development only.
            boundary, limit = (6, 27) if fam=="explore" else (100,300)
            if pid >= limit or (pid < boundary) != (split=="development"):
                continue
            for index, inputs, labels, picked in tasks(rec, fam, dropped):
                if len(set(labels))!=2 or picked not in labels: raise ValueError("bad option key")
                frames.append(dict(family=fam, **inputs))
                answers.append({"family":fam,"person":pid,"trial":index,"line":line_no,"keys":labels,
                                "actual":"L" if picked==labels[0] else "R"})
    return frames, answers, dropped


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split",choices=["development","check"])
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    with CORPUS.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=SOURCE_SHA: raise ValueError("source hash differs")
    if args.split=="check":
        freeze=json.loads((HERE/"freeze.json").read_text())
        for path,expected in freeze.items():
            if hashlib.sha256((LIB/path).read_bytes()).hexdigest()!=expected: raise ValueError("changed input: "+path)
    frames,answers,dropped=extract(args.split)
    with tempfile.TemporaryDirectory() as tmp:
        data=Path(tmp)/"masked.jsonl"
        data.write_text("".join(json.dumps(f)+"\n" for f in frames))
        run=subprocess.run(["lake","env","lean","--run","studies/foundations/Predict.lean",str(data)],
                           cwd=LIB,check=True,text=True,stdout=subprocess.PIPE)
    predictions=[json.loads(l) for l in run.stdout.splitlines()]
    if len(predictions)!=len(answers): raise ValueError("incomplete inference")
    args.output.mkdir(parents=True,exist_ok=False)
    stats=defaultdict(Counter)
    fams=Counter()
    people=defaultdict(set)
    trace=[]
    for inputs,meta,pred in zip(frames,answers,predictions):
        fam=meta["family"]
        fams[fam]+=1
        people[fam].add(meta["person"])
        for name,(left,right,choice) in pred.items():
            k="missing" if choice=="?" else "tie" if choice=="=" else "correct" if choice==meta["actual"] else "wrong"
            stats[fam+"/"+name][k]+=1
        trace.append(dict(**meta,inputs=inputs,rules=pred))
    with gzip.open(args.output/"trials.jsonl.gz","wt") as f:
        for r in trace:f.write(json.dumps(r,separators=(",",":"))+"\n")
    summary={"people":{k:len(v) for k,v in people.items()},"trials":dict(fams),
             "excluded":dict(dropped),"rules":dict(sorted(stats.items()))}
    (args.output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":
    main()
