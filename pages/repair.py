"""Read the repair-v1 archives. Only the study drivers can produce a prediction."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import gzip
from hashlib import sha256
import json

from research import (
    STUDIES,
    bar,
    code,
    details,
    e,
    intro,
    kpis,
    lean_excerpt,
    link,
    load,
    section,
    table,
    words,
)
import repair_program

DIR = STUDIES / "repair-v1"
PATH = "lib/decision-principles/studies/repair-v1"
STAGES = ("translation", "events", "scope", "inquiries", "routes", "final")
STAGE_NAMES = (
    "Original and revised programs",
    "Changes in circumstances",
    "Scope and timing",
    "Payment questions",
    "Broader routes and relationships",
    "Final comparisons",
)
GRADES = {"single": "Match", "contrary": "Mismatch", "open": "Undecided", None: "Unscored"}
STATUS = {
    "recovered": "Recovered by the study policy",
    "alternative": "Fits under another assumption",
    "onlyRival": "Only the rival has support",
    "noDirection": "No distinguishing reason",
    "retained": "Earlier match preserved",
    "withdrawn": "Earlier match withdrawn",
    "unscored": "No recorded choice",
}
REMOVALS = {
    "revision": "Changes to the original CaseTrace program",
    "context": "Extra speaker or personal context",
    "event": "Changed circumstances, rating details or partial offer",
    "timing": "Scope and timing of the check",
    "exchange": "Question, reply and reaction",
    "attribute": "Additional feature comparison",
    "method": "Subject of the payment inquiry",
    "expanded": "Expanded routes or relationships",
}
PHRASE = {
    "flexibleGift": "Give a smaller amount",
    "separateChannel": "Keep this payment for now",
    "serviceInstead": "Help through service",
    "path.avoidUncertainty": "Avoid an uncertain transfer",
    "otherPriority": "Keep resources for another priority",
    "sectorCaution": "Act on sector concerns",
    "differentFocus": "Keep the focus on another cause",
    "pastSuffices": "Treat earlier help as sufficient",
    "partialOpportunity": "Use the option of giving part",
    "taskMethod": "Use the stated payment method",
    "noncashPractice": "Use the other form of support",
    "currentCheck": "Wait to check this offer",
    "unmetCondition": "Wait for an unmet condition",
    "research": "Research before committing",
    "peerExample": "Follow the requested peer example",
    "financialResilience": "Protect a financial reserve",
    "sustainBond": "Maintain a relationship",
    "specificDoubt": "Avoid an uncertain transfer",
    "reliability": "Check the claim",
    "methodBeforeStudy": "Use the stated payment method now",
    "impactUnanswered": "Wait for evidence of impact",
    "priorCommitment": "Honor a prior practice or commitment",
    "valuedImpact": "Act on perceived impact",
    "care": "Help someone in need",
    "valuedHelp": "Give help the person values",
    "event.friction": "Avoid a repeat of the earlier difficulty",
    "event.exposure": "Limit direct exposure",
    "event.breach": "Respond to a prior boundary violation",
    "event.careRequest": "Meet the specific request for care",
    "event.priorLimit": "Respect the earlier boundary",
    "event.strained": "Avoid the strained setting",
    "attribute.fee": "Avoid the specified charge",
    "attribute.urgent": "Protect time for an urgent task",
    "attribute.available": "Use a known opportunity",
    "attribute.exposure": "Avoid another direct encounter",
    "attribute.novel": "Try a different approach",
    "attribute.expression": "Voice an existing grievance",
    "attribute.prompt": "Complete the transaction promptly",
    "attribute.manual": "Take manual control",
    "feature.need": "Meet a current need",
    "feature.harm": "Avoid a prior problem",
    "feature.fear": "Avoid a feared outcome",
    "endpoints": "Exclude an extreme rating",
}
FAMILIES = {
    "doubt": "Doubt about the offer",
    "sector": "Concern about charities generally",
    "focus": "Focus on another cause",
    "channel": "Another way to help",
    "history": "An earlier gift may suffice",
    "check": "Check the claim first",
    "size": "A smaller gift may fit the budget",
    "method": "A practical way to give",
}
SCOPES = {
    "plan": "The recipient plans to look into this organization. The timing alone does not make research mandatory.",
    "before": "The recipient describes a check or request for information before committing.",
    "standard": "The recipient states a general standard. Whether it has been met here is unknown.",
    "habit": "The recipient describes a usual practice of researching charities.",
    "after": "The recipient plans to visit the site after the task.",
    "willing": "The recipient is willing to research the charity. The timing is uncertain.",
}
CUES = {
    "context": "Background or conversation",
    "information": "Request for information",
    "approval": "Favorable comment",
    "otherGiving": "Earlier giving elsewhere",
    "repeatedGiving": "Repeated giving",
    "otherService": "Other forms of service",
    "otherFocus": "Other funding priority",
    "methodQuestion": "Question about giving",
    "sectorConcern": "Concern about charities in general",
    "specificConcern": "Concern about this charity",
    "researchPlan": "Research mentioned",
    "infrequent": "Infrequent giving",
    "limitedBudget": "Personal budget pressure",
    "payConcern": "Concern about the payment",
    "boundary": "Statement near the decision, excluded as a tie breaker",
    "cashAlternative": "Noncash alternative",
    "checkCondition": "Verification condition",
    "checkPending": "Unresolved verification",
    "activeAim": "Personal goal of helping",
    "helpValue": "Value placed on helping",
    "impactAssessment": "Assessment of impact",
    "sameCausePast": "Prior gift to this cause",
    "serviceQuestion": "Question about volunteering",
    "peerHistory": "Fundraiser's earlier giving",
    "peerPlan": "Fundraiser's intended gift",
    "noReplyToCheck": "No substantive answer to the check",
}


def digest(x):
    return sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def rows(name):
    with gzip.open(DIR / (name + ".jsonl.gz"), "rt") as stream:
        seq = list(map(json.loads, stream))
    result = {x["case"]: x for x in seq}
    if len(result) != len(seq):
        raise ValueError("Repeated repair entry in " + name)
    return result


@lru_cache(maxsize=1)
def data():
    import verification

    original = verification.data()[0]
    summary = load(DIR / "summary.json")
    catalog = load(DIR / "policies.json")
    archives = [
        rows(n)
        for n in (
            "programs",
            "forecasts",
            "scores",
            "review",
            "sensitivity",
            "challenge-forward",
            "challenge-scores",
        )
    ]
    timing = rows("timing")
    if any(a.keys() != original.keys() for a in archives) or summary["total"] != len(original):
        raise ValueError("Different repair and verification cases")
    evidence = defaultdict(dict)
    for name in (
        "dialogues",
        "offers",
        "checks",
        "exchanges",
        "inquiries",
        "accounts",
        "changes",
        "ratings",
        "contrasts",
        "connections",
        "questions",
    ):
        with (DIR / (name + ".psv")).open() as stream:
            for r in csv.DictReader(stream, delimiter="|"):
                evidence[r["case"]][name] = r
    entries = {}
    for k, base in original.items():
        packaged, run, score, review, test, later, later_score = [a[k] for a in archives]
        p = packaged["program"]
        attempts = [t for stage in STAGES for t in run[stage]["attempts"]]
        trials = {t["name"]: t for t in attempts}
        if (
            digest(p) != run["program"]
            or digest(run) != score["forecast"]
            or digest(attempts) != test["attempts"]
            or test["program"] != run["program"]
            or later["program"] != run["program"]
            or later["attempts"] != test["attempts"]
            or digest({name: x for name, x in later.items() if name != "case"}) != later_score["forecast"]
            or later["trials"][0]["result"] != test["full"]["result"]
            or any(
                (later_score[n] and later_score[n][later["trials"][0]["code"]])
                != (score[n] and score[n]["bounded"])
                for n in ("primary", "chat")
            )
            or test["full"] != trials["bounded"]
            or review["kept"] != test["full"]["result"]["kept"]
            or p["early"]["models"]["original"] != base["factors"]
            or run["translation"]["traces"]["original"] != base["baseline"]
            or score["observed"] != (base["score"] and base["score"]["observed"])
            or score["position"] != (base["chat"] and base["chat"]["observed"])
            or review["question"] != evidence[k].get("questions", {}).get("missing")
            or review["page"] != base["page"]
            or list(trials) != [n for t in STAGES for n in catalog["stages"][t]]
        ):
            raise ValueError("Stale repair material for " + k)
        entries[k] = dict(
            program=repair_program.display(p),
            trials=trials,
            run=run,
            score=score,
            later=later,
            later_score=later_score,
            review=review,
            test=test,
            evidence=evidence[k],
            timing=timing.get(k),
            base=base,
        )
    if Counter(v["review"]["diagnostic"] for v in entries.values()) != summary["diagnoses"]:
        raise ValueError("Repair register changed")
    return entries, summary, catalog


def label(name):
    return PHRASE.get(name, words(name.replace(".", " ")).capitalize())


def action(v):
    return e(v[0]) if len(v) == 1 else "Both" if v else "Neither"


def survivors(v):
    return e(v[0]) if len(v) == 1 else "both actions" if v else "neither action"


def names(vs):
    return [(r["name"], r["supports"]) if isinstance(r, dict) else tuple(r) for r in vs]


def reasons(t):
    final = t["result"]["first"]
    return [(n, a) for n, a in names(t["reasons"]) if n in final]


def describe(t):
    return " · ".join(e(label(n)) + " → " + e(k) for n, k in reasons(t)) or "No distinction"


def outcome(t, grade):
    if grade is None:
        return "Unscored"
    if grade == "open":
        return "Opposing reasons" if t["result"]["state"] == "conflict" else "No direction"
    return GRADES[grade]


def source_evidence(v, turns):
    ev = v["evidence"]

    def loc(n):
        return link("#turn-" + n, n) if turns else e(n)

    if "dialogues" in ev:
        d = ev["dialogues"]
        rows = []
        for who, key in (("Recipient", "recipient"), ("Fundraiser", "fundraiser")):
            if d[key] != "-":
                for pair in d[key].split(","):
                    tag, number = pair.split("@")
                    rows.append((int(number), [who, loc(number), e(CUES[tag])]))
        offer = ev["offers"]
        partial = (
            "A partial gift was mentioned. Affordability remains a separate question."
            if offer["portionMentioned"] == "yes"
            else "No partial amount was coded for the first offer."
        )
        rows.append((int(offer["turn"]), ["Fundraiser", loc(offer["turn"]), partial]))
        content = ""
        if d["recipientTurns"] == "0":
            content += "<p>The recipient had no earlier speaking turn. The offer gives us no personal preference.</p>"
        if "checks" in ev:
            check = ev["checks"]
            content += "<p>Turn " + loc(check["turn"]) + " · " + e(SCOPES[check["scope"]]) + "</p>"
        if "inquiries" in ev:
            r = ev["inquiries"]
            rows.append(
                (
                    int(r["turn"]),
                    [
                        "Both",
                        loc(r["turn"]) + "–" + loc(r["reply"]),
                        "Question about "
                        + e(words(r["question"]))
                        + ". Reply type · "
                        + e(words(r["information"])),
                    ],
                )
            )
        if "exchanges" in ev:
            r = ev["exchanges"]
            refs = ", ".join(loc(r[n]) for n in ("question", "reply", "response") if r[n] != "-")
            rows.append(
                (
                    int(r["question"]),
                    [
                        "Exchange",
                        refs,
                        "Topic · "
                        + e(r["topic"])
                        + ". Fundraiser reply · "
                        + e(r["answer"])
                        + ". Recipient reaction · "
                        + e(r["reaction"])
                        + ".",
                    ],
                )
            )
        content += table(["Speaker", "Turn", "Earlier observation"], [x[1] for x in sorted(rows)], stack=True)
        return content
    text = []
    for key, row in (
        ("accounts", "Initial review"),
        ("changes", "Circumstance"),
        ("contrasts", "Other feature"),
    ):
        if key not in ev:
            continue
        r = ev[key]
        if r.get("basis") in ("atGoal", "atAvoid", "atFear"):
            continue
        text.append(
            [e(row), e(r["lines"].replace(",", ", ")), e(r["feature"]), e(r["featureA"]), e(r["featureB"])]
        )
    parts = (
        [table(["Review", "Lines", "Same property for both actions", "A", "B"], text, stack=True)]
        if text
        else []
    )
    if "ratings" in ev:
        r = ev["ratings"]
        parts.append(
            f'<p>Rating comparison · A = {e(r["ratingA"])}, B = {e(r["ratingB"])}. '
            f'Merit · {e(r["merit"])}. Defect · {e(r["defect"])}. Lines {e(r["lines"])}.</p>'
        )
    if "connections" in ev:
        r = ev["connections"]
        parts.append(
            f'<p>Relationship tested · {e(r["tie"])}. Source lines {e(r["lines"])}. '
            "The control allows both actions to preserve contact.</p>"
        )
    if not parts:
        parts.append(
            "<p>The extra reason is first described with the decision. It is withheld from this program.</p>"
        )
    return "".join(parts)


def input_changes(v):
    """Compare the actual CaseTrace fields. More specific references alone make no new fact."""
    models = v["program"]["early"]["models"]
    start, after = models["original"], models["revised"]
    facts = [
        (key, start[key], after[key])
        for key in ("cues", "stated", "signal", "basis")
        if start[key] != after[key]
    ]
    routes = [
        (a["key"] + " · routes", a["routes"], b["routes"])
        for a, b in zip(start["options"], after["options"], strict=True)
        if a["routes"] != b["routes"]
    ]
    return facts, routes


def revised_input(v):
    facts, routes = input_changes(v)
    if not facts and not routes:
        return (
            '<p class="note">The original CaseTrace facts and routes stay the same. '
            "The extra observations enter the separate rule tests below.</p>"
        )

    def render(values):
        if values is None:
            return "Unknown"
        if isinstance(values, list):
            return " · ".join("<code>" + e(x) + "</code>" for x in values) or "None coded"
        return "<code>" + e(values) + "</code>"

    content = '<h3 id="repair-edits">What changed in the CaseTrace input?</h3>'
    content += table(
        ["Field", "Original", "Revised"],
        [[e(field), render(before), render(after)] for field, before, after in facts + routes],
        stack=True,
    )
    original = v["program"]["early"]["models"]["original"]
    revised = v["program"]["early"]["models"]["revised"]
    if "sourceDoubt" in revised["cues"] and "sourceDoubt" not in original["cues"]:
        content += (
            "<p>The revision tests a possible reason to check the claim. "
            "The code <code>sourceDoubt</code> alone cannot establish distrust.</p>"
        )
    if routes:
        content += (
            "<p>A route describes what an action could allow. "
            "An unknown route leaves the comparison unresolved.</p>"
        )
    return content


def reasoning(v):
    t = v["trials"]
    run = v["run"]
    facts, routes = input_changes(v)

    def item(name, tag):
        return [e(tag), describe(t[name]), action(t[name]["result"]["kept"])]

    checks = [item("original", "Original program")]
    if facts:
        checks.append(item("evidence", "Change facts only"))
    if routes:
        checks.append(item("routes", "Change routes only"))
    if facts and routes:
        checks.append(item("revised", "Change both"))
    checks.append(item("context", "Add contextual reasons"))
    checks.append(item("bounded", "Study policy"))
    body = (
        '<h3 id="repair-run">Apply the rules before scoring</h3>'
        "<p>CaseTrace checks which action can serve each suggested goal. A reason can distinguish the "
        "actions only when one survives. The study tests which reasons should take priority.</p>"
    )
    body += table(["Test", "Leading reasons", "Kept"], checks, stack=True)
    stages = reasons(t["bounded"])
    used = {n for n, _ in stages}
    explanation = []
    if "currentCheck" in used:
        explanation.append(
            "The policy gives a check on this particular offer priority over general concern "
            "for the cause. It assumes the person will wait before contributing."
        )
    if "sustainBond" in used:
        explanation.append(
            "A prior relationship suggests maintaining contact. The comparison depends on whether "
            "the other action also maintains it."
        )
    if "peerExample" in used:
        explanation.append(
            "This reading assumes the person uses the peer’s example to decide whether to give. "
            "It might influence only the amount."
        )
    if "unmetCondition" in used:
        explanation.append(
            "The recipient placed a condition before commitment and the earlier conversation "
            "left the check outstanding. The policy gives it priority."
        )
    if "methodBeforeStudy" in used:
        explanation.append(
            "This reading gives a practical inquiry with a stated payment method priority over "
            "a possible later review."
        )
    if "priorCommitment" in used and "sustainBond" in used:
        explanation.append(
            "A standing practice points the other way. Without a comparison of their importance, "
            "both actions remain possible."
        )
    if "care" in used:
        explanation.append(
            "Recognizing a need can suggest a care goal. Treating it as a personal reason to act "
            "is a hypothesis."
        )
    for prefix, field in (("event.", "changes"), ("attribute.", "contrasts"), ("feature.", "accounts")):
        if field in v["evidence"] and any(n.startswith(prefix) for n in used):
            explanation.append(v["evidence"][field]["limit"])
    if not stages:
        if not run["final"]["available"]:
            explanation.append(
                "At least one revised route is unknown. The policy cannot fill this gap by "
                "restoring a discarded comparison."
            )
        elif run["priority"]["reasons"]:
            explanation.append(
                "Other readings suggest a direction. No accepted reason in the study policy "
                "distinguishes the actions here."
            )
        else:
            explanation.append(
                "None of the tested reasons distinguishes these actions on the earlier information."
            )
    if explanation:
        body += "<p>" + e(" ".join(explanation)) + "</p>"
    changes = [
        [e(REMOVALS[n]), describe(m), action(m["result"]["kept"])]
        for n, m in v["test"]["without"].items()
        if m["result"]["kept"] != t["bounded"]["result"]["kept"]
    ]
    if changes:
        body += "<h3>Which inputs change the result?</h3>" + table(
            ["Remove", "Remaining reasons", "Kept"], changes, stack=True
        )
    else:
        body += '<p class="note">Removing any one of the eight extra input groups left these survivors unchanged.</p>'
    trace = dict(
        caseTrace=run["translation"]["traces"]["revised"],
        conditions=run["translation"]["paths"],
        alternativeChains=run["translation"]["chains"],
        standards=run["translation"]["tests"],
        event=run["events"]["event"],
        timing=run["scope"]["signals"],
        inquiry=run["inquiries"]["evidence"],
        scope=run["scope"]["specific"],
        eligibility=run["final"]["eligible"],
        final=t["bounded"],
    )
    return body + details("Inspect the intermediate Lean results", code(json.dumps(trace, indent=2)))


def compare(v):
    r, scores, trials = v["review"], v["score"], v["trials"]
    g = scores["primary"]
    trial = trials["bounded"]
    title = '<h3 id="repair-result">Compare with the record</h3>'
    if not g:
        return title + (
            "<p><strong>Unscored.</strong> There is no recorded action. The study policy retained "
            + survivors(r["kept"])
            + ". This program is a control.</p>"
        )
    description = outcome(trial, g["bounded"])
    body = (
        f'<p><strong>{e(description)}.</strong> Lean kept {survivors(r["kept"])}. '
        f'The recorded action was {e(scores["observed"])}. '
        f'The original trial returned “{e(GRADES[g["original"]])}”.</p>'
    )
    if r["earlier"]:
        body += (
            f'<p>The first clear chat position was {e(r["earlier"])}. Against that separate target '
            f'the trial returned “{e(GRADES[scores["chat"]["bounded"]])}”.</p>'
        )
    if r["diagnostic"] == "withdrawn":
        body += (
            "<p><strong>Lost match.</strong> The earlier program selected the recorded key. "
            + e(v["evidence"]["accounts"]["limit"])
            + "</p>"
        )
    if r["question"]:
        message = (
            "All tested directions favor the rival."
            if r["diagnostic"] == "onlyRival"
            else "The tests produced no direction for either action."
        )
        body += (
            '<aside class="limit"><strong>' + message + "</strong><p>Changing the priority of these reasons "
            "cannot recover the choice. " + e(r["question"]) + "</p></aside>"
        )
    elif r["diagnostic"] == "alternative":
        winner = r["reasons"][0]
        body += (
            f"<p>A separate test promotes <code>{e(winner)}</code> to first place. It selects "
            f'{e(r["observed"])} here. The record gives no independent evidence for that priority.</p>'
        )
    elif r["diagnostic"] == "recovered":
        body += (
            "<p>This is one possible reconstruction. The result depends on the coded circumstances "
            "and the priority rule. The person’s actual motive can remain unknown.</p>"
        )
    group = r["collision"]
    if group:
        entries, _, _ = data()
        group_keys = group["cases"]
        seen = group["observed"]
        rival = next(k for k in group_keys if entries[k]["score"]["observed"] != scores["observed"])
        body += (
            f'<p>With these same inputs, {seen["G"]} gave and {seen["K"]} kept the payment. '
            + link(entries[rival]["review"]["page"] + "#attempts", "Compare " + rival)
            + " for the opposite recorded choice.</p>"
        )
    return title + body


def diagnostics(v):
    score, r, run = v["score"], v["review"], v["run"]
    g = score["primary"] or {}
    parts = []
    timing = v["timing"]
    if timing and "turn" in timing and (timing["signals"] or timing["facts"]):
        parts.append(
            "<p><strong>At disclosure only.</strong> Turn "
            + e(timing["turn"])
            + " supplied "
            + ", ".join("<code>" + e(c) + "</code>" for c in timing["facts"] + timing["signals"])
            + ". In the earlier donation reconstruction the supported directions went from "
            + action(timing["before"])
            + " to "
            + action(timing["after"])
            + ". These codes never enter the earlier forecast. A repeated code may leave that reconstruction unchanged.</p>"
        )
    elif timing and "disclosure" in timing:
        parts.append(
            "<p><strong>At disclosure only.</strong> "
            + e(v["evidence"]["accounts"]["limit"])
            + " The hypothetical comparison is excluded from the score.</p>"
        )
    if score["case"] in data()[1]["negativeOnly"]:
        parts.append(
            "<p>Only the reversal control fits the record. Deliberately inverting a prior habit "
            "does not supply evidence of a change.</p>"
        )
    by_result = defaultdict(list)
    for n, t in v["trials"].items():
        if n == "reverse":
            continue
        key = (tuple(t["result"]["kept"]), outcome(t, g.get(n)), tuple(reasons(t)))
        by_result[key].append(n)
    grouped = [
        [e(", ".join(ns)), e(" · ".join(n + " → " + k for n, k in rs) or "—"), action(ks), grade]
        for (ks, grade, rs), ns in by_result.items()
    ]
    ctrl = v["trials"]["reverse"]
    parts.append(
        details(
            "Compare all fixed policies",
            "<p>Runs with identical leading reasons, survivors "
            "and grades share a row. "
            + link("repair.html#policies", "Compare their results across all cases")
            + ".</p>"
            + table(["Policies", "Leading reasons", "Kept", "Comparison"], grouped, stack=True)
            + "<p>Reversal control · "
            + describe(ctrl)
            + ". Kept "
            + action(ctrl["result"]["kept"])
            + ". This control earns no recovery credit.</p>",
        )
    )
    seen = run["priority"]
    if seen["alone"]:
        pairs = Counter(action(ks) for _, ks in seen["pairs"])
        totals = ", ".join(f"{n} kept {label}" for label, n in sorted(pairs.items()))
        parts.append(
            details(
                "Give each reason priority",
                table(
                    ["Only leader", "Kept", "Comparison"],
                    [[e(name), action(ks), GRADES[g.get("prefer." + name)]] for name, ks in seen["alone"]],
                    stack=True,
                )
                + f'<p>Pairs tested · {len(seen["pairs"])}. '
                + (e(totals) + "." if totals else "")
                + " No pair produced a direction unavailable with a single leader. "
                + link("repair.html#stopping", "See the stopping test")
                + ".</p>",
            )
        )
    gaps = run["translation"]["questions"]
    if gaps:
        parts.append(
            details(
                "Which extra assumptions could separate the actions?",
                "<p>These hypothetical tests from <code>Gaps.enumerate</code> assume a motive and a route. "
                "They supply no evidence and earn no credit.</p>" + code(json.dumps(gaps, indent=2)),
            )
        )
    return "".join(parts)


def case_priority(v):
    run, scores = v["later"], v["later_score"]
    groups = run["groups"]
    if not groups:
        if v["review"]["after"] == "contrary":
            return (
                "<p>No competing reason applied in the "
                + link("repair.html#tradeoffs", "additional test of care and budget pressure")
                + ".</p>"
            )
        return ""
    content = (
        "<p>Could a more specific reason qualify the general goal? For this case the applicable "
        "assumptions are listed in code order.</p><ol>"
    )
    for n, vs in groups:
        content += (
            "<li>" + e(FAMILIES[n]) + " · " + " · ".join(e(rule) + " → " + e(k) for rule, k in vs) + "</li>"
        )
    content += (
        "</ol><p>Read one digit per assumption. A 0 omits it, a 1 gives it equal standing with the "
        "general goal and a 2 gives it priority. The first row repeats the study policy. Only the "
        "assumptions present here can change the result.</p>"
    )

    def grade(target, key):
        return GRADES[(scores[target] or {}).get(key)]

    content += table(
        ["Code", "Leading reasons", "Kept", "Donation", "First position"],
        [
            [
                e(t["code"]),
                describe(t),
                action(t["result"]["kept"]),
                grade("primary", t["code"]),
                grade("chat", t["code"]),
            ]
            for t in run["trials"]
        ],
        stack=True,
    )
    content += (
        "<p>" + link("repair.html#tradeoffs", "Compare all assignments across the whole cohort") + ".</p>"
    )
    return details("Challenge the general goal with a more specific reason", content)


def commands(k, record):
    cmd = (
        "study=" + PATH + "\nwork=$(mktemp -d)\n"
        f'python3 "$study/revisit.py" --program {k} > "$work/input.json"\n'
        'python3 "$study/sensitivity.py" --forward < "$work/input.json" > "$work/run.json"\n'
        'cat "$work/run.json"\n'
    )
    if record:
        cmd += f'python3 "$study/sensitivity.py" --compare {record} < "$work/run.json"\n'
    cmd += (
        'python3 "$study/challenge.py" --forward < "$work/input.json" > "$work/extra.json"\n'
        'cat "$work/extra.json"\n'
    )
    if record:
        cmd += f'python3 "$study/challenge.py" --compare {record} < "$work/extra.json"\n'
    return cmd + f'python3 "$study/revisit.py" --case {k}'


def case(row, turns=False):
    k = row["case"]
    v = data()[0][k]
    key = " · ".join(e(n) + " = " + e(name) for n, name in row["actions"].items())
    title = "6 · What changes on replay?" if turns else "What changes on replay?"
    return section(
        title,
        '<div class="problem-return">' + link("#problem", "↑ Problem statement · " + k) + "</div>"
        '<p class="option-key">' + key + "</p>"
        "<p>This follow-up tests the same two actions. It uses experimental rules developed after "
        "reviewing earlier errors. The original run above stays fixed.</p>"
        "<h3>Review the earlier inputs</h3>"
        + source_evidence(v, turns)
        + revised_input(v)
        + '<details id="repair-input"><summary>Full program without the choice</summary><div class="pad">'
        + code(json.dumps(v["program"], ensure_ascii=False, indent=2))
        + "<p>Copy this program into the forward command below. Proposed routes describe possibilities. "
        "A null value marks missing information.</p></div></details>"
        + reasoning(v)
        + compare(v)
        + diagnostics(v)
        + case_priority(v)
        + details("Replay this case from the repository root", code(commands(k, v["score"]["observed"])))
        + bar(
            [
                ("#properties", "Change a task setting"),
                ("repair.html", "Compare all attempts"),
                ("repair.html#cases", "Find another case"),
                ("#program", "Original program"),
            ]
        ),
        "attempts",
    )


def policy_table(counts, names, titles=None):
    return table(
        ["Policy", "Matches", "Mismatches", "Undecided", "New errors", "Matches lost"],
        [
            [
                e(titles[n] if titles else n),
                r["match"],
                r["mismatch"],
                r["undecided"],
                r["newErrors"] + r["reversed"],
                r["reversed"] + r["withdrawn"],
            ]
            for n in names
            for r in [counts[n]]
        ],
        stack=True,
    )


def fixed_results(records, summary):
    p = summary["policies"]
    t, base = p["bounded"], p["original"]
    matches = summary["diagnoses"]
    (withdrawn,) = [k for k, v in records.items() if v["review"]["diagnostic"] == "withdrawn"]

    def example(k):
        return link(records[k]["review"]["page"] + "#attempts", k)

    body = table(
        [f'Same {summary["scored"]} decisions', "Match", "Mismatch", "No direction", "Opposing reasons"],
        [
            [n, counts["single"], counts["contrary"], counts["open"], counts["conflict"]]
            for n, counts in (
                ("Original rules", summary["comparison"]["before"]),
                ("Study policy", summary["comparison"]["after"]),
            )
        ],
        stack=True,
    )
    body += (
        f'<p>The study policy corrected <strong>{t["corrected"]} of {base["mismatch"]} mismatches</strong> '
        f'and selected the recorded action in <strong>{t["resolved"]} of {base["undecided"]} undecided '
        f'cases</strong>. It preserved {matches["retained"]} of the {base["match"]} earlier matches. '
        f"{example(withdrawn)} became undecided because the relative risk was uncertain. "
        "No earlier match or tie became a new mismatch.</p>"
        "<p><strong>Undecided</strong> means that both actions survive. A complete story can still leave "
        "opposing reasons or no distinguishing evidence. The "
        f'{summary["unscored"]} programs without a recorded choice remain <strong>unscored</strong>.</p>'
    )
    body += (
        "<h3>One change in detail</h3>"
        '<ol class="steps"><li>In '
        + example("PFG-15830")
        + ", acknowledging the need supports giving. The recipient also says they plan to research this charity.</li>"
        "<li>Keep the original rules. Add the earlier check and the possibility of waiting. Now care supports "
        "giving and reliability supports keeping. Both actions survive.</li>"
        "<li>Give a current investigation priority. Keeping the payment becomes the sole survivor. "
        "Hiding the timing restores the prediction to give. The lack of time was first reported with the decision.</li>"
        "<li>Check the rival reading in "
        + example("PFG-18784")
        + ". A general research habit does not get that priority. The person gave. "
        "The distinction between a plan and a binding condition still needs independent evidence.</li></ol>"
    )
    body += details(
        f'See all {t["corrected"]} corrected mismatches',
        table(
            ["Problem", "Original", "Study policy", "Record", "Leading reasons"],
            [
                [
                    example(k),
                    action(v["trials"]["original"]["result"]["kept"]),
                    action(v["review"]["kept"]),
                    e(v["score"]["observed"]),
                    describe(v["trials"]["bounded"]),
                ]
                for k, v in records.items()
                if v["review"]["before"] == "contrary" and v["review"]["after"] == "single"
            ],
            stack=True,
        ),
    )
    return section("What changed under one fixed policy?", body, "results")


def policies(summary, catalog):
    s = summary
    changes = s["data"]
    titles = {
        "original": "Original",
        "evidence": "Change facts only",
        "routes": "Change routes only",
        "revised": "Change both",
        "current": "Prioritize current circumstances",
        "scoped": "Separate checks and habits",
        "opportunity": "Add direct comparisons",
        "bounded": "Study policy · bounded",
        "partialFirst": "Prioritize a possible small gift",
        "wider": "Use broader assumptions",
        "oneWayLast": "Fill gaps from any unopposed direction",
    }
    body = (
        f'<p>CaseTrace first ran with {changes["evidence"]} revisions to facts and {changes["routes"]} '
        f'to routes across {changes["changed"]} distinct programs. Changing both produced '
        f'{s["policies"]["revised"]["match"]} matches and corrected no direct mismatches. '
        "Later trials changed the rule for selecting among reasons.</p>"
        + policy_table(s["policies"], titles, titles)
        + "<p>New errors count earlier matches or ties that became mismatches. Matches lost also include "
        "earlier matches that became undecided. These columns can overlap.</p>"
        "<h3>How the study policy works</h3>"
        '<ol class="steps"><li>Generate reasons from the earlier facts and both plans using CaseTrace, '
        "Abduction and Standards. Keep the proposed effect of each action separate from its outcome.</li>"
        "<li>Check current obstacles, specific requests, deadlines and charges. Distinguish a planned check "
        "of the current offer from a general habit. Give an explicitly outstanding condition precedence.</li>"
        "<li>Use the original direction where it remains supported. Limit the use of a peer example or a "
        "general concern alone. Test direct comparisons before falling back to broader context.</li>"
        "<li>Fill an empty result from a close relationship or current check only if both revised routes "
        "are specified. Preserve a tie between contact and an opposing practice. Score after freezing the run.</li></ol>"
        '<aside class="limit"><strong>Why show this policy?</strong><p>It produced no new mismatches in this '
        "development set and exposed one unsupported earlier match. More aggressive assumptions recover "
        "additional records at the cost of errors elsewhere. A partial gift can be offered even when the "
        "recipient cannot afford it. No rule has been admitted to the shared library.</p></aside>"
    )
    for stage, title in zip(STAGES, STAGE_NAMES, strict=True):
        group = catalog["stages"][stage]
        body += details(title + " · " + str(len(group)) + " runs", policy_table(s["policies"], group))
    body += details(
        "Give each named reason first priority · whole-cohort results",
        "<p>If that name is absent, keep the <code>opportunity</code> comparison. Multiple paths with the same "
        "name retain both sides when they disagree. The reversal control is excluded.</p>"
        + policy_table(s["priority"], catalog["priority"]),
    )
    return section("Which strategies helped?", body, "policies")


def tradeoffs(records):
    result = load(DIR / "challenge.json")
    families = [r["name"] for r in result["families"]]
    if families != list(FAMILIES):
        raise ValueError("Changed challenge order")

    def example(k):
        return link(records[k]["review"]["page"] + "#attempts", k)

    wrong = [v for v in records.values() if v["review"]["after"] == "contrary"]
    reasons = Counter(n for v in wrong for n, _ in names(v["test"]["full"]["reasons"]))
    if any(v["review"]["dataset"] != "PersuasionForGood" for v in wrong):
        raise ValueError("Additional mismatch outside donations")
    reach = sum(v["review"]["diagnostic"] == "alternative" for v in wrong)
    sizes = [r for r in result["single"] if r["code"][families.index("size")] == "2"]
    (size,) = sizes
    body = (
        f"<p>All {len(wrong)} remaining mismatches were donations. Concern for the children pointed to giving "
        f'in {reasons["care"]} cases. Budget pressure pointed to keeping the payment in {reasons["financialResilience"]}. '
        f"We found a reason for the recorded action in {reach} of these cases. In the other "
        f"{len(wrong)-reach}, every reason favored the rival.</p>"
        f'<p>We tried {result["total"]:,} ways to weigh eight more specific concerns when a general goal '
        "led alone. Each concern could be left out, given equal standing or given priority. The same "
        f"assignment applied to all {len(records)} programs. It could change a result in "
        f'{result["changed"]} cases.</p>'
        '<aside class="limit"><strong>Every correction cost an earlier match.</strong><p>Only the unchanged '
        f'policy preserved all {result["baseline"]["match"]} matches. Giving other reasons more weight '
        "either reversed an earlier match or left it undecided.</p></aside>"
        "<h3>A smaller gift and a counterexample</h3>"
        "<p>Suppose the option of giving a smaller amount outweighs a tight budget. That assumption "
        f'corrects {size["corrected"]} errors and reverses {size["reversed"]} earlier match. It produces '
        f'{size["match"]} matches and {size["mismatch"]} errors. The offer alone leaves affordability '
        'uncertain.</p><p class="option-key">G = Give · K = Keep the whole payment</p>'
    )
    examples = []
    for k, v in records.items():
        applicable = [name for name, _ in v["later"]["groups"]]
        if "size" not in applicable:
            continue
        local = "".join(size["code"][families.index(n)] for n in applicable)
        (trial,) = [t for t in v["later"]["trials"] if t["code"] == local]
        examples.append(
            [
                example(k),
                action(v["review"]["kept"]),
                action(trial["result"]["kept"]),
                e(v["score"]["observed"]),
                e(v["score"]["position"] or "—"),
                GRADES[v["later_score"]["primary"][local]],
            ]
        )
    body += table(
        ["Problem", "Study policy", "Smaller gift first", "Donation", "First position", "Result"],
        examples,
        stack=True,
    )
    body += (
        "<p>In " + example("PFG-2501") + " the first position was to give. The recorded donation was zero. "
        "The new priority agrees with the first statement and fails on the donation. A dash means "
        "there was no clear first position.</p>"
    )

    def choice(t):
        names = []
        for key, digit in zip(families, t["code"], strict=True):
            if digit != "0":
                names.append(e(FAMILIES[key]) + (" · equal" if digit == "1" else " · first"))
        return "<br>".join(names)

    def report(title, group):
        return details(
            title,
            table(
                ["Assumptions", "Matches", "Errors", "Undecided", "Changes"],
                [
                    [
                        choice(r),
                        r["match"],
                        r["mismatch"],
                        r["undecided"],
                        f'{r["corrected"]} corrected, {r["reversed"]} reversed, {r["withdrawn"]} withdrawn',
                    ]
                    for r in group
                ],
                stack=True,
            ),
        )

    body += (
        "<p>Corrections and losses in this test are measured against the study policy. Reversed matches "
        "became errors. Withdrawn matches became undecided.</p>"
        + report(
            "Test one assumption at a time",
            sorted(result["single"], key=lambda t: next(i for i, d in enumerate(t["code"]) if d != "0")),
        )
        + report("Compare tradeoffs between matches and errors", result["frontier"])
        + '<p class="note">The tradeoff table shows one example for each result where more matches require '
        "more errors, or fewer errors cost matches. These results use known cases.</p>"
    )
    body += details(
        "Review all remaining mismatches",
        table(
            ["Case", "Kept", "Donation", "First position", "Alternative or missing evidence"],
            [
                [
                    example(v["review"]["case"]),
                    action(v["review"]["kept"]),
                    e(v["score"]["observed"]),
                    e(v["score"]["position"] or "—"),
                    e(v["review"]["question"])
                    if v["review"]["question"]
                    else e(label(v["review"]["reasons"][0])),
                ]
                for v in wrong
            ],
            stack=True,
        ),
    )
    return section("Can a more specific reason correct the remaining errors?", body, "tradeoffs")


def stopping(s):
    counts = s["diagnoses"]
    groups = s["collisions"]
    timing = s["timing"]["unsupported"]
    sizes = s["pairs"]["priority"]
    h = (
        "<p>Across the alternatives, "
        + str(s["reached"])
        + " of the "
        + str(s["failed"])
        + " original failures have at least one conditional fit. Selecting a different policy for each case "
        "after reading its answer would overstate performance.</p>"
        + table(
            ["First stage with a conditional fit", "New cases"],
            [
                [label, s["stages"][n]]
                for n, label in (
                    ("translation", "Revised programs and initial rule tests"),
                    ("events", "Circumstances and prior experience"),
                    ("scope", "Timing and direct comparisons"),
                    ("inquiries", "Payment questions and agreement tests"),
                    ("first priority", "First priority test"),
                    ("routes", "Expanded routes and relationships"),
                    ("second priority", "Priority test on the larger pool"),
                    ("final", "Final nine combinations"),
                )
            ],
            stack=True,
        )
        + f'<p>Lean tested {len(s["priority"])} named reasons individually and {sizes["all"]:,} pairs present in '
        f'the programs, including {sizes["scored"]:,} pairs on scored menus. No pair enabled a new direction. '
        "If a group of leading reasons all select one action, at least one name in that group already supports "
        "the action by itself. Changing their order cannot create a missing direction.</p>"
        f'<p>For <strong>{counts["noDirection"]} cases</strong> no reason distinguished the actions. '
        f'For <strong>{counts["onlyRival"]}</strong> every available direction favored the rival. The search '
        "stops at the current evidence and named rules. Other observations or new principles remain possible.</p>"
        "<p>We excluded intentional reversal of a practice from recovery credit. It was the only fitting "
        "reading in "
        + link("case-pfg-3936.html#attempts", "PFG-3936")
        + ".</p>"
        + details(
            "Check the Lean argument",
            lean_excerpt("studies/repair-v1/Sweep.lean", "Exclusive")
            + lean_excerpt("studies/repair-v1/Sweep.lean", "oneLeader")
            + lean_excerpt("studies/repair-v1/Sweep.lean", "exhausted"),
        )
        + "<h3>When the same inputs led to different choices</h3>"
        f'<p>After masking source references, {groups["mixed"]} of {groups["groups"]} donation input patterns '
        f'contained both choices. They cover {groups["cases"]} cases, including {groups["unsupported"]} of the '
        f'{s["withoutSupport"]} without a fitting reason. A deterministic rule on these inputs must miss or '
        f'leave undecided at least <strong>{groups["minimum"]} decisions</strong>. This sums the smaller count '
        "in each mixed group. It assumes the same menu, action meanings and all other input fields.</p>"
    )
    h += details(
        "Inspect the mixed groups",
        table(
            ["Menu", "Gave", "Kept", "Cases"],
            [
                [
                    {"explicit": "Both named", "request": "Decline assumed"}[x["menu"]],
                    x["observed"]["G"],
                    x["observed"]["K"],
                    " · ".join(link("case-pfg-" + k[4:] + ".html#attempts", k) for k in x["cases"]),
                ]
                for x in s["masked"]
                if x["minimum"]
            ],
            stack=True,
        ),
    )
    positions = s["timing"]["all"]["positions"]
    h += (
        "<h3>Information that arrived with the answer</h3>"
        f'<p>Of the {timing["total"]} unsupported donation cases, {timing["noReply"]} had no earlier recipient '
        "turn. In the separate disclosure audit, adding reasons from the first response supplied a new direction "
        f'for the recorded choice in {timing["newDirection"]} cases, including {timing["unique"]} unique directions. '
        "No such result counts as an earlier prediction.</p>"
        f'<p>There were {positions["same"]+positions["different"]} clear first chat positions. '
        f'In {positions["different"]} the position differed from the recorded donation. '
        "Scoring the same study policy against these statements gives "
        f'{s["positions"]["bounded"]["match"]} matches, {s["positions"]["bounded"]["mismatch"]} mismatches '
        f'and {s["positions"]["bounded"]["undecided"]} undecided. The donation field remains the primary target.</p>'
    )
    return section("Where did the search stop?", h, "stopping")


def checks(summary):
    sens = load(DIR / "sensitivity.json")
    body = (
        "<p>Replay the whole policy from the displayed program, omitting one input group each time. "
        "Changed counts the recorded cases with different survivors. Losses and gains are measured "
        "against the full study policy. The rows can overlap.</p>"
        + table(
            ["Remove", "Changed", "Lost matches", "New matches", "Mismatches after removal"],
            [
                [e(title), z["changed"], z["lost"], z["gained"], z["totals"]["contrary"]]
                for n, title in REMOVALS.items()
                for z in [sens[n]]
            ],
            stack=True,
        )
        + "<p>None of the eight removals recovered a previously unsupported choice. Controls also reverse "
        "the menu, swap the keys, hide references, remove evidence, make the options equal or hide "
        "either route. Flipping the separate recorded key changes only the score.</p>"
    )
    rows_by_source = []
    for name, z in summary["byDataset"].items():
        a, b = z["original"], z["bounded"]
        rows_by_source.append(
            [
                e(name),
                z["total"] - b["unscored"],
                a["match"],
                b["match"],
                b["mismatch"],
                b["undecided"],
                z["unsupported"],
            ]
        )
    body += "<h3>Results by source</h3>" + table(
        [
            "Dataset",
            "Scored",
            "Original matches",
            "New total matches",
            "Mismatches",
            "Undecided",
            "No fitting reason",
        ],
        rows_by_source,
        stack=True,
    )
    return section("Which inputs matter?", body, "controls")


def case_list(records, summary):
    body = (
        "<p>Open a case to see the source, program, rule applications, comparison and alternative readings. "
        "The first four groups cover every original failure. The last three track earlier matches "
        "and the cases without a recorded action.</p>"
    )
    for tag in ("recovered", "alternative", "onlyRival", "noDirection", "withdrawn", "retained", "unscored"):
        rows_by_group = []
        for k, v in sorted(records.items(), key=lambda item: (item[1]["review"]["dataset"], item[0])):
            r = v["review"]
            if r["diagnostic"] != tag:
                continue
            g = v["score"]["primary"] or {}
            hint = (
                e(r["question"])
                if r["question"]
                else (e(label(r["reasons"][0])) if tag == "alternative" else describe(v["trials"]["bounded"]))
            )
            rows_by_group.append(
                [
                    link(r["page"] + "#attempts", k),
                    e(r["dataset"]),
                    GRADES[g.get("original")],
                    outcome(v["trials"]["bounded"], g.get("bounded")),
                    e(r["observed"] or "—"),
                    hint,
                ]
            )
        body += details(
            STATUS[tag] + " · " + str(summary["diagnoses"][tag]),
            table(
                [
                    "Case",
                    "Source",
                    "Original",
                    "Study policy",
                    "Record",
                    "Missing information"
                    if tag in ("onlyRival", "noDirection")
                    else "Alternative priority"
                    if tag == "alternative"
                    else "Study reasons",
                ],
                rows_by_group,
                stack=True,
            ),
        )
    return section("All programs and attempts", body, "cases")


def overview():
    _, summary, _ = data()
    main = summary["policies"]["bounded"]
    return section(
        "What changed when we revisited the missed decisions?",
        '<div class="feature"><div><div class="eyebrow">Six datasets · Retrospective experiment</div>'
        f'<h3>One policy recovered {summary["diagnoses"]["recovered"]} choices</h3>'
        f'<p>Revising the inputs and rules corrected {main["corrected"]} mismatches and resolved '
        f'{main["resolved"]} ties. One earlier match became undecided. The proposed rules still need '
        "testing on fresh cases.</p>"
        + link("repair.html", f'Explore all {summary["failed"]} missed decisions →')
        + '</div><ol class="flowlist"><li><strong>'
        + link("case-pfg-15830.html#attempts", "A plan to check a charity")
        + "</strong>Which change made keeping the payment the only option?</li><li><strong>"
        + link("case-narrative-E06.html#attempts", "A lost match")
        + "</strong>Did the account establish which action was safer?</li><li><strong>"
        + link("repair.html#tradeoffs", "A counterexample")
        + "</strong>What happened when a smaller gift was possible?</li></ol></div>",
    )


def page():
    records, summary, catalog = data()
    goal = summary["policies"]["bounded"]
    original = summary["policies"]["original"]
    diagnosis = summary["diagnoses"]
    return (
        intro(
            "DecisionDSL  /  Development study",
            "Can we recover the missed decisions?",
            f'We revisited all {summary["failed"]} mismatches and undecided cases. On the same {summary["scored"]} '
            f'recorded decisions, one policy increased matches from {original["match"]} to {goal["match"]} and '
            f'reduced mismatches from {original["mismatch"]} to {goal["mismatch"]}. {goal["undecided"]} remained undecided.',
            bar(
                [
                    ("case-pfg-15830.html#attempts", "Follow one case"),
                    ("#results", "Fixed result"),
                    ("#policies", "Strategies"),
                    ("properties.html", "Task settings"),
                    ("#tradeoffs", "Remaining errors"),
                    ("#stopping", "Why stop?"),
                    ("#controls", "Controls"),
                    ("#cases", "Find a case"),
                    ("#replay", "Replay"),
                ]
            ),
        )
        + kpis(
            [
                ("ok", "Recovered", diagnosis["recovered"], "With one policy across all cases"),
                ("prc", "Other possible fits", diagnosis["alternative"], "Require a different assumption"),
                (
                    "warn",
                    "No fitting reason",
                    summary["withoutSupport"],
                    "Need more evidence or different rules",
                ),
                ("art", "Withdrawn", diagnosis["withdrawn"], "From the original matches"),
            ]
        )
        + '<aside class="limit"><strong>Retrospective experiment</strong><p>One reader revisited these sources '
        "and selected the study policy after seeing earlier errors. Lean runs before scoring, but we still "
        "need fresh cases to test whether the improvements hold.</p></aside>"
        + fixed_results(records, summary)
        + policies(summary, catalog)
        + tradeoffs(records)
        + stopping(summary)
        + checks(summary)
        + case_list(records, summary)
        + section(
            "Reproduce the comparison",
            "<p>Run from the repository root with Python and the pinned Lean toolchain. Export a program, run it "
            "without the record and supply the choice only for scoring. The last three commands check the full cohort.</p>"
            + code(
                commands("PFG-15830", records["PFG-15830"]["score"]["observed"])
                + '\npython3 "$study/revisit.py"\npython3 "$study/sensitivity.py"\npython3 "$study/challenge.py"'
            )
            + bar(
                [
                    ("run-repair.html", "Study record and code"),
                    ("verification.html", "Original verification"),
                    ("plan.html#phase-5", "Rule admission criteria"),
                ]
            ),
            "replay",
        )
    )
