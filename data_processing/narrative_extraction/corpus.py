"""Read only the selected records from the pinned development corpora."""
import csv
import hashlib
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[2]


def originals(root, keys):
    files = ["personal-happydb-v1/original_hm.csv", "ethical-scruples/anecdotes-v1.0.tar.gz"]
    manifest = ROOT / "data_processing/experiments/local-choice-search/sources.sha256"
    hashes = {name: h for h, name in (s.split() for s in manifest.read_text().splitlines())}
    for name in files:
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != hashes[name]:
            raise ValueError("Source digest mismatch for " + name)
    with (root / files[0]).open(newline="") as f:
        for r in csv.DictReader(f):
            k = "H" + r["hmid"]
            if k in keys:
                yield k, r["hm"]
    with tarfile.open(root / files[1]) as archive:
        for member in archive:
            if member.name.endswith(".jsonl"):
                for line in archive.extractfile(member):
                    r = json.loads(line)
                    k = "S" + r["post_id"]
                    if k in keys:
                        yield k, r["title"] + " " + r["text"]
