"""Static, script-free reader for the Lean studies and their saved decisions."""
from __future__ import annotations

from collections import defaultdict
import csv
import gzip
import json
from html import escape
from pathlib import Path
import re

import yaml

import case_runs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LIB = ROOT / "lib/decision-principles"
STUDIES = LIB / "studies"
GUIDES = yaml.safe_load((HERE / "studies.yaml").read_text())
VERSION = re.search(r'version = "([^"]+)"', (LIB / "lakefile.toml").read_text())[1]


def e(x):
    return escape(str(x))


def load(path):
    return json.loads(path.read_text())


def read_rows(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def code(text):
    return f'<pre><code>{e(text.strip())}</code></pre>'


def program_input(factors):
    """Display the actual inputs in an executable JSON form before showing any inference."""
    case_runs.translated_request(factors, None)
    fields = []
    for name, value in factors.items():
        encoded = json.dumps(value, ensure_ascii=False)
        if name == "options":
            encoded = "[\n    " + ",\n    ".join(json.dumps(v, ensure_ascii=False) for v in value) + "\n  ]"
        fields.append(json.dumps(name) + ": " + encoded)
    program = "{\n  " + ",\n  ".join(fields) + "\n}"
    return ('<h3 id="program">Program input</h3>'
            '<p class="note">These are the coded facts and proposed routes. The recorded answer stays with the scorer.</p>'
            + code(program))


def details(title, content):
    return f'<details><summary>{e(title)}</summary><div class="pad">{content}</div></details>'


def table(head, rows, *, stack=False):
    cells = "".join(f"<th scope=col>{e(k)}</th>" for k in head)
    def cell(i, value):
        label = f' data-label="{e(head[i])}"' if stack else ""
        # On phones the label and value occupy separate grid columns. Keep
        # inline links, separators and line breaks together in the value column.
        if stack and "<" in str(value):
            value = f"<div>{value}</div>"
        return f"<td{label}>{value}</td>"
    body = "".join("<tr>" + "".join(cell(i,v) for i,v in enumerate(row)) + "</tr>" for row in rows)
    return f'<div class="scroll"><table><thead><tr>{cells}</tr></thead><tbody>{body}</tbody></table></div>'


def tabulate(head, rows):
    return table(head, [[e(v) for v in row] for row in rows])


def words(x):
    return re.sub(r"(?<=[a-z])([A-Z])", r" \1", x).replace("_", " ").replace(",", ", ").lower()


def intro(tag, name, brief, links=""):
    return f"""<header class="lead"><div class="eyebrow">{e(tag)}</div>
    <h1>{e(name)}</h1><p>{e(brief)}</p>{links}</header>"""


def section(name, body, anchor=""):
    return f'<section id="{anchor}"><h2>{e(name)}</h2>{body}</section>' if anchor else f'<section><h2>{e(name)}</h2>{body}</section>'


def link(path, label):
    return f'<a href="{e(path)}">{e(label)}</a>'


def bar(items):
    return '<nav class="jump-bar">' + "".join(link(*item) for item in items) + "</nav>"


def kpis(items):
    return '<div class="kpi-grid">' + "".join(
        f'<div class="kpi {kind}"><span class="k">{e(label)}</span>'
        f'<span class="v">{e(n)}</span><span class="s">{e(note)}</span></div>'
        for kind, label, n, note in items) + "</div>"


def lean_excerpt(path, name):
    lines = (LIB / path).read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if
                 re.match(rf'^(?:def|theorem) {re.escape(name)}\b', line))
    end = start + 1
    while end < len(lines) and lines[end].startswith((" ", "where", "|")):
        end += 1
    return (f'<p class="note"><code>{e(path)}</code> · lines {start+1}–{end}</p>'
            + code("\n".join(lines[start:end])))


def file_view(relative):
    path = (LIB / relative).resolve()
    name = path.relative_to(ROOT)
    return details(str(name), code(path.read_text()))


def overview():
    import repair
    import verification
    cases, _, summary = verification.data()
    scores = summary["scopes"]["baseline"]
    return intro(f"DecisionDSL   /   Library {VERSION}   /   Lean 4", "Why did they choose that?",
        "Start with the source. Encode the situation and options. Lean applies the existing rules before seeing the answer. Compare the result with the recorded choice, then investigate what the rules or the input missed.",
        '<div class="actions"><a class="button" href="case-pfg-15830.html">Follow one decision →</a>'
        '<a href="verification.html">Verify the reasoning library</a>'
        '<a href="repair.html">Revisit missed decisions</a>'
        '<a href="properties.html">Change task settings</a>'
        '<a href="experiments.html">Browse all experiments</a></div>') + kpis([
            ("skl", "Recorded choices", len(cases) - scores["unscored"], f'{len(cases)} comparisons across six datasets, {scores["unscored"]} unscored'),
            ("prc", "Original matches", scores["single"], "Only the recorded action remains"),
            ("warn", "Mismatches", scores["contrary"], "Each has a source reference and a proposed check"),
            ("art", "Undecided", scores["open"] + scores["conflict"], f'{scores["conflict"]} with opposing reasons, {scores["open"]} without a direction')]) + repair.overview() + """
    <section><h2>Can a reader find the same choice?</h2>
      <div class="feature"><div><div class="eyebrow">Stack Exchange · Reddit SHP · Amazon</div>
      <h3>What did a more explicit instruction change?</h3>
      <p>In 123 new records, 25 comparisons named both actions on one line. Both instructions located the exact pair in three of those 25. Neither matched all four fields for a completed choice.</p>
      <a href="run-review.html#result">Inspect the evidence →</a></div>
      <ol class="flowlist"><li><strong><a href="case-review-A42.html">A shirt purchase</a></strong>What if two different references cover the same choice?</li>
      <li><strong><a href="case-review-R72.html#sensitivity">Renewing a membership</a></strong>Was the routine in place before the choice?</li>
      <li><strong><a href="run-narrative.html">The original pilot</a></strong>Which decisions were available to test?</li></ol></div>
    </section>
    <section><h2>Does the reason hold up?</h2>
      <div class="feature"><div><div class="eyebrow">8 accounts · 2,028 timing choices</div>
      <h3>What happens when the same person chooses again?</h3>
      <p>Four of six follow-ups contradicted every rule that uniquely picked the first action. In the other two, several rules still fit.</p>
      <a href="run-follow.html">Check the later choices →</a></div>
      <ol class="flowlist"><li><strong><a href="case-follow-Sak03jb.html">Two invitations</a></strong>Why go out an hour later?</li>
      <li><strong><a href="sequence-time-100.html">Money now or later</a></strong>Follow one rule through trial 10.</li></ol></div>
    </section>
    <section><h2>One action, several motives</h2>
      <div class="feature"><div><div class="eyebrow">13 decisions · 7 hypothetical comparisons</div>
      <h3>Why spend time alone?</h3>
      <p>One person wanted an empty house. Another wanted distance from one member of a group. A third needed a break from people they liked.</p>
      <a href="run-rivals.html">Compare the reasoning chains →</a></div>
      <ol class="flowlist"><li><strong><a href="case-rivals-H122244.html">A holiday at home</a></strong>Test what a welcome visitor would change.</li>
      <li><strong><a href="case-rivals-Saudzqv.html">A separate room</a></strong>Remove one person from the gathering.</li></ol></div>
    </section>
    <section><h2>From actions to consequences</h2>
      <div class="feature"><div><div class="eyebrow">10 chains · 8 decisions · 752 combinations</div>
      <h3>Does protecting study time explain a better result?</h3>
      <p>The schedule protects time. For that time to improve exam performance, the student must use it well, prepare enough and apply that preparation on the test.</p>
      <a href="case-priority-Sagdkvu.html#consequences">Follow the three steps →</a></div>
      <ol class="flowlist"><li><strong><a href="run-consequences.html">All ten chains</a></strong>Inspect each assumption and what happens when it fails.</li>
      <li><strong><a href="case-priority-Saw5k19.html#consequences">One calculator, two students</a></strong>Compare the consequences of lending it and keeping it.</li></ol></div>
    </section>
    <section><h2>What can each action achieve?</h2>
      <div class="feature"><div><div class="eyebrow">67 decisions · 130 changes tested</div>
      <h3>Would a different assumption change the answer?</h3>
      <p>In 24 of 31 cases with a single answer and a goal to test, changing one belief about an action could reopen or reverse the result.</p>
      <a href="run-effectiveness.html">Inspect the evidence and tests →</a></div>
      <ol class="flowlist"><li><strong><a href="case-priority-Sa7kj8e.html#effectiveness">A warning at work</a></strong>Find the missing belief about a gentler request.</li>
      <li><strong><a href="case-priority-Sagdkvu.html#effectiveness">A week of exams</a></strong>See what follows from protecting study time.</li></ol></div>
    </section>
    <section><h2>When reasons disagree</h2>
      <div class="feature"><div><div class="eyebrow">67 decisions · 11 conflicts</div>
      <h3>Can we tell which reason comes first?</h3>
      <p>Two writers supplied a usable comparison. For one of them, changing a single assumption about the alternatives reversed the result.</p>
      <a href="run-priority.html">Inspect the priority test →</a></div>
      <ol class="flowlist"><li><strong><a href="case-priority-Sagdkvu.html">Study or call a partner?</a></strong>Test the student’s stated priority.</li>
      <li><strong><a href="case-priority-Sa7kj8e.html">Would a gentler request work?</a></strong>Check how a rival explanation changes the answer.</li></ol></div>
    </section>
    <section><h2>HappyDB and Scruples</h2>
      <div class="feature"><div><div class="eyebrow">99 accounts reviewed · 57 decisions</div>
      <h3>Why stop reaching out to a friend?</h3>
      <p>One person always initiated contact. The other never did. Lean tests what follows from continuing a habit and what follows from sharing the effort equally.</p>
      <a href="case-transfer-Saiy2tk.html">Follow the two reasoning chains →</a></div>
      <ol class="flowlist"><li><strong><a href="run-transfer.html">Five principles across two datasets</a></strong>Compare the rules with the earlier goal test.</li>
      <li><strong><a href="case-transfer-H81255.html">A counterexample</a></strong>A writer breaks a weekend routine to visit a grandparent.</li></ol></div>
    </section>
    <section><h2>Five more principles · 285 decisions</h2>
      <div class="feature"><div><div class="eyebrow">PersuasionForGood · second reconstruction</div>
      <h3>Does giving once explain giving again?</h3>
      <p>Two recipients had given before. One gave again and the other kept the payment. Lean tests continuity and the possibility that an earlier gift was enough.</p>
      <a href="run-standards.html">Review the five principles and results →</a></div>
      <ol class="flowlist"><li><strong>Prior gifts</strong><a href="case-pfg-6504.html#standards">Gave again</a> · <a href="case-pfg-15205.html#standards">Kept the payment</a></li>
      <li><strong><a href="case-pfg-2894.html#standards">Asked for advice</a></strong>Remove either the request or the reply to see what changes.</li></ol></div>
    </section>
    <section><h2>PersuasionForGood · reconstructing reasons</h2>
      <div class="feature"><div><div class="eyebrow">285 decisions · 185 clear first positions</div>
      <h3>When the conversation and the donation disagree</h3>
      <p>In 36 cases the first stated position differed from the recorded donation. Lean tests the same possible reasons against each record.</p>
      <a href="run-abduction.html">Explore the evidence and rules →</a></div>
      <ol class="flowlist"><li><strong><a href="case-pfg-6730.html#reconstruction">6730 · Two records</a></strong>A fifty-cent offer in chat and zero recorded.</li>
      <li><strong><a href="case-pfg-14810.html#reconstruction">14810 · An earlier open result</a></strong>The recipient doubted that money could help.</li></ol></div>
    </section>
    <section><h2>PersuasionForGood · earlier prediction test</h2>
      <div class="feature"><div><div class="eyebrow">1,017 screened · 507 reviewed</div>
      <h3>Does asking where the money goes signal doubt?</h3>
      <p>Among 37 eligible reserved conversations, Lean matched seven choices, contradicted five and left 25 open. Four questions changed the comparison.</p>
      <a href="run-persuasionfinal.html">Read the results →</a> · <a href="pfg-inventory.html">Find any conversation →</a></div>
      <ol class="flowlist"><li><strong>Two recipients</strong>Both recognized a need and asked about the charity.</li>
      <li><strong>Assumption</strong>Giving alone offers an effective way to help.</li>
      <li><strong>Lean result</strong>Give in both cases.</li>
      <li><strong>Recorded decisions</strong><a href="case-pfg-5947.html">One gave fifty cents.</a> <a href="case-pfg-6730.html">One kept everything.</a></li></ol></div>
    </section>
    <section><h2>Earlier study · Physical presence</h2>
      <div class="feature"><div><div class="eyebrow">HappyDB · 78836</div>
      <h3>Why drive twelve hours for Easter?</h3>
      <p>The writer had planned to stay away, then drove home. The account gives no reason for the change of mind.</p>
      <p>Lean tests a video call as an alternative. It keeps the availability of that call unknown, then checks what changes if a call is possible.</p>
      <a href="case-78836.html#interaction">Compare all seven priorities →</a></div>
      <ol class="flowlist"><li><strong>Test a possible goal</strong>Contact with family.</li>
      <li><strong>Contact alone</strong>Visiting or calling could work.</li>
      <li><strong>Prefer sharing a place</strong>Only visiting remains.</li>
      <li><strong>Put low effort first</strong>Call if possible, otherwise stay away.</li></ol></div>
    </section>
    <section><h2>What the project can do now</h2>
      <div class="card-grid">
      <article class="card"><div class="eyebrow">Working</div><h3>Check a reasoning chain</h3>
      <p>The same Lean functions compare possible actions, keep ties and test rival reasons. The case reader runs on coded study inputs without a model call.</p>
      <a href="run-coffee.html">See the coffee example →</a></article>
      <article class="card"><div class="eyebrow">Open problem</div><h3>Did the person have a choice?</h3>
      <p>In the interaction study, all 20 new accounts left the rival’s availability uncertain. If a meeting was impossible, calling tells us little about which channel the person preferred.</p>
      <a href="run-interaction.html">Read the interaction experiment →</a></article>
      <article class="card"><div class="eyebrow">Proposed next step</div><h3>Build everyday knowledge</h3>
      <p>Check the available actions and timing with another reader. Test candidate rules on fresh decisions in at least two sources.</p>
      <a href="plan.html">See the development plan →</a></article>
      </div></section>
      <p class="note">The interaction study revisits the original 100 cases and adds 20 new accounts and two controls. Their totals answer different questions and cannot be added together. The archive below preserves the earlier Racket work.</p>
    """


def case_count(pages):
    return sum(name.startswith("case-") and name.endswith(".html") for name in pages)


def study_index(count):
    groups = defaultdict(list)
    for key, g in GUIDES.items():
        groups[g["group"]].append(f"""<a class="study-card" href="run-{key}.html">
        <span class="eyebrow">{e(g['tag'])}</span><h3>{e(g['name'])}</h3>
        <p>{e(g['finding'])}</p><span class="tail">Read the run →</span></a>""")
    return intro("Experiment guide", "From question to result",
        "Pick a study to see what went in, what Lean computed, how the answer was checked and what remains uncertain. Several studies share the same cases.",
        bar([("cases.html", f"Browse all {count} case records"), ("verification.html", "Verify the library"), ("repair.html", "Revisit missed decisions"), ("properties.html", "Task settings"), ("guide.html", "How to read Lean"),
             ("#legacy", "Earlier Racket runs")])) + "".join(
        section(group, '<div class="card-grid">' + "".join(cards) + "</div>") for group, cards in groups.items())


def runner(key, g, record):
    links = [("experiments.html", "All experiments"), ("#lean", "Lean code"),
             ("#result", "Result"), ("#replay", "Reproduce")]
    if key in {"reconstruction", "motives", "gaps", "interaction"}:
        links.insert(1, ("cases.html", "Choose a case"))
    files = list(dict.fromkeys([g["code"][0], g["file"], *g.get("more", [])]))
    command = f'cd lib/decision-principles\nlake build\nlake env lean {g["file"]}\n' + g.get("run", "")
    steps = "".join(f'<li>{e(v)}</li>' for v in g["steps"])
    body = intro(g["tag"], g["name"], g["finding"], bar(links))
    body += section("The problem", f'<p class="question">{e(g["question"])}</p><p>{e(g["input"])}</p>')
    body += section("How the run works", f'<ol class="steps">{steps}</ol>'
                    f'<aside><strong>One example</strong><p>{e(g["example"])}</p></aside>')
    body += section("What the Lean code does", f'<p>{e(g["read"])}</p>' + lean_excerpt(*g["code"])
                    + '<p class="note">The first file contains the rule. Expand the next file to see how it is called. A <code>#guard</code> fails if its condition is false.</p>'
                    + "".join(file_view(f) for f in files), "lean")
    body += section("What happened", f'<p>{e(g["result"])}</p><aside class="limit"><strong>Limit</strong>'
                    f'<p>{e(g["limit"])}</p></aside>' + record, "result")
    body += section("Reproduce this run", '<p>Start at the repository root with Lean and Lake available. '
        'The first Lean command checks the example or driver. A successful check may print nothing.</p>'
        + (f'<p>{e(g["needs"])}</p>' if "needs" in g else "")
        + code(command) + ('<p class="note">The Python replay runs Lean and compares all traces with the saved results. No model calls are needed.</p>' if key in {"narrativegraph","interaction","persuasion","persuasion50","persuasionfinal","abduction","standards","transfer","priority","effectiveness","consequences","rivals","follow","narrative","review","verification","repair","properties"} else '<p class="note">Ruby study commands compare generated files with saved results. They reuse recorded model replies. The study record includes source and setup notes.</p>')
        + file_view(g["record"]), "replay")
    return body + bar([("guide.html", "Reading a run"), ("experiments.html", "All experiments"), ("plan.html", "What comes next")])


def json_rows(folder, name="traces.jsonl"):
    rows = [json.loads(line) for line in (STUDIES / folder / name).read_text().splitlines()]
    indexed = {x["id"]: x for x in rows}
    if len(indexed) != len(rows):
        raise ValueError(f"Duplicate IDs in {folder}/{name}")
    return indexed


def ledgers(folder, name="LEDGER.md"):
    text = (STUDIES / folder / name).read_text()
    blocks = re.split(r"^### (\d+) · [^\n]+\n", text, flags=re.M)
    return dict(zip(blocks[1::2], blocks[2::2]))


def inline(s):
    s = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", e(s))
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def ledger_content(text):
    html = []
    for ln in text.strip().splitlines():
        if not ln.strip():
            continue
        if ln.strip().startswith("- "):
            cls = "subpoint" if ln.startswith(" ") else "point"
            html.append(f'<p class="{cls}">{inline(ln.strip()[2:])}</p>')
        else:
            html.append(f"<p>{inline(ln)}</p>")
    return "".join(html)


def pdata(folder, filename):
    with (STUDIES / folder / filename).open() as f:
        return list(csv.reader(f, delimiter="|"))


def fmt(items):
    return "Unknown" if items is None else ", ".join(words(x) for x in items) or "None"


def kept(items):
    return " + ".join(items) or "∅"


def rule_source(*names):
    return details("Lean definitions · " + " · ".join(name for _, name in names),
                   "".join(lean_excerpt(f"DecisionPrinciples/{module}.lean", name) for module, name in names))


def problem_statement(situation, decision, after, discussion):
    rows = [("Situation", situation),
            ("Editor’s recommendation" if discussion else "Recorded decision", decision)]
    if after:
        rows.append(("Discussion outcome" if discussion else "What happened afterward", after))
    return '<dl class="problem-statement">' + "".join(
        f'<dt>{label}</dt><dd>{e(value)}</dd>' for label, value in rows) + '</dl>'


