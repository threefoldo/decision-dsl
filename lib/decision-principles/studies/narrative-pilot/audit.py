"""Reconcile the sources and compare two frozen readings. No policy or prediction."""
from collections import Counter
import csv
from datetime import datetime
import gzip
import json
from pathlib import Path

from inventory import HERE, SOURCES, check, digest, encode, file_hash, verify
import revision
import second


def hashes(path):
    for line in path.read_text().splitlines():
        sha, name = line.split()
        check(file_hash(path.parent/name) == sha, name)


def read(name, key="key"):
    with (HERE/(name+".psv")).open() as f:
        rows = list(csv.DictReader(f, delimiter="|"))
    keyed = {r[key]:r for r in rows}
    check(len(rows) == len(keyed) and all(None not in r and all(r.values()) for r in rows), name)
    return keyed


def counts6(rows):
    # Count each source inventory once, irrespective of how many studies reused it.
    totals = Counter(row[1] for row in rows)
    prior = HERE.parent/"standards-transfer/inventory.psv.gz"
    with gzip.open(prior, "rt") as f:
        ids = [r["key"] for r in csv.DictReader(f, delimiter="|")]
        check(len(ids) == len(set(ids)) == 133860, "transfer inventory")
        totals.update({"H":"happydb", "S":"reddit-scruples"}[k[0]] for k in ids)
    with (HERE.parent/"persuasion-final/inventory.psv").open() as f:
        roots = [r["root"] for r in csv.DictReader(f, delimiter="|")]
        check(len(roots) == len(set(roots)) == 1017, "donation inventory")
        totals["persuasion"] = len(roots)
    check(sum(totals.values()) == 145200 and totals["happydb"] == 101094 and
          totals["reddit-scruples"] == 32766, "six inventories")
    return dict(totals)


def inventory(sample, corpus):
    with gzip.open(HERE/"inventory.psv.gz", "rt") as f:
        reader = csv.reader(f, delimiter="|")
        next(reader)
        rows = list(reader)
    additions = read("revision", "source")
    if corpus:
        verified, _, _ = verify(corpus)
        check(rows == [[str(v) for v in r] for r in verified], "inventory")
        revision.extend(corpus, verified)
    check(len(rows) == len({r[0] for r in rows}) == 10323, "inventory size")
    check(set(additions) <= {k for k, _, _, d, h, _ in rows if d == "development" and h == "miss"},
          "revision outside development misses")
    check(len(sample) == len({r["group"] for r in sample.values()}) == 90, "reused group")
    result = {}
    queue = []
    for family, (prefix, size, hits) in SOURCES.items():
        part = [r for r in rows if r[1] == family]
        groups = {}
        sampled = set()
        check(len(part) == size and sum(r[4] == "hit" for r in part) == hits, family)
        check(part == sorted(part, key=lambda r: digest(r[0])), "hash order")
        for source, _, group, split, screen, slot in part:
            check(groups.setdefault(group, split) == split, "split group")
            check(split == "seen" or split == ("development" if int(digest(group),16)%5 else "reserve"), group)
            if slot != "-":
                s = sample[slot]
                check((s["source"], s["group"], s["screen"]) == (source, group, screen)
                      and slot.startswith(prefix) and split == "development", slot)
                sampled.add(group)
        # Verify the selection order independent of the frozen slots.
        picked = set()
        for stage, count in [("hit",20), ("miss",10)]:
            eligible = [r for r in part if r[3] == "development" and r[4] == stage]
            n = 0
            for r in eligible:
                if r[2] not in picked:
                    picked.add(r[2])
                    check(r[-1] == f"{prefix}{len(picked):02d}", r[0])
                    n += 1
                    if n == count:
                        break
            check(n == count, family+" shortfall")
        check(picked == sampled, family)
        # Each candidate retains its own disposition. Only the first unused
        # record per group goes into the next round. Preserve the old hits.
        candidates = [r for r in part if r[3] == "development" and (r[4] == "hit" or r[0] in additions)]
        prior = {r[2] for r in candidates if r[4] == "hit"}
        dispositions = Counter()
        assigned = set()
        for k, _, group, _, screen, slot in candidates:
            if slot != "-":
                state = "sampled"
            elif group in sampled:
                state = "sampleGroup"
            elif group in assigned:
                state = "sameGroup"
            else:
                state = "queued"
                assigned.add(group)
            dispositions[state] += 1
            queue.append([k, group, family, "original" if screen == "hit" else additions[k]["patterns"], state])
        added = [r for r in part if r[0] in additions]
        result[prefix] = dict(family=family, records=size, groups=len(groups),
                              splits=dict(Counter(r[3] for r in part)), groupSplits=dict(Counter(groups.values())),
                              hits=hits, developmentHits=sum(r[3]=="development" and r[4]=="hit" for r in part),
                              added=len(added), sampledAdditions=[r[-1] for r in added if r[-1]!="-"],
                              additionalGroups=len(assigned-prior), candidates=dict(dispositions))
    return counts6(rows), result, encode("source|group|family|screen|disposition", queue)


