"""Presentation and subprocess transport only; semantics live in the Racket DSL."""
import json
from pathlib import Path
from pprint import pformat
import subprocess
from html import escape

from IPython.display import HTML, display

ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / "lib/representation/concepts-v0.1/run.rkt"


def run_source(source):
    execution = subprocess.run(["racket", str(RUNNER)], input=source, text=True,
                               capture_output=True, check=True, timeout=30)
    if execution.stderr:
        raise RuntimeError(execution.stderr)
    return json.loads(execution.stdout)


def result_of(execution, query):
    if execution["status"] != "ok":
        raise ValueError(execution["reason"])
    return next(q["result"] for q in execution["queries"] if q["id"] == query)


def table(headers, rows):
    def row(values, tag):
        return "<tr>" + "".join(f"<{tag}>{escape(str(x))}</{tag}>" for x in values) + "</tr>"
    display(HTML("<table>" + row(headers, "th") + "".join(row(r, "td") for r in rows) + "</table>"))


def show(value):
    print(pformat(value, width=100, sort_dicts=False, compact=True))


def show_results(execution):
    if execution["status"] != "ok":
        show(execution)
        return
    rows = []
    for query in execution["queries"]:
        result = query["result"]
        details = []
        for key in ["distance", "expected", "observed", "path", "reason"]:
            if key in result:
                value = result[key]
                if isinstance(value, float):
                    value = f"{value:.6f}"
                details.append(f"{key}: {value}")
        rows.append([query["id"], result.get("status", result.get("type")), "; ".join(details)])
    table(["DSL query", "Result", "Details"], rows)


def edited(source, before, after):
    """Require a visible counterfactual to apply to the live cell instead of silently doing nothing."""
    if before not in source:
        if after in source:
            return source  # The learner already made this exact edit in the visible DSL.
        raise ValueError("The original text is absent from your edited DSL cell; update this counterfactual too.")
    return source.replace(before, after)
