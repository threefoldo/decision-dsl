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
    stats = load(STUDIES / "gaps-100/counts.json")
    m = load(STUDIES / "motives-100/counts.json")
    return intro(f"DecisionDSL   /   Library {VERSION}   /   Lean 4", "Why did they choose that?",
        "We turn a person’s situation, options and possible reasons into a small program. Lean checks what follows from those assumptions. We change one assumption at a time to find where the explanation stops.",
        '<div class="actions"><a class="button" href="case-78836.html">Follow one decision →</a>'
        '<a href="experiments.html">Browse all experiments</a></div>') + kpis([
            ("skl", "Cases reviewed", sum(stats["decisions"].values()), "80 personal accounts and 20 editorial decisions"),
            ("prc", "Two distinct clues", m["supported_by_basis"]["additional"], "For a goal and a deeper motive in the same account"),
            ("art", "Recurring hypotheses", stats["flagged"], "Found by testing additional reasons on tied options"),
            ("warn", "Survived the rival test", stats["matched_after_change"], "Of six apparent matches in two replay decisions")]) + """
    <section><h2>What changed in the last run?</h2>
      <div class="feature"><div><div class="eyebrow">HappyDB · 83209</div>
      <h3>Why go to the beach for sunrise?</h3>
      <p>The person wanted to see the sunrise. That explains getting up early. It leaves a question about the location.</p>
      <p>We introduced a nearby hill as a test. At first only the beach was coded as enjoyable. Four explanations picked the beach. Giving the hill the same benefit removed all four advantages.</p>
      <a href="case-83209.html">Inspect the inputs and predictions →</a></div>
      <ol class="flowlist"><li><strong>What the person said</strong>See the sunrise.</li>
      <li><strong>What that rules out</strong>Going later, after sunrise.</li>
      <li><strong>What still fits</strong>The beach and the hill.</li>
      <li><strong>What to ask next</strong>What did this beach offer that the hill could not?</li></ol></div>
    </section>
    <section><h2>What the project can do now</h2>
      <div class="card-grid">
      <article class="card"><div class="eyebrow">Working</div><h3>Check a reasoning chain</h3>
      <p>The same Lean functions compare possible actions, keep ties and test rival reasons. The case reader runs on coded study inputs without a model call.</p>
      <a href="run-coffee.html">See the coffee example →</a></article>
      <article class="card"><div class="eyebrow">Open problem</div><h3>Describe both options fairly</h3>
      <p>A missing benefit can make a weak explanation look decisive. All six replay matches relied on such omissions. No new behavioral rule passed the check.</p>
      <a href="run-gaps.html">Read the gap experiment →</a></article>
      <article class="card"><div class="eyebrow">Proposed next step</div><h3>Build everyday knowledge</h3>
      <p>Start with what people can do together in person or remotely. Keep what an option offers separate from how much someone values it.</p>
      <a href="plan.html">See the development plan →</a></article>
      </div></section>
      <p class="note">The three latest studies revisit the same 100 cases. Their totals answer different questions and cannot be added together. The archive below preserves the earlier Racket work.</p>
    """


def study_index():
    groups = defaultdict(list)
    for key, g in GUIDES.items():
        groups[g["group"]].append(f"""<a class="study-card" href="run-{key}.html">
        <span class="eyebrow">{e(g['tag'])}</span><h3>{e(g['name'])}</h3>
        <p>{e(g['finding'])}</p><span class="tail">Read the run →</span></a>""")
    return intro("Experiment guide", "From question to result",
        "Pick a study to see what went in, what Lean computed, how the answer was checked and what remains uncertain. Several studies share the same cases.",
        bar([("cases.html", "Browse the 100 cases"), ("guide.html", "How to read Lean"),
             ("#legacy", "Earlier Racket runs")])) + "".join(
        section(group, '<div class="card-grid">' + "".join(cards) + "</div>") for group, cards in groups.items())


def runner(key, g, record):
    links = [("experiments.html", "All experiments"), ("#lean", "Lean code"),
             ("#result", "Result"), ("#replay", "Reproduce")]
    if key in {"reconstruction", "motives", "gaps"}:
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
        + code(command) + ('<p class="note">The Python replay runs Lean and compares all traces with the saved results. No model calls are needed.</p>' if key == "narrativegraph" else '<p class="note">Ruby study commands compare generated files with saved results. They reuse recorded model replies. The study record includes source and setup notes.</p>')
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


