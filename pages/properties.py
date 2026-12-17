"""Display the unlabelled inputs, Lean comparisons and separate scores in properties-v1."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from hashlib import sha256
import json

from research import STUDIES, bar, code, details, e, intro, kpis, lean_excerpt, link, load, section, table

DIR = STUDIES / "properties-v1"
PATH = "lib/decision-principles/studies/properties-v1"
PRIMARY = "bounded"
GRADES = {"single": "Match", "contrary": "Mismatch", "open": "Undecided"}
STATES = {
    "single": "One option",
    "noReason": "No distinguishing reason",
    "conflict": "Opposing reasons",
    "required": "Only eligible option",
    "unavailable": "Nothing qualifies",
    "incomplete": "Eligibility unknown",
    "tie": "Tied leaders",
}
OPS = {
    "collect": "Combine",
    "first": "First supported group",
    "agree": "Require agreement",
    "extend": "Add only to revisable reasons",
    "confirm": "Check earlier support",
}


def digest(value):
    return sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def rows(filename):
    with gzip.open(DIR / (filename + ".jsonl.gz"), "rt") as stream:
        yield from map(json.loads, stream)


@lru_cache(maxsize=1)
def vocabulary():
    shared, extra = (load(DIR / "profiles" / (name + ".json")) for name in ("shared", "comparison"))
    return dict(
        parameters=shared["parameters"] | extra["parameters"],
        steps={r["name"]: r for part in (shared, extra) for r in part["steps"]},
        definitions=shared["definitions"] + extra["definitions"],
        outputs=extra["outputs"],
        variations=load(DIR / "variations.json"),
    )


@lru_cache(maxsize=1)
def data():
    import verification
    import repair

    cases = verification.data()[0]
    previous = repair.data()[0]
    summary = load(DIR / "summary.json")
    settings = vocabulary()
    archive = {}
    streams = [rows(name) for name in ("programs", "forecasts", "changes", "scores", "parity", "contrasts")]
    for p, f, variants, scores, parity, contrasts in zip(*streams, strict=True):
        k = p["case"]
        if (
            k in archive
            or k not in cases
            or any(x["case"] != k for x in (f, variants, scores, parity, contrasts))
        ):
            raise ValueError("Mismatched property run " + k)
        original = cases[k]
        program = p["program"]
        forecast = f["forecast"]
        trace = forecast["trace"]
        base = previous[k]["test"]["full"]
        stages = {v["name"]: v for v in trace["steps"]}
        default = stages[PRIMARY]
        if (
            forecast["inputHash"] != digest(program)
            or digest({n: v for n, v in forecast.items() if n != "forecastHash"}) != forecast["forecastHash"]
            or scores["forecastHash"] != forecast["forecastHash"]
            or program["library"]["views"]["original"] != original["factors"]
            or forecast["views"]["original"] != original["baseline"]
            or trace["outputs"] != settings["outputs"]
            or len(trace["outputs"]) != parity["trials"]
            or set(forecast["keys"]) != set(original["actions"])
            or default["result"]["kept"] != base["result"]["kept"]
            or default["result"]["state"] != base["result"]["state"]
            or set(default["result"]["first"]) != set(base["result"]["first"])
        ):
            raise ValueError("Changed input or forecast " + k)
        for target, source in (("primary", "score"), ("chat", "chat")):
            record = scores[target]
            if (
                bool(record) != bool(original[source])
                or record
                and (
                    record["forecastHash"] != forecast["forecastHash"]
                    or record["observed"] != original[source]["observed"]
                    or record["grades"]["original"] != original[source]["fit"]
                )
            ):
                raise ValueError("Wrong property comparison " + k)
        values = dict(forecast["settings"]["switches"] + forecast["settings"]["limits"])
        changes = {n: v for n, v in variants.items() if n != "case"}
        if values != settings["parameters"] or changes.keys() - settings["variations"].keys():
            raise ValueError("Incorrect parameter assignment " + k)
        archive[k] = dict(
            program=program,
            trace=trace,
            steps=stages,
            settings=values,
            default=default,
            scores=scores,
            changes=changes,
            contrasts=traced_settings(program, forecast, changes, contrasts),
            page=original["page"],
            actions=original["actions"],
            aliases=parity["deduplicated"],
            dataset=original["dataset"],
        )
    if (
        archive.keys() != cases.keys()
        or len(archive) != summary["cases"]
        or sum(bool(changed(v)) for v in archive.values()) != summary["changed"]
        or Counter(grade(v) for v in archive.values()) != summary["grades"]
    ):
        raise ValueError("Incomplete property report")
    return archive, summary


def grade(v):
    record = v["scores"]["primary"]
    return record["grades"][PRIMARY] if record else "unscored"


def changed(v):
    return [n for n, step in v["changes"].items() if PRIMARY in step["choices"]]


def tokens(items):
    return " · ".join("<code>" + e(x) + "</code>" for x in items) or "—"


def value(x):
    if x is None:
        return "Unknown"
    if type(x) is bool:
        return "Yes" if x else "No"
    return e(x)


def keylist(keys):
    return ", ".join(map(e, keys)) or "None"


def rule_gate(g):
    parts = [e(n) for n in g.get("all", [])]
    parts += ["(" + " or ".join(map(e, x)) + ")" for x in g.get("any", [])]
    if g.get("unlessPresent"):
        parts.append("no recorded " + " or ".join(map(e, g["unlessPresent"])))
    return " and ".join(parts) or "Always"


def criterion(c, settings):
    test = {
        "present": "is true",
        "absent": "is false",
        "atLeast": "≥",
        "atMost": "≤",
        "below": "&lt;",
        "above": "&gt;",
        "highest": "is highest",
        "lowest": "is lowest",
    }[c["test"]]
    if c["limit"]:
        test += " " + e(settings[c["limit"]])
    return e(c["field"]) + " " + test


def program_block(v):
    p = v["program"]
    s = p["situation"]
    keys = [o["key"] for o in s["options"]]
    opts = [o["properties"] for o in s["options"]]
    roles = " · ".join(f'{e(k)} = {e(v["actions"][k])}' for k in keys)
    fields = sorted(set().union(*(x.keys() for x in opts)))
    missing = [name for name in fields if all(o.get(name) is None for o in opts)]
    matrix = [[e(n)] + [value(o.get(n)) for o in opts] for n in fields if n not in missing]
    factors = p["library"]["views"]["revised"]
    inputs = (
        f'<p class="option-key">{roles}</p>'
        + "<p><strong>Earlier observations</strong> · "
        + tokens(s["evidence"])
        + "</p>"
        + "<p><strong>CaseTrace cues</strong> · "
        + tokens(factors["cues"])
        + "</p>"
        + (table(["Property", *keys], matrix, stack=True) if matrix else "")
        + ('<p class="note">Unknown for both options · ' + tokens(missing) + "</p>" if missing else "")
    )
    return inputs + '<details id="property-input"><summary>Full property program without the answer</summary>' + '<div class="pad">' + code(
        json.dumps(p, ensure_ascii=False, indent=2)
    ) + "<p>The comparison profile supplies the defaults. The seven views describe the original factors and " "alternative readings. Lean runs each view before combining reasons. A null value is unknown.</p></div></details>" + details(
        "Task parameters in this run", code(json.dumps(v["settings"], indent=2, sort_keys=True))
    )


def reasoning(v):
    import repair

    leading = repair.reasons(v["default"])
    if not leading:
        return (
            "<p>No reason in the default policy singles out an option. The record may be complete. "
            "The evidence can also leave a property unknown, fail to distinguish the options or fall outside a rule’s scope.</p>"
        )
    items = []
    for name, key in leading:
        tests = [r for r in v["trace"]["tests"] if r["name"] == name and key in r["supported"]]
        line = f"<strong>{e(repair.label(name))} → {e(key)}</strong>"
        if tests:
            test = tests[0]
            comparison = " and ".join(criterion(c, v["settings"]) for c in test["active"])
            line += f" · <code>{e(name)}</code> checks whether {comparison}. "
            outcomes = {True: " passes", False: " fails", None: " is unknown"}
            line += " · ".join(e(k) + outcomes[b] for k, b in test["values"]) + "."
        else:
            sources = [
                g
                for g, reasons in v["trace"]["library"]["groups"]
                if any(x["name"] == name and x["supports"] == key for x in reasons)
            ]
            if not sources:
                raise ValueError("Unlinked leading reason " + name)
            line += " · " + tokens([name]) + " appears in " + tokens(sources) + "."
        items.append("<li>" + line + "</li>")
    return '<ul class="plain">' + "".join(items) + "</ul>"


def trace_block(v):
    trace = v["trace"]
    settings = vocabulary()
    keys = [o["key"] for o in v["program"]["situation"]["options"]]
    definitions = [
        [e(row["name"]), rule_gate(row["gate"])]
        for row in settings["definitions"]
        if row["name"] in trace["facts"]
    ]
    tests = [
        [
            tokens([test["name"]]),
            rule_gate(test["gate"]),
            " and ".join(criterion(c, v["settings"]) for c in test["active"]),
            *[value(dict(test["values"])[k]) for k in keys],
        ]
        for test in trace["tests"]
    ]
    active = (
        "<p>Each active test uses the same criterion for both options. A yes and a no distinguish them. "
        "A missing value leaves the comparison open. An @ marks a task parameter.</p>"
        + (
            "<h4>Derived conditions</h4>" + table(["Condition", "Required inputs"], definitions, stack=True)
            if definitions
            else ""
        )
        + (
            "<h4>Property comparisons</h4>" + table(["Reason", "When", "Test", *keys], tests, stack=True)
            if tests
            else "<p>No property comparison applies. The earlier library calls still run.</p>"
        )
    )
    # Follow the inputs actually used by the declared output. Keep the earlier
    # and combined readings visible even when a stronger reason takes priority.
    steps = v["steps"]
    needed = {"original", "context", PRIMARY}
    for stage in reversed(trace["steps"]):
        if stage["name"] in needed:
            needed.update(stage["used"])
    trail = []
    for n, row in steps.items():
        if n not in needed:
            continue
        desc = settings["steps"][n]
        reasons = " · ".join(e(r["name"]) + " → " + e(r["supports"]) for r in row["reasons"])
        trail.append(
            [
                tokens([n]),
                e(OPS[desc["op"]]),
                tokens(row["used"]),
                reasons or "—",
                keylist(row["result"]["kept"]),
            ]
        )
    return (
        '<h3 id="property-run">Apply the same comparisons</h3>'
        + reasoning(v)
        + details("Which tests applied to these properties?", active)
        + details(
            "Follow the reasoning through the library",
            "<p>Original and combined readings are included for comparison. Each later row names the groups it used. "
            "A conflict at the first supported group stops the search.</p>"
            + table(["Step", "Operation", "Inputs used", "Reasons", "Kept"], trail, stack=True),
        )
    )


def traced_settings(program, forecast, changes, runs):
    """Only the setting may differ. Verify both seals before rendering either path."""
    wanted = {name for name, entry in changes.items() if PRIMARY in entry["reasons"]}
    if set(runs) - {"case"} != wanted:
        raise ValueError("Incomplete comparison of settings")
    result = {}
    for name in sorted(wanted):
        run = runs[name]
        value = not vocabulary()["parameters"][name]
        variant = dict(program, parameters=program["parameters"] | {name: value})
        stages = {s["name"]: s for s in run["trace"]["steps"]}
        if (
            run["inputHash"] != digest(variant)
            or run["modelHash"] != forecast["modelHash"]
            or digest({n: v for n, v in run.items() if n != "forecastHash"}) != run["forecastHash"]
            or run["views"] != forecast["views"]
            or run["trace"]["library"] != forecast["trace"]["library"]
            or dict(run["settings"]["switches"]) != dict(forecast["settings"]["switches"]) | {name: value}
            or run["settings"]["limits"] != forecast["settings"]["limits"]
            or stages[PRIMARY]["result"] != changes[name]["result"]
        ):
            raise ValueError("Mismatched alternative run " + name)
        result[name] = run["trace"]
    return result


def path(trace):
    """Trace back only through groups the Lean run actually used."""
    selected = {PRIMARY}
    for row in reversed(trace["steps"]):
        if row["name"] in selected:
            selected.update(row["used"])
    return selected


def differences(v, name):
    before, after = v["trace"], v["contrasts"][name]
    definitions = [d["name"] for d in vocabulary()["definitions"]]
    lost = [x for x in definitions if x in before["facts"] and x not in after["facts"]]
    gained = [x for x in definitions if x not in before["facts"] and x in after["facts"]]
    active = lambda run: {x["name"] for x in run["tests"]}
    lines = []
    for label, values in (
        ("Conditions no longer derived", lost),
        ("New conditions", gained),
        ("Tests no longer active", sorted(active(before) - active(after))),
        ("New tests", sorted(active(after) - active(before))),
    ):
        if values:
            lines.append("<p><strong>" + label + "</strong> · " + tokens(values) + "</p>")

    def cell(row):
        if not row["enabled"]:
            return "Inactive"
        parts = []
        if row["used"]:
            parts.append("Uses " + tokens(row["used"]))
        if row["removed"]:
            parts.append("Sets aside " + tokens(row["removed"]))
        if row["result"]["first"]:
            parts.append("Leaders " + tokens(row["result"]["first"]))
        parts.append("Kept " + keylist(row["result"]["kept"]) + " · " + e(STATES[row["result"]["state"]]))
        return "<br>".join(parts)

    needed = path(before) | path(after)
    changed_rows = []
    for a, b in zip(before["steps"], after["steps"], strict=True):
        if a["name"] != b["name"]:
            raise ValueError("Different policy steps")
        if a["name"] in needed and a != b:
            changed_rows.append([tokens([a["name"]]), cell(a), cell(b)])
    setting = name + "=" + json.dumps(not v["settings"][name])
    return details(
        "What changed with " + setting + "?",
        "".join(lines)
        + "<p>Changed steps on either reasoning path, in execution order</p>"
        + table(["Step", "Default", setting], changed_rows, stack=True),
    )


def changes_table(v):
    summary = data()[1]
    labels = vocabulary()["variations"]
    default = v["default"]["result"]

    def entry(title, r):
        return [title, tokens(r["first"]), keylist(r["kept"]), e(STATES[r["state"]])]

    rows = [entry("Default settings", default)]
    for n, text in labels.items():
        test = v["changes"].get(n)
        if test and PRIMARY in test["reasons"]:
            variant = json.dumps(summary["variations"][n]["value"])
            rows.append(entry(e(text) + "<br>" + tokens([n + "=" + variant]), test["result"]))
    body = table(["Task setting", "Leading reasons", "Kept", "Result"], rows, stack=True)
    if len(rows) == 1:
        return body + "<p>All eleven individual changes left these leading reasons and options unchanged.</p>"
    return body + (
        '<p class="note">Each extra row changes one setting. Rows with identical leaders and options are omitted. '
        "These hypothetical tests receive no score.</p>"
    )


def compare_block(v):
    records = v["scores"]
    if not records["primary"]:
        return "<p><strong>Unscored.</strong> No choice was recorded for this comparison.</p>"

    def comparison(target):
        record = records[target]
        return e(record["observed"]) + " · " + e(GRADES[record["grades"][PRIMARY]])

    out = "<p><strong>Recorded choice</strong> · " + comparison("primary") + "</p>"
    if records["chat"]:
        out += (
            "<p>First clear chat position · "
            + comparison("chat")
            + ". This is a separate check on the same forecast.</p>"
        )
    elif v["dataset"] == "PersuasionForGood":
        out += "<p>No clear first chat position was available for a separate comparison.</p>"
    return (
        out
        + '<p class="note">Scoring the frozen forecast against the other key gives '
        + comparison("opposite")
        + ".</p>"
    )


def commands(k, v):
    cmd = (
        f"study={PATH}\nwork=$(mktemp -d)\n"
        f'python3 "$study/runner.py" --program {k} > "$work/input.json"\n'
        'python3 "$study/runner.py" --forward < "$work/input.json" > "$work/forecast.json"\n'
        'python3 "$study/runner.py" --inspect bounded < "$work/forecast.json"'
    )
    if v["scores"]["primary"]:
        cmd += f'\npython3 "$study/runner.py" --compare {v["scores"]["primary"]["observed"]} < "$work/forecast.json"'
    for n in v["contrasts"]:
        flag = json.dumps(data()[1]["variations"][n]["value"])
        cmd += (
            f'\npython3 "$study/runner.py" --program {k} --set {n}={flag} > "$work/variant.json"\n'
            'python3 "$study/runner.py" --forward < "$work/variant.json" | python3 "$study/runner.py" --inspect bounded'
        )
    return cmd


def case(row, turns=False):
    key = row["case"]
    v = data()[0][key]
    return section(
        ("7 · " if turns else "") + "What changes with the task?",
        "<p>Keep the evidence and options fixed. Change how the library uses them. The default settings reproduce "
        "the <code>bounded</code> comparison above.</p>"
        + program_block(v)
        + trace_block(v)
        + '<h3 id="property-result">Which options survive?</h3>'
        + changes_table(v)
        + "".join(differences(v, name) for name in v["contrasts"])
        + '<h3 id="property-score">Check the default against the record</h3>'
        + compare_block(v)
        + details("Replay from the repository root", code(commands(key, v)))
        + bar(
            [
                ("properties.html", "Shared rules and task settings"),
                ("properties.html#cases", "Find a comparison"),
                ("#problem", "Back to the problem"),
            ]
        ),
        "properties",
    )


def running_example(records):
    v = records["PFG-15830"]
    return section(
        "Should a plan to investigate come first?",
        "<p>In "
        + link(v["page"] + "#conversation", "conversation 15830")
        + ", the recipient says they want to learn more about the charity in "
        + link(v["page"] + "#turn-15849", "turn 15849")
        + ". The study codes that wish as a plan. Only the reply at "
        + link(v["page"] + "#turn-15851", "turn 15851")
        + " makes the check an explicit prerequisite. That reply is outside the forecast. G gives a positive amount. K keeps the payment.</p>"
        "<p>The evidence is the same in each run. Only the rule for using a plan changes. "
        "The default gives the planned check priority.</p>"
        + changes_table(v)
        + "<p>With equal priority, the reasons point in different directions. Both actions survive. "
        "If only an explicit prerequisite can delay the decision, care points toward giving.</p>"
        + compare_block(v)
        + bar(
            [
                (v["page"] + "#properties", "Inspect the input and trace"),
                (v["page"] + "#attempts", "Earlier attempts"),
            ]
        ),
        "example",
    )


def mechanism():
    return section(
        "Which parts are general?",
        '<ol class="steps"><li><strong>Describe the task.</strong> Name the properties of each option. '
        "Supply earlier observations, boolean switches and numerical limits separately. Facts first reported at disclosure, "
        "later outcomes and hypothetical changes stay outside the forecast.</li>"
        "<li><strong>Check eligibility.</strong> Apply the same requirements to each option. "
        "Exclude known violations. If a remaining option has unknown eligibility, suspend the recommendation. "
        "An option that survives alone by necessity gives no evidence about preference.</li>"
        "<li><strong>Find distinguishing reasons.</strong> A single comparison can check many observations. "
        "For example, a fee and unwanted exposure can both call the same absence test. "
        "Missing evidence cannot pass that test. Tied best options can survive together.</li>"
        "<li><strong>Combine the reasons.</strong> The task can collect reasons, take the first supported group, "
        "require agreement, confirm an earlier direction or add reasons to a revisable conclusion. "
        "Only an applicable priority comparison from the actor can establish an order between reasons.</li>"
        "<li><strong>Check the record.</strong> Seal the forecast and compare it with the supplied answer. "
        "A changed answer can change the score. It cannot affect the earlier reasoning.</li></ol>"
        + details(
            "Read the Lean comparison",
            lean_excerpt("DecisionPrinciples/V1/Properties.lean", "applyRule")
            + lean_excerpt("DecisionPrinciples/V1/Properties.lean", "combine"),
        )
        + bar(
            [
                ("run-properties.html#lean", "Full Lean source and data tables"),
                ("plan.html#phase-5", "Admission criteria"),
            ]
        ),
        "method",
    )


def sample_tasks():
    notes = {
        "planning": (
            "When to start",
            "Starting now serves the stated goal. Waiting leaves time for a planned check. "
            "The risk first mentioned at disclosure does not enter the comparison.",
        ),
        "service": (
            "Which service fits the limits?",
            "Basic costs 60, express 90 and custom 140. Express has the desired feature. "
            "Custom has unknown clearance. The default cost limit is 90. An exact limit passes.",
        ),
        "rooms": (
            "Which room works for the meeting?",
            "Ten people need a room with video. The annex lacks it. "
            "East is quiet and west is nearer. The organizer gives quiet priority over distance. "
            "This program declares its own vocabulary and rules in JSON.",
        ),
    }
    runs = load(DIR / "examples.json")
    body = (
        "<p>These examples have no recorded choices. Each block keeps the same options and evidence. "
        "The first two use the shared profile. The third supplies a new task using the same Lean operations.</p>"
    )
    for name, (title, note) in notes.items():
        program = load(DIR / "examples" / (name + ".json"))
        rows0 = []
        for item in runs[name]:
            f = item["forecast"]
            trace = f["trace"]
            (output,) = trace["outputs"]
            (step,) = [s for s in trace["steps"] if s["name"] == output]
            expected = dict(program, parameters=program.get("parameters", {}) | item["change"])
            if f["inputHash"] != digest(expected):
                raise ValueError("Example changed " + name)
            change = (
                tokens([k + "=" + json.dumps(v) for k, v in item["change"].items()])
                if item["change"]
                else "Default"
            )
            result = step["result"]
            rows0.append(
                [
                    change,
                    keylist(trace["eligibility"]["possible"]),
                    tokens(result["first"]),
                    keylist(result["kept"]),
                    e(STATES[result["state"]]),
                ]
            )
        body += "<h3>" + e(title) + "</h3><p>" + e(note) + "</p>"
        body += details("See the input for this example", code(json.dumps(program, indent=2)))
        body += table(
            ["Settings changed", "Still possible", "Leading reasons", "Kept", "Result"], rows0, stack=True
        )
    return section("Try new tasks with data alone", body, "examples")


def variation_report(records, summary):
    rows0 = []
    for name, label in vocabulary()["variations"].items():
        numbers = summary["variations"][name]
        affected = [(k, v) for k, v in records.items() if name in changed(v)]
        if len(affected) != numbers["primaryChoices"]:
            raise ValueError("Incorrect variation count " + name)
        example = link(affected[0][1]["page"] + "#properties", affected[0][0]) if affected else "—"
        rows0.append(
            [
                e(label) + "<br>" + tokens([name + "=" + json.dumps(numbers["value"])]),
                numbers["primaryReasons"],
                numbers["primaryChoices"],
                numbers["choices"],
                example,
            ]
        )
    return section(
        "Which settings changed the result?",
        f'<p>The default policy changed its surviving options for {summary["changed"]} of {summary["cases"]} programs '
        "under at least one of these settings. A case can appear in several rows. "
        "The last count covers all policies, so a single case can contribute several times.</p>"
        + table(
            [
                "Change one setting",
                "Different leaders or options",
                "Different options",
                "Across all policies",
                "One case",
            ],
            rows0,
            stack=True,
        )
        + "<p>Assuming a smaller payment is affordable is a hypothetical change. The option to give less "
        "does not establish that the person can afford it. See "
        + link("case-pfg-2501.html#properties", "PFG-2501")
        + " and the "
        + link("repair.html#tradeoffs", "earlier counterexamples")
        + ".</p>",
        "settings",
    )


def audit(summary):
    totals = summary["grades"]
    states = summary["states"]
    parity = summary["parity"]
    chat = summary["chat"]
    return section(
        "Did consolidation change the earlier results?",
        f'<p>All {parity["trials"]:,} comparisons kept the same options, states, priority relations and distinct '
        f'reasons. In {parity["aliases"]} trials across {parity["aliasCases"]} cases, the earlier report listed '
        "one event twice under two names. The shared rule keeps one copy.</p>"
        + kpis(
            [
                ("ok", "Match", totals["single"], "Only the recorded option survived"),
                ("warn", "Mismatch", totals["contrary"], "The rival survived alone"),
                (
                    "art",
                    "Undecided",
                    totals["open"],
                    f'{states["noReason"]} without a direction, {states["conflict"]} with opposing reasons',
                ),
                ("prc", "Unscored", totals["unscored"], "No choice was reported"),
            ]
        )
        + f"<p>These are the default results for the earlier <code>bounded</code> policy. The separate check on "
        f'the first clear chat position had {chat["single"]} matches, {chat["contrary"]} mismatches and {chat["open"]} open results.</p>'
        + "<p>The seven controls remove source identities, reverse the menu, rename actions, remove evidence, "
        "make the options equal and hide each option’s properties in turn. The last four give no direction. "
        "Changing the answer uses the same saved forecast.</p>"
        + '<aside class="limit"><strong>Development data</strong><p>The earlier results were known during design. '
        "The replay checks equivalence. Fresh cases are needed to evaluate accuracy or decide whether to adopt a policy. "
        "A matching chain leaves the person’s actual motive uncertain.</p></aside>",
        "checks",
    )


def register(records, summary):
    grouped = defaultdict(list)
    for k, v in records.items():
        grouped[v["dataset"]].append((k, v))
    text = "<p>Open a dataset to find a case. Cases with changed options appear first in each group.</p>"
    for dataset, items in sorted(grouped.items()):
        values = []
        for k, v in sorted(items, key=lambda entry: (not changed(entry[1]), entry[0])):
            g = grade(v)
            result = v["default"]["result"]
            values.append(
                [
                    link(v["page"] + "#properties", k),
                    keylist(result["kept"]),
                    e(GRADES.get(g, "Unscored")),
                    tokens(changed(v)),
                ]
            )
        n = summary["datasets"][dataset]["changed"]
        text += details(
            f"{dataset} · {n} of {len(items)} changed",
            table(["Case", "Default", "Comparison", "Settings that changed the options"], values, stack=True),
        )
    return section("Find a case", text, "cases")


def page():
    records, summary = data()
    return (
        intro(
            "DecisionDSL  /  Task properties",
            "How does the task change the decision?",
            "Keep the evidence fixed and change one assumption. The same Lean comparisons can give a reason priority, "
            "let it compete with other reasons or leave it out.",
            bar(
                [
                    ("#example", "One conversation"),
                    ("#method", "Shared rules"),
                    ("#examples", "New tasks"),
                    ("#settings", "Change one setting"),
                    ("#checks", "Check the replay"),
                    ("#cases", "All cases"),
                    ("#replay", "Replay"),
                ]
            ),
        )
        + running_example(records)
        + mechanism()
        + sample_tasks()
        + variation_report(records, summary)
        + audit(summary)
        + register(records, summary)
        + section(
            "Reproduce the comparison",
            "<p>Run these commands from the repository root. Each variant changes one setting on a copy. "
            "The saved input and the recorded choice stay unchanged.</p>"
            + code(commands("PFG-15830", records["PFG-15830"]))
            + details(
                "Run another task or check every case",
                code(
                    f'study={PATH}\npython3 "$study/runner.py" --forward < "$study/examples/rooms.json"\n'
                    'python3 "$study/replay.py"\npython3 "$study/test_properties.py"'
                ),
            )
            + bar(
                [
                    ("run-properties.html", "Study files"),
                    ("verification.html", "Original verification"),
                    ("repair.html", "Earlier policies"),
                ]
            ),
            "replay",
        )
    )
