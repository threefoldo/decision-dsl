"""Rebuild the text-free inventory and the development sample from the local originals."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import html
import io
import json
from pathlib import Path
import re
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SEARCH = ROOT / "data_processing/experiments/local-choice-search"
sys.path.insert(0, str(SEARCH))
from scan import MENU, WHY, check

SOURCES = {
    "stackexchange": ("E", 4997, 409),
    "reddit-shp": ("R", 4782, 434),
    "amazon-reviews-2023": ("A", 544, 42),
}
DB = "personal-life-extraction-v1/inventory.sqlite"
OLD = "consumer-reasons/amazon-mobile-work-kit-1/source.review-1.json"
OLD_SHA = "1e27ad1f1d809ddcea4e8fc9210ed78f8cb48c32f8ed95fd7dc85d3373774d20"


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def file_hash(path):
    sha = hashlib.sha256()
    with path.open("rb") as f:
        for buf in iter(lambda: f.read(1024**2), b""):
            sha.update(buf)
    return sha.hexdigest()


def row_hash(obj):
    return digest(json.dumps(obj, sort_keys=True, ensure_ascii=False))


def plain(s):
    return html.unescape(re.sub("<[^>]+>", " ", s))


def spans(packet):
    """Give reviewers stable, one-based locators within a single author's evidence."""
    lines = []
    for u in packet["units"]:
        if u["speaker"] not in ("original poster", "source narrator"):
            continue
        text = plain(u["text"]) if packet["family"] == "stackexchange" else u["text"]
        for line in re.split(r"\n+|(?<=[.!?])\s+(?=[A-Z0-9])", text):
            if line.strip():
                lines.append(" ".join(line.split()))
    return lines


def packets(base):
    db = base / DB
    expected = dict(line.split()[::-1] for line in (SEARCH/"sources.sha256").read_text().splitlines())
    check(file_hash(db) == expected[DB], "changed inventory")
    con = sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1", uri=True)
    try:
        for k, packet, state, calibration in con.execute(
                "SELECT id,packet,state,calibration FROM sources WHERE family IN (?,?,?)", tuple(SOURCES)):
            row = json.loads(packet)
            check(row["source_id"] == k, "different source ID")
            yield k, row, bool(calibration or state != "pending")
    finally:
        con.close()


def originals(base):
    """Verify each writer's text without importing votes, ratings or advice."""
    check(file_hash(base/OLD) == OLD_SHA, "previous Amazon source")
    known = json.loads((base/OLD).read_bytes())["user_id"]
    sites, posts = {}, {}
    for k, row, seen in packets(base):
        fam, loc = row["family"], row["source_locator"]
        units = [u for u in row["units"] if u["speaker"] in ("source narrator", "original poster")]
        body = units[-1]["text"]
        author = None
        if fam == "stackexchange":
            asset = base/loc["asset"]
            if asset not in sites:
                sites[asset] = {q["question_id"]:q for q in json.loads(asset.read_bytes())["items"]}
            q = sites[asset][loc["question_id"]]
            check(row_hash(q) == loc["record_sha256"] and all(q[u["unit_id"]] == u["text"] for u in units), k)
            author = q.get("owner", {}).get("account_id")
            body = plain(body)
        elif fam == "amazon-reviews-2023":
            asset = base/loc["asset"]
            review = json.loads(asset.read_bytes())
            check(file_hash(asset) == loc["record_sha256"] and
                  all(review[u["unit_id"]] == u["text"] for u in units), k)
            author = review["user_id"]
            seen |= author == known
        else:
            obs = loc["observations"][0]
            asset = base/obs["asset"]
            if asset not in posts:
                with asset.open() as f:
                    posts[asset] = [(r["post_id"], r["history"], row_hash(r)) for r in map(json.loads, f)]
            check(len(units) == 1 and posts[asset][obs["jsonl_line"]-1] ==
                  (loc["original_id"], body, obs["record_sha256"]), k)
        text = " ".join(u["text"] for u in units)
        if fam == "stackexchange":
            text = plain(text)
        yield k, row, seen, author, " ".join(body.casefold().split()), bool(MENU.search(text) and WHY.search(text))


def select(base):
    parent, tokens, flags, records = {}, {}, {}, {}

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    for k, row, seen, author, body, hit in originals(base.resolve()):
        fam = row["family"]
        parent[k] = k
        loc = row["source_locator"]
        thread = loc["original_id"] if fam == "reddit-shp" else k
        for kind, value in [("thread", thread), ("author", author), ("body", digest(body) if body else None)]:
            if not value:
                continue
            a, b = find(k), find(tokens.setdefault((fam, kind, value), k))
            parent[max(a, b)] = min(a, b)
        flags[k] = (fam, seen, hit)
        records[k] = row
    used = {find(k) for k, (_, seen, _) in flags.items() if seen}
    inventory, sample, texts = {}, [], {}
    for k in sorted(flags, key=digest):
        fam, _, hit = flags[k]
        group = find(k)
        split = "seen" if group in used else "reserve" if int(digest(group), 16) % 5 == 0 else "development"
        inventory[k] = [k, fam, group, split, "hit" if hit else "miss", "-"]
    for fam, (prefix, count, hits) in SOURCES.items():
        rows = [r for r in inventory.values() if r[1] == fam]
        check(len(rows) == count and sum(r[4] == "hit" for r in rows) == hits, fam)
        pos = 0
        for screen, limit in [("hit", 20), ("miss", 10)]:
            taken = 0
            for row in rows:
                k, _, group, split, result, _ = row
                if result != screen or split != "development" or group in used:
                    continue
                pos += 1
                key = f"{prefix}{pos:02}"
                used.add(group)
                row[-1] = key
                lines = spans(records[k])
                texts[key] = lines
                loc = records[k]["source_locator"]
                sample.append([key, k, group, screen, len(lines), digest("\n".join(lines)),
                               loc.get("content_license") or "-", loc.get("url", "-") if prefix == "E" else "-"])
                taken += 1
                if taken == limit:
                    break
    return list(inventory.values()), sample, texts


def encode(header, rows):
    f = io.StringIO()
    w = csv.writer(f, delimiter="|", lineterminator="\n")
    w.writerow(header.split("|"))
    w.writerows(rows)
    return f.getvalue().encode()


def verify(base, create=False):
    rows, sample, texts = select(base)
    for name, data in [
        ("inventory.psv.gz", encode("source|family|group|split|screen|sample", rows)),
        ("sample.psv", encode("key|source|group|screen|lines|sha256|license|url", sample))
    ]:
        path = HERE/name
        if create:
            with path.open("xb") as f:
                f.write(gzip.compress(data, mtime=0) if name.endswith(".gz") else data)
        saved = path.read_bytes()
        check((gzip.decompress(saved) if name.endswith(".gz") else saved) == data, name)
    return rows, sample, texts


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("corpus", type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--create", action="store_true", help="Write once before review")
    mode.add_argument("--read", nargs="+", help="Local review of previously frozen development keys")
    args = p.parse_args()
    rows, sample, texts = verify(args.corpus, args.create)
    for fam in SOURCES:
        subset = [r for r in rows if r[1] == fam]
        print(fam, len(subset), len({r[2] for r in subset}), Counter(r[3] for r in subset),
              Counter(r[4] for r in subset if r[5] != "-"))
    for key in args.read or []:
        check(key in texts, "not in development sample")
        for i, s in enumerate(texts[key], 1):
            print(key, i, s)