def locations(text, size):
    if text == "-":
        return []
    values = [int(n) for n in text.split(",")]
    check(values == sorted(set(values)) and 1 <= min(values) <= max(values) <= size, text)
    return values


def validate(sample, cases, factors):
    check(cases.keys() == factors.keys() <= sample.keys(), "cases and factors")
    for k, c in cases.items():
        count = int(sample[k]["lines"])
        f = factors[k]
        check(1 <= int(c["first"]) <= int(c["second"]) <= count, k)
        check(c["one"] != c["two"] and c["access"] in {"confirmed","unknown"}, k)
        refs, purpose = (locations(f[field], count) for field in ("evidence","purpose"))
        check(refs and set(purpose) <= set(refs) and (purpose or f["stated"] == "-"), k)
        check(f["proposal"] in ("0","1","2") and (f["proposal"] == "0") == (f["signals"] == "-"), k)
        for field in ("cues","stated","oneRoutes","twoRoutes","signals"):
            terms = f[field].split(",")
            check(len(terms) == len(set(terms)) and all(terms), k)
            check("?" not in terms or (len(terms) == 1 and field.endswith("Routes")), k)


def readings(sample, cases, factors, review, answers):
    """Neither reading breaks ties or selects the correct source representation."""
    check(review.keys() == sample.keys(), "review coverage")
    check(cases.keys() == {k for k,r in review.items() if r["status"] in {"reported","pending"}}, "pairs")
    check(answers.keys() == {k for k,r in review.items() if r["status"] == "reported"}, "answers")
    second_rows = [json.loads(s) for s in (HERE/"second.jsonl").read_text().splitlines()]
    check([r["key"] for r in second_rows] == list(sample), "second order")
    per_key, totals = {}, {}
    for r in second_rows:
        k = r["key"]
        n = int(sample[k]["lines"])
        check(r["sourceHash"] == sample[k]["sha256"] and r["model"] == second.SHA, k)
        check(review[k]["status"] in {"noPair","noActor","otherActor","many","forced","reported","pending"}
              and locations(review[k]["lines"], n), k)
        if k in answers:
            check(answers[k]["position"] in ("1","2") and 1 <= int(answers[k]["line"]) <= n, k)
        v = r["refs"]
        check(v is None or second.validate(v,n), k)
        pair = bool(v and v["first"])
        state = ("unusable" if v is None else
                 ("both" if pair else "primaryOnly") if k in cases else
                 ("secondOnly" if pair else "neither"))
        entry = dict(state=state, refs=v)
        if state == "both":
            locs = [int(cases[k][name]) for name in ("first","second")]
            purpose = locations(factors[k]["purpose"], n)
            entry.update(sameActions=locs == [v["first"],v["second"]],
                         sameCompletion=bool(v["completed"]) == (k in answers),
                         samePurpose=bool(v["purpose"]) == bool(purpose),
                         sameDecisionLine=v["completed"] == int(answers.get(k,{}).get("line",0)),
                         samePurposeLine=v["purpose"] in (purpose or [0]))
        per_key[k] = entry
    for prefix, t in read("time","prefix").items():
        def stamp(field):
            return datetime.fromisoformat(t[field].replace("Z","+00:00"))
        rows = [r for r in second_rows if r["key"].startswith(prefix)]
        entries = [per_key[r["key"]] for r in rows]
        totals[prefix] = dict(primarySeconds=int((stamp("endUTC")-stamp("startUTC")).total_seconds()),
                              secondCalls=len(rows), secondSeconds=round(sum(r["seconds"] for r in rows),3),
                              states=dict(Counter(r["state"] for r in entries)),
                              agreements={name:sum(r.get(name, False) for r in entries)
                                          for name in ("sameActions","sameCompletion","samePurpose",
                                                       "sameDecisionLine","samePurposeLine")})
    return per_key, totals
