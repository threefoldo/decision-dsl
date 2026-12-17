"""Read the source first, then follow each verified NarrativeGraph episode in the offline reader."""
from collections import defaultdict
import json
import subprocess
import sys

from research import (
    STUDIES,
    bar,
    code,
    details,
    e,
    intro,
    json_rows,
    link,
    load,
    problem_statement,
    section,
    table,
)

DIR = STUDIES / "narrative-graph-v2-1"
STATUS = {
    "supported": "Earlier evidence",
    "conditional": "Depends on assumptions",
    "generic": "Generic conjecture",
    "unsupported": "No earlier evidence",
    "unresolved": "Missing link or unresolved opposition",
    "conflict": "Conflicting effects",
    "blocked": "Action blocked",
    "unscored": "Plan without an action",
}
LINK = {"unopposed": "Unopposed reason", "rule": "Explicit rule", "noLink": "No link"}


def filename(key):
    return "case-narrativegraph-" + key + ".html"


def atom(a):
    return a["pred"] + "(" + ", ".join(a["args"]) + ")"


def facts(nodes):
    return ", ".join(atom(x["atom"]) for x in nodes) or "None"


def steps(report):
    if not report["steps"]:
        return "<p>No rule fired on these inputs.</p>"
    return table(
        ["Rule", "Premises", "Conclusion"],
        [
            [
                e(step["ruleId"]),
                "<br>".join(e(atom(a)) for a in step["premises"]),
                e(atom(step["conclusion"])),
            ]
            for step in report["steps"]
        ],
        stack=True,
    )


# Display labels only. Every reason and priority comes from the corresponding Lean trace.
REASONS = {
    "time_cost": "avoiding the time cost",
    "travel_burden": "avoiding the long journey",
    "monetary_cost": "avoiding the expense",
    "task_completion": "completing the task",
    "honor_social_obligation": "honoring a social obligation",
    "comparison_complete": "waiting until the comparison is complete",
    "safety": "protecting someone from harm",
}


def describe_link(event):
    """Read the terminal link and any priority actually used on its path."""
    status = event["status"]
    if status == "generic":
        return "This reading assumes the actor valued the chosen activity. The conjecture can be made about either option."
    if status == "unsupported":
        return (
            "This path depends on context alone. It lacks a supporting observation from before the choice."
        )
    if status == "unresolved":
        return (
            "An opposing reason still needs an answer."
            if event["unanswered"]
            else "The current rules leave this event unexplained."
        )
    if status in ("blocked", "conflict"):
        return STATUS[status] + "."

    def label(value):
        return REASONS.get(value, value.replace("_", " "))

    reasons = " and ".join(label(root["args"][-1]) for root in event["roots"])
    tag = event["event"]["atom"]["pred"]
    if tag == "later_feeling":
        return f"The later feeling is consistent with {reasons}."
    action = event["event"]["atom"]["args"][-1]
    priorities = [n["atom"]["args"] for n in event["premises"] if n["atom"]["pred"] == "outweighs"]
    if priorities:
        return " ".join(
            f"Option {action} makes sense if {label(high)} matters more than {label(low)}."
            for _, high, low in priorities
        )
    return f"One reason for option {action} is {reasons}."


def interpretation(number, reading, key):
    c = reading["coverage"]
    title = "All events linked" if c["complete"] else "Open events"
    body = f"<h3>Interpretation {number} · {title}</h3>"
    body += f'<p><strong>Added hypotheses</strong> · {e(facts(reading["assumptions"]))}</p>'
    for event in c["events"]:
        status = STATUS[event["status"]]
        kind = LINK[event["link"]]
        body += f'<p><strong>{e(atom(event["event"]["atom"]))}</strong> · {e(status)} · {e(kind)}</p>'
        body += "<p>" + e(describe_link(event)) + "</p>"
        if event["roots"]:
            body += "<p>Support · " + e(", ".join(map(atom, event["roots"]))) + "</p>"
        if event["opposing"]:
            body += "<p>Opposing reasons · " + e(", ".join(event["opposing"])) + "</p>"
        if event["unanswered"]:
            body += "<p>Unanswered objections · " + e(", ".join(event["unanswered"])) + "</p>"
        body += details(
            "Inputs for this event",
            table(
                ["Kind", "Phase", "Fact", "Source"],
                [
                    [e(x["kind"]), e(x["phase"]), e(atom(x["atom"])), e(x["source"])]
                    for x in event["premises"]
                ],
                stack=True,
            ),
        )
    unused = [x for x in c["unusedFacts"] if x["atom"]["pred"] not in {"actor", "option", "avoids"}]
    body += details("Inspect the rule applications", steps(reading)) if reading["steps"] else steps(reading)
    body += f"<p><strong>Unused source facts beyond the menu</strong> · {e(facts(unused))}</p>"
    body += f'<p>Unused assumptions · {e(facts(c["unusedAssumptions"]))}</p>'
    return body + link("#problem", "Return to the problem · " + key)


