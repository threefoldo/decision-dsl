"""Read the selected source turns and replay the published donation comparisons."""
import csv
from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
LIB = HERE.parent / "lib/decision-principles"
ARCHIVE = HERE.parents[1] / "paper-copilot/data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip"

# Use the study's own assembly of the two evidence windows and its pinned archive.
sys.path.insert(0, str(LIB / "studies/persuasion-principles"))
from compare import pilot, request


def conversations(archive=None):
    """Only the reviewed reader examples may display text. Never export user metadata."""
    selected = defaultdict(list)
    with (HERE / "pfg_turns.psv").open() as src:
        for row in csv.DictReader(src, delimiter="|"):
            selected[row["root"]].append(row)
    if archive is None:
        archive = os.environ.get("DECISIONDSL_PFG_ARCHIVE")
    if archive is None and not ARCHIVE.is_file():
        # The site also builds from a checkout without the external corpus.
        return dict(selected)
    source = Path(archive) if archive is not None else ARCHIVE
    if sha256(source.read_bytes()).hexdigest() != pilot.sample.SHA:
        raise ValueError("Unexpected PersuasionForGood archive")
    original = defaultdict(list)
    with ZipFile(source) as bundle, bundle.open(pilot.sample.BASE + "utterances.jsonl") as lines:
        for line in lines:
            turn = json.loads(line)
            if turn["root"] in selected:
                original[turn["root"]].append((turn["id"], {0: "P", 1: "R"}[turn["meta"]["role"]], turn["text"]))
    for root, rows in selected.items():
        for row, (turn, speaker, text) in zip(rows, original[root], strict=True):
            if (row["turn"], row["speaker"]) != (turn, speaker) or not text.strip():
                raise ValueError("Transcript order or speaker changed for " + root)
            row["text"] = text
    return dict(selected)


def validate_turns(turns, case, rec):
    """Check that references map to the right speaker and side of the cutoff."""
    ids = [r["turn"] for r in turns]
    speakers = {r["turn"]: r["speaker"] for r in turns}
    if ids != sorted(set(ids), key=int) or ids[0] != case["root"] or rec["root"] != case["root"]:
        raise ValueError("Wrong conversation")
    end = ids.index(case["through"])
    stop = case["stop"]
    if stop != rec["stop"] or (ids[end + 1:end + 2] or ["-"]) != [stop]:
        raise ValueError("Wrong decision cutoff")
    if stop != "-" and speakers[stop] != "R":
        raise ValueError("Wrong speaker at disclosure")
    if speakers[case["offer"]] != "P" or ids.index(case["offer"]) > end:
        raise ValueError("Wrong request turn")
    for field in ("cue", "signal"):
        for refs in pilot.codes(case[field]).values():
            if any(speakers[t] != "R" or ids.index(t) > end for t in refs):
                raise ValueError("Invalid forecast reference")
    for item in rec["items"] + rec["standards"]["observations"]:
        t = item["turn"]
        if speakers[t] != item.get("speaker", "R") or item["at"] != (t == stop) or (t != stop and ids.index(t) > end):
            raise ValueError("Invalid reconstruction reference")


def inputs(rec, earlier):
    """Project the frozen codes. Neither scoring field belongs in a forward request."""
    study = rec["standards"]
    data = request(rec, study["observations"], earlier=earlier)
    if not earlier and data != study["request"]:
        raise ValueError("Changed study input for " + rec["root"])
    return {k: data[k] for k in ("situation", "plans", "evidence")}


def removals(data):
    """Withdraw facts before Lean derives their signals. Keep all other observations."""
    situation, evidence = data["situation"], data["evidence"]
    facts = situation["facts"]
    for fact in facts:
        yield fact, dict(data, situation=dict(situation, facts=[x for x in facts if x != fact]))
    for signal in evidence["signals"]:
        rest = [x for x in evidence["signals"] if x != signal]
        yield signal, dict(data, evidence=dict(evidence, signals=rest))
    if len(facts) > 1:
        yield " + ".join(facts), dict(data, situation=dict(situation, facts=[]))


def lean(rows, mode="--forward"):
    """Batch requests through the answer-free adapter or its separate score mode."""
    lake = shutil.which("lake") or str(Path.home() / ".elan/bin/lake")
    proc = subprocess.run(
        [lake, "env", "lean", "--run", str(HERE / "DonationTrace.lean"), mode],
        cwd=LIB, check=True, text=True, input="".join(json.dumps(r) + "\n" for r in rows),
        capture_output=True,
    )
    result = [json.loads(line) for line in proc.stdout.splitlines()]
    if len(result) != len(rows):
        raise ValueError("Missing Lean result")
    return result


def replay(case, forecast, score, rec):
    """Check every displayed forward field against the original two study drivers."""
    root = case["root"]
    factors = pilot.factors(case)
    if factors != forecast["factors"]:
        raise ValueError("Changed forecast input for " + root)
    variants = pilot.variants(factors)
    predictions = dict(zip(variants, pilot.lean(variants.values(), "--forward"), strict=True))
    if predictions["base"] != forecast["trace"] or any(
        predictions[tag]["kept"] != kept for tag, kept in forecast["tests"].items()
    ):
        raise ValueError("Changed CaseTrace prediction for " + root)
    data = {"early": inputs(rec, True), "full": inputs(rec, False)}
    changes = dict(removals(data["full"]))
    earlier = {"early without " + name: row for name, row in removals(data["early"])}
    requests = {**data, **changes, **earlier}
    runs = dict(zip(requests, lean(requests.values()), strict=True))
    for window, original in (("early", "before"), ("full", "full")):
        out = runs[window]
        old = rec[original]
        published = rec["standards"][window]
        if out["chains"] != old["chains"] or out["baseline"] != old["directions"] or any(
            out[k] != published[k] for k in ("baseline", "signals", "tests", "additional", "combined")
        ):
            raise ValueError("Changed Lean reconstruction for " + root)
    # Only now join the records and check a different donation key as a software control.
    keys = runs["full"]["keys"]
    observed = score["observed"]
    other, = [k for k in keys if k != observed]
    position = rec["request"]["position"]
    trials = {k: dict(result=runs[k], position=position, recorded=observed) for k in data}
    trials["standard"] = dict(trials["full"], result=dict(keys=keys, combined=runs["full"]["additional"]))
    trials["opposite"] = dict(trials["full"], recorded=other)
    grades = dict(zip(trials, lean(trials.values(), "--score"), strict=True))
    for window in data:
        if any(grades[window][k] != rec["standards"][window][k] for k in ("position", "recorded")):
            raise ValueError("Changed score for " + root)
    actual, swapped = pilot.lean([dict(factors=factors, observed=k) for k in (observed, other)], "--score")
    if actual["forward"] != predictions["base"] or swapped["forward"] != actual["forward"] or (
        actual["fit"], swapped["fit"]
    ) != (score["fit"], score["flipped"]):
        raise ValueError("Changed forecast after scoring " + root)
    return dict(requests=requests, runs=runs, changes=list(changes), earlier=list(earlier), trials=trials, grades=grades,
                prediction=predictions["base"])