def case_inputs(case, source):
    f = case["request"]["factors"]
    origin = "Source" if case["origin"] == "passage" else "Test assumption"
    input_rows = [("Situation cues", fmt(f["cues"]), "Source coding"),
                  ("Stated goals", fmt(f["stated"]), "Source coding"),
                  ("Motive signal", words(f["signal"]), words(f["basis"])),
                  ("Competing priority", case["pressure"], origin)]
    menu = []
    for opt in f["options"]:
        key = opt["key"]
        kind = "Recorded" if key == "A" else "Named" if key == "B" and not case["proposed"] else "Hypothetical"
        menu.append((key, case["labels"][key], kind, fmt(opt["routes"]),
                     {True:"Yes", False:"No", None:"Unknown"}[opt["pressure"]]))
    return section("Situation factors", tabulate(["Input", "Value", "Basis"], input_rows)
        + tabulate(["Key", "Action", "Source"], [r[:3] for r in menu])
        + tabulate(["Key", "Possible means", "Meets competing priority?"], [(r[0], *r[3:]) for r in menu])
        + '<p class="note">Study coding · all listed options assumed feasible · A is the recorded choice · + means multiple options survive.</p>'
        + details("Input sources and exact Lean request", source
            + code(json.dumps(case["request"], indent=2, ensure_ascii=False))), "inputs")


def run_footer(key):
    return bar([(f"run-{key}.html#lean", "Original study code"),
                (f"run-{key}.html#replay", "Original study replay"), ("#runs", "All runs")])


def leading_results(record):
    return " · ".join(words(r["goal"]) + " → " + kept(r["prediction"])
                      for r in record["readings"] if r["goal"] in record["leaders"]) or "No credited goal"


def goal_run(f, out):
    mappings = [("suggests", cue, fmt(ends)) for cue, ends in zip(f["cues"], out["suggests"], strict=True)]
    mappings += [("serves", x["route"], fmt(x["ends"])) for x in out["serves"]]
    result = '<h3>1 · Rules applied to the inputs</h3>' + tabulate(
        ["Lean rule", "Input", "Possible goals"], mappings)
    result += rule_source(("Evidence","suggests"), ("Evidence","serves"), ("Evidence","hypotheses"),
        ("Evidence","predict"), ("Reconstruction","assess"), ("Evidence","credit"),
        ("Evidence","explain"), ("Evidence","leading"))
    for step, (key, menu) in enumerate([("pair","A, B"), ("full","A, B, C")][:len(f["options"])-1], 2):
        record = out[key]
        result += f'<h3>{step} · Compare {menu}</h3>'
        result += tabulate(["Goal", "predict", "Fit to A", "Credit"],
              [(words(r["goal"]), kept(r["prediction"]), words(r["fit"]), words(r["grade"]))
               for r in record["readings"]])
        result += f'<aside><strong>Result · leading goals</strong> {e(leading_results(record))}</aside>'
    return section("Run 1 · Which goals fit the choice?", result + run_footer("reconstruction"), "reconstruction")


def motive_run(f, out):
    result = tabulate(["Lean rule", "Input", "Output"], [
        ("suggestsMotive", f["signal"], fmt(out["suggestsMotive"])),
        ("Clue.candidates", f["basis"], fmt(out["candidates"]))])
    result += rule_source(("Motives","suggestsMotive"), ("Motives","Clue.candidates"),
        ("Motives","possibleMotives"), ("Motives","paths"), ("Motives","support"),
        ("Motives","comparePriorities"), ("Motives","throughEnds"), ("Motives","replay"))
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
    return section("Run 2 · What changes when priorities compete?", result + run_footer("motives"), "motives")


def gap_run(out):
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
        result + run_footer("gaps"), "gaps")


