"""Read-only checks of the native design lesson, its Lean export and its sources."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
lesson = runpy.run_path(str(HERE / "lean"))
BOOK, LIB, ROOT = (lesson[k] for k in ("BOOK", "LIB", "ROOT"))
LAKE = shutil.which("lake") or str(Path.home() / ".elan/bin/lake")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def lean(source):
    proc = subprocess.run([LAKE, "env", "lean", "--stdin"], cwd=LIB, input=source,
                          capture_output=True, text=True)
    check(proc.returncode == 0, proc.stdout + proc.stderr)
    return proc.stdout


def evaluate(book, parents, body):
    return lean(lesson["assemble"](parents, body, book))


def replay(book):
    cells = book["cells"]
    snippets = list(lesson["snippets"](book))
    check(len({c["id"] for c in cells}) == len(cells), "Duplicate cell ID")
    check(all(c["runner"] in {"shell", "note"} and not c["meta"].get("hidden") for c in cells),
          "The saved lesson must be visible and runnable offline")
    check(len(snippets) == sum(c["runner"] == "shell" for c in cells), "Unrecognized command")
    outputs = []
    for i, deps, _, body in snippets:
        output = evaluate(book, deps, body)
        saved = "".join(p["data"] for p in cells[i-1]["output"])
        check(output and output == saved, f"Stale result in cell {i}")
        outputs.append(output)
    export = (HERE / "DesignLesson.lean").read_text()
    check(export == lesson["export"](book), "Stale Lean export")
    check(lean(export) == "".join(outputs), "Standalone Lean differs from the notebook")
    print(f"{len(snippets)} Lean cells replayed. The standalone program gives identical output.")


def audit_visit(book):
    # Serialize the answer-free Lean result before the separate CaseTrace calls.
    raw = evaluate(book, ["FORECAST"], """
#eval IO.println (Lean.toJson visit).compress
#eval IO.println (Lean.toJson forecast).compress
""")
    context, prediction = map(json.loads, raw.splitlines())
    driver = [sys.executable, str(ROOT / "pages/case_runs.py")]
    factors = subprocess.check_output([*driver, "78836", "--factors"], text=True)
    check(context == json.loads(factors)["interaction"], "Visit differs from the study input")
    traces = [json.loads(subprocess.check_output([*driver, "--observed", answer],
                          input=factors, text=True)) for answer in ("A", "B")]
    check(all(t["interaction"]["after"] == prediction for t in traces), "Answer leaked into forecast")
    check(traces[0]["interaction"] == traces[1]["interaction"], "Forward traces disagree")
    check(traces[0]["interactionScores"] != traces[1]["interactionScores"], "Missing answer control")
    evaluate(book, ["STEPS"], """
#guard (compareOptions { visit with limitMinutes := some 719 }).feasible == ["B", "C"]
#guard (compareOptions { visit with limitMinutes := some 720 }).feasible == ["A", "B", "C"]
#guard worlds.map (choose .presence) == worlds.map (choose .sharedActivity)
#guard worlds.map (choose .contact) == [["A"], ["A","C"]]
""")
    print("The full interaction matches CaseTrace for both scoring keys. The scores differ.")


def audit_giving(book):
    # The reference fixture belongs only in this check. It includes post-cutoff controls.
    anchor = (LIB / "studies/layered-context-v1/Check.lean").read_text()
    reference = anchor[anchor.index("def pfg15830 :"):anchor.index("def evalOutcome ")]
    raw = evaluate(book, ["REASONS"], reference + """
#eval IO.println (Lean.toJson gift).compress
#eval IO.println (Lean.toJson { pfg15830 with claims := activeClaims pfg15830 }).compress
def missing := { gift with claims := gift.claims.filter (·.sourceRef != "R@15845") }
def stateFor (p : Policy) (s : ObservedContext) : String :=
  match evaluate p sharedHierarchy s with
  | .ok t => t.result.state
  | .error e => e
#guard stateFor direct gift == "conflict"
#guard stateFor policyPriorGate gift == "required"
#guard stateFor direct missing == "conflict"
#guard stateFor policyPriorGate missing == "conflict"
#guard stateFor direct pfg15830 == stateFor direct gift
#guard stateFor policyPriorGate pfg15830 == stateFor policyPriorGate gift
""")
    actual, expected = map(json.loads, raw.splitlines())
    check(actual == expected, "The six earlier claims, roles or option bindings differ from Check.lean")
    print("Giving matches the hand-built earlier context. Without turn 15845 both policies conflict.")


if __name__ == "__main__":
    subprocess.run([LAKE, "build", "DecisionPrinciples.V1.LayeredContext"], cwd=LIB, check=True)
    notebook = json.loads(BOOK.read_text())
    replay(notebook)
    audit_visit(notebook)
    audit_giving(notebook)
