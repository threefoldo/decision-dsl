"""Notebook transport and display. All interpretation and resolution execute in Racket."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from IPython import get_ipython
from concept_operations import append_operations, table, brief as concept_brief

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl/decision-v0.2"
RUNNER = ROOT / "lib/representation/run.rkt"


def run_source(source):
    completed = subprocess.run(["racket", str(RUNNER)], input=source, text=True,
                               capture_output=True, timeout=30)
    if completed.stderr:
        raise RuntimeError(completed.stderr)
    result = json.loads(completed.stdout)
    if completed.returncode and result.get("status") != "rejected":
        raise RuntimeError(f"Racket failed with exit {completed.returncode}")
    return result


def brief(value):
    if isinstance(value, list):
        if len(value) == 2 and value[0] in ["answer", "interpreted"]:
            return brief(value[1])
        if len(value) == 3 and value[0] == "option":
            return f"{value[1]}: {brief(value[2])}"
        return "[" + "; ".join(brief(v) for v in value) + "]"
    if not isinstance(value, dict):
        return concept_brief(value)
    if "id" in value and "account" in value and "operations" in value:
        return f'{value["id"]}: {value["meaning"]} [{value["account"]}]'
    if value.get("status") in ["resolved", "unresolved"] and "decision" in value:
        if value["status"] == "resolved":
            return f'{brief(value["meaning"])}; policy={value["policy"]["status"]}; adopted={value["adopted"]}'
        return f'unresolved: {value["reason"]}'
    if "scope" in value and "options" in value:
        return f'{value["scope"]}: {brief(value["options"])}'
    if "interpretation" in value:
        body = value["value"]
        if isinstance(body, dict) and "code" in body and "label" in body:
            return f'{value["interpretation"]}: {body["label"]} (source code {body["code"]})'
        if body == "?":
            for p in value["provenance"]:
                if isinstance(p, dict) and p.get("status") == "missing":
                    return f'{value["interpretation"]}: unknown ({p["missing_tag"]}: {p["missing_label"]})'
        if value["role"] in ["value", "point", "difference", "quantity"]:
            unit = f' {value["unit"]}' if value.get("unit") else ""
            return f'{value["interpretation"]}: {concept_brief(body)}{unit} [{value["role"]}]'
    return concept_brief(value)


def show_results(execution):
    if execution["status"] != "ok":
        table(["Program", "Result"], [[execution["status"], execution["reason"]]])
        return
    rows = []
    for q in execution["queries"]:
        result = q["result"]
        detail = brief(result["value"]) if result["status"] == "ok" else f'{result["status"]}: {result["reason"]}'
        if result["status"] == "ambiguous":
            detail += " " + brief(result["value"])
        rows.append([q["id"], detail])
    table(["Operation", "Result"], rows)


def initialize(name):
    metadata = json.loads((BASE / name).read_text())["metadata"]["decision_snapshot"]
    for relative, expected in metadata["dependency_sha256"].items():
        path = ROOT / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Snapshot dependency changed: {relative}; review and rebuild the notebook.")
    shell = get_ipython()
    if shell is None or shell.find_cell_magic("racket") is None:
        raise RuntimeError("Select the installed SolveIt (GPT-5.6) kernel and restart.")

    def decision_ops(line, cell):
        shell.user_ns.pop("execution", None)
        shell.user_ns.pop("operation_source", None)
        if line.strip():
            raise ValueError("Use %%decision_ops with the DSL operations in its body.")
        source = shell.user_ns.get("model_source")
        if not source:
            raise RuntimeError("Run the representation cell first.")
        execution = run_source(append_operations(source, cell))
        shell.user_ns["operation_source"] = cell
        shell.user_ns["execution"] = execution
        show_results(execution)

    shell.register_magic_function(decision_ops, "cell", "decision_ops")


if __name__ == "__main__":
    initialize(sys.argv[1])
