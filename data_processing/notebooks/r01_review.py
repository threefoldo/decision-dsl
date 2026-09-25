"""Presentation and audit of a native Racket decision; never computes survey answers."""
from itertools import zip_longest
import json

from IPython.display import Markdown, display


def table(columns, rows):
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    lines = [" | ".join(map(cell, columns)), " | ".join("---" for _ in columns)]
    lines += [" | ".join(map(cell, row)) for row in rows]
    display(Markdown("\n".join(lines)))


def show_persona(case, labels):
    table(["Field", "Meaning", "Recorded value", "Status / missingness"], [
        (key, labels[key], value["display_value"],
         value["status"] if value["status"] == "recorded" else
         f"missing ({value['missing_tag']}: {value['missing_label']})")
        for key, value in case["recorded_background"]["attributes"].items()
    ])


def event_text(event):
    if event is None:
        return "No executed step"
    if event["operation"] == "evaluate":
        value = {True: "true", False: "false"}.get(event["value"], event["value"])
        return (f"{event['rule']}: {event['term']}; "
                f"{event['expression']} → {value}")
    return f"{event['rule']}: choose {event['answer']}; stop"


def show_trace(result):
    table(["Step", "Executed reasoning"],
          [(i, event_text(event)) for i, event in enumerate(result["trace"], 1)])
    display(Markdown(f"**Executed answer: `{result['answer']}`.**"))


def compare_trace(result, expected):
    rows = []
    ok = True
    for i, (wanted, actual) in enumerate(zip_longest(expected, result["trace"]), 1):
        match = wanted is not None and wanted["event"] == actual
        ok = ok and match
        rows.append((i, wanted["text"] if wanted else "No further step expected",
                     event_text(actual), "match" if match else "DIFFERENCE"))
    table(["Step", "Test description", "Actual execution trace", "Comparison"], rows)
    return ok


def run_same_cell(shell, source, root, overrides):
    """Run the most recently executed visible Racket source, including unsaved edits."""
    shell.user_ns["trial_request"] = json.dumps({"root": str(root), "overrides": overrides})
    shell.run_cell_magic("racket", "--input trial_request --result trial_execution", source)
    return shell.user_ns["trial_execution"]


def show_trials(shell, source, root, trials):
    results = []
    rows = []
    for title, overrides, expected_answer, expected_route in trials:
        result = run_same_cell(shell, source, root, overrides)
        route = [f"{event['rule']}:{event['operation']}" for event in result["trace"]]
        ok = result["answer"] == expected_answer and route == expected_route
        results.append({"test": title, "matches": ok, "execution": result})
        rows.append((title, json.dumps(overrides), expected_answer,
                     " → ".join(event_text(event) for event in result["trace"]),
                     "match" if ok else "DIFFERENCE"))
    table(["Test description", "Changed circumstances", "Expected answer",
           "Actual reasoning trace", "Comparison"], rows)
    return results
