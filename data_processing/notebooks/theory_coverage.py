"""Notebook transport for the frozen book-coverage review; no DSL semantics live here."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

from IPython import get_ipython
from IPython.display import Markdown, display

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl/theory-coverage"


def run_program(source):
    """Always execute the displayed source through the repository's real interpreter."""
    if shutil.which("racket") is None:
        raise RuntimeError("Racket is required to execute the DSL. Saved outputs remain readable; install Racket and restart.")
    start = time.perf_counter()
    result = subprocess.run(
        ["racket", str(ROOT / "lib/representation/run.rkt")],
        input=source, text=True, capture_output=True, timeout=60,
    )
    elapsed = time.perf_counter() - start
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Interpreter did not return JSON: {result.stderr[:1000]}") from exc
    if result.stderr or (result.returncode and payload.get("status") != "rejected"):
        raise RuntimeError(f"Interpreter failure: {result.stderr[:1000]}")
    return {"result": payload, "elapsed_seconds": elapsed, "exit_code": result.returncode}


def query_value(execution, name):
    return next(q["result"] for q in execution["result"].get("queries", []) if q["id"] == name)


def compact(value):
    if isinstance(value, dict):
        # Keep the semantic result; operation traces have a separate visible inspector.
        return {k: compact(v) for k, v in value.items() if k not in {"trace", "operations"}}
    if isinstance(value, list):
        return [compact(v) for v in value]
    return value


def show_execution(execution):
    payload = execution["result"]
    lines = []
    if payload["status"] != "ok":
        lines.append(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        for query in payload["queries"]:
            result = query["result"]
            lines.append(f"{query['id']} → {result['status']}")
            lines.append(json.dumps(compact(result["value"] if result["status"] == "ok" else result),
                                   indent=2, ensure_ascii=False))
    lines.append(f"\nElapsed: {execution['elapsed_seconds']:.3f} s (one process, including Racket startup).")
    lines.append("Execution reports are observations, not automatic semantic-coverage verdicts.")
    # Standard visible text plus lossless structured evidence in the same saved output.
    display({"text/plain": "\n".join(lines),
             "application/vnd.decision-dsl.execution+json": execution}, raw=True)


def change_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError("The editable variation must match exactly once. Update its old text after editing the main program.")
    return source.replace(old, new, 1)


def trace(execution, name):
    result = query_value(execution, name)
    rows = []
    for item in result.get("trace", []):
        rows.append({"operation": item.get("operation"), "interpretation": item.get("interpretation"),
                     "effect": item.get("contract", {}).get("effect"),
                     "requires": item.get("contract", {}).get("requires")})
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    if isinstance(result.get("value"), dict) and "checks" in result["value"]:
        print("Visited policy checks:")
        print(json.dumps(compact(result["value"]["checks"]), indent=2, ensure_ascii=False))


def initialize(notebook_path):
    path = BASE / notebook_path
    snapshot = json.loads(path.read_text())["metadata"]["theory_coverage"]
    for relative, expected in snapshot["dependency_sha256"].items():
        dependency = ROOT / relative
        if not dependency.is_file() or hashlib.sha256(dependency.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Frozen review dependency changed: {relative}. Review the change before regenerating results.")
    for relative, expected in snapshot["source_sha256"].items():
        source = ROOT / relative
        if not source.is_file():
            print(f"Original source unavailable locally: {relative}. Embedded account and execution remain usable; direct source re-review is unavailable.")
        elif hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Source changed: {relative}. Source-based review must be refreshed.")
    shell = get_ipython()
    if shell is None:
        raise RuntimeError("Open this notebook with its declared SolveIt kernel or a Python IPython kernel.")

    def dsl(line, cell):
        if line.strip():
            raise ValueError("Put the complete program below %%dsl; no arguments are needed.")
        shell.user_ns["program"] = cell
        if hashlib.sha256(cell.strip().encode()).hexdigest() != snapshot["program_sha256"]:
            print("Edited main program: the saved source-based assessment describes the original snapshot. Reassess affected claims after this experiment.")
        execution = run_program(cell)
        shell.user_ns["execution"] = execution
        show_execution(execution)

    shell.register_magic_function(dsl, "cell", "dsl")
    shell.user_ns.update(run_program=run_program, show_execution=show_execution,
                         change_once=change_once, trace=trace, query_value=query_value)
    if shell.find_line_magic("prompt"):
        print("SolveIt dialogue registered. Empty %prompt makes no model call; live backend not tested by this review.")
    else:
        # Explicit unavailable-mode adapter, never a pretend model response.
        def unavailable_prompt(line, cell=None):
            display(Markdown("Dialogue unavailable in this kernel. Select the installed **SolveIt (GPT-5.6)** kernel. No question was sent. The worked answers below are usable offline."))
        shell.register_magic_function(unavailable_prompt, "line_cell", "prompt")
        print("Python execution ready; live dialogue unavailable. Select SolveIt to connect dialogue.")
    print("Frozen decision-v0.2 dependencies verified. Edit the visible DSL; no notebook save is needed before execution.")