def case_inputs(case, source, back):
    f = case["request"]["factors"]
    origin = "Source" if case["origin"] == "passage" else "Test assumption"
    input_rows = [("Situation cues", fmt(f["cues"]), "Source coding"),
                  ("Stated goals", fmt(f["stated"]), "Source coding"),
                  ("Motive signal", words(f["signal"] or "none"), words(f["basis"])),
                  ("Competing priority", case["pressure"], origin)]
    menu = []
    for opt in f["options"]:
        key = opt["key"]
        kind = "Recorded" if key == "A" else "Named" if key == "B" and not case["proposed"] else "Hypothetical"
        menu.append((key, case["labels"][key], kind, fmt(opt["routes"]),
                     {True:"Yes", False:"No", None:"Unknown"}[opt["pressure"]]))
    return section("Situation factors", back + tabulate(["Input", "Value", "Basis"], input_rows)
        + tabulate(["Key", "Action", "Source"], [r[:3] for r in menu])
        + tabulate(["Key", "Possible means", "Meets competing priority?"], [(r[0], *r[3:]) for r in menu])
        + '<p class="note">Runs 1–3 assume all options feasible · Run 4 checks access separately · A is the recorded choice · + means multiple options survive.</p>'
        + details("Source records and coding references", source
            + tabulate(["Study input reference", "Reviewer coding"], [
                (f["evidenceRef"],case["audit"]), (f["signalRef"],case["clue"]),
                (f["pressureRef"],case["pressure"])]))
        + program_input(f), "inputs")


def run_footer(key):
    return bar([(f"run-{key}.html#lean", "Original study code"),
                (f"run-{key}.html#replay", "Original study replay"), ("#runs", "All runs")])


def leading_results(record):
    return " · ".join(words(r["goal"]) + " → " + kept(r["prediction"])
                      for r in record["readings"] if r["goal"] in record["leaders"]) or "No credited goal"


def goal_run(f, out, context):
    mappings = [("suggests", cue, fmt(ends)) for cue, ends in zip(f["cues"], out["suggests"], strict=True)]
    mappings += [("serves", x["route"], fmt(x["ends"])) for x in out["serves"]]
    result = '<h3>1 · Rules applied to the inputs</h3>' + tabulate(
        ["Lean rule", "Input", "Possible goals"], mappings)
    result += rule_source(("Evidence","suggests"), ("Evidence","serves"), ("Evidence","Evidence.forEnd"),
        ("Evidence","opportunities"), ("Evidence","hypotheses"), ("ChoiceRules","prioritizeAspects"),
        ("Foundations/Choice","eliminateByAspect"),
        ("Evidence","predict"), ("Reconstruction","assess"), ("Evidence","credit"),
        ("Evidence","explain"), ("Evidence","leading"))
    for step, (key, menu) in enumerate([("pair","A, B"), ("full","A, B, C")][:len(f["options"])-1], 2):
        record = out[key]
        result += f'<h3>{step} · Compare {menu}</h3>'
        result += tabulate(["Goal", "predict", "Fit to A", "Credit"],
              [(words(r["goal"]), kept(r["prediction"]), words(r["fit"]), words(r["grade"]))
               for r in record["readings"]])
        result += f'<aside><strong>Result · leading goals</strong> {e(leading_results(record))}</aside>'
    return section("Run 1 · Which goals fit the choice?", context + result + run_footer("reconstruction"), "reconstruction")


def motive_run(f, out, context):
    result = tabulate(["Lean rule", "Input", "Output"], [
        ("suggestsMotive", f["signal"], fmt(out["suggestsMotive"])),
        ("Clue.candidates", f["basis"], fmt(out["candidates"]))])
    result += rule_source(("Motives","suggestsMotive"), ("Motives","Clue.candidates"),
        ("Motives","possibleMotives"), ("Motives","paths"), ("Motives","support"),
        ("Motives","possibleWinners"), ("Motives","comparePriorities"), ("Motives","throughEnds"), ("Motives","replay"))
    if not out["motives"]:
        result += '<aside><strong>Result · no eligible motive</strong> · priority comparison skipped</aside>'
    for branch, scores in zip(out["motives"], out["comparisons"], strict=True):
        result += '<h3>1 · Paths to the candidate motive</h3>'
        paths = [(p["option"], " → ".join(words(p["path"][k]) for k in ("route","goal","motive")),
                  words(p["support"])) for p in branch["paths"]]
        result += tabulate(["Key", "Means → goal → motive", "Support"], paths) if paths else "<p>No matching path</p>"
        result += '<h3>2 · Result by priority order</h3>' + tabulate(
            ["comparePriorities", "Kept", "Fit to A"],
            [(label,kept(p["kept"]),p["fit"]) for label,p in zip(
                ["Motive alone", "Motive then competing priority", "Competing priority then motive"], scores, strict=True)])
        if branch["through"]:
            result += '<h3>3 · Require a specific intermediate goal</h3>' + tabulate(
                ["throughEnds", "Motive alone", "Motive first", "Competing priority first"],
                [(words(p["goal"]), *[kept(p["predictions"][k]) for k in ("motiveOnly","motiveFirst","pressureFirst")])
                 for p in branch["through"]])
    return section("Run 2 · What changes when priorities compete?", context + result + run_footer("motives"), "motives")


def gap_run(out, context):
    result = tabulate(["Goal", "Options kept", "discover", "Tests"],
        [(words(s["objective"] or "none"),kept(s["before"]),words(s["state"]),len(s["tests"])) for s in out["gaps"]])
    result += rule_source(("Gaps","objectives"), ("Gaps","discover"), ("Gaps","enumerate"),
                         ("Gaps","contrast"), ("Gaps","check"), ("Gaps","challenges"))
    for s in out["gaps"]:
        if not s["tests"]:
            continue
        title = words(s["objective"]) if s["objective"] else "No objective · hypothetical tests only"
        result += f'<h3>{e(title)} · results in both directions</h3>'
        tests, changes = [], []
        for t in s["tests"]:
            p = t["criterion"]["pathway"]
            path = words(p["goal"]) + " → " + words(p["motive"])
            tests.append([path, kept(t["favor"]), words(t["check"]),kept(t["avoid"]),words(t["reverseCheck"])])
            changes.extend((path, c["rival"], words(c["added"]), kept(c["prediction"])) for c in t["challenges"])
        result += tabulate(["Goal → motive", "Favor", "Check vs A", "Avoid", "Check vs A"], tests)
        if changes:
            result += '<h3>Change one rival input</h3>' + tabulate(
                ["Path", "Rival", "Added means", "New result"], changes)
    return section("Run 3 · Can a library rule separate the options?",
        context + result + run_footer("gaps"), "gaps")


PRIORITIES = {
    "contact": "Contact",
    "presence": "Contact → same place",
    "sharedActivity": "Contact → shared task",
    "distance": "Contact → separate places",
    "ease": "Contact → low effort",
    "presenceFirst": "Contact → same place → low effort",
    "effortFirst": "Low effort → contact → same place",
}


def interaction_table(head, rows):
    return table(head, [[e(v) for v in row] for row in rows], stack=True)


def interaction_run(case, out, context):
    trace = out["interaction"]
    if not trace:
        return section("Run 4 · Interaction", context
            + '<p>Skipped · this decision was outside the seven original contact menus. No channel or availability data was supplied.</p>'
            + run_footer("interaction"), "interaction")
    data = case["request"]["factors"]["interaction"]
    info = case["social"]
    facts = dict(trace["features"])
    yes = {True:"Yes", False:"No", None:"?"}
    body = context + '<h3>1 · What can each option offer?</h3>' + interaction_table(
        ["Who", "When", "Task tested", "Connection goal", "Possible deeper motive"],
        [(info["person"], info["window"], words(data["activity"] or "unknown"),
          trace["basis"], fmt(trace["linkedMotives"]))])
    body += '<p><strong>Comparison assumptions</strong> · ' + e(info["assumptions"]) + '</p>'
    body += interaction_table(["Key", "Channel", "Available?", "Travel minutes", "Extra effort?"],
        [(p["key"],words(p["channel"] or "unknown"),yes[p["available"]],
          p["minutes"] if p["minutes"] is not None else "?",yes[p["effort"]]) for p in data["plans"]])
    body += interaction_table(["If feasible", "Contact", "Same place", "Shared task", "Low effort"],
        [(k,*(yes[v[x]] for x in ("contact","presence","joint","light"))) for k,v in facts.items()])
    body += ('<p class="note">? means unknown or unavailable. Low effort requires zero travel and no extra effort. '
             'A live conversation can happen remotely. An on-site task requires a shared place. '
             'Completing an action shows it was possible. The activity is a test premise. The goal and motive give no preference for a channel.</p>')
    body += '<h3>2 · Compare the full menu</h3>' + interaction_table(
        ["Rule", "Surviving options"], [
            ("1.6 · predict connection, assume all feasible",kept(trace["before"])),
            ("1.7 · contact with coded access",kept(trace["after"]["results"][0]["possible"]))])
    body += '<p class="note">The older connection rule runs even when the account gives no evidence of that goal. The new rule uses the channels above. Each priority is a hypothesis. Read from left to right, using the next feature only to break a tie.</p>'
    for key, score_key, title in [
        ("after","actualAccess","3 · Use coded access and preserve unknowns"),
        ("ifAvailable","ifAvailable","4 · What if every unconfirmed option were available?")]:
        c = trace[key]
        rows = []
        for r,score in zip(c["results"],out["interactionScores"][score_key],strict=True):
            rows.append((PRIORITIES[r["priority"]],kept(r["possible"]),kept(r["guaranteed"]),
                         score["fit"],yes[score["distinguishes"]]))
        body += f'<h3>{title}</h3>' + interaction_table(
            ["Could be feasible", "Always feasible", "Could have no options?", "Always a choice?"],
            [(kept(c["feasible"]),kept(c["alwaysAvailable"]),yes[c["mayBeEmpty"]],yes[c["alwaysChoice"]])])
        body += interaction_table(["Priority order", "Possible", "Guaranteed", "Fit to A", "Distinguishes?"], rows)
        if key == "after":
            body += ('<p class="note">Lean tries each consistent completion of missing facts. Possible means kept at least once. '
                     'Guaranteed means kept every time, including ties. ∅ means none. Fit compares the possible set with A. '
                     'A priority distinguishes only if it leaves one answer and at least two actions are feasible in every completion. '
                     'A forced action cannot show a preference. The next test keeps explicit barriers in place.</p>')
    body += '<aside><strong>Still missing · reviewer check</strong><p>' + e(info["gap"]) + '</p></aside>'
    body += rule_source(*[("Interaction",name) for name in (
        "connectionBasis","offers","withinRange","profiles","completions","criteria","choose",
        "compareOptions","assumeAccess","distinguishes","trace")])
    return section("Run 4 · What does meeting in person change?", body + run_footer("interaction"), "interaction")


def interaction_record():
    counts = load(STUDIES/"interaction/counts.json")
    traces = json_rows("interaction")
    result = bar([("case-78836.html#interaction","Easter drive"),("case-110046.html#interaction","Blocked visit"),
                  ("cases.html#fresh","20 new accounts"),("#comparisons","All comparisons")])
    result += interaction_table(["Sample","Cases","Coded","Always a choice","Goal unknown","Access changes a result"],
        [(label, c["cases"], c["applied"], c["access"].get("comparable",0),
          c["connection"].get("unknown",0), c["changed_if_available"])
         for label,c in [(k,counts[k]) for k in ["original","control","fresh"]]])
    result += '<p>The access column counts cases where granting unconfirmed access changes the possible options for at least one priority. Each row below counts decisions once per priority. Multiple options may reflect a tie or missing facts.</p>'
    for key,title in [("after","As coded"),("ifAvailable","Grant unconfirmed access")]:
        result += f'<h3>20 new accounts · {title}</h3>' + interaction_table(
            ["Priority", "Changed vs 1.6", "Multiple", "Only A with a choice", "Excludes A"],
            [(label, stats["changed_vs_old"], stats["multiple"],stats["only_record_with_choice"],stats["excludes_record"])
             for p,label in PRIORITIES.items() for stats in [counts["fresh"][key][p]]])
    result += '<h3 id="comparisons">Before and after by decision</h3><p>Open any ID for the problem, option key, inputs and seven priority orders. A is the recorded action. The final column tests presence after granting unknown access.</p>'
    rows = []
    for i,item in traces.items():
        tr = item["trace"]
        rows.append((link(f"case-{i}.html#interaction",i),e(item["group"]),e(words(tr["state"])),
                     kept(tr["before"]),kept(tr["after"]["results"][0]["possible"]),
                     kept(tr["after"]["results"][1]["possible"]),kept(tr["ifAvailable"]["results"][1]["possible"])))
    return result + table(["ID","Sample","Access","1.6 connection","1.7 contact","Add presence","Grant access"],rows,stack=True) + file_view("studies/interaction/counts.json")


def case_header(count):
    return intro("Decision records", f"Explore {count} case records",
        "Open a problem to inspect the coded inputs, shared Lean rules, intermediate choices and results.",
        link("verification.html", "Verify the library across six datasets →") +
        bar([("repair.html","Revisit missed decisions"),("properties.html","Task settings"),("#narrativegraph","139 NarrativeGraph episodes"),("#review","49 source comparisons"),("#narrative","43 pilot comparisons"),("#follow","8 follow-up cases"),("#rivals","13 rival motive cases"),("#priority","10 priority cases"),("#transfer","57 transfer cases"),("#donationsfinal","438 final donation cases"),("#donations50","First 50"),("#donations","19 pilot cases"),("case-78836.html","Easter drive"),("case-83209.html","Sunrise"),("run-interaction.html#result","Interaction results"),("#wiki","Wikipedia"),("#controls","2 controls"),("#fresh","20 new accounts")]))


def casebook():
    cases = list(case_runs.cases(include_new=True))
    ids = [c["request"]["factors"]["source"] for c in cases]
    questions = case_runs.records(HERE / "problems.psv")
    questions.update((c["request"]["factors"]["source"], c["problem"]) for c in cases if c["problem"])
    archive = json_rows("interaction")
    if questions.keys() != set(ids) or len(ids) != 122:
        raise ValueError("Case questions and study IDs differ")
    outputs = case_runs.run(c["request"] for c in cases)
    index, pages = [], {}
    for i, (case, out) in enumerate(zip(cases, outputs, strict=True)):
        ident = out["source"]
        problem, situation, decision, after, discussion = questions[ident]
        if not problem.endswith("?") or not situation.strip() or not decision.strip():
            raise ValueError(f"Incomplete problem statement for {ident}")
        f = case["request"]["factors"]
        personal = case["group"] != "original" or len(ident) == 5
        if personal == bool(discussion) or (discussion and not after):
            raise ValueError(f"Inconsistent discussion data for {ident}")
        sample = "HappyDB" if personal else "Wikipedia"
        source = ("https://github.com/megagonlabs/HappyDB/blob/b9e529e1e639db96871b6fa3250bf8664ba1ff85/happydb/data/original_hm.csv"
                  if personal else "https://convokit.cornell.edu/documentation/wiki-articles-for-deletion-corpus.html")
        locator = f"hmid {ident}" if personal else f"utterance {ident} · discussion {discussion}"
        attribution = f'Paraphrased from {link(source, sample)} · {e(locator)}'
        references = (f'<p>{attribution}</p><p>Study files · reconstruction-100/cases.psv · motives-100/context.psv'
            + (' · reconstruction-100/challenges.psv' if "C" in case["labels"] else '') + '</p>')
        if case["problem"]:
            references = f'<p>{attribution}</p><p>Study file · interaction/new.psv · {e(case["group"])}</p>'
        tr = out["interaction"]
        if tr:
            references += '<p>Interaction coding · interaction/plans.psv</p>'
            saved = archive.pop(ident)
            if tr != saved["trace"] or out["interactionScores"] != saved["scores"]:
                raise ValueError(f"Interaction trace changed for {ident}")
        statement = problem_statement(situation, decision, after, discussion)
        back = f'<div class="problem-return">{link("#case", "↑ Problem statement · " + problem)}</div>'
        key = " · ".join(f"{k} = {v}" for k,v in case["labels"].items())
        context = back + f'<p class="option-key">{e(key)}</p>'
        pair, full = out["pair"], out["full"]
        grade = next((r["grade"] for r in pair["readings"] if r["goal"] in pair["leaders"]), "open")
        state = " · ".join((words(s["objective"]) + " → " if s["objective"] else "") + words(s["state"]) for s in out["gaps"])
        index.append((link(f"case-{ident}.html",ident),link(f"case-{ident}.html",problem)
                      + f'<br>{e(case["labels"]["A"])}' + details("Problem statement", statement
                        + link(f"case-{ident}.html", "Open the full case and runs")),
                      e(fmt(pair["leaders"])),e(grade),e(state)))
        body = f"""<header class="lead case-brief" id="case">
          <div class="eyebrow">{sample} / {ident}</div><h1>{e(problem)}</h1>
          <div class="problem-panel" id="problem">
            <h2>Problem statement</h2>{statement}
            <div class="note">{attribution}</div>
          </div>
          {bar([("cases.html","All cases"),("#inputs","Situation factors"),("#runs","Lean runs"),("#interaction","Interaction"),("#replay","Replay"),("guide.html","Read the results")])}
        </header>"""
        body += case_inputs(case, references, back)
        goals = "A, B · " + leading_results(pair)
        if "C" in case["labels"]:
            goals += " | A, B, C · " + leading_results(full)
        priorities = " · ".join(" / ".join(kept(v["kept"]) for v in scores) for scores in out["comparisons"])
        social = ("Connection " + kept(tr["before"]) + " → contact " + kept(tr["after"]["results"][0]["possible"])
                  + " → with presence " + kept(tr["after"]["results"][1]["possible"]) + " · " + words(tr["state"])) if tr else "Skipped · no interaction data"
        body += section(f"Lean runs · library {VERSION}", context + table(["Run", "Rule", "Result"], [
            (link("#reconstruction", "1 · Goals"), "explain → leading", e(goals)),
            (link("#motives","2 · Priorities"), "replay → comparePriorities", e(priorities or "No eligible motive")),
            (link("#gaps","3 · Alternatives"), "discover → check", e(state)),
            (link("#interaction","4 · Interaction"), "offers → compareOptions", e(social))])
            + '<p class="note">Run 2 order · motive alone / motive first / competing priority first. Run 3 uses library paths only. Model proposals and critiques are excluded.</p>'
            + details("What the result labels mean", result_key()), "runs")
        body += goal_run(f, out, context) + motive_run(f, out, context) + gap_run(out, context)
        body += interaction_run(case, out, context)
        body += section("Replay this case", back + code(f"python3 pages/case_runs.py {ident} --factors\npython3 pages/case_runs.py {ident} --input\npython3 pages/case_runs.py {ident}")
                 + details("Full request including the scoring key", code(json.dumps(case["request"], ensure_ascii=False, indent=2)))
                 + details("Input adapter · pages/case_runs.py", code((HERE/"case_runs.py").read_text()))
                 + details("Shared Lean driver · pages/CaseTrace.lean", code((HERE/"CaseTrace.lean").read_text()))
                 + details("Exact Lean output", code(json.dumps(out, ensure_ascii=False, indent=2))), "replay")
        nearby = [("cases.html","Back to the index")]
        if i:
            nearby.insert(0,(f"case-{ids[i-1]}.html", "← Previous"))
        if i+1 < len(ids):
            nearby.append((f"case-{ids[i+1]}.html","Next case →"))
        pages[f"case-{ident}.html"] = (f"{ident} · {problem}", body + bar(nearby))
    if archive:
        raise ValueError("Missing case for a saved interaction trace")
    body = ""
    head = ["ID","Problem and recorded action","Run 1 · goals","Basis","Run 3 · state"]
    for title,sample,anchor in [("Personal decisions · HappyDB",index[:80],"personal"),("Editorial recommendations · Wikipedia",index[80:100],"wiki"),
            ("Interaction controls · HappyDB",index[100:102],"controls"),
            ("Fresh accounts · HappyDB",index[102:],"fresh")]:
        body += section(title,table(head,sample),anchor)
    pages["cases.html"] = ("Case index", body)
    return pages


