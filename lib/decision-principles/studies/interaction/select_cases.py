"""Select the first five distinct new reporters per stratum. Source text stays local."""
import argparse
import csv
import hashlib
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SHA = "d2bf9b04838191bceeb2112e89ba5b65d9a587fc59d13e8d28944424d925730d"
PATTERNS = {
    "work": r"\b(?:I (?:worked|work|am working|got to work|was able to work) from home|I (?:worked|work) remotely)\b",
    "visit": r"\bI (?:went|flew|drove|traveled|travelled|came) (?:back )?(?:home )?to (?:visit|see) (?:my|our)\b",
    "event": r"\bI (?:went to|attended) (?:the |a |an |my )?[^.!?]{0,28}\b(?:concert|festival|wedding|show|game|party)\b[^.!?]{0,28}\bwith\b",
    "call": r"\bI (?:called (?:my|a)|(?:video|voice) chatted|skyped|facetimed|talked (?:to|with) [^.!?]{1,35} on the phone)\b",
}

def select(file):
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected HappyDB snapshot")
    old = {"29865","32367","33484","46881","70494","69657","45651","110046"}
    for path in ["reconstruction-100/cases.psv","gaps-100/additional.psv"]:
        old.update(line.split("|")[0] for line in (HERE.parent/path).read_text().splitlines()[1:])
    with file.open() as source:
        rows = list(csv.DictReader(source))
    seen = {r["wid"] for r in rows if r["hmid"] in old}
    for group,pattern in PATTERNS.items():
        n = 0
        for r in rows:
            text = r["hm"].strip()
            if int(r["hmid"]) < 90000 or r["wid"] in seen or not 50 <= len(text) <= 330:
                continue
            if not re.search(pattern,text,re.I):
                continue
            seen.add(r["wid"])
            yield group,r["hmid"],text
            n += 1
            if n == 5:
                break
        if n != 5:
            raise ValueError(f"Insufficient records for {group}: {n}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--inspect", action="store_true")
    args = parser.parse_args()
    for group, key, text in select(args.csv):
        print(group, key, text if args.inspect else "")
