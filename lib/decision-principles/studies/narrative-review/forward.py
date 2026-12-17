"""Check the development sample and run both frozen Lean tests without observations."""
import argparse
import json
from pathlib import Path

from cohort import HERE, audit, capture, check, file_hash, read, verify
import pilot


def save(name, obj, create):
    capture(name + ".json", (json.dumps(obj, sort_keys=True, indent=2) + "\n").encode(), create)


def check_pairs(sample, cases, factors, access):
    audit.validate(sample, cases, factors)
    check(list(access) == list(cases) == list(factors), "Different menus")
    for k, case in cases.items():
        n = int(sample[k]["lines"])
        available = [audit.locations(access[k][name], n) for name in ("accessOne", "accessTwo")]
        check(all(available) == (case["access"] == "confirmed"), k + " access status")


def run(base=None, create=False):
    for name in ("forward-inputs", "selection", "coding"):
        audit.hashes(HERE / (name + ".sha256"))
    for line in (pilot.ENGINE / "sources.sha256").read_text().splitlines():
        sha, path = line.split()
        check(file_hash(pilot.ROOT / path) == sha, path)
    sample, texts = verify(base)
    cases, factors, access = map(read, ("cases", "factors", "access"))
    check_pairs(sample, cases, factors, access)
    # Only source IDs, references and codes reach the Lean drivers.
    predictions = pilot.predict(sample, factors, None)
    check(list(predictions) == list(cases), "Missing forward result")
    save("forward", predictions, create)
    return sample, texts, cases, factors, access, predictions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path)
    parser.add_argument("--create", action="store_true", help="Initial write only, refuses overwrite")
    args = parser.parse_args()
    forecasts = run(args.corpus, args.create)[-1]
    print(len(forecasts), "pairs without answers", file_hash(HERE / "forward.json"))
