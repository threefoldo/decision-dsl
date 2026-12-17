"""Prepare or check a separate local source reading. No scoring or model calls."""
import argparse
import csv
from pathlib import Path
import re

from cohort import HERE, audit, check, digest, read, verify
import reader

FIELDS = (*reader.FIELDS, "proposal", "signals")
HEADER = ["key", *FIELDS]


def order(sample):
    return sorted(sample, key=lambda k: digest("source-review/" + sample[k]["source"]))


def form(path, sample):
    # No selection by outcomes, disagreements or access. Never overwrite a reading.
    with path.open("x", newline="") as f:
        out = csv.writer(f, delimiter="|", lineterminator="\n")
        out.writerow(HEADER)
        out.writerows([k] + [""] * len(FIELDS) for k in order(sample))


def vocabulary():
    text = (HERE.parents[1] / "DecisionPrinciples/Standards.lean").read_text()
    signals = text.split("inductive Signal where", 1)[1].split("deriving", 1)[0]
    return {**reader.codebook(), "signals": set(re.findall(r"\| (\w+)", signals))}


def validate(rows, sample, partial=False):
    check([r["key"] for r in rows] == order(sample), "Missing, duplicated or reordered study keys")
    allowed = vocabulary()
    remaining = []
    for r in rows:
        k = r["key"]
        check(set(r) == set(HEADER) and None not in r.values(), k + " wrong number of fields")
        if partial and all(r[f] == "" for f in FIELDS):
            remaining.append(k)
            continue
        check(all(r.values()), k + " incomplete reading")
        if all(r[f] == "-" for f in FIELDS):
            continue
        n = int(sample[k]["lines"])
        loc = {f: audit.locations(r[f], n) for f in FIELDS[:7]}
        check(len(loc["first"]) == len(loc["second"]) == 1 and loc["first"] <= loc["second"],
              k + " action lines")
        check(len(loc["completed"]) <= 1 and loc["evidence"] and
              set(loc["purpose"]) <= set(loc["evidence"]) and (loc["purpose"] or r["stated"] == "-"),
              k + " event or purpose")
        check(r["proposal"] in ("0", "1", "2") and (r["proposal"] == "0") == (r["signals"] == "-"),
              k + " proposal")
        for f, terms in allowed.items():
            if r[f] == "-" or (f.endswith("Routes") and r[f] == "?"):
                continue
            values = r[f].split(",")
            check(len(values) == len(set(values)) and set(values) <= terms, k + " unknown or repeated " + f)
    return remaining


def differences(rows, sample):
    # Defer all primary coding and answer reads until the independent form is complete.
    validate(rows, sample)
    for name in ("coding", "answers"):
        audit.hashes(HERE / (name + ".sha256"))
    cases, factors, actions, choices = map(read, ("cases", "factors", "access", "choices"))
    for r in rows:
        k = r["key"]
        if k not in cases or r["first"] == "-":
            yield k, ["pair"] if (k in cases) != (r["first"] != "-") else []
            continue
        primary = {**cases[k], **factors[k], **actions[k], "completed": choices.get(k, {}).get("line", "-")}
        yield k, [f for f in FIELDS if set(r[f].split(",")) != set(primary[f].split(","))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--blank", type=Path, help="Create a new empty form outside the saved study")
    actions.add_argument("--next", type=Path, help="Show the next unfilled account on this machine")
    actions.add_argument("--check", type=Path, help="Validate without revealing the primary reading")
    actions.add_argument("--compare", type=Path, help="Coordinator only, compare a fully saved copy")
    parser.add_argument("--corpus", type=Path, help="Local collection for --next")
    args = parser.parse_args()
    audit.hashes(HERE / "selection.sha256")
    sample = read("sample")
    if args.blank:
        form(args.blank, sample)
        return
    path = args.next or args.check or args.compare
    with path.open() as f:
        source = csv.DictReader(f, delimiter="|")
        check(source.fieldnames == HEADER, "Unexpected form columns")
        rows = list(source)
    if args.next:
        remaining = validate(rows, sample, partial=True)
        if not remaining:
            print("All entries complete.")
            return
        if args.corpus is None:
            parser.error("--next needs --corpus")
        k = remaining[0]
        _, texts = verify(args.corpus)
        print(k, sample[k]["source"])
        for i, text in enumerate(texts[k], 1):
            print(i, text)
    elif args.check:
        validate(rows, sample)
        print(len(rows), "complete entries. No comparisons made.")
    else:
        for k, fields in differences(rows, sample):
            print(k, ", ".join(fields) or "No field differences")


if __name__ == "__main__":
    main()