def episode(data, ledger, siblings, readings):
    s, source = data["story"], data["source"]
    key = s["id"]
    name = source["window"].rstrip(".")
    nav = [
        ("#events", "Interpretations"),
        ("run-narrativegraph.html#result", "Study results"),
        ("cases.html#narrativegraph", "All episodes"),
    ]
    nav.extend((filename(k), "Episode " + k.split(".")[1]) for k in siblings if k != key)
    body = intro(
        f'{s["dataset"]}  /  {key}  /  {source["actor"].replace("_"," ")}',
        name,
        "What could explain the reported behavior?",
        bar(nav),
    )
    option_key = '<div class="option-key">' + " · ".join(e(k + " = " + source[k]) for k in "AB") + "</div>"
    menu_note = (
        "Both options appear in the account."
        if source["proposed"] == "-"
        else f'{source["proposed"]} is a proposed comparison. The menu is conditional.'
    )
    statement = problem_statement(
        source["situation"], source["decision"], "" if source["after"] == "-" else source["after"], False
    )
    if not ledger["record"]:
        statement = statement.replace("Recorded decision", "Reported plan")
    body += section("Problem statement", statement + option_key + "<p>" + e(menu_note) + "</p>", "problem")
    body += section(
        "Before the choice",
        "<p>This first run withholds the decision and later observations. The second run includes them as events to explain.</p>"
        + '<h3 id="program">Program input</h3>'
        + "<p>Source facts · "
        + e(facts(data["forwardProgram"]["dots"]))
        + "</p>"
        + "<p>Context · "
        + e(facts(data["forwardProgram"]["context"]))
        + "</p>"
        + details(
            "Exact program before the choice",
            code(json.dumps(data["forwardProgram"], ensure_ascii=False, indent=2)),
        ),
    )
    c = data["forward"]["coverage"]
    body += section(
        "What reasons were available?",
        option_key
        + details("Earlier rule applications", steps(data["forward"]))
        + "<p>Unopposed options · "
        + e(", ".join(c["unopposedOptions"]) or "None")
        + "</p>"
        + "<p>Feasible substitutes · "
        + e(", ".join(c["substituteOptions"]) or "None")
        + "</p>"
        + "<p>Recorded option · "
        + e(ledger["record"] or "No action recorded")
        + "</p>"
        + link("#problem", "Return to the problem · " + key),
        "reasoning",
    )
    base = data["noAddedHypotheses"]["coverage"]
    content = option_key + details(
        "Story program including the record", code(json.dumps(s, ensure_ascii=False, indent=2))
    )
    content += (
        "<p>Connected before adding hypotheses · " + e(", ".join(base["connected"]) or "None") + "</p>"
    )
    content += '<p class="note">A conditional link requires the displayed assumptions. Generic conjectures earn no evidence credit. A link to a later feeling checks compatibility only.</p>'
    for n, reading in enumerate(data["result"]["interpretations"], 1):
        content += interpretation(n, reading, key)
    body += section("Which events can the rules connect?", content, "events")
    audit = "<p>Each candidate replayed with the same rules, steps, conclusions and event report.</p>"
    if source.get("supportingPassages"):
        audit += table(
            ["Source fact", "Original character range", "Coding judgment"],
            [
                [e(r["fact"]), e(r["start"] + "–" + r["end"]), e(r["scope"])]
                for r in source["supportingPassages"]
            ],
            stack=True,
        )
    if ledger["removals"]:
        audit += "<h3>What changes when one premise is removed?</h3>" + table(
            ["Removed", "Lost links", "New links"],
            [
                [
                    e(atom(r["removed"])),
                    e(", ".join(r["lost"]) or "None"),
                    e(", ".join(r["gained"]) or "None"),
                ]
                for r in ledger["removals"]
            ],
            stack=True,
        )
    if s["batch"] == "pilot":
        diffs = []
        for mode, group in readings.items():
            for model, items in group.items():
                r = items["episodes"][key]

                def describe(field):
                    return ", ".join(" ".join(item) for item in r.get(field, [])) or "None"

                diffs.append(
                    [
                        e("Checklist" if mode == "checklist" else "Compact"),
                        e(model),
                        e(r.get("failure", "Valid format")),
                        e(describe("omitted") if "failure" not in r else "—"),
                        e(describe("added") if "failure" not in r else "—"),
                    ]
                )
        audit += details(
            "How the frozen translations differed",
            "<p>Both readers saw the same actor, window and options. These source differences are shown for review. The graph uses the fixed study record.</p>"
            + table(["Format", "Reader", "Check", "Omitted", "Added"], diffs, stack=True),
        )
    script = "python3 lib/decision-principles/studies/narrative-graph-v2-1/show.py " + key
    audit += "<p>Run from the repository root to reproduce the program and every candidate.</p>" + code(
        script
    )
    return body + section("Evidence and replay", audit, "replay") + bar(nav)