def sufficiency_run(p,s,context,control):
    test = p["revised"]
    a = test["assumptions"]
    labels = {"single":"Matches", "contrary":"Contrary", "open":"Open"}
    variants = [("original","Pilot rules"),("reserveOnly","Only vary how much must remain"),
                ("deliveryOnly","Only vary delivery when questioned"),("both","Both changes"),
                ("canSpare","Enough remains after a small gift"),("needAll","Every unit is needed"),
                ("alwaysUncertain","Always allow delivery to fail"),("equalBenefit","Both actions offer help")]
    rows = [(label,kept(test[k]),"Excluded" if control else labels[s["tests"][k]["fit"]])
            for k,label in variants]
    return section("Can a smaller gift work?",context
        + '<p>Test one possible gift. Two units represent the full payment. G uses one and offers help. K keeps both. Units describe a possible split, independent of the recorded amount. Access to a partial gift is assumed.</p>'
        + interaction_table(["Lean input","Value"],[
            ("Seek a benefit from helping", "Yes" if a["seekBenefit"] else "No supporting clue"),
            ("Protect a reserve", "Yes" if a["protectReserve"] else "No supporting clue"),
            ("Minimum to retain", "Unknown · test enough left and too little left"),
            ("Help reaches its target", "Questioned · try both outcomes" if a["effective"] is None else "Assumed for the main test")])
        + '<p><code>enough</code> checks whether the cost plus the required reserve fits the budget. '
          'If one unit is enough, G and K both pass. If two are needed, only K passes. '
          'This matters only when protecting a reserve is active. A failed transfer gives neither action an advantage for helping.</p>'
          '<p><code>choose</code> checks both orders of the active goals. <code>survivors</code> keeps any action left in at least one order and possible situation.</p>'
        + interaction_table(["Test","Lean kept","Fit"],rows)
        + f'<aside><strong>Both changes · {e(kept(test["both"]))}</strong> · '
        + ("Timing control, excluded from totals." if control else
            f'{labels[s["tests"]["both"]["fit"]]}. With the opposite answer the same options survive and the score becomes {labels[s["tests"]["both"]["flipped"]].lower()}.')
        + '</aside>'
        + details("Lean call for both changes",lean_excerpt("studies/persuasion-50/Run.lean","compareTests"))
        + rule_source(("Sufficiency","enough"),("Sufficiency","choose"),("ChoiceRules","prioritizeAspects"),
                      ("Sufficiency","thresholds"),("Sufficiency","survivors")), "reserve")


def donation_summary(folder,groups,index):
    data = load(folder/"counts.json")
    rows = []
    for menu in ("explicit","request"):
        d = data[menu]
        for key, label in [("original","Pilot"),("reserveOnly","Reserve only"),
                           ("deliveryOnly","Delivery only"),("both","Both changes")]:
            rows.append([groups[menu],label,*[d[key].get(k,0) for k in ("single","contrary","open")],
                         d["observed"]["G"],d["observed"]["K"]])
    return (bar([("case-pfg-17466.html#reserve","Tight budget · gave"),("case-pfg-1959.html#reserve","Tight budget · kept"),
                 ("case-pfg-16166.html#reserve","Asked about costs · kept"),("case-pfg-8220.html#reserve","Asked about costs · gave"),
                 ("run-persuasion.html","Original pilot")])
        + interaction_table(["Offer","Rules","Matches","Contrary","Open","Always give correct","Always keep correct"],rows)
        + bar([("run-persuasionfinal.html","Continue to the completed dataset")])
        + '<p>Allowing a sufficient reserve removed one contradiction and one match. Allowing delivery to fail when questioned removed one contradiction and two matches. Every change left both actions possible. With universal uncertainty or equal benefits, all 27 stayed open.</p>'
          '<h3>Why more cases alone cannot break these ties</h3>'
          '<p>With no known minimum, needing every cent remains possible. Successful delivery also remains possible. Together these reproduce the pilot assumptions. A post-run Lean proof covers all eight combinations of the three input flags. The revised result must keep the pilot result or leave both options open.</p>'
        + details("Lean proof and an example with a known minimum",code((folder/"Inclusion.lean").read_text()))
        + '<p><strong>Synthetic check.</strong> If both goals matter, one unit is known to be enough and delivery is assured, G meets both goals and K meets only one. Lean then selects G in either order. None of these 50 conversations supplied that minimum.</p>'
          '<p>Applying both changes to the eight eligible conversations from the earlier pilot left one match and seven open. '
        + link("case-pfg-2244.html","2244") + ' and ' + link("case-pfg-8676.html","8676")
        + ' moved from contrary to open. ' + link("case-pfg-1540.html","1540") + ' lost its match.</p>'
          '<p>One recorded value, ' + link("case-pfg-19922.html","19922") +
          ', was 20.0 with unclear units. Only its positive sign was used. Excluding it leaves one match, two contrary and four open among seven explicit offers with both changes.</p>'
        + index)


COHORT_NAMES = {"development":"Development", "reserve":"Reserved test",
                "development-miss":"Development miss audit", "reserve-miss":"Reserved miss audit"}


def final_cases(folder):
    def rows(name):
        with (folder/name).open() as f:
            return list(csv.DictReader(f,delimiter="|"))
    cases = rows("development.psv")+rows("reserve.psv")
    predictions = load(folder/"development-forward.json")+load(folder/"reserve-forward.json")
    context = {r["root"]:r["context"] for r in rows("context.psv")}
    inventory = {r["root"]:r for r in rows("inventory.psv")}
    cohorts = {}
    for c in cases:
        root = c["root"]
        info = inventory[root]
        cohorts[root] = COHORT_NAMES[c["cohort"]]+" · group "+info["component"]
        # The display topic is the page heading. Keep the situation separate from the facts Lean receives.
        _, facts = c["situation"].split(". ",1)
        if root in context:
            terms = {"explicit":"Keeping the entire payment was explicitly allowed.",
                     "request":"Declining the request is assumed possible.",
                     "control":"This exchange is a timing or access control."}
            c["situation"] = context[root]+" "+terms[c["menu"]]
        else:
            c["situation"] = facts
    return cases,predictions,cohorts,inventory


def delivery_run(c,p,s,context):
    result = p["delivery"]
    a = result["assumptions"]
    status = {True:"Assumed effective",False:"Expected to fail",None:"Try success and failure"}[a["effective"]]
    if c["evidence"]=="confidence":
        status = "Recipient expects a benefit"
    fit = {"single":"Matches","contrary":"Contrary","open":"Open"}
    control = c["menu"]=="control"
    tests = [("Pilot",p["trace"]["kept"],"original"),("All questions create uncertainty",p["revised"]["both"],"both"),
             ("Distinguish questions from doubt",result["refined"],"refined"),
             ("Require affirmative evidence for delivery",result["strict"],"strict"),
             ("Give the rival the same benefit",result["equal"],"equal")]
    return section("Does asking imply doubt?",context
        + interaction_table(["Recipient evidence","Turn","Lean test"],[
            (c["evidence"],c["deliveryRef"],status),
            ("Reserve needed",c["floorRef"],{None:"Unknown · try both",1:"A small gift is affordable",2:"All funds needed"}[a["minimum"]]),
            ("Helping matters","From earlier cues","Active" if a["seekBenefit"] else "No independent support"),
            ("Protect savings","From budget signal","Active" if a["protectReserve"] else "No independent support")])
        + '<p>The earlier test treated every credibility or allocation question as uncertainty. '
          'The refined test assumes help arrives unless the recipient doubts it. A stated expectation of failure removes the benefit of G. '
          'The stricter test leaves delivery uncertain until the recipient expresses a belief either way.</p>'
        + interaction_table(["Comparison","Lean kept","Fit"],
            [(label,kept(actions),"Excluded" if control else fit[s["tests"][k]["fit"]]) for label,actions,k in tests])
        + f'<aside><strong>Refined result · {e(kept(result["refined"]))}</strong> · '
        + ("Control, excluded from totals." if control else
           f'{fit[s["tests"]["refined"]["fit"]]}. Reversing the recorded choice leaves this set unchanged and the score becomes {fit[s["tests"]["refined"]["flipped"]].lower()}.')
        + '</aside>'
        + details("Lean call and delivery rule",lean_excerpt("studies/persuasion-final/Delivery.lean","delivery")
                  +lean_excerpt("studies/persuasion-final/Delivery.lean","evaluate"))
        + bar([("run-persuasionfinal.html#result","Test results"),("pfg-inventory.html","All source records")]),"delivery")


def final_summary(pages,folder,inventory,index):
    data = load(folder/"counts.json")
    body = intro("PersuasionForGood","Where each conversation went",
        "Each row represents one conversation. A linked number opens the problem and every run. A dash in the hit column means the revised filter found no matching fundraiser turn.",
        bar([("run-persuasionfinal.html","Final study"),("cases.html#donationsfinal","New cases"),
             ("#reserve","79 reserved"),("#development","938 development")]))
    for split in ("reserve","development"):
        lines = []
        for k,r in inventory.items():
            if r["split"]!=split:
                continue
            source = link(f"case-pfg-{k}.html",k) if r["decision"]!="-" else e(k)
            lines.append([source,e(r["component"]),e(r["original"]),e(r["firstHit"]),e(r["cohort"]),e(r["reason"])])
        body += section(f"{split.title()} · {len(lines)}",table(
            ["Root","Group","Original hit","First revised hit","Sample","Review status"],lines,stack=True),split)
    pages["pfg-inventory.html"] = ("PersuasionForGood · inventory",body)
    rows=[]
    for cohort in ("reserve","development","reserve-miss","development-miss"):
        d=data[cohort]
        for kind,title in [("explicit","Explicit zero"),("request","Declining assumed")]:
            stats=d[kind]
            if stats["n"]:
                rows.append([COHORT_NAMES[cohort],title,stats["n"],*[stats["refined"].get(k,0) for k in ("single","contrary","open")],
                             *[stats["observed"].get(k,0) for k in ("G","K")]])
    details_rows=[]
    for cohort in ("reserve","development"):
        d=data[cohort]["eligible"]
        for label,key in [("Pilot","original"),("Reserve and delivery","both"),("Refined","refined"),
                          ("Affirmative support required","strict"),("Rival can also help","equal")]:
            details_rows.append([COHORT_NAMES[cohort],label,*[d[key].get(k,0) for k in ("single","contrary","open")]])
    return (bar([("pfg-inventory.html","All 1,017 records"),("cases.html#donationsfinal","438 new cases"),
                ("run-persuasion.html","Pilot"),("run-persuasion50.html","First 50")])
        + '<h3>Refined rule by offer</h3>'
        + interaction_table(["Sample","Offer","Cases","Matches","Contrary","Open","Always give correct","Always keep correct"],rows)
        + '<h3>What changes when we change an assumption?</h3>'
        + interaction_table(["Sample","Comparison","Matches","Contrary","Open"],details_rows)
        + '<p>Every unique result disappeared when both actions could help. The rule can distinguish these actions only under the assumption that giving provides a unique opportunity to help.</p>'
        + '<h3>Four questions changed the reserved result</h3>'
        + '<p>Allowing a question without expressed skepticism to retain the delivery assumption singled out giving in four previously open cases. Two recipients gave and two kept everything.</p>'
        + bar([(f"case-pfg-{k}.html", k+" · "+label) for k,label in [
            ("5947","Gave"),("6730","Kept"),("10700","Gave"),("2350","Kept")]])
        + '<p>Only one reserved comparison singled out the recorded choice when a positive belief about delivery was required. In another, the recipient said money would fail to help. Removing that benefit left the decision open.</p>'
        + bar([("case-pfg-13164.html","Small gifts can work"),("case-pfg-14810.html","Money will not help"),
               ("case-pfg-18538.html","A small gift is affordable")])
        + '<h3>Counting the source records</h3>'
          '<p>The pilot covered 19 conversations and the first follow-up covered 50. This round adds 362 development hits, 56 reserved hits and two audits of ten misses each. Of 507 reviewed records, 285 supported a comparison and 222 served as controls. The remaining 510 were screened out automatically. Their donation outcomes were outside this study.</p>'
          '<p>One missed request in each audit involved a different way of referring to earnings. Both comparisons stayed open. These two cases are separate from the hit results.</p>'
        + bar([("case-pfg-5725.html","Development miss"),("case-pfg-11871.html","Reserved miss")])
        + index)


REASON_LABEL = {"alignedOnly":"Recorded choice only", "rivalOnly":"Alternative only",
                "bothSides":"Both · priority unknown", "noAnchor":"No distinguishing clue"}
FACT_LABEL = {
    "need":"Recognized need", "helpAim":"Aim to help", "effective":"Expected benefit",
    "pooling":"Small gifts add up", "duty":"Personal obligation", "allocationQuery":"Question about delivery or trust",
    "impactQuery":"Question about impact", "distrust":"Expressed doubt", "verifyFirst":"Check first",
    "confidence":"Expressed trust", "failure":"Expected failure", "lowImpact":"Limited effect",
    "otherUse":"Another use or channel", "scarcity":"Financial pressure", "earningsGoal":"Earning goal",
    "room":"Some room in budget", "jointApproval":"Shared decision", "otherResponsibility":"Responsibility assigned elsewhere",
    "smallCost":"Small cost", "effortCost":"Time spent", "feelUseful":"Feeling useful", "procedureConcern":"Payment procedure"}
CHOICE_LABEL = {"G":"G · Give", "K":"K · Keep", None:"Unclear or absent"}


def reasons(items):
    return " · ".join(FACT_LABEL[x] for x in items)


def chain_table(run):
    rows = []
    for chain in run["chains"]:
        path = chain["path"]
        trace = " → ".join(words(path[k]) for k in ("motive","goal","route"))
        status = kept(chain["kept"]) if not chain["blockers"] else "Blocked by " + reasons(chain["blockers"])
        rows.append([words(chain["principle"]), reasons(chain["anchors"]) or "Speculation only", trace,
                     str(len(chain["gaps"]))+" · "+(" ".join(chain["gaps"]) or "Only the shared assumptions"), status])
    return interaction_table(["Rule","Supporting clue","Possible motive → goal → means","Missing premises","Keeps"], rows)


FOLLOW_UP = {
    "smallCost":"Does a small personal cost make participation worthwhile given a specific benefit?",
    "bareReply":"What consideration favored one option over the other?",
    "priorGift":"Does past support encourage repeating a gift or suggest enough has already been given?",
    "deliveryPreference":"What share must reach recipients, and was that standard met?",
    "allocationQuery":"Did the answer meet a requirement or simply satisfy curiosity?",
    "minimumQuery":"Was the minimum affordable and acceptable?",
    "optionalGesture":"Did the value of the gesture outweigh the cost?",
    "equalSplit":"Was fairness a stated goal independent of the chosen split?",
    "requestedAdvice":"Would a different suggestion have changed the amount?",
    "manyCauses":"Was there a preferred cause competing for the same money?",
    "externalRating":"Did the rating meet a trust requirement that mattered to this decision?"}


PRINCIPLE = {"advice":"Requested advice", "peerExample":"Peer example", "priorCommitment":"Prior commitment",
             "perceivedCost":"Perceived cost", "trustRequirement":"Trust requirement",
             "trustThreshold":"Trust threshold", "fairness":"Fairness"}
TEST_STATUS = {"conditional":"Conditional", "incomplete":"Incomplete", "sensitivity":"What if · excluded"}


def principle_cases(cases):
    folder = STUDIES/"persuasion-principles"
    outputs, counts = load(folder/"results.json"),load(folder/"counts.json")
    if outputs.keys()!=cases.keys():
        raise ValueError("Principle study cohort")
    data = []
    for k, case in cases.items():
        out = outputs[k]
        if (case["request"]["situation"]!=out["request"]["situation"] or
            any(case["request"][f]!=out["request"][f] for f in ("position","recorded")) or
            case["full"]["directions"]!=out["full"]["baseline"]):
            raise ValueError("Changed reconstruction "+k)
        case["standards"] = out
        run = out["full"]
        data.append([link("case-pfg-"+k+".html#standards", "PFG-"+k),
                     e(", ".join(dict.fromkeys(PRINCIPLE[t["rule"]] for t in run["tests"])) or "None"),
                     e(kept(run["baseline"]) or "—"), e(kept(run["combined"]) or "—"),
                     e(out["request"]["recorded"]), e(REASON_LABEL[run["recorded"]])])
    totals = counts["all"]
    rows = [[title,*[values.get(key,0) for key in REASON_LABEL]] for title,values in [
        ("Original reconstruction",totals["original"]),("New run · earlier clues",totals["early"]),
        ("New run · include disclosure",totals["full"]),("16 earlier reserve gaps · include disclosure",counts["gaps"]["full"])]]
    def links(ids):
        return bar([("case-pfg-"+k+".html#standards","PFG-"+k) for k in ids])
    return (interaction_table(["Comparison","Recorded only","Alternative only","Both","Neither"],rows)
            + '<h3>Seven cases gained their first path</h3>' + links(totals["first"])
            + '<h3>Four gained a competing path</h3>' + links(totals["rival"])
            + '<h3>How often did each test run?</h3><p>Counts are distinct cases per column. A case may have both an incomplete test and a hypothetical comparison.</p>'
            + interaction_table(["Rule","Conditional","Incomplete","What if · excluded"],[
                [PRINCIPLE[r],*[ns.get(key,0) for key in TEST_STATUS]] for r,ns in totals["rules"].items()])
            + bar([("case-pfg-8344.html#standards","Preferred threshold"),("case-pfg-12078.html#standards","Shared burden"),
                   ("case-pfg-13863.html#standards","Small cost alone"),("run-abduction.html","First reconstruction")])
            + '<h3>All 285 cases</h3><p>G = give · K = keep · ∅ = no distinguishing clue. Cases with applicable tests appear first.</p>'
            + table(["Case","Tests","Before","After","Recorded","Clues favor"],sorted(data,key=lambda row:row[1]=="None"),stack=True))


