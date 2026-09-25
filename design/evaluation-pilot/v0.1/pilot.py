"""Evaluation pilot v0.1 helper: run programs, apply probes, and make name-scrambled copies.

Usage (from the repository root):
  python3 design/evaluation-pilot/v0.1/pilot.py run RECORD-ID        # print compact results
  python3 design/evaluation-pilot/v0.1/pilot.py all                  # run programs + probes, save runs/
  python3 design/evaluation-pilot/v0.1/pilot.py scramble             # write programs-scrambled/
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PILOT = Path(__file__).resolve().parent
RUNNER = ROOT / "lib/representation/run.rkt"

# Language vocabulary that must survive scrambling: grammar forms, operators, operation names,
# account kinds, enum literals. Everything else that is a bare identifier or a string is renamed.
KEEP = set("""
decision-model version dimension domain space property relation concept geometry process bind query call
label labels text value difference state instance description prototype region conditions
nominal ordinal ordered measured angular affine ratio coded scope partial warrant category observation
source recorded missing record decision subject question entity define information about alternatives
open closed option answer context policy unknown basis hypothesis reported rule test choose otherwise
datum quality ref truth person group object place institution model
< <= = > >= accept and asks asserts at autonomy available believes compare consequence considered desires
discussion distribution emotion expects habitual hypothetical implementation intends mass means measurement
not occurs oppose or permission plan possibilities prediction-question prefer range reference reject
requests requires selected sibling-of smoke support temporal time travel uncertain under validity visit
weight witness
accepts rejects uncertain better worse equal incomparable possible expected intended stipulated
fear anger sadness joy guilt love felt anticipated occurred ongoing not-occurred known unavailable
granted refused withdrawn
less greater included excluded
resolve evaluate probability condition gap interpolate elicit convert shift view fields assess refine
intersect union subset project distance is-a identify expect observe predict specialize valid rotate midpoint
counterexamples value-of-information term contexts occurrences response intersect-time
before meets overlaps starts during finishes after met-by overlapped-by started-by contains finished-by
proportion probability
dimensions box set when then expectation regions finite-boxes one interval arc in boundary parents typical
values claims euclidean additive across within domain-weights dimension-weights domains conserves
""".split())


def run(source: str) -> dict:
    proc = subprocess.run(["racket", str(RUNNER)], input=source, capture_output=True, text=True, cwd=ROOT)
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"status": "runner-error", "stderr": proc.stderr, "stdout": proc.stdout}


def brief(value, limit=220):
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + "…"


def compact(result: dict) -> list:
    if "queries" not in result:
        return [{"model_status": result.get("status"), "reason": result.get("reason") or result.get("stderr")}]
    rows = []
    for q in result["queries"]:
        r = q["result"]
        rows.append({"query": q["id"], "status": r.get("status"), "value": r.get("value"), "reason": r.get("reason")})
    return rows


def show(rows):
    for row in rows:
        if "model_status" in row:
            print("  MODEL", row["model_status"], row["reason"])
        else:
            print(f"  {row['query']:<28} {row['status']:<13} {brief(row['value'])}" + (f"  [{row['reason']}]" if row["reason"] else ""))


def program(record_id: str) -> str:
    return (PILOT / "programs" / f"{record_id}.dsl").read_text()


def apply_probe(source: str, probe: dict) -> str:
    for old, new in probe["replace"]:
        if source.count(old) != 1:
            raise SystemExit(f"probe {probe['id']}: expected exactly one match for {old!r}, found {source.count(old)}")
        source = source.replace(old, new)
    return source


def run_all():
    probes = json.loads((PILOT / "probes.json").read_text())
    out = PILOT / "runs"
    out.mkdir(exist_ok=True)
    for path in sorted((PILOT / "programs").glob("*.dsl")):
        rid = path.stem
        base = compact(run(path.read_text()))
        print(f"== {rid}")
        show(base)
        record = {"record": rid, "base": base, "probes": []}
        for probe in probes.get(rid, []):
            rows = compact(run(apply_probe(path.read_text(), probe)))
            print(f"  -- probe {probe['id']}: {probe['change']}")
            show(rows)
            record["probes"].append({"id": probe["id"], "change": probe["change"], "results": rows})
        (out / f"{rid}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False))


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+')


def scramble(source: str) -> str:
    """Rename every non-vocabulary identifier to n1, n2, … and every string to s1, s2, …"""
    names, strings, parts = {}, {}, []
    for tok in TOKEN.findall(source):
        if tok == '"decision-v0.2"':
            parts.append(tok)
        elif tok.startswith('"'):
            strings.setdefault(tok, f'"s{len(strings) + 1}"')
            parts.append(strings[tok])
        elif tok in "()" or tok in KEEP or re.fullmatch(r"[-+]?[0-9./]+|#[tf]|\?|na|empty", tok):
            parts.append(tok)
        else:
            names.setdefault(tok, f"n{len(names) + 1}")
            parts.append(names[tok])
    text = " ".join(parts).replace("( ", "(").replace(" )", ")")
    return text


def scramble_all():
    out = PILOT / "programs-scrambled"
    out.mkdir(exist_ok=True)
    for path in sorted((PILOT / "programs").glob("*.dsl")):
        scrambled = scramble(path.read_text())
        base, again = compact(run(path.read_text())), compact(run(scrambled))
        if "model_status" in again[0]:
            print(f"{path.stem}: scrambled copy REJECTED: {again[0]['reason']}")
            (out / path.name).write_text(scrambled + "\n")
            continue
        same = [a["status"] for a in base] == [b["status"] for b in again]
        print(f"{path.stem}: scrambled copy runs with same statuses: {same}")
        (out / path.name).write_text(scrambled + "\n")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        show(compact(run(program(sys.argv[2]))))
    elif cmd == "all":
        run_all()
    elif cmd == "scramble":
        scramble_all()
