"""Audit the full offer text separately from the frozen coding and scoring."""
import argparse
import json
from pathlib import Path
import re
import replay
from sample import HERE,sample

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    args=ap.parse_args()
    original = replay.read("cases.psv")
    edits = {e["root"]:e for e in replay.read("eligibility.psv")}
    rows = [{**r,**edits.get(r["root"],{})} for r in original]
    replay.check(set(edits)=={"8676"},"Unexpected eligibility revision")
    replay.check(list(map(replay.factors,rows))==list(map(replay.factors,original)),"Input change")
    _,split,_ = sample(args.archive)
    groups = replay.validate_archive(args.archive,rows,split)
    # Read the whole fundraiser turn, including possible late mentions of zero.
    zero = re.compile(r"(?<![.\d])(?:0(?:\.00?)?|zero)\s*(?:-|–|to|through|up to)",re.I)
    for r in rows:
        k=r["root"]
        explicit = [t["id"] for t in groups[k] if t["meta"]["role"]==0
                    and int(t["id"])<=int(r["through"]) and zero.search(t["text"])]
        replay.check(explicit==([r["offer"]] if r["menu"]=="explicit" else []), k+" check zero offer")
    traces = replay.forward(rows)
    replay.check(traces==json.loads((HERE/"forward.json").read_text()),"Forward drift")
    scores = replay.score(rows,traces,replay.outcomes(args.archive,rows,groups))
    replay.check(scores==json.loads((HERE/"scores.json").read_text()),"Score drift")
    for stage,records in [("Initial",original),("Audited",rows)]:
        for menu in ["explicit","request","control"]:
            chosen=[s for r,s in zip(records,scores,strict=True) if r["menu"]==menu]
            print(stage,menu,len(chosen),{k:sum(s["fit"]==k for s in chosen)
                    for k in ["single","contrary","open"]},"gave",sum(s["observed"]=="G" for s in chosen))

if __name__=="__main__":
    main()
