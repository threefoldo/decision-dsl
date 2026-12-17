"""Optional local verification of the source locations in review.psv. Exports no source text."""
from decimal import Decimal
from hashlib import sha256
import json
import re
import sqlite3
from zipfile import ZipFile

from programs import rows, check, DONATIONS, NARRATIVES
import inventory
import sample
import select_cases


def verify(corpus, ledger, notes):
    from donations import earlier
    locations = {k: where for k, _, where in earlier()}
    refs = {k: [int(n) for n in r["location"].split(",")] for k, r in notes.items()}
    checked = set()
    archive = corpus / "dialogue-persuasion-for-good/persuasionforgood.zip"
    check(sha256(archive.read_bytes()).hexdigest() == sample.SHA, "Dialogue archive")
    with ZipFile(archive) as bundle:
        conversations = json.load(bundle.open(sample.BASE + "conversations.json"), parse_float=Decimal)
        selected = {k[4:] for k in ledger if k.startswith("PFG-")}
        turns = {int(t["id"]): t for t in map(json.loads, bundle.open(sample.BASE + "utterances.jsonl"))
                 if t["root"] in selected}
    split = rows("persuasion-pilot", "split", "root")
    for study in DONATIONS:
        cases = rows(study, "development" if study == "persuasion-final" else "cases", "root")
        for root in selected & cases.keys():
            k = "PFG-" + root
            row, c, record = ledger[k], cases[root], conversations[root]
            check(split[root]["split"] == "development" and row["study"] == study, k + " cohort")
            check(row["score"]["observed"] == ("G" if Decimal(record["donation_ee"]) > 0 else "K"), k + " field")
            for turn, speaker, _ in locations[root]:
                t = turns[int(turn)]
                check(t["root"] == root and int(turn) <= int(c["through"])
                      and t["meta"]["role"] == {"P": 0, "R": 1}[speaker], k + " earlier speaker")
            for field in ("cue", "signal"):
                if c[field] == "-":
                    continue
                for code in c[field].split(";"):
                    for loc in code.split("@")[1].split(","):
                        t = turns[int(loc)]
                        check(t["root"] == root and t["user"] == record["user_ee"]
                              and int(loc) <= int(c["through"]), k + " earlier evidence")
            if k in refs:
                for n in refs[k]:
                    t = turns[n]
                    check(t["root"] == root and t["user"] == record["user_ee"] and t["text"].strip(), k)
                    check(n <= int(c["through"]) or str(n) == c["stop"], k + " review window")
                checked.add(k)

    samples = rows("standards-transfer", "sample") | rows("standards-transfer", "extra") | rows("priority-transfer", "sample")
    for k, full, body, *_ in select_cases.originals(corpus):
        if k in refs:
            check(select_cases.digest(full) == samples[k]["sha256"], k + " source")
            sentences = re.split(r"(?<=[.?!])\s+|\n+", body.strip())
            check(all(sentences[n - 1].strip() for n in refs[k]), k + " location")
            checked.add(k)

    db = corpus / inventory.DB
    hashes = dict(line.split()[::-1] for line in (inventory.SEARCH / "sources.sha256").read_text().splitlines())
    check(inventory.file_hash(db) == hashes[inventory.DB], "Narrative inventory")
    conn = sqlite3.connect(db.as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        for study in NARRATIVES:
            sample_rows = rows(study, "sample")
            for k in refs.keys() & sample_rows.keys():
                source = sample_rows[k]
                packet, = conn.execute("SELECT packet FROM sources WHERE id=?", (source["source"],)).fetchone()
                spans = inventory.spans(json.loads(packet))
                check(inventory.digest("\n".join(spans)) == source["sha256"], k + " source")
                check(all(spans[n - 1].strip() for n in refs[k]), k + " location")
                checked.add(k)
    finally:
        conn.close()
    check(checked == refs.keys(), "Missing review locations")
