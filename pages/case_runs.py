"""Adapt the frozen study codes to the shared Lean driver. No model or narrative input."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LIB = HERE.parent / "lib/decision-principles"
if not LIB.is_dir() and (HERE.parent / "lakefile.toml").is_file():
    LIB = HERE.parent  # Standalone source release
STUDIES = LIB / "studies"


def records(path, header=True):
    with path.open() as f:
        rows = csv.reader(f, delimiter="|")
        if header:
            next(rows)
        result = {}
        for key, *row in rows:
            if key in result:
                raise ValueError(f"Duplicate ID {key} in {path}")
            result[key] = row
        return result


def codes(value):
    if value == "?":
        return None
    return [] if value == "-" else value.split(",")


INTERACTION = STUDIES / "interaction"
BOOL = {"y": True, "n": False, "?": None}
CHANNEL = {"T": "inPerson", "R": "liveRemote", "M": "message", "A": "apart", "?": None}


def social_inputs(labels, row):
    person, window, task, a, b, c, assumptions, gap = row
    plans = []
    for key, value in zip(labels, [a,b,c] if c else [a,b], strict=True):
        mode, available, minutes, effort = value.split(",")
        plans.append(dict(key=key, channel=CHANNEL[mode], available=BOOL[available],
                          minutes=None if minutes == "?" else int(minutes),
                          effort=BOOL[effort], distanceKm=None))
    scenario = dict(activity=None if task == "?" else task, limitMinutes=None,
                    limitKm=None, plans=plans)
    notes = dict(person=person, window=window, assumptions=assumptions, gap=gap)
    return scenario, notes


def cases(include_new=False):
    """Keep the original cohort addressable independently of transfer and controls."""
    pairs = records(STUDIES / "reconstruction-100/cases.psv")
    extra = records(STUDIES / "reconstruction-100/challenges.psv", header=False)
    context = records(STUDIES / "motives-100/context.psv")
    if pairs.keys() != context.keys() or not extra.keys() <= pairs.keys():
        raise ValueError("Study source IDs disagree")
    plans = records(INTERACTION / "plans.psv")
    new = records(INTERACTION / "new.psv")
    original = records(STUDIES / "gaps-100/interaction.psv")
    if (pairs.keys() & new.keys() or set(plans) != original.keys() | new.keys()
            or any("".join(p[0] for p in plans[k][3:6] if p) != v[0] for k,v in original.items())):
        raise ValueError("Interaction cases or historical channels differ")
    if include_new:
        for ident, row in new.items():
            group, question, situation, decision, after, a, b, named, cues, stated, ar, br, signal, basis, pressure, values, origin = row
            pairs[ident] = [a, b if named == "yes" else "?"+b, situation, cues, stated, ar, br, question]
            context[ident] = [signal,basis,situation,pressure,origin,values]
    for ident, row in pairs.items():
        a, b, audit, cues, stated, ar, br, _ = row
        signal, basis, detail, pressure, origin, values = context[ident]
        labels = {"A": a, "B": b.removeprefix("?")}
        routes = [ar, br]
        if ident in extra:
            labels["C"], cr = extra[ident]
            routes.append(cr)
        if not audit.strip() or not detail.strip() or len(values) != len(labels):
            raise ValueError(f"Missing source reference or pressure value for {ident}")
        # Evidence.account and Clue.detail are only checked for presence by the
        # library. Keep pointers to the actual fields, never feed commentary to Lean.
        options = [{"key": key, "routes": codes(rs), "pressure": {"y": True, "n": False, "?": None}[v]}
                   for key, rs, v in zip(labels, routes, values, strict=True)]
        factors = dict(source=ident, evidenceRef=f"reconstruction-100/cases.psv#{ident}/source audit",
                       cues=codes(cues), stated=codes(stated), signal=signal, basis=basis,
                       signalRef=f"motives-100/context.psv#{ident}/clue",
                       pressureRef=f"motives-100/context.psv#{ident}/competing consideration", options=options)
        group, problem, social = "original", None, None
        if ident in new:
            group, q, situation, decision, after = new[ident][:5]
            problem = [q, situation, decision, after, ""]
            ref = f"interaction/new.psv#{ident}"
            factors.update(evidenceRef=ref+"/situation", signalRef=ref+"/signal",
                           pressureRef=ref+"/pressure", signal=None if signal == "-" else signal)
            detail = "No signal" if signal == "-" else signal
        if ident in plans:
            factors["interaction"], social = social_inputs(labels,plans[ident])
        yield dict(request=dict(factors=factors, observed="A"), labels=labels,
                   group=group, problem=problem, social=social,
                   proposed=b.startswith("?"), pressure=pressure, origin=origin,
                   audit=audit, clue=detail)


def translated_request(factors, observed):
    """Only translated factors cross the input boundary. The caller supplies the observation."""
    fields = {"source", "evidenceRef", "cues", "stated", "signal", "basis",
              "signalRef", "pressureRef", "options"}
    if isinstance(factors, dict) and "interaction" in factors:
        fields.add("interaction")
        data = factors["interaction"]
        if not isinstance(data,dict) or set(data) != {"activity","limitMinutes","limitKm","plans"}:
            raise ValueError("Invalid interaction fields")
        if not isinstance(data["plans"],list) or any(
            not isinstance(p,dict) or set(p) != {"key","channel","available","minutes","effort","distanceKm"}
            for p in data["plans"]
        ):
            raise ValueError("Invalid interaction plan")
    if not isinstance(factors, dict) or set(factors) != fields:
        raise ValueError(f"Expected only the factor fields {sorted(fields)}")
    if not isinstance(factors["options"], list) or any(
        not isinstance(o, dict) or set(o) != {"key", "routes", "pressure"} for o in factors["options"]
    ):
        raise ValueError("Each option requires only key, routes and pressure")
    for ref, required in [
        ("evidenceRef", factors["cues"] or factors["stated"]),
        ("signalRef", factors["signal"] is not None),
        ("pressureRef", any(o["pressure"] is not None for o in factors["options"])),
    ]:
        if not isinstance(factors[ref], str) or (required and not factors[ref].strip()):
            raise ValueError(f"Invalid or missing {ref}")
    return dict(factors=factors, observed=observed)


def run(requests):
    """A single Lean process handles all cases. Fail the build on invalid data."""
    lake = shutil.which("lake") or str(Path.home() / ".elan/bin/lake")
    subprocess.run([lake, "build", "DecisionPrinciples.V1"], cwd=LIB, check=True, stdout=sys.stderr)
    rows = [translated_request(**r) for r in requests]
    result = subprocess.run([lake, "env", "lean", "--run", str(HERE / "CaseTrace.lean")],
                            cwd=LIB, text=True, input="".join(json.dumps(r) + "\n" for r in rows),
                            stdout=subprocess.PIPE)
    if result.returncode:
        raise RuntimeError(result.stdout or "Lean case run failed")
    outputs = [json.loads(line) for line in result.stdout.splitlines()]
    if [r["factors"]["source"] for r in rows] != [r["source"] for r in outputs]:
        raise ValueError("Lean output count or order changed")
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", nargs="?", help="Study ID, or all original, transfer and control cases when omitted")
    parser.add_argument("--input", action="store_true", help="Print structured input only")
    parser.add_argument("--factors", action="store_true", help="Export only the translated factors")
    parser.add_argument("--observed", help="Score a translated factors object on stdin against this key")
    args = parser.parse_args()
    if args.observed is not None:
        if args.id or args.input or args.factors:
            parser.error("--observed takes a single factors object from stdin")
        try:
            rows = [translated_request(json.load(sys.stdin), args.observed)]
        except ValueError as exc:
            parser.error(str(exc))
    else:
        rows = [c["request"] for c in cases(include_new=True) if args.id in (None, c["request"]["factors"]["source"])]
    if not rows:
        parser.error("Unknown case ID")
    for row in rows if args.input or args.factors else run(rows):
        print(json.dumps(row["factors"] if args.factors else row, ensure_ascii=False))