def casebook():
    cases = list(case_runs.cases())
    ids = [c["request"]["factors"]["source"] for c in cases]
    questions = case_runs.records(HERE / "problems.psv")
    if questions.keys() != set(ids) or len(ids) != 100:
        raise ValueError("Case questions and study IDs differ")
    outputs = case_runs.run(c["request"] for c in cases)
    index, pages = [], {}
    for i, (case, out) in enumerate(zip(cases, outputs, strict=True)):
        ident = out["source"]
        problem, situation, decision, after, discussion = questions[ident]
        if not problem.endswith("?"):
            raise ValueError(f"Missing problem for {ident}")
        f = case["request"]["factors"]
        personal = len(ident) == 5
        sample = "HappyDB" if personal else "Wikipedia"
        source = ("https://github.com/megagonlabs/HappyDB/blob/b9e529e1e639db96871b6fa3250bf8664ba1ff85/happydb/data/original_hm.csv"
                  if personal else "https://convokit.cornell.edu/documentation/wiki-articles-for-deletion-corpus.html")
        references = (f'<p>{link(source, sample)} · {"hmid" if personal else "utterance ID"} {ident}</p>'
            + '<p>Reviewer-coded inputs · reconstruction-100/cases.psv · motives-100/context.psv'
            + (' · reconstruction-100/challenges.psv' if "C" in case["labels"] else '') + '</p>')
        pair, full = out["pair"], out["full"]
        grade = next((r["grade"] for r in pair["readings"] if r["goal"] in pair["leaders"]), "open")
        state = " · ".join((words(s["objective"]) + " → " if s["objective"] else "") + words(s["state"]) for s in out["gaps"])
        index.append((link(f"case-{ident}.html",ident),link(f"case-{ident}.html",problem)
                      + f'<br>{e(case["labels"]["A"])}',e(fmt(pair["leaders"])),e(grade),e(state)))
        body = f"""<header class="lead case-brief" id="case">
          <div class="eyebrow">{sample} / {ident} · The problem</div><h1>{e(problem)}</h1>
          <div class="problem-panel"><h2>Problem statement</h2>{problem_statement(situation, decision, after, discussion)}</div>
          {bar([("cases.html","All cases"),("#inputs","Situation factors"),("#runs","Lean runs"),("#replay","Replay"),("guide.html","Read the results")])}
        </header>"""
        body += case_inputs(case, references)
        goals = "A, B · " + leading_results(pair)
        if "C" in case["labels"]:
            goals += " | A, B, C · " + leading_results(full)
        priorities = " · ".join(" / ".join(kept(v["kept"]) for v in scores) for scores in out["comparisons"])
        body += section(f"Lean runs · library {VERSION}", table(["Run", "Rule", "Result"], [
            (link("#reconstruction", "1 · Goals"), "explain → leading", e(goals)),
            (link("#motives","2 · Priorities"), "replay → comparePriorities", e(priorities or "No eligible motive")),
            (link("#gaps","3 · Alternatives"), "discover → check", e(state))])
            + '<p class="note">Run 2 order · motive alone / motive first / competing priority first. Run 3 uses library paths only. Model proposals and critiques are excluded.</p>', "runs")
        body += goal_run(f, out) + motive_run(f, out) + gap_run(out)
        body += section("Replay this case", code(f"python3 pages/case_runs.py {ident} --input\npython3 pages/case_runs.py {ident}")
                 + details("Shared Lean driver · pages/CaseTrace.lean", code((HERE/"CaseTrace.lean").read_text()))
                 + details("Exact Lean output", code(json.dumps(out, ensure_ascii=False, indent=2))), "replay")
        nearby = [("cases.html","Back to the index")]
        if i:
            nearby.insert(0,(f"case-{ids[i-1]}.html", "← Previous"))
        if i+1 < len(ids):
            nearby.append((f"case-{ids[i+1]}.html","Next case →"))
        pages[f"case-{ident}.html"] = (f"{ident} · {problem}", body + bar(nearby))
    body = intro("Decision records", "Follow one of 100 decisions",
        "Open a problem to inspect the coded inputs, shared Lean rules, intermediate choices and results.",
        bar([("#narrativegraph","139 NarrativeGraph episodes"),("case-78836.html","Easter drive"),("case-83209.html","Sunrise"),("case-75443.html","Singing"),("#wiki","Wikipedia")]))
    head = ["ID","Problem and recorded action","Run 1 · goals","Basis","Run 3 · state"]
    for title,sample,anchor in [("Personal decisions · HappyDB",index[:80],"personal"),("Editorial recommendations · Wikipedia",index[80:],"wiki")]:
        body += section(title,table(head,sample),anchor)
    pages["cases.html"] = ("Case index", body)
    return pages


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
        result[key] += bar([("cases.html","All 100 decisions"),("case-78836.html#"+key,"The Easter drive"),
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


def guide():
    return intro("Reader’s guide", "How to read a run",
        "The case reader runs one Lean program on structured data. The question and action names are display labels. Each result comes from Lean.",
        bar([("case-78836.html","Follow the Easter drive"),("experiments.html","Choose an experiment")])) + section(
        "One decision, from source to result", table(["HappyDB 78836", "Operation", "Inspect"], [
            (link("case-78836.html#inputs","Situation factors"), "Translate the source into codes", "Cues, stated goals, possible means, assumptions"),
            (link("case-78836.html#reconstruction","Run 1 · Goals"), "suggests → serves → predict → credit", "Which goals distinguish A from B? Add C and check again."),
            (link("case-78836.html#motives","Run 2 · Priorities"), "paths → support → comparePriorities", "Which options survive each ordering?"),
            (link("case-78836.html#gaps","Run 3 · Alternatives"), "discover → check → challenges", "Do rival options survive the same rule?"),
            (link("case-78836.html#replay","Reproduce"), "Run the shared driver locally", "Lean source, input and output")
        ])) + section("Where the data comes from",
            tabulate(["Layer","Source","Role"],[
                ("Problem", "pages/problems.psv","Editorial question for navigation"),
                ("Factors", "Study case, challenge and context records","Existing reviewer coding. The original choice was visible during coding."),
                ("New translations", "Structured fields only","A frozen model can fill input fields. The recorded answer is supplied separately."),
                ("Reasoning", "pages/CaseTrace.lean","Run shared DecisionPrinciples rules. No model call."),
                ("Results", "Lean JSON","Predictions, evidence grades and checks against the recorded action"),
                ("Original experiments", "Experiment guides","Historical critiques and model proposals stay in the study archive.")
            ])) + section("Reading the result", tabulate(["Label", "Meaning"], [
                ("A / B / C", "Recorded action / comparison / optional hypothetical action"),
                ("A + C", "Both A and C survive the rule."),
                ("single / narrow / open / contrary", "Only A / A and some rivals / all options / A excluded"),
                ("stated / context / unknown", "A reported purpose / a contextual clue / insufficient credit"),
                ("additional / shared / assumed / later", "Independent clue / reused clue / assumption / outcome after the choice"),
                ("separates / contradicts / uninformative", "Only A remains / A is excluded / the test leaves all surviving options open")
            ])) + section("A small Lean dictionary",tabulate(
            ["You see","Read it as"],[
            ("def","A named calculation or a value. Look to the right of := for its definition."),
            ("→","In a type, the input leads to an output. In the case notes, it links two proposed reasoning steps."),
            ("[a, b]","A list. When it holds the remaining choices, either one is still possible."),
            ("some true / some false / none","Confirmed, ruled out or unknown when coding a condition. A missing selection can also mean a tie."),
            ("#guard","Lean calculates an expression and fails the file if the condition is false."),
            ("theorem / by","A general claim and the proof Lean checks using its premises."),
            ("Open / conflict","Open leaves the choice unresolved. Conflict favors a different choice.")])) + """
    <section><h2>Which kind of run is this?</h2>
      <p><strong>Reconstruction.</strong> The reviewer sees the choice and tries rival reasons. A successful reconstruction shows that the premises can explain it.</p>
      <p><strong>Prediction check.</strong> The input goes to the rule without the outcome. The scorer compares results with the recorded choice. Compare against a simple baseline and count ties.</p>
      <p><strong>Control.</strong> An invented or edited case tests a property, such as what happens if both options offer the same benefit. It cannot establish a person’s beliefs.</p>
      <aside><strong>To reproduce a study</strong><p>Open an experiment and use “Reproduce this run”. Read the saved inputs and outputs first. The project uses Lean 4 with Lake. Scripts use Ruby or Python. Saved model replies allow replay without retraining or calling a model.</p></aside>
    </section>"""


def roadmap():
    text = (ROOT/"design/knowledge-library-plan.md").read_text()
    chunks = text.strip().split("\n## ")
    body = intro("Future development  /  Proposed", "Build common sense one distinction at a time",
                 chunks[0].split("\n\n",1)[1].strip(),bar([("run-gaps.html","Why start here?"),("case-78836.html","First test case")]))
    for i, part in enumerate(chunks[1:]):
        heading, content = part.strip().split("\n",1)
        paragraphs = "".join(f"<p>{inline(chunk.strip())}</p>" for chunk in content.strip().split("\n\n"))
        body += section(heading,paragraphs,"phase-"+str(i))
    return body + bar([("run-gaps.html","Latest experiment"),("case-78836.html","First comparison"),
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


def generate():
    pages = casebook()
    pages["plan.html"] = ("Knowledge library plan",roadmap())
    pages["guide.html"] = ("Read a run",guide())
    attached = records(pages)
    from narrativegraph import record as narrativegraph_record
    attached["narrativegraph"] = narrativegraph_record(pages)
    for name, guide_data in GUIDES.items():
        pages[f"run-{name}.html"] = (guide_data["name"],runner(name,guide_data,attached[name]))
    return pages