def principle_run(c,context):
    v = c["standards"]
    full, early, req = v["full"], v["early"], v["request"]
    def direction(ds):
        return kept(ds) if ds else "Neither"
    def outcome(run):
        chat = run["position"]
        return [direction(run["baseline"]),direction(run["additional"]),direction(run["combined"]),
                REASON_LABEL[run["recorded"]],REASON_LABEL[chat].replace("Recorded choice","Chat position") if chat else "Unclear"]
    def paths(run):
        if not run["tests"]:
            return '<p>No new test had a triggering clue. The first reconstruction carries through unchanged.</p>'
        return interaction_table(["Rule and evidence","Possible aim and reasoning","Conditions to check","Result"],[
            [PRINCIPLE[t["rule"]]+" · "+(", ".join(words(s) for s in t["basis"]) or "Reported and preferred shares"),
             t["aim"]+". "+t["implication"]," ".join(t["assumptions"]),
             TEST_STATUS[t["status"]]+" · "+kept(t["kept"])] for t in run["tests"]])
    evidence = [("Recipient",x["turn"],x["at"],x["detail"],reasons(x["facts"])) for x in c["items"]]
    evidence += [("Recipient" if x["speaker"]=="R" else "Fundraiser",x["turn"],x["at"],x["detail"],
                  words(x["signal"])) for x in v["observations"]]
    facts = [[who+" · "+turn,"Disclosure" if at else "Earlier",detail,factor]
             for who, turn, at, detail, factor in sorted(evidence,key=lambda x:int(x[1]))]
    body = (context + '<p>First chat position · <strong>'+e(CHOICE_LABEL[req["position"]])
            + '</strong> &nbsp; Recorded donation · <strong>'+e(CHOICE_LABEL[req["recorded"]])+'</strong></p>'
            + '<h3>1 · Evidence for the comparison</h3>'
            + interaction_table(["Speaker and turn","When","Source detail","Factor"],facts or [
                ["—","—","No independent clue coded.","None"]])
            + '<p>G participates in the proposal. K declines. The two answers above stay outside the rule inputs. '
              'The original chains are in the '+link("#reconstruction","first reconstruction")+'.</p>'
            + '<h3>2 · Additional rules</h3>' + paths(full)
            + '<p class="note">Each row tests one possible priority. Only a conditional row keeping one option contributes. '
              'An incomplete comparison leaves both available. Hypothetical changes never count.</p>'
            + '<h3>3 · Which options have a supporting clue?</h3>'
            + interaction_table(["Evidence","First run","New rules","Combined","Against donation","Against chat"],
                                [["Earlier",*outcome(early)],["With disclosure",*outcome(full)]])
            + '<p>Lean keeps every direction with a qualifying path. Two paths for one option count once. '
              'When both directions survive, the evidence does not establish which priority mattered more.</p>')
    if full["without"]:
        body += details("Remove one signal at a time",'<p>Only the new rules change here. The original paths stay fixed.</p>'
                        + interaction_table(["Signal removed","Directions from remaining new rules"],
                                            [[words(s),direction(ds)] for s,ds in full["without"]]))
    return section("Five additional principles",body + details("Before the disclosure · new paths",paths(early))
        + rule_source(("Standards","supplement"),("Standards","indicated"),("Standards","tests"),("Standards","comparePlans"),
                      ("Requirement","chooseByRequirement"),("Standards","directions"),("Standards","score"))
        + details("Exact Lean request and result · second reconstruction",
                  code("python3 lib/decision-principles/studies/persuasion-principles/compare.py --case "+c["root"])
                  + code(json.dumps(req,indent=2)) + code(json.dumps(full,indent=2)))
        + bar([("run-standards.html#result","All 285 cases"),("run-standards.html#lean","Lean source"),
               ("run-standards.html#replay","Replay"),("#reconstruction","First reconstruction")]),"standards")


def reconstruction_run(c, context):
    req, full, before = c["request"], c["full"], c["before"]
    pos, action = req["position"], req["recorded"]
    mismatch = pos and pos != action
    stop = "turn "+c["stop"] if c["stop"]!="-" else "no turn identified"
    warning = ('<aside class="limit"><strong>Different records</strong><p>The first position and the donation field differ. '
               'The conversation may have changed later. The reason for the difference is unknown.</p></aside>' if mismatch else "")
    notes = "".join(f'<p>Turn {e(x["turn"])} · {e(x["detail"])}</p>' for x in c["context"])
    facts = [("At disclosure" if x["at"] else "Earlier", x["turn"], x["detail"], reasons(x["facts"])) for x in c["items"]]
    options = [(o["key"], " · ".join(words(v) for v in o["routes"])) for o in req["situation"]["menu"]]
    gap = ""
    if "review" in c:
        g = c["review"]
        gap = ('<aside><strong>Follow-up review · outside this run</strong>'
               + f'<p>Turn {e(g["turn"])} · {e(g["detail"])}</p><p>{e(FOLLOW_UP[g["factor"]])}</p></aside>')

    def comparison(run):
        return [kept(run["directions"]) if run["directions"] else "Neither",
                REASON_LABEL[run["recorded"]], REASON_LABEL[run["position"]].replace("Recorded choice","Chat position")
                if pos else "No clear position"]
    return section("Reconstruct the reasons", context
        + '<h3>1 · Separate the two records</h3>'
        + interaction_table(["First position · "+stop,"Donation field","Clues favor"],[
            (CHOICE_LABEL[pos], CHOICE_LABEL[action], REASON_LABEL[full["recorded"]])])
        + warning + (details("Chat details · excluded from the rule input",notes) if notes else "")
        + '<h3>2 · Which clues did the recipient supply?</h3>'
        + interaction_table(["When","Turn","Source detail","Lean factor"],facts or [
            ("Through disclosure","—","No independent clue coded.","None")])
        + '<p class="note">Codex translated recipient statements. The earlier prediction excluded the entire disclosure. '
          'Here a reason in that turn can supply a factor. A bare choice cannot.</p>'
        + interaction_table(["Option","Assumed ways this option might serve a goal"],options)
        + '<h3>3 · Test each possible reason with the same rules</h3>'
        + '<p>Read each row as a separate possibility. Assume the person puts this reason first and accepts the missing premises. '
          'Lean checks which options can serve that motive through the stated goal and means. An available route is an assumption.</p>'
        + chain_table(full)
        + '<p class="note">Chains with a clue come first, followed by speculation. Within each group fewer missing premises rank first. '
          'Equal costs tie. A question alone cannot establish distrust. Blocked paths, ties and speculation give neither option credit.</p>'
        + '<h3>4 · Compare the same chains with each record</h3>'
        + interaction_table(["Reconstruction","Options with a clue","Against donation","Against chat"],[
            ["Earlier clues only",*comparison(before)],["Include disclosure reasons",*comparison(full)]])
        + '<p>Each option counts once if a chain with a clue singles it out. No ranking decides between competing motives. '
          'The actual priority remains unknown. The earlier prediction run follows below.</p>'
        + gap + details("Earlier clues only · all chains",chain_table(before))
        + rule_source(("Abduction","hypotheses"),("Motives","paths"),("Evidence","serves"),
                      ("Motives","possibleMotives"),("Motives","possibleWinners"),("Abduction","generate"),
                      ("Abduction","directions"),("Reconstruction","assess"),("Abduction","audit"))
        + details("Exact Lean request and output · replay one case",
                  code("python3 lib/decision-principles/studies/persuasion-reconstruction/reconstruct.py --case "+c["root"])
                  + code(json.dumps(req,indent=2)) + code(json.dumps(full,indent=2)))
        + bar([("run-abduction.html#result","All reconstructions"),("run-abduction.html#lean","Lean source"),
               ("run-abduction.html#replay","Reproduce"),("#inputs","Earlier prediction")]), "reconstruction")


def reconstruction_record(cases):
    counts = load(STUDIES/"persuasion-reconstruction/counts.json")
    reviews = []
    for k,c in cases.items():
        if "review" in c:
            g = c["review"]
            reviews.append([link("case-pfg-"+k+".html#reconstruction","PFG-"+k),e(g["turn"]),
                            e(g["detail"]),e(FOLLOW_UP[g["factor"]])])
    rows = []
    for key, label in [("all","All eligible"),("allOpen","Previously open"),("reserve","Reserved hits"),
                       ("reserveOpen","Open reserved hits")]:
        for phase, time in [("before","Earlier"),("full","Include disclosure")]:
            group = counts[key]
            rows.append([label, time, group["n"], *[group[phase].get(k,0) for k in REASON_LABEL]])
    data = []
    for k,c in sorted(cases.items(),key=lambda pair:(pair[1]["cohort"]!="reserve",pair[1]["old"]!="open",int(pair[0]))):
        req = c["request"]
        data.append([link("case-pfg-"+k+".html#reconstruction","PFG-"+k),e(words(c["cohort"])),e(c["old"]),
                     e(req["position"] or "—"),e(req["recorded"]),e(REASON_LABEL[c["full"]["recorded"]])])
    return ('<h3>Which options have a reason with a supporting clue?</h3>'
            + interaction_table(["Cases","Evidence","Total","Recorded only","Alternative only","Both","Neither"],rows)
            + '<p>Groups overlap. Earlier and expanded rows use the same new rules. In the 25 open reserved cases, four gained a first distinguishing clue from the disclosure. The original prediction results stay fixed.</p>'
            + bar([("case-pfg-14810.html#reconstruction","Earlier doubt and expected failure"),
                   ("case-pfg-5947.html#reconstruction","Small gifts add up"),
                   ("case-pfg-6730.html#reconstruction","Chat and donation differ"),
                   ("run-persuasionfinal.html","Earlier test")])
            + '<h3>Why are 16 reserved cases still open?</h3>'
            + '<p>Thirteen had no coded factor, two had only a question and one mentioned a small cost. '
              'On rereading, five offered only a bare reply in this review. Other turns raised questions about prior gifts, '
              'advice and trust. These notes were collected after the run and supplied no credit.</p>'
            + details("Inspect the 16 remaining gaps",table(["Case","Turn","Recipient detail","Missing information"],reviews,stack=True))
            + '<h3>Open a case · previously open reserved hits first</h3>'
            + '<p>G = give · K = keep · — = unclear or absent. A single prediction matched the recorded option. A contrary one selected the other option.</p>'
            + table(["Case","Group","Old prediction","First position","Recorded","Clues favor"],data,stack=True))


def donation_cases(pages, reconstructions, followup=False, final=False, conversations=None):
    import verification
    folder = STUDIES / ("persuasion-final" if final else "persuasion-50" if followup else "persuasion-pilot")
    study = "run-persuasionfinal.html" if final else "run-persuasion50.html" if followup else "run-persuasion.html"
    anchor = "donationsfinal" if final else "donations50" if followup else "donations"
    if final:
        cases,predictions,cohorts,inventory = final_cases(folder)
    else:
        with (folder/"cases.psv").open() as f:
            cases = list(csv.DictReader(f, delimiter="|"))
        predictions = load(folder/"forward.json")
    if followup and not final:
        with (folder/"queue.psv").open() as f:
            cohorts = {r["root"]:"Group "+r["component"]+(" · seen earlier" if r["earlierView"]=="True" else "")
                       for r in csv.DictReader(f, delimiter="|")}
    elif not final:
        with (folder/"eligibility.psv").open() as f:
            edits = {r["root"]:r for r in csv.DictReader(f,delimiter="|")}
        cases = [{**r,**edits.get(r["root"],{})} for r in cases]
        with (folder/"split.psv").open() as f:
            cohorts = {r["root"]:r["pilot"] for r in csv.DictReader(f, delimiter="|")}
    nav = [("cases.html#"+anchor,f"All {len(cases)} cases"),("#inputs","Situation factors"),
           ("#reasoning","Lean reasoning"),("#checks","Pilot rule tests")]
    if followup:
        nav.append(("#reserve","Reserve and delivery"))
    if final:
        nav.append(("#delivery","Refined result"))
    nav.append(("#replay","Replay"))
    groups = {"explicit":"Zero explicitly offered", "request":"Declining assumed possible",
              "control":"Timing and access controls"}
    fit = {"single":"Matches", "contrary":"Contrary", "open":"Open"}
    rows, totals = defaultdict(list), defaultdict(list)
    for c, p, s in zip(cases, predictions, load(folder/"scores.json"), strict=True):
        root, kind = c["root"], c["menu"]
        ident, name = "PFG-"+root, f"case-pfg-{root}.html"
        t, f = p["trace"], p["factors"]
        if s["root"] != root or ident != t["source"] or ident != f["source"]:
            raise ValueError(f"Misaligned pilot data for {ident}")
        amount = "$" + format(float(s["amount"]),".2f")
        answer = "G · Gave " + amount if s["observed"] == "G" else "K · Kept the full payment ($0.00 donated)"
        if float(s["amount"])>2:
            amount = s["amount"]+" (unit unclear)"
            answer = "G · Positive donation recorded as "+amount+". Only its sign is used."
        key = 'G = give a positive amount · K = keep the whole payment'
        result = s["tests"]["both"]["fit"] if followup else s["fit"]
        if final:
            result = s["tests"]["refined"]["fit"]
            if ident!=p["delivery"]["source"] or name in pages:
                raise ValueError(ident)
        decision = fit[result] if kind != "control" else "Excluded"
        group = (c["cohort"],kind) if final else kind
        rows[group].append([link(name,ident),link(name,c["title"]),e(cohorts[root]),e(c["through"]),
                           e(kept(t["kept"])),*([e(kept(p["revised"]["both"]))] if followup else []),
                           *([e(kept(p["delivery"]["refined"]))] if final else []),e(amount),e(decision)])
        totals[kind].append(s)
        back = '<div class="problem-return">' + link("#case","↑ Problem statement · "+ident) + '</div>'
        context = back + f'<p class="option-key">{key}</p>'
        loc = ("PersuasionForGood · conversation " + root + " · recipient · through utterance " + c["through"]
               + " · recorded field donation_ee")
        rec = reconstructions.get(root)
        if bool(rec) != (kind != "control") or rec and (rec["old"] != result or rec["request"]["recorded"] != s["observed"]):
            raise ValueError("Reconstruction drift for "+ident)
        eligible = rec and (not final or c["cohort"].startswith("development"))
        check = verification.record(ident, f, t, s) if eligible else None
        jumps = list(nav)
        if check:
            jumps.insert(4, ("#verification", "Library check"))
            jumps.insert(5, ("#attempts", "Further tests"))
            jumps.insert(6, ("#properties", "Task settings"))
            if "earlier" in check:
                jumps.insert(7, ("#evidence-check", "Change the input"))
        if rec:
            jumps[-1:-1] = [("#reconstruction","First reconstruction"), ("#standards","Five additional principles")]
        header = f"""<header class="lead case-brief" id="case">
          <div class="eyebrow">{ident} / {e(cohorts[root])} / {e(groups[kind])}</div>
          <h1>{e(c["title"])}</h1>
          <div class="problem-panel" id="problem"><h2>Problem statement</h2>
          <p>Would the recipient give any of the task payment to Save the Children or keep it all?</p>
          {problem_statement(c["situation"],answer,"",False)}<div class="note">{e(loc)}</div></div>
          {bar(jumps)}
          </header>"""
        turns = conversations.get(root) if conversations else None
        body = "" if turns else header
        status = "Excluded from totals · diagnostic comparison only" if kind=="control" else groups[kind]
        body += section("Situation factors",context + interaction_table(
            ["Timing and evidence","Source"], [
                ("Decision window", "Through turn "+c["through"]+" inclusive"),
                ("First excluded disclosure", "None identified" if c["stop"]=="-" else "Turn "+c["stop"]),
                ("Task offer", "Unconfirmed" if c["offer"]=="-" else "Turn "+c["offer"]),
                ("Comparison status",status),("Recipient cues and turns",c["cue"] if f["cues"] else "None"),
                ("Motive signal and turn", c["signal"] if f["signal"] else "None")])
            + f'<p><strong>Cutoff audit</strong> · {e(c["timing"])}</p>'
            + '<p class="note">The timing note and recorded amount stay outside the inputs. Both options are assumed feasible for this comparison. A control cannot establish a preference.</p>'
            + (program_input(f) if not turns else ""),"inputs")
        body += section("Lean reasoning",context
            + '<h3>1 · Test the same opportunities in every conversation</h3>'
            + interaction_table(["Action","Coded route","serves · possible goals"],
                [(o["key"],words(r),fmt(dict(t["routes"])[r])) for o in f["options"] for r in o["routes"]])
            + '<p class="note">G offers a way to help. K protects the entire payment. These are assumed opportunities. Each is tested below.</p>'
            + '<h3>2 · Follow the recipient’s earlier clues</h3>'
            + interaction_table(["Input", "Lean rule", "Possible goal or motive","Options kept"],
                [(words(cue),"suggests → predict",words(g),kept(dict(t["goals"])[g]))
                 for cue,gs in zip(f["cues"],t["cues"],strict=True) for g in gs]
                + [(words(f["signal"]),"suggestsMotive → comparePriorities",words(m),kept(options))
                   for m,options in t["motives"]]
                or [("No eligible clue","evidenceContrast","None",kept(t["kept"]))])
            + (interaction_table(["Key","Route → goal → possible motive","Motive has its own signal?"],
                [(k," → ".join(words(path[a]) for a in ("route","goal","motive")),
                  "Yes" if path["motive"] in dict(t["motives"]) else "No · hypothesis only") for k,path in t["paths"]])
               if t["paths"] else "")
            + '<h3>3 · Combine the comparisons before scoring</h3>'
            + '<p>Only reasons that distinguish the options can narrow the choice. If they disagree or none distinguishes, both survive. A question about reliability alone leaves both options open.</p>'
            + f'<aside><strong>Lean kept {e(kept(t["kept"]))}</strong> · {e(t["state"])}</aside>'
            + details("Lean comparison code",lean_excerpt("../../pages/CaseTrace.lean","evidenceContrast"))
            + rule_source(("Evidence","suggests"),("Evidence","serves"),("Evidence","predict"),
                          ("Motives","possibleMotives"),("Motives","suggestsMotive"),
                          ("Motives","comparePriorities"),("Reconstruction","assess")), "reasoning")
        body += section("Pilot rule tests" if followup else "Result and tests", context + interaction_table(["Lean kept","Recorded","Fit","Included?"],
            [(kept(t["kept"]),answer,fit[s["fit"]],"No · control" if kind=="control" else "Yes")])
            + interaction_table(["Change one assumption","Lean kept"],[(label,kept(p["tests"][k])) for k,label in [
                ("noEvidence","Remove all recipient clues"),("bothReserve","Allow a small gift to preserve a sufficient buffer"),
                ("bothAssist","Let keeping also support assistance"),("dropAssistance","Remove the opportunity to help through G"),
                ("reverse","Swap menu order")]])
            + f'<p>Changing only the recorded action kept {e(kept(t["kept"]))}. The score for that opposite answer was {e(fit[s["flipped"]].lower())}.</p>'
            + bar([(study+"#result","All results"),(study+"#lean","Study code")]),"checks")
        if check and not turns:
            body += verification.check_case(check)
            if "earlier" in check:
                body += verification.evidence_check(check, rec)
        if followup:
            body += sufficiency_run(p,s,context,kind=="control")
        if final:
            body += delivery_run(c,p,s,context)
        if rec and not turns:
            body += reconstruction_run(rec, context) + principle_run(rec, context)
        req = dict(factors=f,observed=s["observed"])
        commands = ["cd lib/decision-principles","lake build"]
        for flag,item in [("--forward",f),("--score",req)]:
            commands.append(f"echo '{json.dumps(item)}' | lake env lean --run ../../pages/CaseTrace.lean {flag}")
        if followup:
            commands.append(f"echo '{json.dumps(p['input'])}' | lake env lean --run studies/persuasion-50/Run.lean")
            trial = dict(observed=s["observed"],kept=p["revised"]["both"])
            commands.append(f"echo '{json.dumps(trial)}' | lake env lean --run studies/persuasion-50/Score.lean")
        if final:
            commands.append(f"echo '{json.dumps(p['deliveryInput'])}' | lake env lean --run studies/persuasion-final/Delivery.lean")
            trial = dict(observed=s["observed"],kept=p["delivery"]["refined"])
            commands.append(f"echo '{json.dumps(trial)}' | lake env lean --run studies/persuasion-50/Score.lean")
        body += section("Replay this case",back + '<p>Run from the repository root. Only scoring requests supply the recorded answer.</p>'
            + code("\n".join(commands))
            + details("Exact factors and Lean results",code(json.dumps({"prediction":p,"score":s},indent=2)))
            + bar([(study+"#replay","Replay the full study"),("cases.html#"+anchor,"Case index")]),"replay")
        if turns:
            from pfg_reader import walkthrough
            reading = walkthrough(turns, c, p, s, rec, answer, cohorts[root], "cases.html#"+anchor, check)
            records = reconstruction_run(rec, context) + principle_run(rec, context)
            body = (reading + details("Original forecast studies, sensitivity tests and replay", body)
                    + details("Original reconstruction studies and replay", records))
        pages[name] = (ident+" · "+c["title"],body)
    head = ["ID","Problem","Sample","Through","Kept","Gave","Result"]
    if followup:
        head[4:5] = ["Pilot","Both changes"]
        head[-1] = "Revised result"
    index = '<p>G means give something. K means keep everything. G + K leaves both open. Controls show what the rules return under assumed access and are excluded from the comparison.</p>'
    if final:
        head.insert(-2,"Refined")
        head[-1]="Refined result"
        index += bar([("#pfg-"+cohort,COHORT_NAMES[cohort]) for cohort in ("reserve","development","reserve-miss","development-miss")])
        for cohort in ("reserve","development","reserve-miss","development-miss"):
            index += f'<h3 id="pfg-{cohort}">{e(COHORT_NAMES[cohort])}</h3>'
            for kind,title in groups.items():
                entries=rows[cohort,kind]
                if entries:
                    index += f'<h4>{e(title)} · {len(entries)}</h4>'+table(head,entries,stack=True)
        title,body = pages["cases.html"]
        pages["cases.html"] = title,body+section("PersuasionForGood · final 438 cases",
            bar([(study,"Final study"),("pfg-inventory.html","Inventory")])+index,anchor)
        return final_summary(pages,folder,inventory,index)
    for kind,title in groups.items():
        index += f'<h3>{e(title)} · {len(rows[kind])}</h3>' + table(head,rows[kind],stack=True)
    title,body = pages["cases.html"]
    if followup:
        pages["cases.html"] = title, body + section("PersuasionForGood · 50 further conversations",
            bar([(study,"Reserve and delivery tests")])+index,anchor)
        return donation_summary(folder,groups,index)
    pages["cases.html"] = title, body + section("Donation decisions · PersuasionForGood",
        bar([("run-persuasion.html","Pilot and baselines")])+index,"donations")
    summary = []
    for kind in ("explicit","request"):
        ss = totals[kind]
        summary.append([groups[kind],len(ss),*[sum(s["fit"]==v for s in ss) for v in ("single","contrary","open")],
                        *[sum(s["observed"]==v for s in ss) for v in ("G","K")]])
    return (bar([("case-pfg-2244.html","The one-cent gift"),("case-pfg-8676.html","Giving and trust"),("case-pfg-1540.html","A conditional match"),("case-pfg-3854.html","No prior clue")])
        + interaction_table(["Menu","Cases","Matches","Contrary","Open","Always give correct","Always keep correct"],summary)
        + '<p><strong>Audit correction.</strong> The first count included seven cases. The full text of turn 8690 in conversation 8676 offered zero. Restoring that case added one contrary result. Its prediction was already frozen.</p>'
        + '<p><strong>Next records.</strong> A broader search for requests involving task pay found 412 additional development conversations outside this pilot. See the <a href="run-persuasion50.html">first 50 timing checks and comparisons</a>.</p>'
        + index)


