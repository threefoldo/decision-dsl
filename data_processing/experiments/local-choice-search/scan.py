"""Read-only local search. Outputs aggregates and locators, never raw narratives."""
import argparse
import csv
import hashlib
import html
import json
import re
import sqlite3
import tarfile
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parents[2] / "lib/decision-principles/studies"
FAMILIES = {"happydb", "reddit-scruples", "stackexchange", "reddit-shp", "amazon-reviews-2023"}
# Broad exploratory cues, including requests and unsuccessful attempts.
MENU = re.compile(r"\b(?:instead of|rather than|as opposed to|choice between|"
                  r"(?:a|the) (?:choice|option)|i could(?: have|['’]ve)|"
                  r"in person|over text|face.to.face|offered|invited|declined|turned it down|we text to talk)\b", re.I)
WHY = re.compile(r"\b(?:because|since|wanted|didn['’]t want|felt|so (?:i|we|they)|"
                 r"wasn['’]t about to|refused|nerves|making sense|i chose|i was given)\b", re.I)
RANGE = re.compile(r"(?<![\d.])(?:0(?:\.00?)?|zero)\s*(?:-|–|to|and|~|through|up to)\s*\$?(?:2|two)\b",re.I)
CUE = re.compile(r"\b(?:because|prefer|already donate|can.t afford|care about|my (?:own|kids|children|family)|"
                 r"rather|skeptical|on a budget|overhead|i (?:usually|always) donate|personal experience|"
                 r"as a (?:father|mother|parent))\b",re.I)


def rows(name):
    with (HERE/name).open() as src:
        return list(csv.DictReader(src, delimiter="|"))


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def verify(root):
    for line in (HERE/"sources.sha256").read_text().splitlines():
        expected, name = line.split()
        digest = hashlib.sha256()
        with (root/name).open("rb") as src:
            for block in iter(lambda: src.read(1024**2), b""):
                digest.update(block)
        check(digest.hexdigest() == expected, f"Different source snapshot: {name}")


def old_writers(root):
    old = {"29865","32367","33484","46881","70494","69657"}
    for name in ["reconstruction-100/cases.psv","gaps-100/additional.psv","interaction/new.psv"]:
        old.update(line.split("|")[0] for line in (STUDIES/name).read_text().splitlines()[1:])
    with (root/"personal-happydb-v1/original_hm.csv").open() as f:
        happy = {a["hmid"]:a for a in csv.DictReader(f)}
    return happy, {happy[k]["wid"] for k in old if k in happy}


def accounts(root, hits):
    happy, seen = old_writers(root)
    wanted = {r["original_id"]:r["family"] for r in rows("accounts.psv")}
    db = root/"personal-life-extraction-v1/inventory.sqlite"
    conn = sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1", uri=True)
    scanned, found = Counter(), Counter()
    checked, scruples = set(), {}
    for key, family, raw in conn.execute("SELECT id,family,packet FROM sources ORDER BY rowid"):
        if family not in FAMILIES:
            continue
        row = json.loads(raw)
        units = row["units"]
        if family == "reddit-shp":
            units = [u for u in units if u["speaker"] == "original poster"]
        text = " ".join(u["text"] for u in units)
        if family == "stackexchange":
            text = html.unescape(re.sub("<[^>]+>", " ",text))
        scanned[family] += 1
        if family == "happydb" and happy[key[4:]]["wid"] in seen:
            continue
        if not MENU.search(text) or not WHY.search(text):
            continue
        if hits:
            print(family, key)
        found[family] += 1
        loc = row["source_locator"]
        ident = loc.get("original_id")
        if wanted.get(ident) != family:
            continue
        check(ident not in checked, f"Duplicate record {ident}")
        if family == "happydb":
            check(text.replace("\r\n","\n") == happy[ident]["hm"], ident)
        else:
            scruples[loc["member"], loc["line"]] = (ident, units)
        checked.add(ident)
    conn.close()
    check(checked == set(wanted), f"Missing from screen: {set(wanted)-checked}")
    with tarfile.open(root/"ethical-scruples/anecdotes-v1.0.tar.gz") as archive:
        for name in sorted({m for m,_ in scruples}):
            for line, raw in enumerate(archive.extractfile(name),1):
                if (name,line) in scruples:
                    ident, units = scruples.pop((name,line))
                    data = json.loads(raw)
                    check(data["post_id"] == ident and all(data[u["unit_id"]] == u["text"] for u in units), ident)
    check(not scruples,"Missing Scruples originals")
    return {"indexed":dict(scanned),"hits":dict(found),"reviewed":len(checked)}


def dialogues(root):
    groups = defaultdict(list)
    base = "persuasionforgood_corpus/"
    with zipfile.ZipFile(root/"dialogue-persuasion-for-good/persuasionforgood.zip") as z:
        for line in z.open(base+"utterances.jsonl"):
            t = json.loads(line)
            groups[t["root"]].append(t)
        matches = {}
        for key, turns in groups.items():
            menu = next((t for t in turns if t["meta"]["role"] == 0 and RANGE.search(t["text"])),None)
            cue = next((t for t in turns if t["meta"]["role"] == 1 and CUE.search(t["text"])),None)
            if menu and cue and int(cue["id"]) < int(menu["id"]):
                matches[key] = menu["id"]
        # Only verify the recorded decisions after selection on transcript alone.
        outcomes = json.load(z.open(base+"conversations.json"))
    review = rows("dialogues.psv")
    check(matches == {r["root"]:r["menu_turn"] for r in review},"Dialogue selection changed")
    for r in review:
        key = r["root"]
        meta = outcomes[key]
        check(Decimal(str(meta["donation_ee"])) == Decimal(r["recorded_usd"]), key)
        check(r["cutoff_inclusive"] in {t["id"] for t in groups[key]},key)
        check(all(t["user"] == meta["user_ee"] for t in groups[key] if t["meta"]["role"] == 1), key)
    return {"dialogues":len(groups),"hits":len(matches),"recipients":len({outcomes[k]["user_ee"] for k in matches}),
            "review":dict(Counter(r["status"] for r in review))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus",type=Path)
    parser.add_argument("--hits",action="store_true",help="Also list narrative source keys")
    args = parser.parse_args()
    root = args.corpus.resolve()
    verify(root)
    print(json.dumps(dict(accounts=accounts(root,args.hits),donation=dialogues(root)),indent=2,sort_keys=True))
