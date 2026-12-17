"""Rebuild the development forecasts, then open the choices and check the mismatch register."""
import argparse
from collections import Counter, defaultdict
from itertools import groupby
import json
from pathlib import Path

import engine
from engine import batch, require
from programs import HERE, programs, records, rows

DONATIONS = "PersuasionForGood"
REVIEWS = {"input", "record", "domain", "general", "unknown"}


def frozen(name, content, create):
    path = HERE / name
    data = content.encode("utf-8")
    if create:
        with path.open("xb") as stream:
            stream.write(data)
    require(path.read_bytes() == data, name + " changed")


def lines(records):
    return "".join(batch.compact(row) + "\n" for row in records)


def groups(ledger):
    """Only donation comparisons use the same two action meanings across accounts."""
    pairs = defaultdict(list)
    for k, row in ledger.items():
        if row["dataset"] == DONATIONS:
            shape = [row["menu"], row["actions"], engine.neutral(row["factors"])]
            pairs[batch.compact(shape)].append(k)
    out = []
    for group in pairs.values():
        first = ledger[group[0]]
        for k in group[1:]:
            for policy in ("baseline", "candidate"):
                require(ledger[k][policy]["kept"] == first[policy]["kept"], k + " identical programs differ")
        out.append(dict(cases=group, menu=first["menu"], kept=first["baseline"]["kept"],
                        observed=dict(Counter(ledger[k]["score"]["observed"] for k in group))))
    return out


def category(row, policy):
    if row["score"] is None:
        return "unscored"
    if row[policy]["state"] == "conflict":
        return "conflict"
    return row["score"]["fit" if policy == "baseline" else "candidateFit"]


def counts(records, scope):
    def policy(row):
        return "candidate" if scope == "general" or (scope == "donations" and row["dataset"] == DONATIONS) else "baseline"
    tally = Counter(category(r, policy(r)) for r in records)
    return {key: tally[key] for key in ("single", "contrary", "conflict", "open", "unscored")}


def summarize(ledger, notes):
    by_dataset = {}
    data = list(ledger.values())
    for dataset, part in groupby(sorted(data, key=lambda r: r["dataset"]), key=lambda r: r["dataset"]):
        records = list(part)
        by_dataset[dataset] = dict(baseline=counts(records, "baseline"), candidate=counts(records, "general"),
            menus={menu: counts([r for r in records if r["menu"] == menu], "baseline")
                   for menu in sorted({r["menu"] for r in records})})
    changes = {}
    for scope in ("donations", "general"):
        outcomes = Counter()
        for row in data:
            if scope == "donations" and row["dataset"] != DONATIONS:
                continue
            before, after = category(row, "baseline"), category(row, "candidate")
            if before != after:
                outcomes[before + "-" + after] += 1
        changes[scope] = dict(outcomes)
    return dict(byDataset=by_dataset, scopes={s: counts(data, s) for s in ("baseline", "donations", "general")},
                changes=changes, review=dict(Counter(r["review"] for r in notes.values())), groups=groups(ledger),
                chat=dict(Counter("unknown" if not r["chat"] else "same" if
                     r["chat"]["observed"] == r["score"]["observed"] else "different"
                     for r in data if r["dataset"] == DONATIONS)))


def score(items, forecasts):
    keyed = {k: forecasts[r["factors"]["source"]] for k, r in items.items()}
    answers, fits = records(items, keyed)
    primary = engine.compare(forecasts, {items[k]["factors"]["source"]: v for k, v in answers.items()})
    # Score a clear position at the original disclosure, never a later reply.
    replies = rows("persuasion-reconstruction", "disclosure", "root")
    positions = {k: replies[k[4:]]["position"] for k in items
                 if k.startswith("PFG-") and k[4:] in replies and replies[k[4:]]["position"] in ("G", "K")}
    chats = engine.compare(forecasts, positions)
    result = {}
    for k, r in items.items():
        src = r["factors"]["source"]
        comparison = primary.get(src)
        require((comparison and comparison["fit"]) == fits.get(k), k + " archived grade")
        result[k] = {name: r[name] for name in ("case", "study", "dataset", "menu", "actions", "page")}
        result[k].update(source=src, forecast=engine.digest(keyed[k]), score=comparison, chat=chats.get(src))
    return result


def review(ledger):
    notes = rows(HERE.name, "review", "case")
    require(set(notes) == {k for k, r in ledger.items() if category(r, "baseline") == "contrary"},
            "Each baseline mismatch needs one review")
    for k, note in notes.items():
        require(note["review"] in REVIEWS and all(int(n) > 0 for n in note["location"].split(",")), k + " review")
        if note["review"] == "record":
            require(ledger[k]["chat"] and ledger[k]["chat"]["fit"] == "single", k + " different target")
    return notes


def replay(items, create=False):
    forecasts = engine.forward([r["factors"] for r in items.values()])
    frozen("forecasts.jsonl", lines(forecasts.values()), create)
    # Only a byte-for-byte replay of the saved prediction may reach this join.
    graded = score(items, forecasts)
    frozen("comparisons.jsonl", lines(graded.values()), create)
    ledger = {k: dict(**forecasts[r["source"]], **r) for k, r in graded.items()}
    notes = review(ledger)
    summary = summarize(ledger, notes)
    frozen("summary.json", json.dumps(summary, sort_keys=True, indent=2) + "\n", create)
    return ledger, notes, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--create", action="store_true", help="Initial write only, refuses to overwrite")
    mode.add_argument("--program", help="Print just the input program for a case, without scoring")
    mode.add_argument("--case", help="Print a checked trace, scores and separate review notes")
    parser.add_argument("--corpus", type=Path, help="Check review references against local originals")
    args = parser.parse_args()
    items = programs()
    key = args.program or args.case
    if key is not None and key not in items:
        parser.error("unknown case")
    if args.program:
        print(batch.compact(items[key]["factors"]))
        return
    ledger, notes, summary = replay(items, args.create)
    if args.corpus:
        from source_check import verify
        verify(args.corpus.resolve(), ledger, notes)
    if args.case:
        r = ledger[key]
        print(json.dumps(dict(problem="pages/own/site/" + r["page"] + "#problem",
                              menu=r["menu"], actions=r["actions"], factors=r["factors"], baseline=r["baseline"],
                              candidate=r["candidate"], withheldCare=r["withheldCare"], controls=r["controls"],
                              score=r["score"], chat=r["chat"], review=notes.get(key)), ensure_ascii=False, indent=2))
    else:
        print(json.dumps({k: summary[k] for k in ("scopes", "changes", "chat", "review")}, indent=2))


if __name__ == "__main__":
    main()
