"""Display the paired translation test and the separate source checks on Lean inputs."""
import csv
import json

import narrative as pilot
from research import STUDIES, bar, code, details, e, fmt, kept, link, load, section, table, tabulate, words

BASE = STUDIES / "narrative-review"
PATH = "python3 lib/decision-principles/studies/narrative-review/"
ARMS = (("original", "Original"), ("repeat", "Repeat line"))
COVERAGE = {"exact": "Exact pair", "covered": "Both actions in cited lines", "part": "Partial",
            "other": "Different material", "invalid": "Invalid", "none": "No pair"}


def data(name):
    return pilot.data(name, BASE)


def grid(head, rows):
    return table(head, [[e(x) for x in row] for row in rows], stack=True)


def reading(row):
    if row["refs"] is None:
        return "Invalid · " + row["status"]
    return " / ".join(map(str, row["refs"])) if row["refs"][0] else "No pair"


def expected(row):
    a, b, done, goals = row["expected"]
    return f'{a} / {b} / {done} / {", ".join(map(str, goals))}' if a else "No pair"


def panel(k, record, check):
    rows = [["Primary", expected(record), "Reference"]]
    for seed in ("1703", "1704"):
        for mode, name in ARMS:
            output = record[seed][mode]
            label = "All four fields" if output["match"]["full"] else (
                "Action lines only" if output["match"]["pair"] else "No exact pair")
            rows.append([name + " · " + seed, reading(output), label])
    return (f'<h3>Which passages did the readers use?</h3><p>{e(check["note"])}</p>'
            + '<p>Each row gives first action / second action / completion / purpose. Zero means absent. '
              'Any one of the listed purpose lines counts. The first run uses 1703. The second only checks stability.</p>'
            + grid(["Reading", "Lines in source order", "Exact agreement"], rows)
            + '<p>Later inspection by the original reader · '
            + " · ".join(e(name + " (" + COVERAGE[check[m]] + ")") for m, name in ARMS)
            + '. See ' + link("run-review.html#review-" + k[0], "the full source review") + '.</p>')


def alternative_tests(variants, labels):
    rows = []
    for key, label in labels:
        entry = variants[key]
        outcome, score = entry["forecast"], entry["score"]
        d = outcome["standards"]["directions"]
        rows.append([label, kept(outcome["goals"]["kept"]), pilot.FIT[score["fit"]],
                     kept(d) if d else "None", pilot.GRADE[score["grade"]]])
    return (grid(["Reading", "Goal survivors", "Goal check", "Principle directions", "Principle check"], rows)
            + '<p>Each comparison starts from the original inputs. Hypothetical means have no source credit. '
              'The same reported choice is checked after each run.</p>'
            + details("Inputs, intermediate paths and checks", code(json.dumps(variants, indent=2))))


def pilot_checks():
    checks = data("sensitivity")
    tests = load(BASE / "sensitivity.json")
    if tests.keys() != checks.keys():
        raise ValueError("Missing pilot source check")
    output = {}
    for k, r in checks.items():
        labels = [("original", "Pilot"), ("narrow", "Narrower reading" if r["drop"] != "-" else "Unchanged")]
        body = ('<p><strong>Same-author check.</strong> ' + e(r["discrepancy"]) + '</p><p>'
                + e(r["sourceCheck"]) + '</p><p>Access lines in mention order · ' + e(r["accessOne"])
                + ' / ' + e(r["accessTwo"]) + '. A dash indicates missing evidence.</p>')
        if r["drop"] != "-":
            body += '<p>Removed or marked unknown · <code>' + e(r["drop"]) + '</code></p>'
        if "shared" in tests[k]:
            labels.append(("shared", "Hypothetical rival"))
            body += '<p><strong>Hypothetical rival.</strong> ' + e(r["alternative"]) + '</p>'
        output[k] = (body + alternative_tests(tests[k], labels) + code(PATH + "sensitivity.py --case " + k)
                     + link("run-review.html#pilot", "Review of the eleven pilot cases"))
    return output


