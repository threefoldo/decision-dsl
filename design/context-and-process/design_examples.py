"""Local I/O for the design notebook. All decision operations use the existing Lean drivers."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIB = ROOT / "lib/decision-principles"
STUDIES = LIB / "studies"
ROOMS = STUDIES / "properties-v1/examples/rooms.json"
PILOT = STUDIES / "layered-context-v1"
POLICIES = {"1_strict_observed": "Strict", "2_domain_equal": "Domain",
            "3_priors_soft": "Soft", "4_priors_ordered": "Ordered"}


def snapshot():
    """Fingerprint the replay code and inputs independently of the recorded answers."""
    files = [
        Path(__file__).resolve(), HERE / "Composition.lean", HERE / "InteractionForward.lean",
        HERE / "check_review.py", HERE / "audit.py", LIB / "lean-toolchain", ROOMS,
        LIB / "lakefile.toml", LIB / "DecisionPrinciples.lean",
        *(LIB / "DecisionPrinciples").rglob("*.lean"),
        *(ROOT / "pages" / name for name in ("CaseTrace.lean", "PropertyTrace.lean",
                                            "case_runs.py", "batch_runs.py")),
        *(PILOT / name for name in ("apply_cases.py", "Run.lean", "hierarchy.json", "policies.json")),
        *(STUDIES / "properties-v1" / name for name in ("runner.py", "profile_data.py",
                                                       "inputs_map.py", "controls.py")),
        *(STUDIES / name for name in ("verification-v1/programs.py", "interaction/plans.psv",
                                      "interaction/new.psv", "gaps-100/interaction.psv",
                                      "reconstruction-100/cases.psv", "reconstruction-100/challenges.psv",
                                      "motives-100/context.psv")),
    ]
    stamp = sha256()
    for path in sorted(files):
        if not path.is_file():
            raise FileNotFoundError(f"Restore {path.relative_to(ROOT)} to run the design examples.")
        stamp.update(str(path.relative_to(ROOT)).encode())
        stamp.update(sha256(path.read_bytes()).digest())
    return stamp.hexdigest()


def prepare(expected):
    if snapshot() != expected:
        raise RuntimeError("The design examples or their Lean sources changed. Review the new version "
                           "against the saved outputs before updating the notebook fingerprint.")
    for path in (PILOT / "contexts.jsonl.gz", PILOT / "forecasts.jsonl.gz",
                 PILOT / "scores.jsonl.gz", STUDIES / "properties-v1/programs.jsonl.gz"):
        if not path.is_file():
            raise FileNotFoundError(f"Restore {path.relative_to(ROOT)} for the donation example.")
    import check_review as review
    if not Path(review.LAKE).is_file():
        raise RuntimeError("Install Lean with elan and the version in lib/decision-principles/lean-toolchain.")
    build = subprocess.run([review.LAKE, "build", "DecisionPrinciples.V1",
                            "DecisionPrinciples.V1.LayeredContext"], cwd=LIB,
                           capture_output=True, text=True)
    if build.returncode:
        raise RuntimeError("The Lean library build failed.\n" + build.stdout + build.stderr)
    return (LIB / "lean-toolchain").read_text().strip()


def lean_table(source):
    """Run a visible Lean snippet which prints one JSON table."""
    from check_review import LAKE
    job = subprocess.run([LAKE, "env", "lean", "--stdin"], cwd=LIB,
                         input=source, capture_output=True, text=True)
    if job.returncode:
        raise RuntimeError("Lean could not run the example.\n" + job.stdout + job.stderr)
    rows = json.loads(job.stdout)
    if None in rows:
        raise ValueError("Each option needs nonnegative probabilities summing to one.")
    return rows


def room_runs(programs):
    from runner import forward, verify
    results = forward(programs)
    for result in results:
        verify(result)
    return [result["trace"] for result in results]


def giving_context(case, expected):
    from check_review import load, digest
    row = load(PILOT.name, "contexts")[case]
    if digest(row["context"]) != row["digest"] or row["digest"] != expected:
        raise ValueError("The coded context changed. Recheck the source and policy results.")
    return row["context"]


def giving_runs(contexts):
    """Bind named policies by their identifiers. The fifth tests third-party norms."""
    from apply_cases import run_lean
    hierarchy = json.loads((PILOT / "hierarchy.json").read_text())
    registry = json.loads((PILOT / "policies.json").read_text())
    by_name = {policy["name"]: policy for policy in registry}
    policies = [by_name[name] for name in POLICIES]
    lines = [json.dumps(dict(hierarchy=hierarchy, policies=policies))]
    for ctx in contexts:
        if set(ctx) != {"domain", "entities", "options", "claims", "priorityClaims"}:
            raise ValueError("Supply only the fields of a layered context.")
        lines.append(json.dumps(dict(context=ctx)))
    return [{POLICIES[t["policy"]]: t for t in traces}
            for traces in run_lean(["--forward"], lines)]


def giving_record(case):
    from check_review import load
    record = load(PILOT.name, "scores")[case]
    return record["chat"], record["observed"]


def giving_scores(frozen, answer):
    from apply_cases import run_lean
    run = json.loads(frozen)
    forecasts = [dict(policy=t["policy"], state=t["result"]["state"], kept=t["result"]["kept"])
                 for t in run["traces"].values()]
    request = dict(keys=run["keys"], forecasts=forecasts, observed=answer)
    grades, = run_lean(["--score"], [json.dumps(request)])
    return {POLICIES[row["policy"]]: row["grade"] for row in grades}


def visit_factors():
    return json.loads(subprocess.check_output(
        [sys.executable, str(ROOT / "pages/case_runs.py"), "78836", "--factors"], text=True))


def visit_runs(situations):
    from check_review import LAKE
    return json.loads(subprocess.check_output(
        [LAKE, "env", "lean", "--run", str(HERE / "InteractionForward.lean")],
        cwd=LIB, input=json.dumps(situations), text=True))


def visit_scores(factors, frozen, answers):
    """Compare the same prediction with each scoring key using the shared CaseTrace driver."""
    scores = []
    prediction = json.loads(frozen)
    for answer in answers:
        job = subprocess.run([sys.executable, str(ROOT / "pages/case_runs.py"), "--observed", answer],
                             input=json.dumps(factors), capture_output=True, text=True)
        if job.returncode:
            raise RuntimeError("CaseTrace scoring failed.\n" + job.stderr + job.stdout)
        result = json.loads(job.stdout)
        if result["interaction"]["after"] != prediction:
            raise ValueError("CaseTrace disagrees with the frozen interaction. Rerun the visit cells.")
        scores.append(result["interactionScores"]["actualAccess"])
    return scores


def proof_report():
    from check_review import LAKE
    return subprocess.check_output([LAKE, "env", "lean", str(HERE / "Composition.lean")],
                                   text=True, cwd=LIB)
