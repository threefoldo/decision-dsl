"""Reader for the versioned comparison of frozen CaseTrace predictions with recorded choices."""
from collections import Counter
import csv
from functools import lru_cache
from hashlib import sha256
import json

from research import STUDIES, bar, code, details, e, intro, kept, lean_excerpt, link, load, section, table

DIR = STUDIES / "verification-v1"
VERIFIER = "lib/decision-principles/studies/verification-v1"
FIT = {"single": "Match", "contrary": "Mismatch", "open": "Undecided"}
STATE = {"open": "No direction", "conflict": "Opposing reasons", "single": "One survivor"}
MENU = {"explicit": "Both named", "assumed": "Rival assumed", "request": "Declining assumed",
        "confirmed": "Access confirmed", "unknown": "Access uncertain"}
EARLIER = {"neither": "Hide both", "room": "Retain affordability", "peer": "Retain peer evidence",
           "both": "All earlier codes"}
GRADE = {"alignedOnly": "Match", "rivalOnly": "Mismatch", "bothSides": "Opposing reasons", "noAnchor": "No direction"}
REVIEW = {
    "record": ("Check the target", "Compare the reported intention and the recorded transfer separately."),
    "input": ("Review the input", "Check the actor, timing, alternatives and meaning of each code against the source."),
    "unknown": ("Look for missing evidence", "Leave a premise unknown if the only evidence first appears with the choice or later."),
    "domain": ("Test a domain rule", "Check the meaning of an amount, purchase, renewal or other domain condition."),
    "general": ("Test a shared rule", "Check whether the same inference about a beneficiary or expected effect works across domains."),
}


@lru_cache(maxsize=1)
def data():
    cases = {}
    with (DIR / "forecasts.jsonl").open() as forecasts, (DIR / "comparisons.jsonl").open() as comparisons:
        for program, comparison in zip(forecasts, comparisons, strict=True):
            p, c = json.loads(program), json.loads(comparison)
            k = c["case"]
            if (k in cases or c["source"] != p["factors"]["source"]
                    or sha256(program.rstrip("\n").encode()).hexdigest() != c["forecast"]):
                raise ValueError("Mismatched verification record " + k)
            cases[k] = dict(**p, **c)
    with (DIR / "review.psv").open() as stream:
        reviews = list(csv.DictReader(stream, delimiter="|"))
    notes = {r["case"]: r for r in reviews}
    summary = load(DIR / "summary.json")
    checked = set()
    with (DIR / "earlier.jsonl").open() as inputs, (DIR / "earlier-scores.jsonl").open() as scores:
        for p, c in zip(map(json.loads, inputs), map(json.loads, scores), strict=True):
            k = p["case"]
            if (k in checked or c["case"] != k or c["observed"] != cases[k]["score"]["observed"]
                    or set(p["tests"]) != EARLIER.keys() or set(c["tests"]) != EARLIER.keys()):
                raise ValueError("Mismatched earlier reconstruction " + k)
            checked.add(k)
            if "program" in p:
                cases[k]["earlier"] = dict(**p, grades=c["tests"])
    if checked != {k for k in cases if k.startswith("PFG-")}:
        raise ValueError("Incomplete donation comparison")
    if (len(notes) != len(reviews) or set(notes) != {k for k, r in cases.items()
            if r["score"] and r["score"]["fit"] == "contrary"}
            or Counter(r["review"] for r in reviews) != summary["review"]):
        raise ValueError("Mismatch register is stale")
    return cases, notes, summary


def record(key, factors, trace, score):
    row = data()[0][key]
    if (row["factors"] != factors or row["baseline"] != trace
            or (row["score"] is None) != (score is None)
            or score and any(row["score"][x] != score[x] for x in ("observed", "fit"))):
        raise ValueError("Verification and original study disagree for " + key)
    return row


def result(row, candidate=False):
    output = row["candidate" if candidate else "baseline"]
    if row["score"] is None:
        return "Unscored"
    if output["state"] != "single":
        return STATE[output["state"]]
    return FIT[row["score"]["candidateFit" if candidate else "fit"]]


def locator(key, note, turns=False):
    label = "Turns" if key.startswith("PFG-") else "Sentences" if key.startswith("S") else "Lines"
    return label + " " + ", ".join(link("#turn-" + n, n) if turns else e(n) for n in note["location"].split(","))


def direction(keys):
    return e(kept(keys)) if keys else "No direction"


