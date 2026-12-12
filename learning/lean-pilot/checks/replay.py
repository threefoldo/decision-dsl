"""Offline integrity, source, and kernel replay for a completed pilot. No model calls."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cases import POLICIES, ENGINE, HERE, SOURCE, SOURCE_SHA, baseline, cases, digest, split, witnesses
from wake import SECONDS, TOKENS, compile_lean, construct, library, row, trial


def replay(run):
    protocol = json.loads((run / "protocol.json").read_text())
    freeze = json.loads((run / "freeze.json").read_text())
    result = json.loads((run / "results.json").read_text())
    assert digest((run / "protocol.json").read_bytes()) == freeze["protocol_sha256"]
    assert digest((run / "Library.lean").read_bytes()) == freeze["library_sha256"]
    for name, expected in protocol["code"].items():
        assert digest((ENGINE if name == ENGINE.name else HERE / name).read_bytes()) == expected
    with SOURCE.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == SOURCE_SHA == protocol["source"]
    participants = [i for group in protocol["split"].values() for i in group]
    assert len(participants) == len(set(participants))
    pairs = {c["id"]: (c, t) for c,t in cases(participants)}
    with gzip.open(run/"trace.jsonl.gz", "rt") as stream:
        records = [json.loads(line) for line in stream]
    for record in records:
        if record["stage"] == "representation":
            case = record["case"]
            assert case == pairs[case["id"]][0]
        elif record["stage"] == "explanation":
            assert record["target"] == pairs[record["case_id"]][1]
    searched = {(r["arm"], r["case_id"]): r["result"] for r in records if r["stage"] == "protected_search"}
    assert len(searched) == len(result["trials"]) == 3*len(protocol["trials"])*len(split()["protected"])
    active = freeze["sleep"]["active"]
    counts = Counter()
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        ok, audit = compile_lean(folder, HERE/"Ratings.lean", time.monotonic()+SECONDS, folder/"Ratings.olean")
        assert ok, audit
        for arm, rules in [("bounded", []), ("fixed", []), ("expanded", active)]:
            source, _ = library(folder, rules)
            if arm == "expanded":
                assert source == (run/"Library.lean").read_text()
            for (label, case_id), output in searched.items():
                if label != arm:
                    continue
                case, target = pairs[case_id]
                assert case["participant"] in split()["protected"]
                assert output["tokens"] <= TOKENS
                if output["status"] != "complete":
                    counts["incomplete_searches"] += 1
                    continue
                expected = {p: w for p,w in witnesses(case).items() if w["option"] is not None}
                assert output["conclusions"] == expected
                if arm == "bounded":
                    assert baseline(case)[0] == expected
                    counts["generator_replays"] += 1
                    continue
                for event in output["events"]:
                    assert event["attempts"][-1]["ok"]
                    tactic = event["attempts"][-1]["tactic"]
                    passed, diag = trial(folder, event["statement"], tactic, time.monotonic()+SECONDS)
                    assert passed, diag
                    counts["lean_proofs_replayed"] += 1
                    if arm == "fixed":
                        # Diagnostic after freezing: exhaust both retrieved actions
                        # in fixed order. Measure coverage only, outside arm costs.
                        options = ["decide"] + ["exact "+construct(p)+" (by decide)" for p in POLICIES]
                        direct, _ = trial(folder, event["statement"], "first | "+" | ".join(options),
                                          time.monotonic()+SECONDS)
                        counts["deterministic_diagnostic_attempts"] += 1
                        counts["deterministic_diagnostic_closures"] += int(direct)
        # A one-rating reversal must reject a proposed tally proof.
        a, b = row([0,0,0,0]), row([0,0,0,1])
        ok, _ = trial(folder, f"Favors .tally {a} {b}", "exact "+construct("tally")+" (by decide)",
                      time.monotonic()+SECONDS)
        assert not ok
        counts["invalid_proofs_rejected"] += 1
    reviews = {(r["case_id"], json.dumps(r["conclusions"], sort_keys=True)): r["assessment"]
               for r in records if r["stage"] == "explanation"}
    representations = {r["case"]["id"]: r["assessment"] for r in records
                       if r["stage"] == "representation" and r["split"] == "protected"}
    for r in result["trials"]:
        search = searched[r["arm"], r["case"]]
        verdict = reviews.get((r["case"], json.dumps(search["conclusions"], sort_keys=True)))
        assert r["accepted"] == bool(verdict and verdict["passed"] and representations[r["case"]]["passed"])
        assert search["tokens"] == sum(c["tokens"] for c in search.get("calls", []))
    for arm, summary in result["summary"].items():
        rows = [r for r in result["trials"] if r["arm"] == arm]
        assert sum(r["accepted"] for r in rows) == summary["accepted"]
        assert all(not r["accepted"] or r["matched"] for r in rows)
        assert all(r["target"] == pairs[r["case"]][1] for r in rows)
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    replay(parser.parse_args().run)