def new_checks():
    tests = load(BASE / "inspection.json")["tests"]
    with (BASE / "challenges.psv").open() as f:
        rows = list(csv.DictReader(f, delimiter="|"))
    result = {}
    for k, variants in tests.items():
        body = '<p>These additional tests were chosen after scoring. They leave the study results intact.</p>'
        labels = [("original", "Original")]
        for r in rows:
            if r["key"] == k:
                kind = "Hypothetical" if r["kind"] == "assumed" else "Narrower reading"
                label = f'{kind} · {words(r["id"])}'
                labels.append((r["id"], label))
                body += (f'<p><strong>{e(label)}.</strong> {e(r["basis"])} '
                         f'<code>{e(r["field"])} → {e(r["replacement"])}</code></p>')
        result[k] = body + alternative_tests(variants, labels) + code(PATH + "inspect_round.py --case " + k)
    return result


def translations(summary, comparisons, inspection):
    primary = summary["runs"]["1703"]
    rows = []
    for group, label in (("shared", "Same line"), ("separate", "Separate lines"), ("excluded", "Excluded"),
                         ("pairs", "All pairs"), ("reported", "Completed"), ("all", "All records"),
                         ("controls", "Authored controls")):
        row = primary["groups"][group]
        rows.append([label, row["original"]["n"]] + [
            " / ".join(str(row[m][field]) for m, _ in ARMS)
            for field in ("valid", "pair", "event", "completion", "purpose", "full")])
    body = ('<h3 id="translation">Can one sentence help the reader?</h3>'
            '<p>The original instruction allowed both actions on one line. The new instruction explicitly asked '
            'the reader to repeat the number. Each cell shows original / revised for the first run. '
            'An invalid reading earns no credit. Exclusions require four zeros. A missed pair can still agree '
            'on whether an action was completed or a purpose was absent.</p>'
            + grid(["Primary group", "Count", "Valid", "Action lines", "Completed or open",
                    "Completion line", "Purpose line", "All four"], rows))
    for seed, label in (("1703", "First run"), ("1704", "Stability run")):
        run = summary["runs"][seed]
        changed = run["changes"]["all"]["pair"]
        both = run["groups"]["shared"]
        body += (f'<p><strong>{label}.</strong> Same-line matches went from {both["original"]["pair"]} '
                 f'to {both["repeat"]["pair"]}. Exact pair matches gained · {e(", ".join(changed["gain"]))}. '
                 f'Lost · {e(", ".join(changed["loss"]))}.</p>')
    body += ('<p>Every net gain in the first run came from exclusions. No reported pair matched all four fields. '
             'The second run also lost valid responses overall. The change failed the predeclared criteria.</p>'
             '<h3>What if a different line mentions the very same action?</h3>'
             '<p>The primary reader checked the two cited lines together after the scores were frozen. '
             'The primary protocol asked for the earliest occurrence. The local instructions specified mention order. '
            'This more permissive check requires both actions from the same decision, even if one reference '
             'is redundant. It still requires exact completion and an allowed purpose line for the final column.</p>')
    rows = []
    for mode, label in ARMS:
        for kind, subset in (("pairs", "All pairs"), ("reported", "Reported")):
            row = inspection[mode][kind]
            rows.append([label, subset, *[row["counts"].get(cat, 0) for cat in COVERAGE],
                         len(row["alsoCompletionAndPurpose"])])
    body += grid(["Reading", "Subset", "Exact", "Both elsewhere", "Partial", "Other", "Invalid", "No pair",
                  "Either location + both markers"], rows)
    control_rows = []
    for k, row in load(BASE / "controls.json").items():
        state = comparisons[k]
        control_rows.append([k, " ".join(row["lines"]), expected(state),
                             *[reading(state["1703"][m]) for m, _ in ARMS]])
    return (body + '<p>' + link("case-review-A42.html#inputs", "A shirt purchase")
            + ' is the only completed choice recovered this way under either instruction. '
            + link("case-review-A41.html#inputs", "The toy comparison")
            + ' points to a different item. This inspection is by the same reader, with the results visible.</p>'
            + details("Eight authored checks · excluded from the study counts",
                      grid(["ID", "Test input", "Expected", "Original", "Repeat line"], control_rows))
            + details("Counts, errors, stability and gains or losses for each field", code(json.dumps(summary, indent=2))))