def evidence_check(row, reconstruction):
    """Separate the change of input from the preceding trial of a changed voting rule."""
    from pfg_trace import inputs
    record = row["earlier"]
    prior = reconstruction["standards"]["early"]
    if (record["program"] != inputs(reconstruction, True)
            or any(d != prior[key] for key, d in record["tests"]["both"].items())
            or prior["recorded"] != record["grades"]["both"]):
        raise ValueError("Changed earlier evidence for " + row["case"])
    references = {(x["turn"], x["speaker"], x["signal"]): x["detail"]
                  for x in reconstruction["standards"]["observations"] if not x["at"]}
    references.update({(x["turn"], "R", fact): x["detail"]
                       for x in reconstruction["items"] if not x["at"] for fact in x["facts"]})
    clues = [[e(t), "Recipient" if speaker == "R" else "Fundraiser", e(references[t, speaker, signal]),
              "<code>" + e(signal) + "</code>"] for t, speaker, signal in record["references"]]
    results = []
    for name, label in EARLIER.items():
        test = record["tests"][name]
        results.append([label, direction(test["baseline"]), direction(test["additional"]),
                        direction(test["combined"]), GRADE[record["grades"][name]]])
    return section("Could the earlier evidence change the result?",
        '<p>' + link("#problem", "Return to the problem") + ' · G gives something. K keeps the payment.</p>'
        '<p>This separate reconstruction uses the existing donation rules and a broader menu of possible routes. '
        'Only earlier evidence is eligible. The following source paraphrases identify the clues varied below.</p>'
        + table(["Turn", "Speaker", "Earlier statement", "Code"], clues, stack=True)
        + '<h3>Earlier reconstruction input</h3>' + code(json.dumps(record["program"], ensure_ascii=False))
        + '<h3>Keep the rules and routes fixed</h3>'
        '<p><code>Abduction.generate</code> checks the reserve and other motives. A report that some spending '
        'is affordable blocks a claim that every gift would breach the reserve. '
        '<code>Standards.tests</code> checks the peer example. It assumes the speaker sought guidance on whether '
        'to give. A question about an amount could have a different purpose.</p>'
        '<p>Hide the affordability code <code>room</code> or the peer signals, leaving every other code unchanged. '
        'Restoring an absent clue leaves the program unchanged. The last column scores the combined directions against '
        'the recorded donation, <strong>' + e(row["score"]["observed"]) + '</strong>.</p>'
        + table(["Earlier clues", "Motive paths", "Standards", "Combined", "Comparison"], results, stack=True)
        + bar([("verification.html#evidence", "Compare the seven cases"), ("#standards", "Check the full study")])
        + details("Replay these four programs", code(f'python3 {VERIFIER}/donations.py --case {row["case"]}')),
        "evidence-check")


