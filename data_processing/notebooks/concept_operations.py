"""Transport and presentation only. Concept semantics execute in the Racket candidate."""
import json
import hashlib
from html import escape
from pathlib import Path
from pprint import pformat
import subprocess
import sys

from IPython import get_ipython
from IPython.display import display

ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / "lib/representation/concepts-v0.2/run.rkt"


def run_source(source):
    run = subprocess.run(["racket", str(RUNNER)], input=source, text=True,
                         capture_output=True, check=True, timeout=30)
    if run.stderr:
        raise RuntimeError(run.stderr)
    return json.loads(run.stdout)


def result_of(execution, query):
    if execution["status"] != "ok":
        raise ValueError(execution["reason"])
    return next(q["result"] for q in execution["queries"] if q["id"] == query)


def value_of(execution, query):
    return result_of(execution, query)["value"]


def show(value):
    print(pformat(value, width=100, sort_dicts=False, compact=True))


def table(headers, rows):
    def row(values, tag):
        return "<tr>" + "".join(f"<{tag}>{escape(str(v))}</{tag}>" for v in values) + "</tr>"
    html = "<table>" + row(headers, "th") + "".join(row(r, "td") for r in rows) + "</table>"
    plain = "\n".join(" | ".join(map(str, r)) for r in [headers, *rows])
    display({"text/html": html, "text/plain": plain}, raw=True)


def show_results(execution, selected=None):
    if execution["status"] != "ok":
        show(execution)
        return
    rows = []
    for q in execution["queries"]:
        if selected is not None and q["id"] not in selected:
            continue
        r = q["result"]
        v = r["value"]
        detail = brief(v) if r["status"] == "ok" else f'{r["status"]}: {r["reason"]}'
        if r["status"] == "ambiguous":
            detail += " " + brief(v)
        rows.append([q["id"], detail])
    table(["Operation", "Result"], rows)


def brief(value):
    """Render returned semantic values; no classification or inference occurs here."""
    if isinstance(value, list):
        return "[" + "; ".join(brief(v) for v in value) + "]"
    if not isinstance(value, dict):
        return f"{value:.6g}" if isinstance(value, float) else str(value)
    if "interpretation" in value:
        body = value["value"]
        unit = f' {value["unit"]}' if value.get("unit") else ""
        if isinstance(body, dict) and "threshold-base" in body:
            return f'{body["quality"]} ≥ {body["threshold-base"]} in base units; reference: {brief(body["reference"])}'
        if isinstance(body, dict) and "boxes" in body:
            return f'possible: {brief(body["boxes"])}; claims: {brief(body["claims"])}'
        return f'{brief(body)}{unit}'
    if "distance" in value:
        return f'distance = {value["distance"]:.6g} ({value["geometry"]})'
    if value.get("kind") == "conditional-prediction":
        return f'conditional prediction: {brief(value["before"])} → {brief(value["after"])}; occurred={value["occurred"]}'
    if "status" in value:
        parts = [value["status"]]
        for key in ["expected", "observed", "path", "counterexample", "attributed-category", "specific-defaults"]:
            if key in value and value[key] not in ["none", False]:
                parts.append(f'{key}: {brief(value[key])}')
        if value["status"] == "unresolved" and "inside-witness" in value:
            parts += [f'inside: {brief(value["inside-witness"])}', f'outside: {brief(value["outside-witness"])}']
        return "; ".join(parts)
    return ", ".join(f"{k}: {brief(v)}" for k, v in value.items())


def trace_of(execution, query):
    rows = []
    for step in result_of(execution, query)["trace"]:
        c = step["contract"]
        rows.append([step["operation"], step["interpretation"], c["effect"], ", ".join(c["laws"])])
    table(["Operation", "Interpretation", "Effect", "Law obligations"], rows)


def edited(source, before, after):
    if before not in source:
        if after in source:
            return source
        raise ValueError("Original text is absent from the live DSL; update this counterfactual to match your edits.")
    return source.replace(before, after)


def append_operations(model_source, operation_source):
    """Append displayed DSL forms inside a complete model; Racket validates all syntax."""
    source = model_source.rstrip()
    if not source.endswith(")"):
        raise ValueError("The representation must end with its model's closing parenthesis.")
    return source[:-1] + "\n" + operation_source + "\n)\n"


def initialize(notebook_name):
    """One-line setup: verify snapshot dependencies and register a transport-only cell magic."""
    notebook = ROOT / "learning/notebooks/decision-dsl/concepts-v0.2" / notebook_name
    metadata = json.loads(notebook.read_text())["metadata"]["concept_snapshot"]
    for relative, expected in metadata["dependency_sha256"].items():
        path = ROOT / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Snapshot dependency changed: {relative}; review and rebuild this notebook.")
    shell = get_ipython()
    if shell is None or shell.find_cell_magic("racket") is None:
        raise RuntimeError("Select the installed SolveIt (GPT-5.6) kernel and restart.")

    def concept_ops(line, cell):
        shell.user_ns.pop("execution", None)
        shell.user_ns.pop("operation_source", None)
        if line.strip():
            raise ValueError("Use %%concept_ops followed by DSL operations in the cell body.")
        source = shell.user_ns.get("model_source")
        if not source:
            raise RuntimeError("Run the concept representation cell first.")
        execution = run_source(append_operations(source, cell))
        shell.user_ns["operation_source"] = cell
        shell.user_ns["execution"] = execution
        show_results(execution)

    shell.register_magic_function(concept_ops, "cell", "concept_ops")


if __name__ == "__main__":
    initialize(sys.argv[1])
