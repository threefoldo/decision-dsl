"""Load the reviewed episode coding and the separately versioned relation bindings."""
import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1]
PREVIOUS = HERE.parent / "narrative-graph-v2-1"
sys.path.insert(0, str(PREVIOUS))
from coding import check, ev, node, observation, options, payload
from show import catalog
from assemble import SOURCE, assemble, earlier, fit, policy, read, request, reviewed_window

PROGRAMS, SOURCES = catalog()
# These examples already have frozen, coded records. No raw extraction runs here.
CODED = {"HappyDB-78836", "H117468.1", "H117468.2", "Scruples-Satp2to", "Scruples-Satp2to.2"}
DEFAULTS = json.loads((HERE / "defaults.json").read_text())
TRIP = ("Sai8xi5.1", "Sai8xi5.3")
EXAMPLES = {
    "house": ["H100696.1"],
    "ballot": ["H115686.1"],
    "ride": ["H32231.1"],
    "ride-try": ["H32231.1"],
    "pickup": ["H32231.2"],
    "theater": list(TRIP),
    "friend": ["Sai8xi5.2"],
    "easter": ["HappyDB-78836"],
    "phone": ["H30008.1"],
    "routine": ["H117468.1", "H117468.2"],
    "dating": ["Scruples-Satp2to", "Scruples-Satp2to.2"],
}


def library(defaults=False):
    return dict(worldKB=ev.load_kb(), defaults=deepcopy(DEFAULTS) if defaults else [])


def window(key, scope, revised=True, access="assumeOffered", variant=None):
    if revised and key not in CODED:
        return reviewed_window(key, scope, access, variant)
    s = deepcopy(payload(PROGRAMS[key]))
    check(not s["bridges"], "Program input cannot contain a supplied explanation")
    return dict(story=s, scope=scope, access=access)


def frame(w):
    """Retain the earlier actor, menu and contrasts for a no-evidence control."""
    out = deepcopy(earlier(w))
    for field in ("dots", "context"):
        out["story"][field] = [
            n for n in out["story"].get(field) or [] if n["atom"]["pred"] in ("option", "actor", "avoids")
        ]
    return out


def omit(w, pred, *args):
    out = deepcopy(w)
    found = 0
    for field in ("dots", "context"):
        nodes = out["story"].get(field) or []
        for n in nodes.copy():
            a = n["atom"]
            if a["pred"] == pred and (not args or a["args"] == list(args)):
                nodes.remove(n)
                found += 1
    check(found == 1, "expected one premise to remove " + str((pred, args)))
    return out


def alternative(w):
    """A changed decision for a control. Drop incompatible revisions and later events."""
    s = w["story"]
    (other,) = [key for key in options(s) if key != observation(s)]
    (actor,) = [n["atom"]["args"][0] for n in s["dots"] if n["atom"]["pred"] == "actor"]
    rival = deepcopy(earlier(w))
    rival["story"]["dots"].append(node("actual_action", [actor, other], "control/rival", phase="decision"))
    rival["story"]["targets"] = ["actual_action"]
    return rival


def example(name, revised=True, *, source_only=False):
    # Separate follow-up release. Keep the original example group and hashes unchanged.
    if name == "visit" and revised:
        source = SOURCE.parent / "visit-v1"
        row = read(source / "records/HappyDB-78836.json")
        assumptions = None if source_only else read(HERE / "visit-scenario.json")[row["episode"]]
        w = assemble(row, read(source / "review.json"), "easter", "assumeOffered", assumptions)
        return fit([w], library())
    if name == "visit":
        name = "easter"
    keys = EXAMPLES[name]
    if source_only:
        check(revised and not CODED.intersection(keys), "no separate source release for this example")
        scope = "ride" if name == "ride-try" else name
        return fit([reviewed_window(k, scope, "assumeOffered", source_only=True) for k in keys], library())
    variant = name if name == "ride-try" else None
    scope = "ride" if variant else name
    return fit(
        [window(k, scope, revised, variant=variant) for k in keys], library(revised and name == "theater")
    )


def build():
    subprocess.run(
        [ev.find_lake(), "build", "DecisionPrinciples.V2.ProgramAudit"],
        cwd=LIB,
        check=True,
        stdout=sys.stderr,
    )


def execute(requests, *, errors=False):
    """One JSON object per call. Only the Lean command derives or grades results."""
    if not requests:
        return []
    inp = "".join(json.dumps(req, allow_nan=False, separators=(",", ":")) + "\n" for req in requests)
    proc = subprocess.run(
        [ev.find_lake(), "env", "lean", "--run", str(HERE / "Run.lean"), "--batch"],
        cwd=LIB,
        text=True,
        input=inp,
        capture_output=True,
    )
    if proc.returncode not in (0, 2):
        raise RuntimeError(proc.stdout[-1000:] + proc.stderr)
    rows = list(map(json.loads, proc.stdout.splitlines()))
    check(len(rows) == len(requests), "Lean batch length changed")
    check(proc.returncode == (2 if any(not x["ok"] for x in rows) else 0), "batch exit status")
    if errors:
        return rows
    for i, row in enumerate(rows):
        check(row["ok"], f"Rejected request {i} " + row.get("error", ""))
    return [x["result"] for x in rows]
