"""Regenerate the visit literal or verify the family-visit lesson from the project root."""
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import sys

from check_lesson import HERE, LIB, ROOT, LAKE, check, lean, lesson

sys.path.insert(0, str(ROOT / "pages"))
import case_runs

NAME = "1216-family-visit"
PATH = ROOT / "nbs" / (NAME + ".rnb.json")
SOURCE = HERE / "FamilyVisit.lean"


def literal(x):
    """Serialize a field of an Interaction.Situation. Do not impute missing values."""
    if x is None:
        return "none"
    if isinstance(x, bool):
        return "some " + str(x).lower()
    if isinstance(x, int) and x >= 0:
        return f"some {x}"
    if isinstance(x, str) and re.fullmatch("[a-zA-Z]+", x):
        return "some ." + x
    raise ValueError(f"Unsupported interaction field {x!r}")


def visit_source(data):
    """A mechanical Lean spelling of the interaction part of --factors."""
    lines = ["def visit : Situation String := {"]
    fields = ("activity", "limitMinutes", "limitKm")
    lines.append("  " + ", ".join(f"{field} := {literal(data[field])}" for field in fields))
    lines.append("  plans := [")
    rows = []
    for p in data["plans"]:
        key = p["key"]
        check(re.fullmatch("[A-Z]+", key), "Unexpected plan key")
        rows.append(
            f'    {{ key := "{key}", channel := {literal(p["channel"])},\n'
            f'      available := {literal(p["available"])}, minutes := {literal(p["minutes"])},\n'
            f'      effort := {literal(p["effort"])}, distanceKm := {literal(p["distanceKm"])} }}')
    lines.extend([",\n".join(rows), "  ]", "}"])
    return "\n".join(lines)


def factors():
    return json.loads(subprocess.check_output(
        [sys.executable, str(ROOT / "pages/case_runs.py"), "78836", "--factors"], text=True))


def verify(book, data):
    """Check the source, executable results, authorship boundary and case-driver comparisons."""
    cells = book["cells"]
    snippets = list(lesson["snippets"](book))
    check(len({c["id"] for c in cells}) == len(cells), "Duplicate cell ID")
    check(all(c["runner"] in {"shell", "note"} and not c["meta"].get("hidden") for c in cells),
          "The family lesson must be visible and runnable without a model")
    check(len(snippets) == sum(c["runner"] == "shell" for c in cells), "Unrecognized cell")
    check(all(c["input"][0]["data"].startswith(f"design/context-and-process/lean --book {NAME} ")
              for c in cells if c["runner"] == "shell"), "Wrong source notebook")
    notes = "\n".join(c["input"][0]["data"] for c in cells if c["runner"] == "note")
    code = LIB / "DecisionPrinciples"
    library = [(code / f).read_text() for f in
               ("Interaction.lean", "Foundations/Choice.lean", "ChoiceRules.lean", "Reconstruction.lean")]
    quotes = re.findall(r"~~~lean\n(.*?)\n~~~", notes, re.S)
    for quote in quotes:
        check(any(quote in source for source in library), f"Stale library excerpt {quote.splitlines()[0]}")
    bindings = lesson["blocks"](book)
    check(visit_source(data["interaction"]) in bindings["VISIT"][1], "Visit differs from generated literal")
    check(bindings["FORECAST"][0] == ["VISIT"] and bindings["VISIT"][0] == ["LIB"] and
          bindings["LIB"][0] == [], "Unexpected dependency in the forecast")
    results = []
    for i, deps, _, body in snippets:
        program = lesson["assemble"](deps, body, book, PATH)
        saved = "".join(p["data"] for p in cells[i - 1]["output"])
        check(saved and lean(program) == saved, f"Stale Lean output in cell {i}")
        results.append(saved)
    exported = SOURCE.read_text()
    check(exported == lesson["export"](book, PATH), "Regenerate FamilyVisit.lean")
    check(lean(exported) == "".join(results), "Lean export differs from the notebook")
    print(f"{len(snippets)} Lean cells, {len(quotes)} library excerpts and the Lean export agree.")

    # Only LIB, VISIT and FORECAST. None of the demonstrations or scoring code is loaded.
    forward = lesson["assemble"](["FORECAST"], """
#eval IO.println (Lean.toJson visit).compress
#eval IO.println (Lean.toJson forecast).compress
#eval IO.println (Lean.toJson (compareOptions { visit with activity := none })).compress
#eval IO.println (Lean.toJson (compareOptions { assumeAccess visit with activity := some .live })).compress
#guard (compareOptions { visit with limitMinutes := some 719 }).feasible == ["B", "C"]
#guard (compareOptions { visit with limitMinutes := some 720 }).feasible == ["A", "B", "C"]
""", book, PATH)
    visit, prediction, unknown, live = map(json.loads, lean(forward).splitlines())
    check(visit == data["interaction"], "Lean round trip changed the study data")
    saved_request = next(c["request"] for c in case_runs.cases() if c["request"]["factors"] == data)
    check(saved_request["observed"] == "A", "The record changed")
    missing = deepcopy(data)
    missing["interaction"]["activity"] = None
    video = deepcopy(data)
    video["interaction"]["activity"] = "live"
    video["interaction"]["plans"][2]["available"] = True
    actual, control, no_task, remote = case_runs.run(
        dict(factors=f, observed=k) for f, k in [(data, "A"), (data, "B"), (missing, "A"), (video, "A")])
    check(actual["interaction"] == control["interaction"], "The record affected the forward trace")
    check(actual["interaction"]["after"] == prediction, "Visit differs from CaseTrace")
    check(no_task["interaction"]["after"] == unknown, "Unknown activity differs from CaseTrace")
    check(remote["interaction"]["after"] == live, "Live conversation differs from CaseTrace")

    # Check the actual, separate grade display against the case driver's spellings.
    fits = {"single": "singlesOut", "contrary": "conflicts", "narrow": "narrows", "open": "leavesOpen"}
    first, second = (r["interactionScores"]["actualAccess"] for r in (actual, control))
    lines = []
    for a, b in zip(first, second, strict=True):
        check(a["priority"] == b["priority"], "CaseTrace changed priority order")
        lines.append(f"{a['priority']}   A {fits[a['fit']]}   B {fits[b['fit']]}")
    grade_index, = [i for i, _, _, body in snippets if 'def recorded :=' in body]
    check(cells[grade_index - 1]["output"][0]["data"].splitlines() == lines, "Fit comparison differs")
    print(f"CaseTrace matches {len(lines)} priorities, both scoring keys and both activity controls.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--input"]:
        print(visit_source(factors()["interaction"]))
    elif not sys.argv[1:]:
        subprocess.run([LAKE, "build", "DecisionPrinciples.V1"], cwd=LIB, check=True)
        verify(json.loads(PATH.read_text()), factors())
    else:
        raise SystemExit("Usage: python3 design/context-and-process/check_family_visit.py [--input]")

