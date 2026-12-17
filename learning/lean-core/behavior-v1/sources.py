"""Check the source locations in the case notes. Never export original text."""
import csv
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[3]
STUDIES = ROOT / "lib/decision-principles/studies"
NARRATIVES = {"Satp2to", "Sagdkvu", "Sa7kj8e", "Saiy2tk", "H106151"}
# Markers are audit locations only. P = fundraiser, R = recipient.
DIALOGUES = {
    "1215": ("1228", None, "0", "1220R 1224R 1225P 1226R 1227P 1228R"),
    "4894": ("4901", "K", "0", "4894P 4897R 4898P 4899R 4901R"),
    "18036": ("18057", None, "0", "18048P 18053R 18055R 18056P 18057R"),
    "18311": ("18326", "K", "0", "18318R 18322R 18324R 18325P 18326R"),
    "3936": ("3943", "K", "0.10", "3942P 3943R 3945R 3947R 3948P 3949R"),
    "15830": ("15851", "K", "0", "15837R 15846P 15849R 15850P 15851R"),
    "7660": ("-", None, "0", "7673R 7675R 7676P 7677R 7678P 7679R 7680P"),
}


def require(ok, label):
    if not ok:
        raise ValueError("Source check failed for " + label)


def verify(corpus, cases, dialogues):
    files = [
        "personal-happydb-v1/original_hm.csv",
        "ethical-scruples/anecdotes-v1.0.tar.gz",
        "dialogue-persuasion-for-good/persuasionforgood.zip",
    ]
    manifest = ROOT / "data_processing/experiments/local-choice-search/sources.sha256"
    checksums = {name: h for h, name in (line.split() for line in manifest.read_text().splitlines())}
    for file in files:
        require(sha256((corpus / file).read_bytes()).hexdigest() == checksums[file], file)
    hashes, expected = {}, {}
    with (corpus / files[0]).open() as f:
        for r in csv.DictReader(f):
            k = "H" + r["hmid"]
            if k in NARRATIVES:
                hashes[k] = sha256(r["hm"].encode()).hexdigest()
    with tarfile.open(corpus / files[1]) as f:
        for item in f:
            if item.name.endswith(".jsonl"):
                for raw in f.extractfile(item):
                    r = json.loads(raw)
                    k = "S" + r["post_id"]
                    if k in NARRATIVES:
                        hashes[k] = sha256((r["title"] + " " + r["text"]).encode()).hexdigest()
    for study in ("standards-transfer", "priority-transfer"):
        with (STUDIES / study / "sample.psv").open() as f:
            expected.update({r["key"]: r["sha256"] for r in csv.DictReader(f, delimiter="|")})
    require(
        NARRATIVES <= cases.keys() and hashes == {k: expected[k] for k in NARRATIVES}, "narrative records"
    )
    with zipfile.ZipFile(corpus / files[2]) as z:
        base = "persuasionforgood_corpus/"
        records = json.load(z.open(base + "conversations.json"), parse_float=Decimal)
        turns = {
            r["id"]: r for r in map(json.loads, z.open(base + "utterances.jsonl")) if r["root"] in DIALOGUES
        }
    with (STUDIES / "persuasion-final/development.psv").open() as f:
        menus = {r["root"]: r for r in csv.DictReader(f, delimiter="|")}
    for k, (stop, position, value, refs) in DIALOGUES.items():
        req = dialogues[k]["full"]["request"]
        require(menus[k]["stop"] == stop and req["position"] == position, k + " initial report")
        require(Decimal(records[k]["donation_ee"]) == Decimal(value), k + " donation field")
        require(req["recorded"] == ("G" if Decimal(value) > 0 else "K"), k + " donation key")
        for marker in refs.split():
            t = turns[marker[:-1]]
            role = marker[-1]
            require(t["root"] == k and t["meta"]["role"] == int(role == "R"), marker)
            if role == "R":
                require(t["user"] == records[k]["user_ee"], marker + " speaker")
