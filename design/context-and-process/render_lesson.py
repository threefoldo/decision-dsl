"""Refresh the lesson in notebook.html. Keep its hand-written controls and styles in place."""
import argparse
from hashlib import sha256
from html import escape
from itertools import product
import json
import re
import subprocess
import sys

import mistune
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

from check_lesson import BOOK, HERE, LAKE, LIB, ROOT, check, evaluate

sys.path.insert(0, str(ROOT / "pages"))
import case_runs

READER = HERE / "notebook.html"
ANCHORS = {
    "c_0907f231": "start", "c_3a8f6f0f": "easter", "c_e3b81689": "layers",
    "c_8e9afe9d": "forecast", "c_e24290b6": "proof", "c_096b3934": "giving",
    "c_d11d911d": "quality", "c_c5ff48b9": "library", "c_004986bc": "rooms",
    "c_6f2e7957": "tickets", "c_a98a829c": "question", "c_648bf101": "review"
}


def comparisons(book):
    """Change video and task independently. Run the answer-free library before scoring."""
    subprocess.run([LAKE, "build", "DecisionPrinciples.V1.LayeredContext"], cwd=LIB, check=True)
    factors = json.loads(subprocess.check_output(
        [sys.executable, str(ROOT / "pages/case_runs.py"), "78836", "--factors"], text=True))
    original = json.loads(evaluate(book, ["VISIT"], "#eval IO.println (Lean.toJson visit).compress"))
    check(original == factors["interaction"], "The visit input differs from the study")
    contexts = {}
    for video, task in product([None, True, False], ["onSite", "live", None]):
        plans = [dict(p, available=video) if p["key"] == "C" else p for p in original["plans"]]
        key = json.dumps([video, task], separators=(",", ":"))
        contexts[key] = dict(original, activity=task, plans=plans)
    raw = subprocess.check_output(
        [LAKE, "env", "lean", "--run", str(HERE / "InteractionForward.lean")], cwd=LIB,
        text=True, input=json.dumps(list(contexts.values())))
    forecasts = dict(zip(contexts, json.loads(raw), strict=True))
    runs = case_runs.run(dict(factors=dict(factors, interaction=s), observed=k)
                         for s in contexts.values() for k in ("A", "B"))
    grid = {}
    for key, observed, changed in zip(contexts, runs[::2], runs[1::2], strict=True):
        prediction = forecasts[key]
        check(prediction == observed["interaction"]["after"] == changed["interaction"]["after"],
              f"CaseTrace gave a different prediction for {key}")
        grid[key] = dict(forecast=prediction,
                         A=observed["interactionScores"]["actualAccess"],
                         B=changed["interactionScores"]["actualAccess"])
    return grid


def lesson_html(book):
    md = mistune.create_markdown(escape=True, plugins=["table"])
    lexer, formatter = get_lexer_by_name("lean4"), HtmlFormatter(nowrap=True)
    before, after = [], []
    parts = before
    for number, cell in enumerate(book["cells"], 1):
        uid = cell["id"]
        check(len(cell["input"]) == 1, f"Unexpected attachment in cell {number}")
        source = cell["input"][0]["data"]
        if cell["runner"] == "note":
            if ANCHORS.get(uid) == "giving":
                parts = after
            html = md(source).replace("<table>", '<div class="grid"><table>')
            html = html.replace("</table>", "</table></div>")
            parts.append(f'<section id="{ANCHORS.get(uid, uid)}" data-cell="{uid}">\n{html}</section>')
            continue
        check(cell["runner"] == "shell" and len(cell["output"]) == 1, f"Check cell {number}")
        start, *body, end = source.splitlines()
        lean = highlight("\n".join(body), lexer, formatter).rstrip("\n")
        result = escape(cell["output"][0]["data"])
        parts.append(f'''<figure data-cell="{uid}"><figcaption>Cell {number} · Lean 4</figcaption>
<pre><code><span class="shell">{escape(start)}</span>
{lean}
<span class="shell">{escape(end)}</span></code></pre>
<output><span>Saved result</span><pre>{result}</pre></output></figure>''')
    return "\n".join(before), "\n".join(after)


def render(source, old):
    book = json.loads(source)
    visit, giving = lesson_html(book)
    grid = json.dumps(comparisons(book), separators=(",", ":")).replace("<", "\\u003c")
    page = re.sub(r'(<meta name="source-sha256" content=")[0-9a-f]+',
                  lambda m: m[1] + sha256(source).hexdigest(), old)
    for key, text in (("visit", visit), ("giving", giving), ("runs", f'<script type="application/json" id="runs">{grid}</script>')):
        start, end = f"<!-- begin {key} -->", f"<!-- end {key} -->"
        check(page.count(start) == page.count(end) == 1, f"Missing {key} region")
        page = page.split(start)[0] + start + "\n" + text + "\n" + end + page.split(end)[1]
    check(all(f'id="{a}"' in page for a in ANCHORS.values()), "Missing navigation target")
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update the saved reading copy")
    args = parser.parse_args()
    current = READER.read_text()
    updated = render(BOOK.read_bytes(), current)
    if args.write:
        READER.write_text(updated)
    else:
        check(updated == current, "Reading copy differs. Check the changes before using --write.")
    print("Reading copy checked against the notebook, nine Lean forecasts and 18 CaseTrace runs.")