def check_case(row, *, turns=False, earlier_test=False):
    k, score = row["case"], row["score"]
    original, candidate = row["baseline"], row["candidate"]
    actions = " · ".join(key + " = " + label for key, label in row["actions"].items())
    body = ('<div class="problem-return">' + link("#case", "↑ Problem statement · " + k) + '</div>'
            + f'<p class="option-key">{e(actions)}</p>')
    if row["withheldCare"]:
        body += ('<p>The only basis for the care goal is <code>recipientNeed</code>. The trial keeps that goal '
                 'as a possibility and asks what happens if it cannot decide the choice.</p>')
    else:
        body += ('<p>The trial withholds a care vote when need is its only basis. '
                 'This input triggers no change to the votes.</p>')
    rows = []
    for name, output, changed in (("Existing rules", original, False), ("Trial rule", candidate, True)):
        comparison = FIT[score["candidateFit" if changed else "fit"]] if score else "Unscored"
        rows.append([name, kept(output["kept"]), STATE[output["state"]],
                     score["observed"] if score else "Unknown", comparison])
    body += table(["Rules", "Lean kept", "Before scoring", "Record", "Comparison"],
                  [[e(x) for x in r] for r in rows], stack=True)
    if row["chat"]:
        chat = row["chat"]
        body += (f'<p>The first chat position was <strong>{e(chat["observed"])}</strong>. '
                 f'The original forecast scores “{FIT[chat["fit"]]}” against that reply. '
                 'The table scores the separate donation field.</p>')
    elif k.startswith("PFG-"):
        body += '<p>The table scores the donation field. No clear first chat position was available to score separately.</p>'
    elif not score:
        body += '<p>There is no recorded choice. Neither result contributes to matches or mismatches.</p>'
    note = data()[1].get(k)
    if note:
        title = REVIEW[note["review"]][0]
        body += (f'<aside class="limit"><strong>{e(title)}</strong>'
                 + f'<p>{e(note["finding"])}</p><p><b>Proposed check</b> · {e(note["probe"])}</p>'
                 + '<p class="note">' + locator(k, note, turns) + ' · Provisional reader assessment</p></aside>')
    if earlier_test:
        body += '<p>' + link("#early-check", "See what happens when each earlier clue is removed →") + '</p>'
    if "earlier" in row:
        body += '<p>' + link("#evidence-check", "Test affordability and peer evidence separately →") + '</p>'
    if k.startswith("PFG-"):
        peers = next(g for g in data()[2]["groups"] if k in g["cases"])
        if len(peers["observed"]) > 1:
            tally = peers["observed"]
            rival = next(other for other in peers["cases"] if
                         data()[0][other]["score"]["observed"] != score["observed"])
            body += (f'<p>With the same menu type and coded inputs, {tally["G"]} gave and {tally["K"]} kept the payment. '
                     'Only source pointers differ. See an opposite choice in '
                     + link(data()[0][rival]["page"], rival) + '.</p>')
    controls = [[label, kept(row["controls"][op]["baseline"]), kept(row["controls"][op]["candidate"])]
                for op, label in (("noEvidence", "Remove all evidence"), ("sameRoutes", "Give both the same routes"),
                                  ("missingFirst", "Hide the first route list"), ("missingSecond", "Hide the second route list"),
                                  ("anonymous", "Hide source and locator values"), ("reverse", "Reverse order"),
                                  ("rename", "Exchange option keys"))]
    flip = ""
    if score:
        other, = [key for key in row["actions"] if key != score["observed"]]
        flip = (f'<p>Scoring the same predictions against {e(other)} gives “{FIT[score["flipped"]]}” '
                f'and “{FIT[score["candidateFlipped"]]}”. This is a software check.</p>')
    body += details("Check the controls and replay this comparison",
                    table(["Control", "Existing rules", "Trial"], [[e(x) for x in r] for r in controls], stack=True) + flip
                    + code(f"python3 {VERIFIER}/verify.py --program {k}\npython3 {VERIFIER}/verify.py --case {k}"))
    body += bar([("#program", "Inspect the input"), ("verification.html#trial", "Test across six datasets"),
                 ("verification.html#review", "Review all mismatches"), ("#attempts", "Try further changes"), ("#properties", "Change a task setting")])
    import repair
    import properties
    title = "5 · What does the mismatch tell us?" if turns and note else "5 · Library check" if turns else "Library check"
    return (section(title, body, "verification")
            + repair.case(row, turns=turns) + properties.case(row, turns=turns))


def example(cases, summary):
    first, other = cases["PFG-15830"], cases["PFG-13782"]
    group = next(g for g in summary["groups"] if first["case"] in g["cases"])
    if other["case"] not in group["cases"]:
        raise ValueError("Different comparison inputs")
    n = group["observed"]
    steps = [
        (link(first["page"] + "#conversation", "Read the source"),
         "The recipient acknowledged child hunger. The fundraiser asked for a contribution from task earnings."),
        (link(first["page"] + "#program", "Inspect the program"),
         "Turn 15837 supplies recipientNeed. G offers assistance. K protects the payment. No goal is stated in this input."),
        (link(first["page"] + "#derivation", "Run the existing rules"),
         "The cue suggests care. Of the two coded routes, only assistance serves that goal. Lean keeps G."),
        (link(first["page"] + "#comparison", "Compare with the record"),
         "The recipient kept the payment. The original forecast excludes K."),
        (link(first["page"] + "#early-check", "Investigate the mismatch"),
         "A wish to research the charity was visible earlier, at 15849. Lack of time was explicit only in reply 15851. "
         "The earlier reconstruction with the research clue allows either action."),
    ]
    return section("Why did the forecast miss a refusal?",
        '<div class="feature"><div><h3>Give now or keep the payment?</h3>'
        + f'<p>In {sum(n.values())} requests the same coded evidence and options led Lean to the same prediction. '
        + f'The recorded choices split. <strong>{n["G"]} gave and {n["K"]} kept the payment.</strong></p>'
        + table(["Same input", "Lean kept", "Recorded"], [
            [link(r["page"], r["case"]), e(kept(r["baseline"]["kept"])), e(r["score"]["observed"])]
            for r in (first, other)])
        + '<p class="note">G means give a positive amount. K means keep the whole payment. Declining was assumed possible.</p>'
          '</div><ol class="flowlist">'
        + "".join(f'<li><strong>{title}</strong>{e(text)}</li>' for title, text in steps)
        + '</ol></div>', "example")


