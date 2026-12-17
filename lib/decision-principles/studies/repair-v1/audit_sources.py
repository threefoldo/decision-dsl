"""Verify the original archive, group membership, utterance boundary, speaker and cited lines.

This verifies references. It cannot establish the accuracy of a reader's interpretation.
No raw account, participant identifier or later dialogue turn is exported.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import re
import sqlite3
from zipfile import ZipFile

from inputs import check, read, programs, unpack
import inventory
import sample
import select_cases


def originals(items, corpus):
    corpus = corpus.resolve()
    chat, accounts = read("dialogues"), read("accounts")
    archive = corpus / "dialogue-persuasion-for-good/persuasionforgood.zip"
    check(sha256(archive.read_bytes()).hexdigest() == sample.SHA, "Unexpected dialogue archive")
    selected = {k: int(c["through"]) for _, k, c in programs.donation_cases()}
    turns = defaultdict(dict)
    with ZipFile(archive) as bundle:
        for t in map(json.loads, bundle.open(sample.BASE + "utterances.jsonl")):
            k = t["root"]
            if k in selected and int(t["id"]) <= selected[k]:
                check(t["id"] not in turns[k], "Repeated utterance")
                turns[k][t["id"]] = (t["meta"]["role"], t["text"].strip())
    inquiries = read("inquiries")
    offers, checks, sequences = (read(n) for n in ("offers", "checks", "exchanges"))
    pointers = {"PFG-" + k: r["offer"] for _, k, r in programs.donation_cases()}
    split = programs.rows("persuasion-pilot", "split", "root")
    seen = set()
    total = Counter()
    for name, r in chat.items():
        k = name[4:]
        rows = turns[k]
        offer = offers[name]["turn"]
        check(offer == pointers[name] and rows[offer][0] == 0 and rows[offer][1], name + " solicitation")
        total["offers"] += 1
        if name in inquiries:
            for role, field in enumerate(("reply", "turn")):
                loc = inquiries[name][field]
                check(rows[loc][0] == role and rows[loc][1], name + " logistics")
                total["methodTurns"] += 1
        if name in checks:
            loc = checks[name]["turn"]
            check(rows[loc][0] == 1 and rows[loc][1], name + " check")
            total["checks"] += 1
        if name in sequences:
            r0 = sequences[name]
            for i, col in enumerate(("question", "reply", "response")):
                loc = r0[col]
                want = str(int(r0["question"]) + i)
                if loc == "-":
                    check(want not in rows, name + " missing turn")
                    continue
                check(loc == want and rows[loc][0] == 1 - i % 2 and rows[loc][1], name + " " + col)
                total[col] += 1
        check(split[k]["split"] == "development" and max(map(int, rows)) == selected[k], name + " cutoff")
        check(
            int(r["recipientTurns"]) == sum(speaker == 1 for speaker, _ in rows.values()),
            name + " turn count",
        )
        for column, refs in unpack(r, selected[k]).items():
            for field, loc in refs:
                role, text = rows[loc]
                check(text and role == {"recipient": 1, "fundraiser": 0}[column], name + " " + field)
                total[column] += 1
        seen.add(name)
    samples = programs.rows("standards-transfer", "sample") | programs.rows("standards-transfer", "extra")
    samples.update(programs.rows("priority-transfer", "sample"))
    refs = {k: set(r["lines"].split(",")) for k, r in accounts.items()}
    for table in ("changes", "ratings", "contrasts", "connections"):
        for key, item in read(table).items():
            parts = item["lines"].split(",")
            check(len(set(parts)) == len(parts), key + " duplicate lines")
            refs[key].update(parts)

    def verify(k, spans):
        check(
            k not in seen and all(0 < int(n) <= len(spans) and spans[int(n) - 1].strip() for n in refs[k]),
            k + " cited lines",
        )
        total["lines"] += len(refs[k])
        seen.add(k)

    for k, full, body, *_ in select_cases.originals(corpus):
        if k in refs:
            check(select_cases.digest(full) == samples[k]["sha256"], k + " source hash")
            verify(k, re.split(r"(?<=[.?!])\s+|\n+", body.strip()))
    db = corpus / inventory.DB
    manifest = dict(
        line.split()[::-1] for line in (inventory.SEARCH / "sources.sha256").read_text().splitlines()
    )
    check(inventory.file_hash(db) == manifest[inventory.DB], "Narrative corpus changed")
    conn = sqlite3.connect(db.as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        for study in programs.NARRATIVES:
            rows = programs.rows(study, "sample")
            for k in refs.keys() & rows.keys():
                source = rows[k]
                check(source["source"] == items[k]["factors"]["source"], k + " identity")
                (packet,) = conn.execute(
                    "SELECT packet FROM sources WHERE id=?", (source["source"],)
                ).fetchone()
                lines = inventory.spans(json.loads(packet))
                check(inventory.digest("\n".join(lines)) == source["sha256"], k + " source hash")
                verify(k, lines)
    finally:
        conn.close()
    check(seen == items.keys(), "Missing source")
    return dict(cases=len(seen), **total)