def trial_pages(pages, key, split, rows, render, guide):
    """Keep the case ranges small enough to open and find a trial on a phone."""
    links = []
    for i in range(0, len(rows), 60):
        part = rows[i:i+60]
        filename = f"trials-{key}-{split}-{i//60+1}.html"
        scope = f"{part[0][0]} – {part[-1][0]}"
        links.append((filename, scope))
        jump = [(f"run-{key}.html#result","Back to results")]
        if len(links) > 1:
            jump.append((links[-2][0],"← Earlier"))
        if i+60 < len(rows):
            jump.append((f"trials-{key}-{split}-{i//60+2}.html","Later →"))
        pages[filename] = (f"{key} · {scope}", intro(
            f"{key} / {split}", scope, guide, bar(jump))
            + "".join(render(label, item) for label,item in part) + bar(jump))
    return details(f"{split.capitalize()} · {len(rows):,} records", bar(links))


def psych_card(label, item):
    f = item["inputs"]
    def option(side):
        data = f[side]
        if f["family"] == "risk":
            return ", ".join(f"{v} points at {p or 'unknown odds'}" for v,p in data)
        if f["family"] == "time":
            return f"{data[0]} after {data[1]} years"
        return "Rewards " + ", ".join(map(str,data))
    notes = (" · long horizon" if f.get("long") else " · short horizon") if "long" in f else ""
    inputs = tabulate(["Side","Key","Input"],[("Left",item["keys"][0],option("left")),
                                           ("Right",item["keys"][1],option("right"))])
    stats = []
    for rule,(a,b,d) in item["rules"].items():
        stats.append((words(rule),a,b,{"?":"Unknown","=":"Tie","L":"Left","R":"Right"}[d],
                      "Match" if d==item["actual"] else "Open" if d in {"?","="} else "Miss"))
    return details(f"{label} · chose {'left' if item['actual']=='L' else 'right'}{notes}",
        f'<p>Source line {item["line"]}</p>' + inputs + tabulate(["Rule","Left score","Right score","Pick","Check"],stats))


def negotiation_card(label, row):
    if row["status"] != "scored":
        return details(label+" · no submission","<p>There was no formal offer to score.</p>")
    sizes, hits = json.loads(row["stage_sizes"]),json.loads(row["stage_hits"])
    candidates = json.loads(row["candidates"])
    actual = row["actual"]
    result = "No prediction" if not candidates else "Included" if actual in candidates else "Excluded"
    table_rows = [(name,n,"Included" if hit else "Excluded" if n else "No prediction")
                  for name,n,hit in zip(["Exchange","With balance","With repayment"],sizes,hits)]
    return details(f"{label} · offer {actual} · {result}",
        f'<p>Turn {e(row["turn"])} · Ranks {e(" / ".join(json.loads(row["ranks"])))} · Earlier giver {e(row["giver"])}</p>'
        +tabulate(["Rule","Options left","Recorded offer"],table_rows)
        +f'<p>Final options · {e(", ".join(candidates) or "None selected")}</p>')


def records(pages):
    result = defaultdict(str)
    for split in ["check","development"]:
        folder = STUDIES / "foundations" / split
        summary = load(folder / "summary.json")
        groups = defaultdict(list)
        with gzip.open(folder / "trials.jsonl.gz","rt") as stream:
            for line in stream:
                item = json.loads(line)
                groups[item["family"]].append((f'{item["person"]}/{item["trial"]}',item))
        for key, items in groups.items():
            if len(items) != summary["trials"][key]:
                raise ValueError("Trial count mismatch")
            stats = [(words(rule.split("/")[1]), *[v.get(field,0) for field in ["correct","wrong","tie","missing"]])
                     for rule,v in summary["rules"].items() if rule.startswith(key+"/")]
            if split == "check":
                result[key] += tabulate(["Policy","Matched","Missed","Tie","Unknown"],stats)
            result[key] += trial_pages(pages,key,split,items,psych_card,
                "Each row names a participant and trial. Open it for both inputs and every policy’s scores. A question mark means missing information. Participant IDs are local to this task.")
        casino = STUDIES / "casino" / split
        trials = read_rows(casino / "trials.tsv")
        if len(trials) != load(casino / "summary.json")["dialogues"]:
            raise ValueError("Dialogue count mismatch")
        result["casino"] += trial_pages(pages,"casino",split,[(r["id"],r) for r in trials],negotiation_card,
            "Read each three-digit offer as food, water and wood for participant 1. For example, 013 means zero food, one water and three wood. Rankings use H, M and L for high, middle and low. A question mark means no linked earlier giver.")
    result["casino"] += details("Pre-offer review of 12 dialogues",tabulate(
        ["ID","Turns","Exchange","Balance","Repayment","Evidence"],
        [list(row.values()) for row in read_rows(STUDIES/"casino/reason-audit.tsv")]))
    data = load(ROOT/"learning/lean-pilot/run-01/results.json")
    result["pilot"] = tabulate(["Condition","Trials","Matched","Search tokens","Total tokens","Total seconds"],
        [(k,v["trials"],v["matched"],v["search_tokens"],v["charged_tokens"],round(v["charged_seconds"],2))
         for k,v in data["summary"].items()]) + details("All three procedures on 30 trials",tabulate(
             ["Trial","Procedure","Target","Matched","Proofs closed","Search tokens","All checks passed"],
             [(x["case"],x["arm"],x["target"],x["matched"],x["formal_closed"],x["search_tokens"],x["accepted"])
              for x in data["trials"]]))
    result["traits"] = tabulate(["Prediction","Gave more","Kept more"],
        [(k,v["give"],v["keep"]) for k,v in load(STUDIES/"foundations/trait-results.json")["check_by_prediction"].items()])
    afd = STUDIES/"cross-dataset-v1"
    grounds = dict(re.findall(r'\("(\d+)", \.(\w+)\)',(afd/"AfD.lean").read_text()))
    result["masked"] = tabulate(["Comment","Ground","Predicted","Recorded","Outcome"],
        [(r["id"],words(grounds[r["id"]]),r["prediction"],r["recorded"],r["disposition"])
         for r in read_rows(afd/"afd-results.tsv")])
    for key in ["gaps","motives","reconstruction"]:
        result[key] += bar([("cases.html","Original 100 decisions"),("case-78836.html#"+key,"The Easter drive"),
                            ("case-83209.html#"+key,"The sunrise"),("case-75443.html#"+key,"Singing outside")])
    for key in ["gaps","motives"]:
        result[key] += details("Recorded totals",code((STUDIES/(key+"-100")/"counts.json").read_text()))
    screen = load(STUDIES/"gaps-100/rules.json")
    def score_links(results):
        return ", ".join(link(f"case-{k}.html#gaps",f"{k} · {words(v)}") for k,v in results.items()) or "No applicable case"
    result["gaps"] += details("All recurring hypotheses and the decisions that triggered them",
        table(["Objective / additional goal → motive","Discovery","Replay","After changing the rival"],
            [(e(words(k)),score_links(screen["all"][k]["discovery"]),score_links(screen["all"][k]["replay"]),
              e(", ".join(x["after"] for x in screen["stress"] if x["key"]==k) or "—")) for k in screen["flagged"]]))
    extra = ledgers("gaps-100","ADDITIONAL.md")
    result["features"] = '<p>Read A as the observed action and B as its alternative.</p>' + "".join(
        details(f"{ident} · {a} / {b}",ledger_content(extra[ident]))
        for ident,a,b,*rest in pdata("gaps-100","additional.psv")[1:])
    return result


def result_key():
    return tabulate(["Label", "Meaning"], [
        ("A / B / C", "Read the action key on each page. The original 122 cases use A for the record. Later studies vary the order."),
        ("A + C", "Both A and C survive the rule."),
        ("Possible / guaranteed", "Survives in some / every completion of unknown facts. Either can include ties."),
        ("Distinguishes", "One survivor with a real choice in every completion. The priority is still a hypothesis."),
        ("single / narrow / open / contrary", "Only the record / the record and some rivals / no narrowing / record excluded"),
        ("stated / context / unknown", "A reported purpose / a contextual clue / insufficient credit"),
        ("additional / shared / assumed / later", "Independent clue / reused clue / assumption / outcome after the choice"),
        ("separates / contradicts / uninformative", "Only A remains / A is excluded / the test leaves all surviving options open")
    ])


def guide():
    return intro("Reader’s guide", "How to read a run",
        "The case reader runs one Lean program on structured data. The question and action names are display labels. Each result comes from Lean.",
        bar([("case-pfg-15830.html","Follow a conversation"),("verification.html","Verify the library"),("repair.html","Revisit missed decisions"),("properties.html","Task settings"),
             ("case-78836.html","Follow the Easter drive"),("experiments.html","Choose an experiment")])) + section(
        "One decision, from source to result", table(["HappyDB 78836", "Operation", "Inspect"], [
            (link("case-78836.html#case","Problem statement"), "Read the source account", "Situation, recorded decision and later outcome"),
            (link("case-78836.html#inputs","Situation factors"), "Translate the source into codes", "Cues, stated goals, possible means, assumptions"),
            (link("case-78836.html#reconstruction","Run 1 · Goals"), "suggests → serves → predict → credit", "Which goals distinguish A from B? Add C and check again."),
            (link("case-78836.html#motives","Run 2 · Priorities"), "paths → support → comparePriorities", "Which options survive each ordering?"),
            (link("case-78836.html#gaps","Run 3 · Alternatives"), "discover → check → challenges", "Do rival options survive the same rule?"),
            (link("case-78836.html#interaction","Run 4 · Interaction"), "offers → compareOptions → distinguishes", "How do access and a preference for presence change the result?"),
            (link("case-78836.html#replay","Reproduce"), "Run the shared driver locally", "Lean source, input and output")
        ])) + section("Where the data comes from",
            tabulate(["Layer","Source","Role"],[
                ("Problem", "pages/problems.psv or studies/interaction/new.psv","Question and source paraphrase for readers. These fields stay outside the Lean request."),
                ("Factors", "Study case, challenge and context records","Existing reviewer coding. The original choice was visible during coding."),
                ("New translations", "Structured fields only","A frozen model can fill input fields. The recorded answer is supplied separately."),
                ("Reasoning", "pages/CaseTrace.lean","Run shared DecisionPrinciples rules. No model call."),
                ("Results", "Lean JSON","Predictions, evidence grades and checks against the recorded action"),
                ("Original experiments", "Experiment guides","Historical critiques and model proposals stay in the study archive.")
            ])) + section("Reading the result", result_key()) + section("A small Lean dictionary",tabulate(
            ["You see","Read it as"],[
            ("def","A named calculation or a value. Look to the right of := for its definition."),
            ("→","In a type, the input leads to an output. In the case notes, it links two proposed reasoning steps."),
            ("[a, b]","A list. When it holds the remaining choices, either one is still possible."),
            ("some true / some false / none","Confirmed, ruled out or unknown when coding a condition. A missing selection can also mean a tie."),
            ("#guard","Lean calculates an expression and fails the file if the condition is false."),
            ("theorem / by","A general claim and the proof Lean checks using its premises."),
            ("CaseTrace · open / conflict","No reason distinguishes the options / reasons point in opposite directions. Both keep the pair."),
            ("CaseTrace · contrary","After scoring, the surviving set excludes the recorded choice.")])) + """
    <section><h2>Which kind of run is this?</h2>
      <p><strong>Reconstruction.</strong> The reviewer sees the choice and tries rival reasons. A successful reconstruction shows that the premises can explain it.</p>
      <p><strong>Prediction check.</strong> The input goes to the rule without the outcome. The scorer compares results with the recorded choice. Compare against a simple baseline and count ties.</p>
      <p><strong>Control.</strong> An invented or edited case tests a property, such as what happens if both options offer the same benefit. It cannot establish a person’s beliefs.</p>
      <aside><strong>To reproduce a study</strong><p>Open an experiment and use “Reproduce this run”. Read the saved inputs and outputs first. The project uses Lean 4 with Lake. Scripts use Ruby or Python. Saved model replies allow replay without retraining or calling a model.</p></aside>
    </section>"""


def roadmap():
    text = (ROOT/"design/knowledge-library-plan.md").read_text()
    chunks = text.strip().split("\n## ")
    body = intro("Knowledge library  /  Progress and plans", "Build the decision library across six datasets",
                 chunks[0].split("\n\n",1)[1].strip(),bar([
                     ("#phase-2","First comparison"), ("#phase-3","Six pilots"),
                     ("#phase-4","Reasoning process"), ("#phase-5","Rule tests"),
                     ("#phase-6","Progress and completion")]))
    for i, part in enumerate(chunks[1:]):
        heading, content = part.strip().split("\n",1)
        paragraphs = "".join(f"<p>{inline(chunk.strip())}</p>" for chunk in content.strip().split("\n\n"))
        body += section(heading,paragraphs,"phase-"+str(i))
    return body + bar([("verification.html","Library check"),("run-review.html","Narrative review"),("run-narrative.html","First narrative pilot"),("run-follow.html","Follow-up choices"),("case-78836.html","First comparison"),
                       ("case-72276.html","Where presence ties"),("case-71958.html","Reunion example")])


def historical(name, data):
    """Interpret the old result format without treating it as a Lean study."""
    if name == "two-loop-experiments-01":
        return ("<p>Could a review catch mistakes even when a program ran? Two dialogue studies left the explanation unresolved. "
                "In one, the reviewer caught a currency assumption. Two authored job-dependency exercises passed both reviews. "
                "One required removing an unsupported claim about when a job would start.</p>"
                + tabulate(["Subrun","Final state","Reason"],[(k,r["terminal"]["status"],r["terminal"]["reason"])
                    for k,r in data["runs"].items()]))
    if name == "single-cycle-01":
        return ("<p>Could a stated willingness to give explain a later commitment? The team separated what the speaker said from an actual payment. "
                "The bounded search inspected 300 of 741 combinations and missed a question and reply link. "
                "The representation passed review but the proposed explanation stayed unresolved.</p>")
    if name == "constructor-kind-fix-01":
        return ("<p>Why were all 39 observations rejected? The code confused the meaning of a record with where it came from. "
                "Separating those fields removed the search errors and produced ten conclusions. "
                "That technical fix still left the speaker’s reasons unresolved.</p>")
    return ""


TRANSFER = STUDIES/"standards-transfer"
TRANSFER_FIT = {"single":"Recorded choice", "open":"Open", "contrary":"Rival"}
TRANSFER_GRADE = {"alignedOnly":"Recorded choice only", "rivalOnly":"Rival only",
                  "bothSides":"Both directions", "noAnchor":"No distinction"}
TRANSFER_GROUP = {"hit":"Pilot hit","miss":"Pilot miss","focused":"Targeted search","revision":"Revised search"}


def transfer_source(k):
    return ("HappyDB · hmid " if k[0]=="H" else "Scruples · post_id ")+k[1:]


PRIORITY = STUDIES/"priority-transfer"
PRIORITY_STATE = {"single":"One option", "conflict":"Competing reasons", "noReason":"No distinguishing reason",
                  "cycle":"Inconsistent comparisons","invalid":"Invalid menu"}
PRIORITY_GRADE = {"match":"Recorded choice only","rival":"Rival only","open":"Open","invalid":"Cannot score"}


EFFECTS = STUDIES/"effectiveness"
EFFECT_BASIS = {"unknown":"Unknown", "planYes":"Yes by plan", "planNo":"No by plan",
                "expectsYes":"Writer expects success", "expectsNo":"Writer expects failure",
                "laterYes":"Unknown · later success", "laterNo":"Unknown · later failure",
                "otherYes":"Unknown · another person expects success",
                "otherNo":"Unknown · another person doubts success"}


def effect_change(f):
    kept = f["reference"]["result"]["kept"]
    changes = [w["result"]["kept"] for _,w in f["changes"]]
    if not changes:
        return "No goal to vary"
    if len(kept)!=1:
        return "Initially open"
    if any(len(x)==1 and x!=kept for x in changes):
        return "Can reverse"
    if any(x!=kept for x in changes):
        return "Can reopen"
    return "Stable to one change"


CHAINS = STUDIES/"consequences"