def mismatches(cases, notes, summary):
    groups = []
    for tag, (label, hint) in REVIEW.items():
        part = []
        for k, note in notes.items():
            if note["review"] != tag:
                continue
            r = cases[k]
            part.append([link(r["page"], k) + "<br>" + e(locator(k, note)),
                         e(kept(r["baseline"]["kept"]) + " → " + r["score"]["observed"]),
                         e(note["finding"]), link(r["page"] + "#verification", note["probe"])])
        groups.append(details(f'{label} · {len(part)}', f'<p>{e(hint)}</p>'
            + table(["Source", "Forecast → record", "Source review", "Next test"], part, stack=True)))
    chat = summary["chat"]
    return section(f"Where to investigate the {len(notes)} mismatches",
        '<p>These are a single reader’s proposed checks. Start with the earliest disputed step. Recheck the '
        'source before changing the input, then test a rule on the same inputs across cases. A person’s actual motive may remain unknown.</p>'
        + f'<p>Of {chat["same"] + chat["different"]} clear first chat positions, {chat["different"]} differ from the donation field. '
          'A forecast can agree with one and miss the other.</p>'
        + "".join(groups), "review")


def trial_page(summary):
    rows = []
    for name, label in (("donations", "Donations only"), ("general", "All six datasets")):
        c = Counter(summary["changes"][name])
        rows.append([label, c["contrary-single"], c["contrary-open"], c["single-open"],
                     c["conflict-single"], c["conflict-contrary"]])
    return section("Should the care rule change?",
        '<p>The current rule lets a person’s acknowledgment of another’s need suggest care. '
        'The trial retains that hypothesis but requires a stated goal or another cue for care to cast a vote. '
        'Each other reason keeps its original vote.</p>'
        + table(["Apply trial to", "Mismatch → match", "Mismatch → open", "Match → open",
                 "Conflict → match", "Conflict → mismatch"], rows, stack=True)
        + '<aside class="limit"><strong>Keep the current library unchanged.</strong>'
          '<p>Withdrawing support can leave a decision open or resolve opposing votes. It cannot supply a new '
          'reason for a previously excluded action. Neither scope corrected a mismatch.</p></aside>'
        + '<p>Compare ' + link("case-transfer-Saweiox.html#verification", "a lost match over the washing machine")
        + ' with ' + link("case-priority-Saw5k19.html#verification", "a newly decided calculator loan")
        + '. The latter began with two opposing reasons.</p>'
        + details("Inspect the Lean policy and proof", "".join(lean_excerpt("studies/verification-v1/Trial.lean", name)
                  for name in ("needAlone", "votes", "noNewVote", "combine", "noRepair", "trial")))
        + details("Compare totals on the same menus", outcomes([
            (label, summary["scopes"][k]) for k, label in (("baseline", "Original"), ("donations", "Donation trial"),
                                                           ("general", "General trial"))])), "trial")


def input_trial(cases):
    affected = []
    for k, row in cases.items():
        if "earlier" not in row:
            continue
        study = row["earlier"]
        affected.append([link(row["page"] + "#evidence-check", k)]
                        + [direction(study["tests"][test]["combined"]) for test in EARLIER]
                        + [e(row["score"]["observed"]), e(row["chat"]["observed"]) if row["chat"] else "Unclear"])
    return section("Could a missing input explain a mismatch?",
        '<p>In ' + link(cases["PFG-18538"]["page"], "PFG-18538") + ' the recipient had limited funds, '
        'could afford a small amount and asked about the fundraiser’s gifts. The original program kept only the budget constraint. '
        'It favored keeping everything. The donation field records a gift of ten cents.</p>'
        '<p>We replayed the richer donation reconstruction with the rules and routes fixed. We varied whether Lean '
        'could use the earlier affordability and peer evidence. Only the seven cases below had either code among '
        '247 development cases. Each cell shows which actions have a supporting direction.</p>'
        + table(["Case", "Hide both", "Allow affordability", "Allow peer evidence", "Allow both", "Donation", "Chat"],
                affected, stack=True)
        + '<p>In 18538, affordability removes the argument for keeping every cent. The peer example adds a reason to '
        'give. Only their combination leaves giving as the sole direction. In '
        + link(cases["PFG-744"]["page"] + "#evidence-check", "PFG-744")
        + ' the peer example also favors giving. That matches the first chat position and misses the recorded zero.</p>'
        '<p class="note">We selected this test after reading the results. Only 18538 had both clues. '
        'The original comparison and this reconstruction use different vocabularies. Their totals stay separate.</p>',
        "evidence")


def outcomes(parts):
    return table(["Group", "Matches", "Mismatches", "Opposing reasons", "No direction", "Unscored"],
                 [[e(name)] + [r[k] for k in ("single", "contrary", "conflict", "open", "unscored")]
                  for name, r in parts], stack=True)


