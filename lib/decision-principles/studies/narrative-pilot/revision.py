"""One additional screen on original development misses. No new scores or source text."""
import argparse
from collections import Counter
from pathlib import Path
import re

from inventory import HERE, SOURCES, check, encode, originals, spans, verify

# The three patterns were suggested by the E23, E24 and A25 misses.
PATTERNS = {
    "questions": r"\b(?:is there|is it|should (?:i|we)|would (?:it|you)|can (?:i|we))\b.{0,130}?\bor\b.{0,120}?\?",
    "stopping": r"\b(?:never|stopped|quit|no longer|didn['’]t|wouldn['’]t)\b.{0,55}?\b(?:again|asking|inviting|anymore|trying)\b",
    "price": r"\b(?:unless|if|only when)\b.{0,90}?\b(?:price|cost|cheaper|less expensive)\b.{0,100}?\b(?:buy\w*|purchas\w*|order\w*|pay\w*)\b",
}


def extend(base, inventory, create=False):
    patterns = {n: re.compile(p, re.I) for n, p in PATTERNS.items()}
    eligible = {k for k, _, _, split, screen, _ in inventory
                if split == "development" and screen == "miss"}
    hits = {}
    for k, row, *_ in originals(base.resolve()):
        if k not in eligible:
            continue
        text = " ".join(spans(row))
        matches = [n for n, pattern in patterns.items() if pattern.search(text)]
        if matches:
            hits[k] = ",".join(matches)
    rows = [[r[0], hits[r[0]]] for r in inventory if r[0] in hits]
    path = HERE/"revision.psv"
    content = encode("source|patterns", rows)
    if create:
        with path.open("xb") as f:
            f.write(content)
    check(path.read_bytes() == content, "revised screen")
    return hits


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("corpus", type=Path)
    p.add_argument("--create", action="store_true")
    args = p.parse_args()
    rows, _, _ = verify(args.corpus)
    hits = extend(args.corpus, rows, args.create)
    for family in SOURCES:
        extra = [r for r in rows if r[1] == family and r[0] in hits]
        print(family, len(extra), Counter(hits[r[0]] for r in extra),
              [r[-1] for r in extra if r[-1] != "-"])