CONDITIONS = {
    "resourceUsedWell":"The resource is put to productive use",
    "practiceSuffices":"The work is enough to prepare",
    "preparationTransfers":"Preparation translates into performance",
    "resultOpensDoors":"The result qualifies the person for a later opportunity",
    "remainingRequirementsMet":"The other requirements for completion are met",
    "timePutToUse":"The available time is used for the intended activity",
    "activityRestores":"The activity reduces strain",
    "attendanceFeasible":"The other requirements for attending are met",
    "responseReceived":"The other party responds",
    "exchangeBuildsSupport":"The exchange builds mutual support",
    "complianceLasts":"Compliance lasts long enough to end the exposure",
    "exposureMatters":"Ending this exposure reduces the risk",
}


def premise_text(pair):
    premise,holds = pair
    if "initial" in premise:
        link = premise["initial"]["link"]
        statement = link["key"]+" meets the earlier "+words(link["goal"])+" test"
    elif "bridge" in premise:
        statement = CONDITIONS[premise["bridge"]["condition"]]
    else:
        statement = premise["otherMeans"]["key"]+" achieves the later goal another way"
    return statement+(" (yes)" if holds else " (no)")


def assumption_sets(sets):
    if not sets:
        return "No sufficient set"
    return " OR ".join(" + ".join(map(premise_text,assignment)) or "Already follows" for assignment in sets)


def chain_run(row,tests,context,actions):
    body = context
    if not tests:
        body += ('<p>Run 4 found no immediate effect fixed by the plans or by the writer’s own expectations. '
                 'This run requires at least one such starting point. The earlier comparison remains open.</p>')
    for index,t in enumerate(tests,1):
        q = t["trial"]["input"]
        goal = q["test"]["goal"]
        f = t["run"]["forward"]
        anchor = row["criteria"][goal]
        def names(keys):
            return " or ".join(keys) or "Neither"
        def result(label,s):
            return (label,names(s["exclusive"]),"Yes" if s["canTie"] else "No",names(s["robust"]))
        body += ('<h3>'+e(str(index)+" · "+words(goal).capitalize()+" · "+t["criterion"])+'</h3>'
            + interaction_table(["Immediate test", "A", "B"],[(anchor["criterion"],*[
                EFFECT_BASIS[next(b for l,b in q["readings"] if l==dict(key=k,goal=goal))] for k in "AB"])])
            + '<p>'+e(anchor["basis"])+'</p>'
            + '<p>Lean derived these steps for both actions. Each condition is hypothetical. Only the final outcome can count toward this goal.</p>'
            + interaction_table(["From","Required condition","To"],[
                (words(step["before"]),CONDITIONS[step["requires"]],words(step["after"])) for step in f["steps"]])
            + '<p>Keep the other goals and priorities from run 4. Start with this route alone. Break one link at a time. Finally allow either action to achieve the goal another way.</p>'
            + interaction_table(["Assumptions","Can win alone","Can stay open","Always wins alone"],[
                result("All steps hold",f["direct"]),
                *[result("Remove step "+str(i),s) for i,(_,s) in enumerate(f["broken"],1)],
                result("Steps uncertain",f["routeOnly"]),result("Also allow other means",f["full"])])
            + '<p><strong>Across all '+str(2**len(f["unknown"]))+' combinations · '
            + e(PRIORITY_GRADE[t["run"]["grade"]])+'</strong> · '+e(actions(f["full"]["possible"]))+'</p>'
            + '<h4>What would make this chain support a single choice?</h4>'
            + '<p>Assume there is no other way to reach this later outcome. Require the tested goal to favor the winner. Each set below suffices across all remaining unknowns.</p>'
            + interaction_table(["To select only","Smallest sufficient sets"],[
                (actions([k]),assumption_sets(sets)) for k,sets in f["via"]])
            + details("Allow other ways of reaching the goal",
                '<p>Here any reason may select the winner. An unspecified alternative is a possibility with no evidence credit.</p>'
                + interaction_table(["To select only","Smallest sufficient sets"],[
                    (actions([k]),assumption_sets(sets)) for k,sets in f["missing"]]))
            + details("One example for each possible result",
                interaction_table(["Assumptions","Reasons that distinguish","Could come first","Result"],[
                    (" · ".join(map(premise_text,x["inputs"])),
                     ", ".join(words(r["name"])+" → "+r["supports"] for r in x["world"]["reasons"]) or "None",
                     ", ".join(map(words,x["world"]["result"]["first"])) or "None",
                     actions(x["world"]["result"]["kept"])) for x in f["examples"]])))
    if tests:
        body += (rule_source(*[("Consequences",n) for n in
                   ("predecessor","derive","follows","reaches","propagate","summarize","sufficientSets","analyze")])
                 + details("Exact inputs and Lean traces for run 5",code(json.dumps(tests,indent=2))))
    return section("Run 5 · What happens next?",body
        + bar([("run-consequences.html#result","All 11 decisions"),("run-consequences.html#lean","Lean code"),
               ("#replay","Replay this decision")]),"consequences")


def chain_record(rows,effects,priorities):
    if set(rows)!={k for k,v in effects.items() if v["criteria"]}:
        raise ValueError("Consequence review drift")
    included,skipped = [],[]
    for k,tests in rows.items():
        url = ("case-transfer-" if priorities[k]["cohort"]=="earlier" else "case-priority-")+k+".html#consequences"
        for t in tests:
            f = t["run"]["forward"]
            key = t["trial"]["observed"]
            support = [a for a,sets in f["via"] if sets]
            label = "Neither" if not support else "Both" if len(support)==2 else "Recorded" if key in support else "Rival"
            included.append([link(url,k),e(t["criterion"]),len(f["steps"]),2**len(f["unknown"]),label,
                             e(PRIORITY_GRADE[t["run"]["grade"]])])
        tested = {t["trial"]["input"]["test"]["goal"] for t in tests}
        for g,c in effects[k]["criteria"].items():
            if g not in tested:
                skipped.append([link(url,k),e(words(g)),e(c["criterion"]),e(c["basis"])])
    return (bar([("case-priority-Sagdkvu.html#consequences","Study time to exam performance"),
                 ("case-priority-Saw5k19.html#consequences","Two uses of one calculator"),
                 ("case-priority-H106151.html#consequences","Pay and time off"),
                 ("case-transfer-Saiy2tk.html#consequences","No established starting point")])
        + '<h3>Ten tests in eight decisions</h3>'
        + '<p>“Chain supports” asks whether the tested goal can favor a sole winner under some assumptions with no other means. '
          '“Overall” includes every unknown and allows other ways to reach the goal. Each row changes one success test.</p>'
        + table(["Decision","Later test","Steps","Combinations","Chain supports","Overall"],included,stack=True)
        + '<h3>Which rules were reused?</h3>'
        + interaction_table(["Condition in the Lean library","Tests using it"],[
            (CONDITIONS[k],n) for k,n in sorted(load(CHAINS/"counts.json")["reuse"].items(),key=lambda x:-x[1])])
        + details("Ten goals without a fixed starting effect",
            table(["Decision","Goal","Immediate test","Source basis"],skipped,stack=True)))


def effectiveness_run(row,context,actions):
    f = row["run"]["forward"]
    ref = f["reference"]
    def outcome(w):
        r = w["result"]
        return PRIORITY_STATE[r["state"]]+" · "+actions(r["kept"])
    def fact(pair):
        l,v = pair
        return l["key"]+(" meets " if v else " misses ")+words(l["goal"])
    def reasons(w):
        return ", ".join(words(r["name"])+" → "+r["supports"] for r in w["reasons"]) or "None"
    body = context + '<p><strong>'+e(effect_change(f))+'</strong> · Starting result from run 3 · '+e(outcome(ref))+'</p>'
    if f["changes"]:
        body += ('<p>First, treat every listed route as effective for the ends it serves. Change one assumption and rerun the same rules. These changes can contradict the plans. Each row tests sensitivity only.</p>'
            + interaction_table(["Original assumption","Change only this","Reasons after change","Result"],
                [(fact((l,not v)),fact((l,v)),reasons(w),outcome(w)) for (l,v),w in f["changes"]]))
    else:
        body += '<p>No supported end was available to test. The conditional principles from run 2 still apply.</p>'
    if "report" in f:
        report = f["report"]
        readings = {(l["key"],l["goal"]):EFFECT_BASIS[b] for l,b in row["trial"]["input"]["readings"]}
        body += ('<h3>What can we establish from this account?</h3>'
            + '<p>Use the same success test for both actions. Only a reported expectation or a consequence built into the plan fixes an answer. Another speaker’s view and later outcomes stay unknown.</p>'
            + interaction_table(["Goal and test","A","B","Basis"],[
                (words(g)+" · "+c["criterion"],readings["A",g],readings["B",g],c["basis"])
                for g,c in row["criteria"].items()]))
        body += ('<h3>Does one choice survive all the unknowns?</h3>'
            + interaction_table(["Evidence held fixed","Combinations","Possible","Sole winner every time"],[
                (label,len(d["worlds"]),actions(d["possible"]),actions(d["robust"]) if d["robust"] else "None")
                for label,d in [("Reported expectations only",f["actorOnly"]),("Also include plan details",report)]])
            + '<p><strong>With plan details · '+e(PRIORITY_GRADE[row["run"]["grade"]])+'</strong></p>'
            + '<p>Lean tries success and failure for each unknown independently. Each combination runs the goal, principle and priority rules again. The number of combinations is unrelated to their likelihood.</p>')
        def show(sets):
            if not sets:
                return "No assumption about effects alone suffices"
            if [] in sets:
                return "Already follows from the fixed inputs"
            return " OR ".join(" and ".join(fact(c) for c in cs) for cs in sets)
        body += ('<h3>What else would have to be true?</h3>'
            + interaction_table(["To select only","Smallest sufficient assumptions about unknown effects"],[
                (actions([k]),show(sets)) for k,sets in report["missing"]])
            + '<p class="note">Read “meets” and “misses” against the goal tests above. Each set must select that option under every remaining possibility. These are hypotheses. See <a href="#priority">run 3</a> to change the priorities instead.</p>')
        unknown = {(l["key"],l["goal"]) for l,b in row["trial"]["input"]["readings"]
                   if b not in {"planYes","planNo","expectsYes","expectsNo"}}
        body += details("Inspect all combinations with plan details",interaction_table(
            ["Assumptions about unknowns","Reasons","Could come first","Result"],[
            (", ".join(fact((l,v)) for l,v in w["effects"] if (l["key"],l["goal"]) in unknown) or "None",
                reasons(w),", ".join(map(words,w["result"]["first"])) or "None",outcome(w))
            for w in report["worlds"]]))
    else:
        body += '<p class="note">The detailed review of reported expectations covered the 11 cases with conflicting reasons before priorities. This case was outside that review.</p>'
    return section("Run 4 · What can each action achieve?",body
        + rule_source(*[("Effectiveness",n) for n in ("reference","compareEffects","perturb","fixed","completions","sufficient","audit")])
        + details("Exact effectiveness inputs and Lean results",code(json.dumps(row,indent=2)))
        + bar([("run-effectiveness.html#result","Study results"),("run-effectiveness.html#lean","Full Lean code"),
               ("#replay","Replay this case")]),"effectiveness")


def effectiveness_record(rows,priorities):
    stats = load(EFFECTS/"counts.json")
    if rows.keys()!=priorities.keys() or stats["decisions"]!=len(rows):
        raise ValueError("Effectiveness case drift")
    reviewed,allrows = [],[]
    for k,v in rows.items():
        f = v["run"]["forward"]
        url = ("case-transfer-" if priorities[k]["cohort"]=="earlier" else "case-priority-")+k+".html#effectiveness"
        allrows.append([link(url,k),e(PRIORITY_GRADE[priorities[k]["run"]["grade"]]),
                        len(f["changes"]),e(effect_change(f))])
        if "report" in f:
            report = f["report"]
            reviewed.append([link(url,k),len(report["worlds"]),e(PRIORITY_GRADE[v["run"]["grade"]]),
                e(", ".join(a for a,sets in report["missing"] if sets) or "Neither")])
    return (bar([("case-priority-Sa7kj8e.html#effectiveness","A gentler request"),
                 ("case-priority-Sagdkvu.html#effectiveness","Protecting study time"),
                 ("case-transfer-Saiy2tk.html#effectiveness","An unresolved friendship")])
        + '<h3>11 decisions with competing reasons</h3><p>The last column asks which actions could ever win alone by resolving uncertainty about effects. Each letter belongs to the linked problem. No additional priority assumptions are allowed.</p>'
        + table(["Problem","Combinations with plan details","Compared with decision","Could win alone"],reviewed,stack=True)
        + '<h3>Change one assumption at a time</h3>'
        + interaction_table(["Outcome among the original single choices","Cases"],[
            (label,stats[field]) for field,label in [("stable","Stable to any single change"),("opens","Can reopen without reversing"),
            ("reversed","Can reverse"),("noGoals","No goal to vary")]])
        + '<p>A reversal takes precedence in this count if a separate change also reopens the case. Sensitivity tests may contradict the descriptions. The detailed review above keeps stated expectations and plan details fixed.</p>'
        + table(["Problem","Earlier result","Changes tested","Sensitivity"],allrows,stack=True))


def priority_run(row,context,actions):
    f = row["run"]["forward"]
    def criterion(n):
        return "regular practice" if n=="priorCommitment" and "routine" in row["input"]["problem"]["evidence"]["signals"] else words(n)
    def order(edges):
        return " and ".join(criterion(x)+" above "+criterion(y) for x,y in edges) or "None"
    def outcome(r):
        return PRIORITY_STATE[r["state"]]+" · "+actions(r["kept"])
    def step(label,r):
        return (label,", ".join(map(criterion,r["first"])) or "None",outcome(r))
    reasons = [(criterion(r["name"]),actions([r["supports"]])) for r in f["reasons"]]
    body = context + (interaction_table(["Reason from runs 1 and 2","Supports"],reasons) if reasons else
                     "<p>No goal or conditional principle singled out an option. A priority cannot supply a missing reason.</p>")
    claim = row["claim"]
    if claim:
        body += interaction_table(["Source comparison","Scope","Used by Lean"],[
            (claim["detail"],words(claim["kind"]),order(f["edges"]))])
        if not f["edges"]:
            body += '<p>The comparison requires the decision maker’s own statement in this situation and two distinguishing reasons.</p>'
    else:
        body += '<p>No comparison of the relative importance of these reasons was supplied.</p>'
    steps = [step("Without priorities",f["unranked"]),step("With source evidence",f["source"])]
    if f["edges"]:
        steps.extend(step("Remove "+order([edge]),r) for edge,r in f["remove"])
        steps.append(step("Reverse the comparison",f["reverse"]))
    body += ('<p>Lean keeps every reason that could come first. Each such reason can select an option. The number of reasons on each side has no weight.</p>'
             + interaction_table(["Test","Could come first","Result"],steps)
             + '<p><strong>Scored against the decision · '+e(PRIORITY_GRADE[row["run"]["grade"]])+'</strong></p>')
    if f["source"]["state"]=="conflict":
        body += '<h3>What extra assumption would explain each choice?</h3>'
        body += interaction_table(["To select only","Sufficient extra comparisons"],[
            (actions([k])," OR ".join(order(es) for es in sets) or "No order alone suffices") for k,sets in f["extra"]])
        body += '<p class="note">Each row is a hypothesis. Fewer comparisons do not make an explanation more likely.</p>'
    if f["hypothesis"]:
        body += ('<h3>What if a stated aim takes priority over a habit?</h3>'
            + interaction_table(["Unscored assumption","Could come first","Result"],[
                step(order(f["hypothesis"]),f["statedFirst"]),
                step(order([(b,a) for a,b in f["hypothesis"]]),f["routineFirst"])])
            + '<p>A stated goal alone cannot establish its importance relative to another reason.</p>')
    if "shared" in row:
        s = row["shared"]
        g = s["run"]["forward"]
        body += ('<h3>'+e(s["change"]["detail"])+'</h3>'
            + interaction_table(["Extra route","Remaining comparisons","Result","Against the decision"],[
                (words(s["change"]["route"]),order(g["edges"]),outcome(g["source"]),PRIORITY_GRADE[s["run"]["grade"]])])
            + '<p class="note">A goal that both options can serve stops distinguishing them. This is a separate test of the assumed routes.</p>')
    body += (rule_source(*[("Priority",name) for name in
              ("collect","admissible","leaders","acyclic","resolve","witnesses","statedOverRoutine")])
             + details("Lean driver · priority comparison",lean_excerpt("studies/priority-transfer/Run.lean","trace"))
             + bar([("run-priority.html#result","Results for all 67 decisions")]))
    return section("Run 3 · Which reason takes priority?",body,"priority")


def priority_record(pages,results,effects,chains):
    def read(name):
        with (PRIORITY/(name+".psv")).open() as src:
            return {r["key"]:r for r in csv.DictReader(src,delimiter="|")}
    cases,selected,rejected = map(read,("cases","sample","review"))
    if (cases.keys()|rejected.keys()!=selected.keys() or
        set(results)!=cases.keys()|load(TRANSFER/"results.json").keys()):
        raise ValueError("Priority sample drift")
    index,earlier,new = [],[],[]
    for k,row in results.items():
        f = row["run"]["forward"]
        if k in cases:
            name = "case-priority-"+k+".html"
            c = cases[k]
            body,choice,menu = transfer_case(c,row["comparison"],row,effects[k],chains.get(k))
            pages[name] = (k+" · "+c["question"],body)
            index.append([link(name,k),link(name,c["question"]),e(menu),e(choice),
                          e(PRIORITY_GRADE[row["run"]["grade"]])])
        else:
            name = "case-transfer-"+k+".html"
        (new if k in cases else earlier).append([link(name+"#priority",k),
            e(PRIORITY_STATE[f["unranked"]["state"]]),e(PRIORITY_STATE[f["source"]["state"]]),
            e(PRIORITY_GRADE[row["run"]["grade"]])])
    title,current = pages["cases.html"]
    pages["cases.html"] = title,current+section("Priority · 10 additional decisions",
        bar([("run-priority.html","All 67 comparisons and exclusions")])
        + table(["ID","Problem","Menu","Recorded choice","With priorities"],index,stack=True),"priority")
    headers = ["Decision","Without priority","With source evidence","Compared with choice"]
    return (bar([("case-priority-Sagdkvu.html","Study time and calls"),("case-priority-Sa7kj8e.html","A warning at work"),
                 ("case-priority-Saw5k19.html","Someone else’s priority"),("case-transfer-Saiy2tk.html#priority","Friendship"),
                 ("case-priority-H106151.html","Time and income")])
        + '<h3>Ten additional decisions</h3>'+table(headers,new,stack=True)
        + details("24 exclusions from the priority search",interaction_table(["Source","Search","Status","Reason"],[
            (transfer_source(k),selected[k]["topic"],r["status"],r["reason"]) for k,r in rejected.items()]))
        + '<h3>57 earlier decisions</h3>'+table(headers,earlier,stack=True))