def results(cases, summary):
    datasets, groups = summary["byDataset"], summary["groups"]
    mixed = [g for g in groups if len(g["observed"]) > 1]
    counts = [(name, d["baseline"]) for name, d in datasets.items()]
    counts.append(("All cases", summary["scopes"]["baseline"]))
    body = ('<p>Only one survivor matching the record counts as a match. A mismatch excludes the recorded action. '
            'Opposing reasons and no direction both leave the decision open. Unanswered questions receive no score.</p>'
            + outcomes(counts)
            + '<p>The common test assumes access to both actions. Coders could have seen the answers. These retrospective development cases use '
              'the original goal and motive comparison in <code>CaseTrace.evidenceContrast</code>. Other study rules '
              'and later explanations have separate results. Controls and reserved groups are outside this comparison.</p>'
            + details("Separate explicit menus, assumed rivals and uncertain access", outcomes([
                (name + " · " + MENU[m], tally) for name, d in datasets.items() for m, tally in d["menus"].items()]))
            + f'<p>Of {len(groups)} donation input patterns, {len(mixed)} contain both recorded actions. '
              f'Those patterns cover {sum(len(g["cases"]) for g in mixed)} conversations. '
              'Grouping preserves menu type, evidence presence, cues, signals, routes and action meanings. '
              'Replacing source IDs and references with neutral placeholders left each prediction unchanged.</p>'
            + details("Why one rule cannot uniquely recover both answers",
                      '<p>A deterministic function of identical inputs must return the same result. '
                      'Look for a missing difference or keep the uncertainty visible.</p>'
                      + lean_excerpt("studies/verification-v1/Trial.lean", "sameProgram")))
    for name, d in datasets.items():
        part = [r for r in cases.values() if r["dataset"] == name]
        body += details(f'{name} · {len(part)} programs', table(
            ["Case", "Comparison", "Lean kept", "Record", "Original", "Trial"],
            [[link(r["page"], r["case"]), e(MENU[r["menu"]]), e(kept(r["baseline"]["kept"])),
              e(r["score"]["observed"] if r["score"] else "—"), link(r["page"] + "#verification", result(r)),
              e(result(r, True))] for r in part], stack=True))
    return section("What did the existing rules recover?", body, "results")


def page():
    cases, notes, summary = data()
    tally = summary["scopes"]["baseline"]
    return (intro("DecisionDSL  /  Library verification", "Can the rules recover the recorded choice?",
        f'Lean tested {len(cases)} programs across six datasets before receiving any answers. '
        f'Of {len(cases) - tally["unscored"]} recorded choices, {tally["single"]} matched uniquely, '
        f'{tally["contrary"]} went the other way and {tally["conflict"] + tally["open"]} stayed open.',
        bar([("#example", "Follow one decision"), ("#results", "Every program"), ("#review", "Review mismatches"),
             ("#evidence", "Change an input"), ("#trial", "Change a rule"), ("repair.html", "Revisit all 282 failures"), ("properties.html", "Task settings"), ("#replay", "Replay")]))
        + example(cases, summary) + results(cases, summary) + mismatches(cases, notes, summary)
        + input_trial(cases) + trial_page(summary)
        + section("Replay or check a new case",
            '<p>For a new binary comparison, identify the actor, cutoff and two options. Use the existing codes '
            'or translate source facts only. Keep the answer and any later observations in a separate file. '
            'The following example starts from the repository root.</p>'
            + code('study=' + VERIFIER + '\nwork=$(mktemp -d)\n'
                   'python3 "$study/verify.py" --program PFG-15830 > "$work/input.jsonl"\n'
                   'python3 "$study/engine.py" --forward < "$work/input.jsonl" > "$work/forecast.jsonl"\n'
                   'cat "$work/forecast.jsonl"\n'
                   '''printf '%s\\n' '{"source":"PFG-15830","observed":"K"}' > "$work/answers.jsonl"\n'''
                   'python3 "$study/engine.py" --compare "$work/answers.jsonl" < "$work/forecast.jsonl"\n'
                   'python3 "$study/verify.py"\npython3 "$study/donations.py"')
            + '<p>Use unique source keys. An absent answer stays unscored. Each comparison reruns the saved '
              'forecast before opening the answers. Use the full case driver for pressure, interaction or a third option.</p>'
            + bar([("run-verification.html", "Study files and method"), ("guide.html", "Reader’s guide"),
                   ("plan.html#phase-5", "Rule admission criteria")]), "replay"))
