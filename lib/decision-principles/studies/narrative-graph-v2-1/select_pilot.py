"""Rebuild the development queue without writing or displaying the underlying sources."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parent
ROOT = STUDIES.parents[2]
CORPUS = ROOT.parent / "paper-copilot/data/decision-corpus"
QUEUE = HERE / "queue.psv"
SCREENS = [
    (
        "H",
        "revision",
        8,
        r"changed (?:my|our|his|her|their) mind|(?:originally|planned|was going to|at first).{1,140}\b(?:but|instead|decided|ended up)\b",
    ),
    (
        "H",
        "constraint",
        8,
        r"(?:couldn.t|unable to|could not|too (?:far|tired|expensive|late|busy)|had to).{1,100}\b(?:so|but|instead|decided)\b",
    ),
    (
        "H",
        "exchange",
        8,
        r"(?:asked|offered|invited|told|called) (?:me|us).{1,140}\b(?:said|decided|agreed|accepted|refused|declined|went|did|told)\b",
    ),
    ("H", "comparison", 12, r"\b(?:instead of|rather than|chose|opted for)\b"),
    ("H", "purpose", 8, r"\b(?:so (?:that )?(?:i|we) (?:could|can)|in order to)\b"),
    ("H", "short", 8, r"\b(?:decided|agreed|declined|chose|refused|bought|went|gave)\b"),
    ("S", "reply", 10, r"\b(?:told (?:him|her|them)|said no|refused|declined|said yes)\b"),
    ("S", "comparison", 10, r"\b(?:instead|rather than|chose|decided|ended up|changed my mind)\b"),
]


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def rows(path):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else path.open()) as f:
        return list(csv.DictReader(f, delimiter="|"))


def eligible():
    inv = rows(STUDIES / "standards-transfer/inventory.psv.gz")
    excluded = set()
    for sub, field in [
        ("standards-transfer/extra", "key"),
        ("standards-transfer/queue", "key"),
        ("priority-transfer/sample", "key"),
        ("priority-transfer/queue", "key"),
        ("rival-motives/sources", "source"),
        ("follow-through/sources", "key"),
        ("standards-transfer/cases", "key"),
        ("priority-transfer/cases", "key"),
    ]:
        excluded.update(r[field] for r in rows(STUDIES / (sub + ".psv")))
    for path in [ROOT / "pages/problems.psv", STUDIES / "interaction/new.psv"]:
        excluded.update("H" + r["id"] for r in rows(path))
    excluded.update(r["case"] for r in rows(STUDIES / "properties-v1/cases.psv"))
    for line in (STUDIES / "narrative-graph-v2/cases.jsonl").read_text().splitlines():
        key = json.loads(line)["id"].replace("HappyDB-", "H").removeprefix("Scruples-")
        excluded.add(key)
    used = {r["group"] for r in inv if r["key"] in excluded or r["sample"] != "-"}
    return {r["key"]: r["group"] for r in inv if r["split"] == "development" and r["group"] not in used}


def originals(root, keys):
    # Only the optional source-audit and sampling commands need raw text.
    import sys
    sys.path.insert(0, str(ROOT))
    from data_processing.narrative_extraction.corpus import originals as raw_records
    yield from raw_records(root, keys)


def select(root):
    groups = eligible()
    docs = dict(originals(root, groups))
    # Historical sampling salts are part of the frozen v2.1 queue.
    order = sorted(docs, key=lambda k: digest("story-graph-v2.1/" + k))
    picked, used = [], set()
    for family, topic, count, pattern in SCREENS:
        rx = re.compile(pattern, re.I | re.S)
        for k in order:
            if k[0] != family or groups[k] in used:
                continue
            text = docs[k]
            limit = 19 if topic == "short" else 100 if family == "S" else 85
            if not 6 <= len(text.split()) <= limit or not rx.search(text):
                continue
            used.add(groups[k])
            picked.append("|".join([k, topic, groups[k], digest(text)]))
            count -= 1
            if not count:
                break
        if count:
            raise ValueError(f"Insufficient development groups for {topic}, short {count}")
    return "key|screen|group|sha256\n" + "\n".join(picked) + "\n"


def check_groups(stress=False):
    groups = eligible()
    queue = rows(QUEUE)
    if stress:
        queue += rows(HERE / "stress/queue.psv")
    if len({r["group"] for r in queue}) != len(queue) or any(
        groups.get(r["key"]) != r["group"] for r in queue
    ):
        raise ValueError("Reused group or ineligible source")
    return queue


# Independent stress sample, fixed after observing zero pilot tensions.
STRESS = [
    (
        "cost",
        r"\b(?:expensive|afford|cheaper|costs?|too far|hours? (?:away|drive)|too tired|long drive|long trip|out of (?:my|our) way)\b",
    ),
    ("request", r"(?:help|support|need|donat|volunteer|favor)"),
    ("choice", r"\b(?:but|although|instead|rather than|despite|even though|anyway|still)\b"),
    (
        "decision",
        r"\b(?:i|we) (?:decided|chose|went|bought|took|agreed|declined|refused|paid|got|gave|drove|made|helped)\b",
    ),
    (
        "reversal",
        r"\b(?:changed (?:my|our) mind|wasn.t going to|originally planned|(?:meant|planned|intended) to)\b",
    ),
    ("prerequisite", r"\b(?:until|unless|refused to|before (?:we|i) (?:can|could|would))\b"),
    ("substitution", r"\b(?:couldn.t|could not|unable to|closed|impossible|canceled|cancelled)\b"),
    ("alternative", r"\b(?:instead|rather than|so (?:we|i)|ended up)\b"),
]
STRESS_GROUPS = [
    ("S", "cost request", 4),
    ("H", "cost", 4),
    ("H", "reversal", 3),
    ("S", "reversal", 1),
    ("H", "substitution alternative", 2),
    ("S", "substitution alternative", 2),
    ("H", "prerequisite", 2),
    ("S", "prerequisite", 2),
]


def stress_queue(root):
    exclude = {r["group"] for r in check_groups()}
    groups = {k: g for k, g in eligible().items() if g not in exclude}
    patterns = {k: re.compile(p, re.I) for k, p in STRESS}
    pool = {}
    for k, text in originals(root, groups):
        if (
            13 <= len(text.split()) <= 170
            and patterns["decision"].search(text)
            and patterns["choice"].search(text)
        ):
            pool[k] = text
    output = ["key|screen|group|sha256"]
    for family, screen, count in STRESS_GROUPS:
        for k in sorted(pool, key=lambda k: digest("story-graph-v2.1/stress/" + k)):
            if k[0] != family or groups[k] in exclude:
                continue
            if all(patterns[part].search(pool[k]) for part in screen.split()):
                output.append("|".join([k, screen, groups[k], digest(pool[k])]))
                exclude.add(groups[k])
                count -= 1
                if count == 0:
                    break
        if count:
            raise ValueError(f"Stress sample {screen} short {count}")
    return "\n".join(output) + "\n"


def source_texts(root, stress=False):
    queue = rows(HERE / "stress/queue.psv") if stress else check_groups()
    texts = dict(originals(root, {r["key"] for r in queue}))
    for r in queue:
        if digest(texts[r["key"]]) != r["sha256"]:
            raise ValueError("Changed story " + r["key"])
    return texts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=CORPUS, type=Path)
    parser.add_argument("--init", action="store_true", help="Create a new queue only if absent")
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    selection = stress_queue(args.root) if args.stress else select(args.root)
    dest = HERE / "stress/queue.psv" if args.stress else QUEUE
    if args.init:
        with dest.open("x") as f:
            f.write(selection)
    if dest.read_text() != selection:
        raise ValueError("Changed development queue")
    print(f"{len(rows(dest))} distinct eligible development groups, exact source digests")