def agreement():
    results = load(BASE / "agreement.json")
    rows = []
    for key, label in (("completed", "Same completed pair"), ("unresolved", "Same open pair"),
                       ("noPair", "All say no pair"), ("different", "Differ, all valid"),
                       ("invalid", "At least one invalid")):
        r = results[key]
        rows.append([label, r["n"], *[r["primary"].get(k, 0) for k in ("reported", "pending", "excluded")],
                     len(r["availableReports"])])
    return ('<h3 id="agreement">Can unanimous readings save review work?</h3>'
            '<p>This extra check groups each account by agreement across all four fields and all four calls. '
            'The same model supplied every call. The remaining columns describe the primary reading.</p>'
            + grid(["Local readings", "Records", "Reported", "Open", "Excluded", "Reported with both available"], rows)
            + '<p>Dropping unanimous negatives would lose three open questions and two completed choices with both '
              'actions available. The tenant in ' + link("case-review-R54.html", "R54") + ' declined a reduced offer. '
              'The homeowner in ' + link("case-review-R61.html", "R61") + ' chose to tell neighbours in advance. '
              'Only two of the sixteen unanimous completions were also completed in the primary reading. '
              'All 123 accounts remain in the study.</p>')


def outcomes(study, answers, scores):
    sources = []
    for prefix, label in [*pilot.FAMILY.items(), ("all", "Total")]:
        s = study[prefix]
        sources.append([label, s["n"], s["completed"]["n"], s["confirmed"]["n"], s["pending"]["n"], s["excluded"]])
    rows = []
    for key, label in (("confirmed", "Both available"), ("unknown", "Access uncertain"), ("completed", "All reported")):
        s = study["all"][key]
        rows.append([label, s["n"], " / ".join(str(s["goals"].get(v, 0)) for v in pilot.FIT),
                     " / ".join(str(s["standards"].get(v, 0)) for v in pilot.GRADE),
                     " / ".join(str(s["position"].get(str(i), 0)) for i in (1, 2))])
    return ('<h3 id="behavior">Which accounts supplied a decision?</h3>'
            + grid(["Source", "Reviewed", "Reported", "Both available", "Unresolved", "Excluded"], sources)
            + '<p>Both available counts reported choices with evidence for each action. '
              'Goal counts show recorded only / rival only / open. Principle counts show recorded only / '
              'rival only / opposing paths / no distinction. The last column uses source mention order.</p>'
            + grid(["Access", "Scored", "Goals", "Five principles", "First / second matches"], rows)
            + '<h3>Where a test pointed just one way</h3>' + pilot.matched_subsets(answers, scores, "review")
            + '<p>Inspect changes to the earlier evidence for '
            + ", ".join(link(f"case-review-{k}.html#sensitivity", text) for k, text in
                        (("A39", "the magazine"), ("A41", "the toy"), ("R72", "the pool")))
            + '. Earlier enjoyment, a suitable offer and repeated registration all depend on how the account is read. '
              'The two rating cases contributed no unique result. Excluding the toy as a possible omission '
              'leaves ten reported choices with both options available and no single direction under either test.</p>')


def coverage(cases, factors, forecasts, scores):
    """Group saved results for scored choices with access to both actions."""
    rows = {}
    for k, score in scores.items():
        if cases[k]["access"] != "confirmed":
            continue
        trace = forecasts[k]
        if not trace["tests"]["original"]["goals"]["goals"]:
            row = "unmarked" if factors[k]["purpose"] == "-" else "uncoded"
        elif score["fit"] == "open":
            row = "unknown" if any(o["routes"] is None for o in trace["factors"]["options"]) else "open"
        else:
            row = score["fit"]
        rows.setdefault(row, []).append(k)
    return rows


def both_rounds(cases, factors, forecasts, scores):
    earlier = coverage(pilot.data("cases"), pilot.data("factors"),
                       load(pilot.BASE / "forward.json"), load(pilot.BASE / "scores.json"))
    current = coverage(cases, factors, forecasts, scores)
    rows = []
    for category, label in (("unmarked", "No goal tested · no purpose line marked"),
                            ("uncoded", "No goal tested · purpose line marked"),
                            ("unknown", "Open · goal tested with a route unknown"),
                            ("open", "Open · goal tested with both routes coded"),
                            ("contrary", "Rival alone"), ("single", "Recorded action alone")):
        cells, count = [], 0
        for study, groups in (("narrative", earlier), ("review", current)):
            keys = groups.get(category, [])
            count += len(keys)
            cells.append(" · ".join(link(f"case-{study}-{k}.html#inputs", k) for k in keys) or "—")
        rows.append([e(label), *cells, str(count)])
    return ('<h3 id="coverage">Why did most goal comparisons stay open?</h3>'
            '<p>Across both development rounds, 46 of 213 accounts reported a choice. These 18 had evidence '
            'that both actions were available. The table uses the original inputs and Lean results. The two '
            'rounds used different sampling rules.</p>'
            + table(["Goal comparison", "Pilot", "New round", "Total"], rows, stack=True)
            + '<p>In six accounts a reader marked a purpose without assigning a goal code. For example, '
              'E39 concerns protecting another person’s privacy and R61 concerns courtesy. Check the source '
              'and what each action could achieve before proposing a new rule. In E08 both routes could serve '
              'progress. In A10 neither coded route supplied relief.</p>')