def transfer_case(row, out, priority, effects, chains):
    import verification
    k, grade = out["key"],out["result"]["grade"]
    req, tr = out["trial"],out["result"]["forward"]
    base, f = out["baseline"]["forward"],out["base"]["factors"]
    labels = {a:row[role] for a,role in out["roles"].items()}
    def actions(keys):
        return " or ".join(a+" · "+labels[a] for a in keys) or "No distinguishing path"
    observed = actions([req["observed"]])
    menu = "Both actions described" if row["menu"]=="explicit" else "Rival assumed"
    new = out["stage"]=="priority"
    study = "run-priority.html" if new else "run-transfer.html"
    group = ("cases.html#priority","10 new cases") if new else ("cases.html#transfer","All 57 cases")
    extra = [("#consequences","Later outcomes")] if chains is not None else []
    jumps = bar([group,("#factors","Evidence"),("#goals","Goal comparison"),("#verification","Library check"),("#attempts","Further tests"),("#properties","Task settings"),
                 *extra,("#priority","Compare reasons"),("#effectiveness","Test effects"),
                 ("#standards","Five principles"),("#challenge","Change a premise"),("#replay","Replay")])
    context = ('<div class="problem-return">'+link("#case","↑ Problem statement · "+k)+'</div>'
               +'<p class="option-key">'+e(" · ".join(a+" = "+labels[a] for a in labels))+'</p>')
    body = f"""<header class="lead case-brief" id="case">
        <div class="eyebrow">{e(transfer_source(k))} / {e("Priority search" if new else TRANSFER_GROUP[out["stage"]])}</div>
        <h1>{e(row["question"])}</h1>
        <div class="problem-panel" id="problem"><h2>Problem statement</h2>
        {problem_statement(row["situation"],observed,"" if row["after"]=="-" else row["after"],False)}
        <p class="note">{menu} · {e(actions(["A","B"]))}</p></div>{jumps}</header>"""
    signals = req["problem"]["evidence"]["signals"]
    def describe(xs):
        return " · ".join(words(s) for s in xs) or "None"
    body += section("Situation factors", context + '<p>'+e(row["basis"])+'</p>'
        + interaction_table(["Input","Value"],[("Source",transfer_source(k)),("Comparison",menu),
            ("Situation cues",describe(f["cues"])),("Stated ends",describe(f["stated"])),
            ("Signals for the five principles",describe(signals))])
        + interaction_table(["Action","Role in the test","Assumed routes"],[
            (actions([a["key"]]),"Focal act" if p["participates"] else "Alternative",describe(a["routes"]))
            for a,p in zip(f["options"],req["problem"]["plans"],strict=True)])
        + '<p class="note">The focal act is the opportunity or practice under test. The recorded answer and later outcomes are excluded from both calculations.</p>'
        + program_input(f) + details("Five principles input", code(json.dumps(req["problem"], indent=2))),"factors")
    body += section("Run 1 · What goals do the options serve?",context
        + interaction_table(["Rule input","Possible ends"],[(words(r),describe(ends)) for r,ends in base["routes"]])
        + interaction_table(["Supported end","Options kept"],[(words(g),actions(keys)) for g,keys in base["goals"]]
                            or [("No supported end distinguishes these options",actions(base["kept"]))])
        + '<p><strong>'+e(TRANSFER_FIT[out["baseline"]["fit"]])+'</strong> · '+e(actions(base["kept"]))+'</p>'
        + '<p class="note">CaseTrace matches reported cues and stated goals to available routes. A goal shared by both options cannot select either one.</p>'
        + rule_source(("Evidence","suggests"),("Evidence","serves"),("Evidence","predict"))
        + details("Lean driver · evidenceContrast",lean_excerpt("../../pages/CaseTrace.lean","evidenceContrast")),"goals")
    check = verification.record(k, f, base, dict(observed=req["observed"], fit=out["baseline"]["fit"]))
    body += verification.check_case(check)
    rows = [[PRINCIPLE[t["rule"]]+" · "+describe(t["basis"]),t["aim"]+". "+t["implication"],
             " ".join(t["assumptions"]),TEST_STATUS[t["status"]]+" · "+actions(t["kept"])] for t in tr["tests"]]
    body += section("Run 2 · Which principles apply?", context
        + (interaction_table(["Rule and clue","Reasoning","Conditions to check","Surviving options"],rows)
           if rows else '<p>No coded signal triggered a test for prior commitments, social influence, fairness, perceived cost or trust.</p>')
        + '<p><strong>'+e(TRANSFER_GRADE[grade])+'</strong> · '+e(actions(tr["directions"]))+'</p>'
        + '<p class="note">Each conditional path assumes its reason takes priority. Incomplete comparisons give no option credit. The goal comparison above is scored separately.</p>'
        + rule_source(("Standards","indicated"),("Standards","tests"),("Standards","comparePlans"),
                      ("Requirement","chooseByRequirement"),("Standards","directions"),("Standards","score")),"standards")
    body += section("Change one premise",context
        + (interaction_table(["Signal removed","Remaining directions"],[(words(s),actions(ds)) for s,ds in tr["without"]])
           if tr["without"] else '<p>No individual signal was available to remove.</p>')
        + interaction_table(["Hypothetical priority","Survivors"],[("Listed order",actions(tr["first"])),
            ("Reverse order",actions(tr["reverse"]))])
        + '<p>Lean applies each distinguishing reason to the surviving menu in turn. With no distinguishing reason both options survive. Different results across orders leave the actor’s priority unknown.</p>'
        + rule_source(("ChoiceRules","prioritizeAspects"))
        + '<p class="note">Both runs also passed controls for changed answers, reversed and renamed options, missing evidence and equal opportunities.</p>',"challenge")
    body += priority_run(priority,context,actions)
    body += effectiveness_run(effects,context,actions)
    if chains is not None:
        body += chain_run(effects,chains,context,actions)
    body += section("Replay this decision",context
        + (code("python3 lib/decision-principles/studies/consequences/chains.py --case "+k) if chains is not None else "")
        + code("python3 lib/decision-principles/studies/effectiveness/replay.py --case "+k)
        + details("Replay through run 3",code("python3 lib/decision-principles/studies/priority-transfer/priority.py --case "+k))
        + details("Priority inputs, assumptions and Lean trace",code(json.dumps(priority,indent=2)))
        + details("Exact inputs and both Lean traces",code(json.dumps(out,indent=2)))
        + bar([(study+"#result","Study results"),(study+"#lean","Lean code"),
               ("run-consequences.html#replay" if chains is not None else "run-effectiveness.html#replay","Full replay")]),"replay")
    return body,observed,menu


def transfer_rules(results):
    families = {"Prior commitments":["priorCommitment"], "Social influence":["advice","peerExample"],
                "Fairness":["fairness"], "Perceived cost":["perceivedCost"],
                "Trust requirements":["trustRequirement","trustThreshold"]}
    rows = []
    for label, rules in families.items():
        for source, name in [("H","HappyDB"),("S","Scruples")]:
            # Tally existing Lean rows. A case can supply more than one path.
            matches, rivals, incomplete = [], [], []
            for k,r in results.items():
                if k[0]!=source:
                    continue
                for t in r["result"]["forward"]["tests"]:
                    if t["rule"] not in rules or t["status"]=="sensitivity":
                        continue
                    if t["status"]=="incomplete" or len(t["kept"])!=1:
                        incomplete.append(k)
                    elif r["trial"]["observed"] in t["kept"]:
                        matches.append(k)
                    else:
                        rivals.append(k)
            def cell(keys):
                return (str(len(keys))+" · "+", ".join(link("case-transfer-"+k+".html#standards",k) for k in keys)
                        if keys else "0")
            rows.append([e(label),name,cell(matches),cell(rivals),cell(incomplete)])
    return ('<h3>Which principles had evidence in each source?</h3>'
            + '<p>Counts refer to Lean paths. One decision can have several paths. A zero across the row means there was no applicable test in this sample. Open a source ID to inspect the chain.</p>'
            + table(["Principle","Source","Kept the recorded choice","Kept the rival","Incomplete"],rows,stack=True))


def transfer_record(pages,priorities,effects,chains):
    def read(name):
        with (TRANSFER/(name+".psv")).open() as src:
            return {r["key"]:r for r in csv.DictReader(src,delimiter="|")}
    rows,results,stats = read("cases"),load(TRANSFER/"results.json"),load(TRANSFER/"counts.json")
    sample, rejected = read("sample") | read("extra"),read("review")
    if rows.keys()!=results.keys() or (rows.keys()|rejected.keys())!=sample.keys():
        raise ValueError("Transfer sample drift")
    index, omissions = [],[]
    for k,entry in sample.items():
        if k in rejected:
            omissions.append([transfer_source(k),entry["sample"],rejected[k]["status"],rejected[k]["reason"]])
            continue
        c,r = rows[k],results[k]
        body,choice,menu = transfer_case(c,r,priorities[k],effects[k],chains.get(k))
        name = "case-transfer-"+k+".html"
        pages[name] = (k+" · "+c["question"],body)
        index.append([link(name,k),link(name,c["question"]),e(menu),e(choice),
                      e(TRANSFER_FIT[r["baseline"]["fit"]]),e(TRANSFER_GRADE[r["result"]["grade"]])])
    grid = table(["ID","Problem","Menu","Recorded choice","Goals","Five principles"],index,stack=True)
    title, current = pages["cases.html"]
    pages["cases.html"] = title,current+section("Transfer · HappyDB and Scruples",
        bar([("run-transfer.html","Method and exclusions"),("case-transfer-Saiy2tk.html","Two conflicting reasons")])+grid,"transfer")
    totals = []
    for f,name in [("H","HappyDB"),("S","Scruples")]:
        for group in ("all","explicit","assumed",*TRANSFER_GROUP):
            s = stats[f][group]
            totals.append([name,TRANSFER_GROUP.get(group,group),s["n"],*[s["grade"].get(k,0) for k in TRANSFER_GRADE]])
    return ('<h3>What happens when a habit and a fairness rule disagree?</h3>'
        + bar([("case-transfer-Saiy2tk.html","One-sided friendship"),("case-transfer-H81255.html","Break a weekend routine"),
               ("case-transfer-H82998.html","Low price for a needed item"),("case-transfer-Sb3pcb4.html","Increase a meal contribution"),
               ("case-transfer-Sb4ut3x.html","Advice before a date"),("case-transfer-Satp2to.html","Wait for confirmation")])
        + interaction_table(["Source","Subset","Cases","Recorded only","Rival only","Both","Neither"],totals)
        + '<p>Subsets overlap. Explicit and assumed describe the alternatives. Hit and miss refer to the original search. The targeted and revised searches used additional development groups.</p>'
        + transfer_rules(results)
        + details("42 records outside scoring · reasons and source IDs",
                  interaction_table(["Source","Search","Status","Reason"],omissions))
        + '<h3>All 57 decisions</h3>'+grid)


RIVALS = STUDIES/"rival-motives"
AIMS = {"solitude":"Have time physically alone","avoidPerson":"Avoid the focal person or group",
        "recovery":"Take a break","obligation":"Keep an earlier agreement","contact":"Maintain contact",
        "company":"Be with the focal person or group","discreetExchange":"Converse without speaking across someone",
        "honesty":"Answer candidly"}
RIVAL_STATE = {"single":"One supported option","accessUnknown":"Access unconfirmed","blocked":"No free comparison",
               "conflict":"Supported reasons disagree","noContrast":"No supported distinction"}


def probe_table(pairs,probes,full=False):
    rows = []
    for pair in pairs:
        strong = pair["opposite"]
        weak = pair["oneSided"]
        chosen = strong[:1] if strong else weak[:2]
        if full:
            chosen = strong+weak
        for d in chosen:
            p = probes[d["probe"]]
            left,right = AIMS[pair["left"]],AIMS[pair["right"]]
            def options(keys):
                return " or ".join(keys)
            tells = []
            if d["onlyLeft"]:
                tells.append(options(d["onlyLeft"])+" rules out “"+right+"”")
            if d["onlyRight"]:
                tells.append(options(d["onlyRight"])+" rules out “"+left+"”")
            rows.append(("X · "+p["x"],"Y · "+p["y"],left+" → "+options(d["left"]),
                         right+" → "+options(d["right"]),". ".join(tells)))
    return (interaction_table(["Option X","Option Y","First motive","Second motive","What an answer could show"],rows)
            if rows else "<p>No distinguishing comparison in this set.</p>")


def rival_page(row,diag,probes):
    c = row["case"]
    k,source = c["key"],transfer_source(c["source"])
    trial,r = row["trial"],row["run"]
    f = r["forward"]
    a = f["analysis"]
    observed = trial["observed"]
    labels = {x:c[x.lower()] for x in "AB"}
    def actions(ids):
        return " or ".join(x+" · "+labels[x] for x in ids)
    def aims(ids):
        return " · ".join(AIMS[v] for v in ids) or "None"
    def display(v):
        return {True:"Yes",False:"No",None:"Unknown"}.get(v,words(str(v)))
    def report(finding):
        return RIVAL_STATE[finding["state"]]+" · "+actions(finding["kept"])
    def verdict(part,grade):
        return (report(part),PRIORITY_GRADE[grade],aims(part["contributing"]))
    menu = {"explicit":"Alternatives described","assumed":"Rival assumed","offer":"Invitation · attendance unverified"}[c["menu"]]
    context = ('<div class="problem-return">'+link("#case","↑ Problem statement · "+k)+'</div>'
               +'<p class="option-key">'+e(" · ".join(x+" = "+v for x,v in labels.items()))+'</p>')
    jumps = bar([("#inputs","Situation factors"),("#rivals","Rival motives"),("#result","Result"),
                 ("#distinguish","What would distinguish them?"),("#earlier","Earlier rules"),("#replay","Replay")])
    body = f"""<header class="lead case-brief" id="case">
        <div class="eyebrow">{e(source)} / {e(menu)}</div><h1>{e(c["question"])}</h1>
        <div class="problem-panel" id="problem"><h2>Problem statement</h2>
        {problem_statement(c["situation"],actions([observed]),"" if c["after"]=="-" else c["after"],False)}
        <p class="note">{e(actions(["A","B"]))}</p></div>{jumps}</header>"""
    plans = trial["problem"]["plans"]
    facts = [("available","Available"),("alone","Physically alone"),("focal","Focal person present"),
             ("pause","Can pause the activity"),("promise","Keeps the agreement"),("channel","Channel"),
             ("across","Speaks across someone"),("candid","Answers truthfully")]
    body += section("Situation factors",context+"<p>"+e(c["scope"])+"</p>"
        + interaction_table(["Feature","A","B"],[(title,*[display(p[key]) for p in plans]) for key,title in facts])
        + interaction_table(["Source detail","Timing or source","Clue"],[
            (v["detail"],words(v["basis"]),words(v["fact"])) for v in row["clues"]])
        + '<h3 id="program">Program input</h3>'
        + '<p class="note">Only reported reasons and context qualify as evidence. Lean ignores entries marked later or other. The scorer receives the choice separately.</p>'
        + code(json.dumps(trial["problem"], ensure_ascii=False, indent=2)), "inputs")
    predictions = []
    for prediction in a["predictions"]:
        support = " · ".join(words(x["fact"])+" ("+x["basis"]+")" for x in prediction["clues"]) or "No supporting clue"
        features = dict(prediction["features"])
        predictions.append((AIMS[prediction["aim"]],display(features["A"]),display(features["B"]),
                            " or ".join(prediction["kept"]),support))
    body += section("Which motives favor the same action?",context
        + '<p>Test one motive at a time assuming both actions are available. Each column shows whether the action meets that motive’s requirement. Unknowns can go either way.</p>'
        + interaction_table(["Motive","A","B","Kept","Evidence"],predictions)
        + interaction_table(["Action","All motives that would select it alone"],[
            (actions([key]),aims(ms)) for key,ms in f["sameChoice"]])
        + '<p class="note">A motive can predict an action without any evidence that the person held it.</p>'
        + rule_source(("RivalMotives","feature"),("RivalMotives","suggestsAim"),("RivalMotives","relevant"),
                      ("RivalMotives","predictAim"),("Motives","possibleWinners")),"rivals")
    body += section("Result with source evidence",context
        + interaction_table(["Test","Result","Against the record","Reasons that distinguish"],[
            ("Evidence and access",*verdict(a["evidence"],r["grade"])),
            ("Hide stated reasons",*verdict(a["contextOnly"],r["contextOnly"])),
            ("Assume both options available",*verdict(a["ifAvailable"],r["ifAvailable"]))])
        + '<p>No vote counting. Lean keeps both options if reasons disagree, no supported reason distinguishes them or access is uncertain.</p>'
        + details("Remove one clue at a time",interaction_table(["Removed","Remaining result"],[
            (v["detail"],report(without)) for v,(_,without) in zip(row["clues"],a["without"],strict=True)]))
        + rule_source(("RivalMotives","combine"),("RivalMotives","analyze")),"result")
    notes = ""
    if a["evidence"]["state"]=="accessUnknown":
        notes += "<p>First establish availability for "+e(actions([p["key"] for p in plans if p["available"] is None]))+".</p>"
    supported = {p["aim"] for p in a["predictions"] if p["clues"]}
    pending = [(AIMS[m],key," and ".join(x+" · "+display(v) for x,v in needs))
               for m,rows in f["needs"] if m in supported for key,needs in rows]
    if pending:
        notes += '<p>With both options available, these missing facts would make a supported motive decisive on its own.</p>'
        notes += interaction_table(["Motive","Would select","Missing answers to the requirement"],pending)
    overlap = [p for p in diag["pairs"] if any(p["left"] in ms and p["right"] in ms for _,ms in f["sameChoice"])]
    if overlap:
        notes += ('<h3>Follow-up choices for motives that agree here</h3>'
            + '<p>These are hypothetical tests. Only the two named motives are compared. “X or Y” means both responses fit.</p>'
            + probe_table(overlap,probes))
    if not notes:
        notes = '<p>No pair of the tested motives selects the same action alone. See the shared comparisons for other situations.</p>'
    body += section("What would distinguish them?",context+notes
        + bar([("run-rivals.html#probes","All hypothetical comparisons"),("run-follow.html#audit","Check for real follow-ups")])
        + rule_source(("RivalMotives","missingFeatures"),("RivalMotives","contrast"),("RivalMotives","distinguish")),"distinguish")
    g = row["goals"]
    body += section("Earlier goal and channel rules",context
        + interaction_table(["Earlier goal","Kept"],[(words(name),actions(ids)) for name,ids in g["forward"]["goals"]]
                            or [("No supported goal",actions(g["forward"]["kept"]))])
        + '<p>Goal comparison · '+e(TRANSFER_FIT[g["fit"]])+'</p>'
        + interaction_table(["Channel priority","Possible","Survives every completion"],[
            (words(x["priority"]),actions(x["possible"]),actions(x["guaranteed"]) or "Neither")
            for x in row["channel"]["after"]["results"] if x["priority"] in ("contact","presence")])
        + '<p class="note">The earlier presence test reads the communication channel. A message alone leaves physical company unspecified in the new test. The goal comparison assumes access.</p>'
        + rule_source(("Interaction","offers"),("Interaction","compareOptions"),("Evidence","predict")),"earlier")
    body += section("Replay this decision",context
        + code("python3 lib/decision-principles/studies/rival-motives/replay.py --case "+k)
        + details("Exact inputs and Lean traces",code(json.dumps(row,indent=2)))
        + bar([("run-rivals.html#result","All results"),("run-rivals.html#lean","Lean code"),
               ("run-rivals.html#replay","Replay study"),("cases.html#rivals","Other cases")]),"replay")
    return body


