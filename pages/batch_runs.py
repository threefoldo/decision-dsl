"""Stream structured CaseTrace requests in bounded, restartable JSONL batches."""
import argparse
import hashlib
from itertools import islice
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import case_runs

HERE = Path(__file__).resolve().parent
LIB = case_runs.LIB
LAKE = shutil.which("lake") or str(Path.home()/".elan/bin/lake")
MODES = {"full": [], "forward": ["--forward"], "score": ["--score"]}


def sources():
    return sorted([Path(__file__).resolve(), HERE/"case_runs.py", HERE/"CaseTrace.lean",
                   LIB/"lean-toolchain", LIB/"lakefile.toml", LIB/"lake-manifest.json",
                   LIB/"DecisionPrinciples.lean", *(LIB/"DecisionPrinciples").rglob("*.lean")])


def fingerprint():
    """Changing even a shared import invalidates every affected checkpoint."""
    h = hashlib.sha256()
    for path in sources():
        h.update(str(path.relative_to(LIB) if path.is_relative_to(LIB) else path.name).encode())
        h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def compact(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"))


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate field")
    return obj


def validate(raw, mode):
    value = json.loads(raw, object_pairs_hook=unique) if isinstance(raw, (str, bytes)) else raw
    if not isinstance(value, dict):
        raise ValueError("expected object")
    if mode == "forward":
        factors, observed = value, None
    else:
        if set(value) != {"factors", "observed"} or not isinstance(value["observed"], str):
            raise ValueError("expected factors and observed key")
        factors, observed = value["factors"], value["observed"]
    case_runs.translated_request(factors, observed)
    if not isinstance(factors["source"], str) or not factors["source"].strip():
        raise ValueError("missing source")
    keys = [o["key"] for o in factors["options"]]
    if (len(keys) not in ((2, 3) if mode == "full" else (2,))
            or any(not isinstance(k, str) or not k.strip() for k in keys)
            or len(set(keys)) != len(keys) or (observed is not None and observed not in keys[:2])):
        raise ValueError("invalid menu or observation")
    if "interaction" in factors and [o["key"] for o in factors["interaction"]["plans"]] != keys:
        raise ValueError("interaction keys differ")
    if mode != "full" and ("interaction" in factors or factors["pressureRef"]
                           or any(o["pressure"] is not None for o in factors["options"])):
        raise ValueError("use full mode for interaction or pressure")
    # Lean decodes the enums and checks the remaining field types.
    text = json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))
    text.encode("utf-8")  # Refuse unpaired Unicode surrogates before invoking Lean.
    return factors["source"], text


def invoke(lines, mode):
    return subprocess.run([LAKE, "env", "lean", "--run", str(HERE/"CaseTrace.lean"), *MODES[mode]],
                          cwd=LIB, input="\n".join(lines)+"\n", text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def compute(valid, mode):
    """CaseTrace emits one result per line up to the first rejected request."""
    out = []
    while len(out) < len(valid):
        result = invoke([text for _, text in valid[len(out):]], mode)
        rows = [json.loads(s) for s in result.stdout.rstrip("\n").split("\n") if s]
        expected = [k for k, _ in valid[len(out):len(out)+len(rows)]]
        if [r["source"] for r in rows] != expected:
            raise RuntimeError("CaseTrace output count or source order changed")
        out.extend({"result": row} for row in rows)
        if result.returncode == 0:
            if len(out) != len(valid):
                raise RuntimeError("Incomplete CaseTrace output")
            break
        # Only FromJson data errors from this driver are row failures. Never
        # turn process failures, crashes or failed builds into data exclusions.
        field = "Factors." if mode == "forward" else "Request."
        error = result.stderr.strip()
        if (result.returncode != 1 or not error.startswith("uncaught exception: "+field)
                or len(out) >= len(valid)):
            raise RuntimeError(error or f"CaseTrace exited {result.returncode}")
        out.append({"error": "invalid Lean field"})
    return out


def checkpoint(cache, engine, mode, valid):
    if cache is None:
        return compute(valid, mode)
    key = hashlib.sha256((engine+"\n"+mode+"\n"+"\n".join(t for _, t in valid)).encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    dest = cache/(key+".cache")
    if dest.exists():
        try:
            checksum, payload = dest.read_bytes().split(b"\n", 1)
            if checksum.decode() == hashlib.sha256(key.encode()+payload).hexdigest():
                saved = json.loads(payload)
                if len(saved) == len(valid) and all(
                        row.get("result", {}).get("source") == k or row == {"error": "invalid Lean field"}
                        for row, (k, _) in zip(saved, valid)):
                    return saved
        except (ValueError, TypeError, AttributeError):
            pass  # Recompute a damaged checkpoint.
    rows = compute(valid, mode)
    payload = compact(rows).encode()
    checksum = hashlib.sha256(key.encode()+payload).hexdigest().encode()
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as f:
            temp = Path(f.name)
            f.write(checksum+b"\n"+payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, dest)
    finally:
        if temp:
            temp.unlink(missing_ok=True)
    return rows


def run(inputs, mode="full", size=512, cache=None):
    """Preserve line order and repeated source IDs. Resume only whole matching batches."""
    if size < 1 or mode not in MODES:
        raise ValueError("Invalid batch size or mode")
    subprocess.run([LAKE, "build", "DecisionPrinciples.V1"], cwd=LIB, check=True, stdout=sys.stderr)
    engine = fingerprint() if cache is not None else None
    stream = iter(enumerate(inputs, 1))
    while batch := list(islice(stream, size)):
        accepted = {}
        for number, raw in batch:
            try:
                accepted[number] = validate(raw, mode)
            except (ValueError, TypeError, RecursionError, OverflowError):
                continue  # Quarantine, never log free text or invalid source data.
        results = checkpoint(cache, engine, mode, list(accepted.values())) if accepted else []
        ready = dict(zip(accepted, results, strict=True))
        for number, _ in batch:
            yield dict(line=number, **ready.get(number, {"error": "invalid JSON or request shape"}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--size", type=int, default=512)
    p.add_argument("--cache", type=Path, help="Directory of local checkpoints, indexed by rules and inputs")
    p.add_argument("--mode", choices=MODES, default="full", help="forward accepts factors alone")
    args = p.parse_args()
    if args.size < 1:
        p.error("--size must be positive")
    rejected = 0
    for result in run(sys.stdin.buffer, args.mode, args.size, args.cache):
        print(compact(result), flush=True)
        rejected += "error" in result
    if rejected:
        print(f"{rejected} rejected line(s)", file=sys.stderr)
        sys.exit(2)
