"""Transport and display for grammar lessons; the unchanged DSL runtime owns semantics."""
import hashlib
import json
from pathlib import Path
import sys

from IPython import get_ipython
from concept_operations import append_operations, table
from decision_operations import run_source, show_results, brief
from grammar_teaching import TEACHING

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl/grammar-v0.2"


def check_answers(lesson_number, cell):
    """Give authored feedback on fixed study questions, never grade DSL or free text."""
    questions = TEACHING[lesson_number]["checks"]
    rows = []
    seen = set()
    for line in cell.splitlines():
        if not line.strip():
            continue
        key, separator, answer = line.partition("=")
        key, answer = key.strip(), answer.strip().upper()
        if not separator or key not in questions:
            rows.append([key or "Answer", "Check format", "Use prediction, diagnosis or transfer followed by = and A, B or C."])
            continue
        if key in seen:
            rows.append([key, "Repeated answer", "Keep one answer line for this question."])
            continue
        seen.add(key)
        question = questions[key]
        if answer in ("", "?"):
            rows.append([key, "Not answered", "Replace ? with A, B or C, then rerun this cell. Explain your reasoning before reading the worked answer."])
        elif answer not in question["options"]:
            rows.append([key, "Check format", "Use A, B or C. Write your longer explanation in the response cell below."])
        else:
            verdict = "Correct prediction" if answer == question["correct"] else "Reconsider"
            rows.append([key, verdict, question["explanations"][answer]])
    return rows or [["Answer", "Not answered", "Enter a question name followed by = and A, B or C."]]


def initialize(name):
    snapshot = json.loads((BASE / name).read_text())["metadata"]["grammar_snapshot"]
    for relative, expected in snapshot["dependency_sha256"].items():
        path = ROOT / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Lesson dependency changed: {relative}; review and rebuild the notebook.")
    shell = get_ipython()
    if shell is None or shell.find_cell_magic("racket") is None:
        raise RuntimeError("Select the SolveIt (GPT-5.6) kernel and restart this notebook.")

    def grammar_ops(line, cell):
        shell.user_ns.pop("execution", None)
        if line.strip():
            raise ValueError("Put DSL bindings and queries in the %%grammar_ops cell body.")
        source = shell.user_ns.get("model_source")
        if not source:
            raise RuntimeError("Run the representation cell first.")
        execution = run_source(append_operations(source, cell))
        shell.user_ns["execution"] = execution
        shell.user_ns["operation_source"] = cell
        show_results(execution)

    def grammar_trace(line):
        execution = shell.user_ns.get("execution")
        if not execution or execution["status"] != "ok":
            raise RuntimeError("Run the operations cell successfully first.")
        result = next((q["result"] for q in execution["queries"] if q["id"] == line.strip()), None)
        if result is None:
            raise ValueError("Use %grammar_trace followed by a displayed query name.")
        value = result["value"]
        if isinstance(value, dict) and "checks" in value:
            table(["Visited rule", "Status", "Judgment", "Expected"],
                  [[c["rule"], c["status"], brief(c["judgment"]) if c["status"] == "ok" else "—",
                    brief(c["expected"])] for c in value["checks"]])
        table(["Operation", "Meaning that licenses it", "Effect"],
              [[t["operation"], t["interpretation"], t["contract"]["effect"]] for t in result["trace"]])

    def check_understanding(line, cell):
        if line.strip():
            raise ValueError("Put answers in the cell body, for example: prediction = A")
        table(["Question", "Feedback", "Reason"], check_answers(snapshot["lesson"], cell))

    shell.register_magic_function(grammar_ops, "cell", "grammar_ops")
    shell.register_magic_function(grammar_trace, "line", "grammar_trace")
    shell.register_magic_function(check_understanding, "cell", "check_understanding")


if __name__ == "__main__":
    initialize(sys.argv[1])