def record(pages):
    """Generate from the same Lean responses the text viewer checks against the ledger."""
    output = subprocess.check_output([sys.executable, str(DIR / "show.py"), "--episodes"], text=True)
    data = list(map(json.loads, output.splitlines()))
    records = json_rows("narrative-graph-v2-1", "ledger.jsonl")
    report = load(DIR / "summary.json")
    readings = load(DIR / "reading_checks.json")
    groups = defaultdict(list)
    for d in data:
        k = d["story"]["id"]
        groups[k.split(".")[0]].append(k)
    rows = []
    for d in data:
        key = d["story"]["id"]
        source = d["source"]
        row = records[key]
        name = filename(key)
        title = key + " · " + source["window"]
        pages[name] = (title, episode(d, row, groups[key.split(".")[0]], readings))
        rows.append(
            [
                link(name, key),
                link(name, source["window"]),
                e(source["actor"].replace("_", " ")),
                e(STATUS[row["status"]]),
                "All" if row["complete"] else "Open",
            ]
        )
    grid = table(["Episode", "Decision window", "Actor", "Action support", "Events"], rows, stack=True)
    title, body = pages["cases.html"]
    pages["cases.html"] = title, body + section(
        "NarrativeGraph · reconstructed episodes",
        link("run-narrativegraph.html", "Read the study and its limits") + grid,
        "narrativegraph",
    )
    summary = []
    for group, label in [("pilot", "Primary"), ("stress", "Stress")]:
        r = report[group]
        c = r["counts"]
        a = r["action"]
        t = r["stories"]
        summary.append(
            [
                label,
                str(c["episodes"]),
                str(a.get("supported", 0)),
                str(a["conditional"]),
                str(a["generic"]),
                str(a["unsupported"]),
                f'{c["credited_events"]} / {c["observed_events"]}',
                f'{t["complete"]} / {t["with_action"]}',
            ]
        )
    return (
        bar(
            [
                (filename("H100011.1"), "A stated safety goal"),
                (filename("Sai8xi5.3"), "Two possible priorities"),
                (filename("H30008.1"), "A sparse report"),
                ("cases.html#narrativegraph", "All episodes"),
            ]
        )
        + table(
            [
                "Sample",
                "Episodes",
                "Supported",
                "Conditional",
                "Generic",
                "Unsupported",
                "Events linked",
                "Accounts covered",
            ],
            summary,
            stack=True,
        )
        + "<p>Each row separates action support from event and account coverage. The primary sample includes two plans with no recorded action. All five accounts with every event connected still have unused source details.</p>"
    )