def rival_record(pages):
    data,diag = load(RIVALS/"results.json"),load(RIVALS/"diagnostics.json")
    with (RIVALS/"probes.psv").open() as f:
        probes = {r["id"]:r for r in csv.DictReader(f,delimiter="|")}
    index = []
    for k,r in data.items():
        name = "case-rivals-"+k+".html"
        pages[name] = (k+" · "+r["case"]["question"],rival_page(r,diag,probes))
        result = r["run"]
        index.append([link(name,k),link(name,r["case"]["question"]),e(r["case"][r["trial"]["observed"].lower()]),
            e(RIVAL_STATE[result["forward"]["analysis"]["evidence"]["state"]]),
            e(PRIORITY_GRADE[result["grade"]]),e(PRIORITY_GRADE[result["contextOnly"]])])
    grid = table(["ID","Problem","Decision","Source evidence","Compared with decision","Hide stated reasons"],index,stack=True)
    title,current = pages["cases.html"]
    pages["cases.html"] = title,current+section("Rival motives · 13 decisions",
        bar([("run-rivals.html","Method and results"),("run-rivals.html#probes","Follow-up choices")])+grid,"rivals")
    core = ["solitude","avoidPerson","recovery","obligation"]
    matrix = []
    for key,items in diag["matrix"]:
        p = probes[key]
        matrix.append([p["x"],p["y"],*[" or ".join(dict(items)[a]) for a in core]])
    return (bar([("case-rivals-H122244.html","Holiday alone"),("case-rivals-Saudzqv.html","A separate room"),
                 ("case-rivals-S9y2das.html","A break from friendly company"),("case-rivals-Saav0l0.html","A promise and a party"),
                 ("case-rivals-Saxm5jc.html","Texting while together")])
        + '<h3 id="probes">Can a different choice separate the motives?</h3>'
        + '<p>These are hypothetical alternatives. In the first row all four motives select X. The other rows change the situation. Each column assumes just one motive. No answer was collected.</p>'
        + interaction_table(["X","Y","Solitude","Avoid one person","Take a break","Keep a promise"],matrix)
        + '<h3>What an answer could rule out</h3><p>Five pairs give opposite predictions in at least one test. Solitude and avoiding a person overlap. Accepting a welcome visitor rules out a strict preference for solitude in that comparison. Declining the visit fits both motives.</p>'
        + probe_table(diag["core"],probes)
        + details("Lean theorem · being alone implies separation",lean_excerpt("DecisionPrinciples/RivalMotives.lean","solitudeImpliesSeparation"))
        + '<h3>All 13 decisions</h3>'+grid
        + details("HappyDB exclusions",interaction_table(["ID","Reason"],pdata("rival-motives","review.psv")[1:]))
        + details("All comparison outputs",code(json.dumps(diag,indent=2))))


FOLLOW = STUDIES/"follow-through"
FOLLOW_AIMS = AIMS | {"obligation":"Keep a prior commitment","skipEvent":"Skip the proposed social activity","stayIn":"Avoid going out"}
SCOPE = {"initiative":"Later contact initiated by the writer","accessUnknown":"What if both actions were available?", "revision":"What if reconsidering counted twice?",
         "newChoice":"Two recorded choices"}


def sequence_replay(arg, row):
    return section("Replay this sequence",
        code("python3 lib/decision-principles/studies/follow-through/follow.py "+arg)
        + details("Exact inputs, answers and Lean traces",code(json.dumps(row,indent=2)))
        + bar([("#case","Problem statement"),("run-follow.html#result","Study results"),
               ("run-follow.html#lean","Lean source"),("run-follow.html#replay","Replay study")]),"replay")


def follow_page(row):
    c,clue,episodes = row["case"],row["clue"],row["rounds"]
    answers,run = row["request"]["answers"],row["result"]
    strict,broad = run["strict"],run["includingTies"]
    supported = episodes[0]["forward"]["supported"]
    def names(ids):
        return " · ".join(FOLLOW_AIMS[key] for key in ids) or "None"
    def show(value):
        return {None:"Unknown",True:"Yes",False:"No"}.get(value,words(str(value)))
    def prediction(i):
        return {p["rule"]:p["kept"] for p in episodes[i]["forward"]["menu"]["predictions"]}
    def menu(i):
        return {p["id"]:p["action"] for p in episodes[i]["options"]}
    def action(i):
        return answers[i]+" · "+menu(i)[answers[i]]
    jumps = bar([("#inputs","Situation factors"),("#rules","Rules"),("#result","Reasoning and result"),
                 ("#earlier","Earlier rules"),("#replay","Replay")])
    back = '<div class="problem-return">'+link("#case","↑ Problem statement · "+c["key"])+'</div>'
    body = f"""<header class="lead case-brief" id="case">
        <div class="eyebrow">{e(transfer_source(c["key"]))} / {e(SCOPE[row["kind"]])}</div><h1>{e(c["question"])}</h1>
        <div class="problem-panel" id="problem"><h2>Problem statement</h2>
        {problem_statement(c["situation"],action(0),c["next"]+" Later choice · "+action(1),False)}</div>{jumps}</header>"""
    fields = [("available","Available"),("alone","Physically alone"),("focal","With the focal people"),
              ("pause","Can take a break"),("promise","Keeps the commitment"),("channel","Contact channel"),
              ("social","Takes part in this activity"),("outing","Goes out")]
    inputs = back+"<p>"+e(c["scope"])+"</p>"
    keys = ""
    for i,ep in enumerate(episodes):
        key = '<p class="option-key">'+e(("First" if not i else "Later")+" · "+
            " · ".join(a+" = "+b for a,b in menu(i).items()))+"</p>"
        keys += key
        inputs += key+interaction_table(["Feature",*menu(i)],[
            (title,*[show(p[f]) for p in ep["input"]["plans"]]) for f,title in fields])
    body += section("Situation factors",inputs
        + "<p>Speaking across someone and truthfulness are unknown for every action.</p>"
        + interaction_table(["Earlier evidence","Basis","Clue"],[
            (clue["detail"],words(clue["basis"]),words(clue["fact"]))])
        + '<aside class="limit">'+e(c["limit"])+'</aside>'
        + '<h3 id="program">Program inputs in decision order</h3>'
        + '<p class="note">Each line goes to Lean separately. Both forecasts are made before scoring either choice.</p>'
        + code("\n".join(json.dumps(ep["input"], ensure_ascii=False) for ep in episodes)), "inputs")
    first,later = prediction(0),prediction(1)
    tests = []
    for rule,name in FOLLOW_AIMS.items():
        if rule in strict["initial"]:
            status = "Selected the first action alone"
        elif rule in broad["initial"]:
            status = "Allowed the first action in a tie"
        else:
            status = "Excluded the first action"
        tests.append((name,"Yes" if rule in supported else "No"," or ".join(first[rule]),status,
                      " or ".join(later[rule]),"Fits" if answers[1] in later[rule] else "Contradicts"))
    body += section("What each rule predicts",back+keys
        + '<p>Rules suggested by the earlier clue · '+e(names(supported))+'</p>'
        + '<p>Read each row as a separate priority. Keep every action that could be best given the unknowns. The last two columns show each rule in isolation, even if the first choice excluded it.</p>'
        + interaction_table(["Priority","Earlier clue","First prediction","First check · "+answers[0],
                             "Later prediction","Later check · "+answers[1]],tests)
        + rule_source(("RivalMotives","suggestsAim"),("RivalMotives","feature"),("RivalMotives","predictAim"),
                      ("Motives","possibleWinners"),("FollowThrough","socialMenu")),"rules")
    step = strict["steps"][0]
    label = "Counted" if run["comparable"] else "What if only"
    supported_fit = [r for r in supported if r in run["creditedRemaining"]]
    body += section("Reasoning and result",back+keys
        + "<p>Assume the same priority governs both decisions. Start with rules that selected "+e(action(0))+
          " alone. Compare their forecasts with "+e(action(1))+".</p>"
        + interaction_table(["Step","Rules"],[
            ("1 · Picked the first action alone",names(strict["initial"])),
            ("2 · Also had an earlier clue",names([r for r in supported if r in strict["initial"]])),
            ("3 · Later answer conflicts with the forecast · "+label,names(step["removed"])),
            ("4 · Remain after applying the access and scope checks",names(run["creditedRemaining"])),
            ("5 · Remaining rules with an earlier clue",names(supported_fit))])
        + "<p>"+e(c["limit"])+"</p>"
        + ("<p>This comparison cannot eliminate any rule. The conditional result assumes both choices qualify.</p>"
           if not run["comparable"] else
           "<p>Each remaining rule fits both answers. The evidence can still leave the motive uncertain.</p>"
           if strict["finalRules"] else "<p>No single rule that picked the first action alone fits both choices. The earlier clue can still matter.</p>")
        + "<h3>What if we admit ties on the first choice?</h3>"
        + interaction_table(["Test","Both answers allowed","Of those, with an earlier clue"],[
            (label,names(broad["finalRules"]),names([r for r in supported if r in broad["finalRules"]]))])
        + "<p>A tie leaves alternatives open. A rule that allows every action makes no distinction.</p>"
        + rule_source(("FollowThrough","nominate"),("FollowThrough","update"),("FollowThrough","noReturn")),"result")
    earlier = []
    for i,ep in enumerate(episodes,1):
        for pair in ep["baseline"]:
            v = pair["forward"]
            routes = ["%s · %s"%(p["key"],", ".join(map(words,p["routes"]))) for p in pair["input"]["options"]]
            earlier.append((i,*routes,", ".join(words(g) for g,_ in v["goals"]) or "None",v["state"]," or ".join(v["kept"])))
    body += section("Earlier goal rules",back+keys+
        "<p>CaseTrace compares two actions at a time using the same initial cues in both rounds. These comparisons assume access and stay separate from the full choice sets.</p>"
        + interaction_table(["Round","Route","Rival route","Goals","State","Kept"],earlier)
        + details("Lean comparison",lean_excerpt("../../pages/CaseTrace.lean","evidenceContrast")),"earlier")
    return body+sequence_replay("--case "+c["key"],row)


def time_offer(r):
    def offer(pair):
        amount,t = pair
        return ("Pay $" if amount.startswith("-") else "Receive $")+amount.lstrip("-")+[" now"," in a year"," in two years"][t]
    return "L · "+offer(r["inputs"]["left"])+" / R · "+offer(r["inputs"]["right"])


def time_sequence(pid,row):
    rounds = row["rounds"]
    run = row["result"]["strict"]
    def rules(ids):
        return ", ".join(map(words,ids)) or "None"
    body = f"""<header class="lead case-brief" id="case">
        <div class="eyebrow">Psych-101 / Ruggeri / participant {e(pid)} / source line {rounds[0]["line"]}</div>
        <h1>Can one timing rule explain these {len(rounds)} choices?</h1>
        <div class="problem-panel" id="problem"><h2>Problem statement</h2>
        {problem_statement("First offer · "+time_offer(rounds[0]),rounds[0]["actual"],
            "Next offer · "+time_offer(rounds[1])+". Chose "+rounds[1]["actual"]+".",False)}</div>
        {bar([("#program","Program inputs"),("#sequence","Every decision"),("#scores","Scores and keys"),("#replay","Replay")])}</header>"""
    body += section("Program inputs in decision order",
        '<p>Each line gives the two offers for a trial. Each pair contains a signed amount and the delay in years. '
        'The scorer receives the recorded choices separately.</p>'
        + code("\n".join(json.dumps(r["inputs"]) for r in rounds)), "program")
    steps = []
    tests = []
    for i,r in enumerate(rounds):
        step = run["steps"][i-1] if i else None
        preds = step["predictions"] if i else row["request"]["menus"][0]["predictions"]
        kept = step["remaining"] if i else run["initial"]
        removed = step["removed"] if i else [p["rule"] for p in preds if p["rule"] not in kept]
        if step and step["separates"]:
            tests.append("Rivals disagree at trial "+str(r["trial"])+".")
        if step and len(step["before"])==1 and not any(t.startswith("First test") for t in tests):
            tests.append("First test of the sole survivor at trial "+str(r["trial"])+" · "+
                         words(step["before"][0])+" predicts "+" or ".join(preds[0]["kept"])+
                         ". Recorded "+r["actual"]+". The position baseline predicts L.")
        steps.append((r["trial"],time_offer(r),
            " · ".join(words(p["rule"])+" → "+" or ".join(p["kept"]) for p in preds) or "None",
            r["actual"],rules(removed),rules(kept)))
    body += section("Every decision in order",
        "<p>Compare the left (L) and right (R) offers. Keep the rules that uniquely picked the first answer, then remove a rule only when it excludes the next answer. Once the list is empty it stays empty. Trial numbers skip wording the original parser could not read.</p>"
        + interaction_table(["Trial","Options","Forecast before answer","Chose","Removed","Remaining"],steps)
        + "<h3>Result</h3><p>"+e(" ".join(tests))+"</p><p>Rules fitting the full sequence · "+e(rules(run["finalRules"]))+"</p>","sequence")
    body += section("How Lean scores the offers",
        "<p>Receipts are positive and payments negative. The higher score wins. Undiscounted uses face value. Exponential keeps 90% per year. Hyperbolic divides by 1 plus years divided by 9. Present bias applies an extra factor of 0.8 to any future exponential score. The panels show all rules even after elimination.</p>"
        + rule_source(("Foundations/Choice","exponential"),("Foundations/Choice","hyperbolic"),
                      ("Foundations/Choice","presentBias"),("FollowThrough","update"))
        + "".join(psych_card("Trial "+str(r["trial"]),r) for r in rounds),"scores")
    return body+sequence_replay("--person "+pid,row)


def follow_record(pages):
    pairs = load(FOLLOW/"social.json")
    with gzip.open(FOLLOW/"timing.json.gz","rt") as f:
        people = json.load(f)
    index = []
    for key,row in pairs.items():
        name = "case-follow-"+key+".html"
        c = row["case"]
        pages[name] = (key+" · "+c["question"],follow_page(row))
        chosen = [next(p["action"] for p in ep["options"] if p["id"]==answer)
                  for ep,answer in zip(row["rounds"],row["request"]["answers"])]
        trace = row["result"]["strict"]
        end = str(len(trace["finalRules"])) if row["result"]["comparable"] else "Unscored"
        index.append([link(name,key),link(name,c["question"]),*map(e,chosen),e(SCOPE[row["kind"]]),
                      str(len(trace["initial"])),end])
    grid = table(["ID","Problem","First decision","Later decision","Comparison","Initial rules","Remaining"],index,stack=True)
    title,current = pages["cases.html"]
    pages["cases.html"] = title,current+section("Follow-up choices · 8 accounts",
        bar([("run-follow.html","Study results"),("run-follow.html#timing","183 timing sequences")])+grid,"follow")
    rows = []
    for pid,row in people.items():
        name = "sequence-time-"+pid+".html"
        pages[name] = ("Timing choices · "+pid,time_sequence(pid,row))
        run = row["result"]["strict"]
        steps = list(zip(row["rounds"][1:],run["steps"]))
        split = next((r["trial"] for r,s in steps if s["separates"]),"—")
        single = next((str(r["trial"])+" · "+("miss" if s["removed"] else "match")
                       for r,s in steps if len(s["before"])==1),"—")
        rows.append([link(name,pid),str(len(row["rounds"])),str(len(run["initial"])),str(split),single,
                     e(", ".join(map(words,run["finalRules"])) or "None")])
    audit = [[link("case-rivals-"+k+".html",k) if "case-rivals-"+k+".html" in pages else e(k),e(status),e(reason)]
             for k,status,reason in pdata("follow-through","audit.psv")[1:]]
    return (bar([("case-follow-Sak03jb.html","Two invitations"),("case-follow-Sa5f5qa.html","A shorter visit"),
                 ("sequence-time-100.html","Watch a rule fail"),("sequence-time-121.html","A surviving rule")])
        + '<h3>Social decisions</h3><p>Each count starts with rules that picked the first action alone. A rule can match without any clue supporting it. No two surviving rules made mutually exclusive forecasts on the six later menus. If we require a renewed offer or request, the writer who called a friend drops out. Three of the remaining five lose every initial rule and two keep several.</p>'+grid
        + '<h3 id="audit">Why the earlier examples could not settle this</h3>'
        + table(["Source","Issue","Reason to exclude"],audit,stack=True)
        + '<h3 id="timing">Timing decisions · 183 participants</h3>'
        + '<p>129 began with several rules. The first offer that separated them left one rule for 106 people and two for 23. Another 54 began with one. On the next choice after a single rule remained, it picked R every time. Always choosing L came from 659 left choices in 1,015 development trials. Offer order matters here.</p>'
        + interaction_table(["Test","Matches","Total"],[("Next choice after a split left one rule",27,106),
            ("Next choice after one rule remained, including the first trial’s sole survivors",45,160),
            ("Always L on those same choices",115,160)])
        + '<p>156 participants eventually contradicted a sole remaining rule. The complete sequences left one rule for four people and two for two. In a separate check added afterward, 57 of 170 people with repeated offers chose different sides at least once on identical amount and delay pairs.</p>'
        + '<p>Choose a participant to see every decision, score and elimination. A dash means that step never occurred.</p>'
        + table(["Participant","Choices","Initial rules","First split trial","First sole rule test","Final rules"],rows,stack=True))


def generate():
    import properties
    import repair
    import verification
    from narrative import narrative_record
    from narrative_review import pilot_checks, review_record
    from pfg_trace import conversations
    pages = casebook()
    pages["plan.html"] = ("Knowledge library plan",roadmap())
    pages["guide.html"] = ("Read a run",guide())
    pages["verification.html"] = ("Verify the reasoning library",verification.page())
    pages["repair.html"] = ("Revisit missed decisions",repair.page())
    pages["properties.html"] = ("How does the task change the decision?",properties.page())
    attached = records(pages)
    from narrativegraph import record as narrativegraph_record
    attached["narrativegraph"] = narrativegraph_record(pages)
    attached["properties"] = bar([("properties.html","Change one setting"), ("properties.html#examples","New tasks"),
        ("case-pfg-15830.html#properties", "A planned investigation"),
        ("case-transfer-H48795.html#properties", "A relationship")])
    attached["repair"] = bar([("repair.html", "Compare the strategies"), ("repair.html#cases", "Find a case"),
        ("case-pfg-15830.html#attempts", "A current investigation"),
        ("case-pfg-18784.html#attempts", "A general practice")])
    attached["verification"] = bar([("verification.html", "Compare the six datasets"),
        ("verification.html#review", "Inspect each mismatch"), ("case-pfg-15830.html", "Follow the conversation"),
        ("case-pfg-18538.html#evidence-check", "Change only the input"),
        ("case-transfer-Saweiox.html#verification", "A lost match"),
        ("case-pfg-14433.html#verification", "A new mismatch")])
    attached["interaction"] = interaction_record()
    study = load(STUDIES/"persuasion-reconstruction/results.json")
    with (STUDIES/"persuasion-reconstruction/gaps.psv").open() as source:
        for row in csv.DictReader(source,delimiter="|"):
            study[row["root"]]["review"] = row
    attached["abduction"] = reconstruction_record(study)
    attached["standards"] = principle_cases(study)
    readings = conversations()
    if not readings.keys() <= study.keys():
        raise ValueError("No reconstruction for a selected transcript")
    attached["persuasion"] = donation_cases(pages,study,conversations=readings)
    attached["persuasion50"] = donation_cases(pages,study,True,conversations=readings)
    attached["persuasionfinal"] = donation_cases(pages,study,True,True,conversations=readings)
    priorities = load(PRIORITY/"results.json")
    effects = load(EFFECTS/"results.json")
    chains = load(CHAINS/"results.json")
    attached["consequences"] = chain_record(chains,effects,priorities)
    attached["transfer"] = transfer_record(pages,priorities,effects,chains)
    attached["priority"] = priority_record(pages,priorities,effects,chains)
    attached["effectiveness"] = effectiveness_record(effects,priorities)
    attached["rivals"] = rival_record(pages)
    attached["follow"] = follow_record(pages)
    attached["narrative"] = narrative_record(pages,pilot_checks())
    attached["review"] = review_record(pages)
    title, body = pages["cases.html"]
    pages["cases.html"] = (title, case_header(case_count(pages)) + body)
    for name, guide_data in GUIDES.items():
        pages[f"run-{name}.html"] = (guide_data["name"],runner(name,guide_data,attached[name]))
    return pages
