"""Additional audit of a possible shortcut. No exclusions or revisions are applied."""
import argparse
from collections import Counter
import json

from cohort import HERE, audit, capture, check, read
from probe import CONTROLS, MODES, SEEDS


def classify(refs):
    """The calls must agree on all four valid references. Missing is never a negative."""
    check(len(refs) == len(SEEDS) * len(MODES), "Four reference sets required")
    if any(x is None for x in refs):
        return "invalid"
    if any(x != refs[0] for x in refs):
        return "different"
    if not refs[0][0]:
        return "noPair"
    return "completed" if refs[0][2] else "unresolved"


def compare(records, reviews, cases):
    check(records.keys() == reviews.keys() | CONTROLS.keys(), "Account coverage")
    buckets = {k: [] for k in ("completed", "unresolved", "noPair", "different", "invalid")}
    for k in reviews:
        refs = [records[k][str(seed)][m]["refs"] for seed in SEEDS for m in MODES]
        buckets[classify(refs)].append(k)
    result = {}
    for category, keys in buckets.items():
        counts = Counter(reviews[k]["status"] if k in cases else "excluded" for k in keys)
        confirmed = [k for k in keys if reviews[k]["status"] == "reported" and cases[k]["access"] == "confirmed"]
        exact = [k for k in keys if all(records[k][str(seed)][m]["match"]["full"] for m in MODES for seed in SEEDS)]
        result[category] = dict(n=len(keys), keys=keys, primary=dict(counts), availableReports=confirmed, full=exact)
    return result


def run(create=False):
    for name in ("results", "coding", "translations"):
        audit.hashes(HERE / (name + ".sha256"))
    rows = json.loads((HERE / "comparisons.json").read_text())
    result = compare(rows, read("review"), read("cases"))
    capture("agreement.json", (json.dumps(result, sort_keys=True, indent=2) + "\n").encode(), create)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create", action="store_true")
    args = parser.parse_args()
    for group, row in run(args.create).items():
        print(group, row["n"], row["primary"], "available reports", row["availableReports"], "full", len(row["full"]))