def review_record(pages):
    sample, review, cases, factors, answers, access, alignment = map(
        data, ("sample", "review", "cases", "factors", "choices", "access", "alignment"))
    forecasts, scores, compared, result, inspection = [
        load(BASE / (n + ".json")) for n in ("forward", "scores", "comparisons", "summary", "inspection")]
    if not (sample.keys() == review.keys() == (compared.keys() - load(BASE / "controls.json").keys())
            and cases.keys() == factors.keys() == access.keys() == forecasts.keys() == alignment.keys()
            and answers.keys() == scores.keys() <= cases.keys()):
        raise ValueError("Incomplete development round")
    supplements = new_checks()
    index, all_rows = [], {p: [] for p in pilot.FAMILY}
    for k, s in sample.items():
        dest = f"case-review-{k}.html"
        r, ref = review[k], compared[k]
        entry = (link(dest, k) if k in cases else k) + " · " + e(s["screen"])
        note = e(r["note"]) + "<br>Lines " + e(r["lines"].replace(",", ", "))
        coordinates = [e(reading(ref[seed][m])) for seed in ("1703", "1704") for m, _ in ARMS]
        all_rows[k[0]].append([entry, pilot.source(s), e(pilot.STATUS[r["status"]]), note, e(expected(ref)),
                              coordinates[0] + "<br>" + coordinates[1], coordinates[2] + "<br>" + coordinates[3]])
        if k in cases:
            c, answer, score = cases[k], answers.get(k), scores.get(k)
            content = pilot.case_page(k, s, c, factors[k], answer, forecasts[k], score, panel(k, ref, alignment[k]),
                                      study="review", access_lines=access[k], supplement=supplements.get(k, ""))
            pages[dest] = (k + " · " + c["question"], content)
            index.append(pilot.case_row(dest, k, c, answer, score))
    cases_grid = pilot.case_grid(index)
    title, old = pages["cases.html"]
    pages["cases.html"] = title, section(f"Source review · {len(index)} comparisons",
        bar([("run-review.html#result", "Study results"), ("run-review.html#review", "All reviewed records")])
        + cases_grid, "review") + old
    pilot_summary = ('<h3 id="pilot">Eleven earlier cases revisited</h3>'
                     '<p>The original reader returned to the source lines after seeing the pilot results. '
                     'A narrower reading reopened three of four unique goal directions. Only the subscription price '
                     'contrast remained. Giving the rival a hypothetical way to serve the same end reopened all four. '
                     'The seven cases with both actions available stayed open. Independent review remains outstanding.</p>'
                     + bar([(f"case-narrative-{k}.html#sensitivity", k) for k in data("sensitivity")]))
    return (bar([("#translation", "Reader comparison"), ("#agreement", "Unanimous readings"),
                 ("#behavior", "Lean results"), ("#coverage", "Both rounds"), ("#pilot", "Earlier cases"),
                 ("#cases", "49 comparisons"), ("#review", "All 123 accounts")])
            + translations(result["readings"], compared, inspection["alignment"])
            + agreement() + outcomes(result["study"], answers, scores)
            + both_rounds(cases, factors, forecasts, scores) + pilot_summary
            + '<h3 id="cases">Read a problem and follow both tests</h3>' + cases_grid
            + '<h3 id="review">Every reviewed account</h3>'
            + '<p>Rows show first action / second action / decision / purpose. Zero indicates no reference. '
              'For each run the original instruction comes first and the revision second. '
              'The source notes are paraphrases. Stack Exchange links point to the posts. '
              'The local records lack license metadata for three of them.</p>'
            + bar([("#review-" + p, name) for p, name in pilot.FAMILY.items()])
            + "".join(f'<h3 id="review-{p}">{e(name)}</h3>'
                      + table(["ID · screen", "Source", "Status", "Source check", "Primary", "First run", "Stability"],
                              all_rows[p], stack=True) for p, name in pilot.FAMILY.items()))
