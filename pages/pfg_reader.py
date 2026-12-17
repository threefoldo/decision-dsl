"""Source-first walkthroughs for the donation reader. All inferences come from Lean."""
from collections import defaultdict
import json
import shlex

from research import (CHOICE_LABEL, PRINCIPLE, TEST_STATUS, bar, code, details, e, kept,
                      lean_excerpt, link, problem_statement, program_input, section, table, words)
import pfg_trace as trace
import verification

SPEAKER = {"R": "Recipient", "P": "Fundraiser"}
ACTION = {"G": "Give now", "K": "Keep the payment"}
FIT = {"single": "Matches", "contrary": "Opposite choice", "open": "Both possible",
       "alignedOnly": "Matches", "rivalOnly": "Opposite choice", "bothSides": "Both possible",
       "noAnchor": "No direction", None: "No clear reply"}


def turn_link(turn):
    return link("#turn-" + turn, turn)


def tokens(items):
    return " ".join("<code>" + e(x) + "</code>" for x in items) or "—"


def direction(keys):
    if not keys:
        return "No direction"
    if len(keys) == 1:
        return e(keys[0] + " · " + ACTION[keys[0]])
    return "Both actions"


def source(case, turns, answer, rec, cohort, index, check=None):
    ident = "PFG-" + case["root"]
    original = "text" in turns[0]
    title = "Original conversation" if original else "Conversation in paraphrase"
    provenance = (f'{len(turns)} turns · Original wording and spelling · Participant IDs omitted' if original else
                  'The original archive is unavailable in this checkout. These are turn-by-turn paraphrases.')
    dialogue = []
    for row in turns:
        t, speaker = row["turn"], row["speaker"]
        if t == case["stop"]:
            dialogue.append('<li class="pfg-cut">The forecast stops here. The next reply contains the decision.</li>')
        ref = (f'<a href="#input-{e(t)}" aria-label="See how turn {e(t)} was coded">{e(t)} ↓</a>'
               if row["codingNote"] else e(t))
        dialogue.append(f'<li class="pfg-turn speaker-{speaker}" id="turn-{e(t)}">'
                        f'<span><strong>{SPEAKER[speaker]}</strong> {ref}</span>'
                        f'<p>{e(row["text"] if original else row["paraphrase"])}</p></li>')
    nav = bar([("#conversation","1 · Conversation"),("#representation","2 · Extracted inputs"),
               ("#derivation","3 · Library rules"),("#comparison","4 · Decision check"),
               *([("#verification","5 · Library check"),("#attempts","6 · Further tests"),("#properties","7 · Task settings")] if check else []),("#rerun","Replay")])
    pos = CHOICE_LABEL[rec["request"]["position"]]
    return f"""<header class="lead case-brief pfg-brief" id="case">
      <div class="eyebrow">{ident} / PersuasionForGood / {e(case["title"])}</div>
      <h1>Would the recipient give to Save the Children?</h1>
      {nav}
      <div class="pfg-source">
        <section id="conversation"><h2>1 · {title}</h2>
          <p class="note">{e(provenance)}<br>Follow a turn marked ↓ to see how it was coded.</p>
          <ol class="pfg-chat">{"".join(dialogue)}</ol>
        </section>
        <div class="problem-panel" id="problem">
          <h2>Problem statement</h2>
          {problem_statement(case["situation"], answer, "", False)}
          <p><strong>Chat decision</strong> · {turn_link(case["stop"])} · {e(pos)}</p>
          <p class="note">The chat decision and donation field stay separate. Neither answer goes into the rules.</p>
          <div class="pfg-locator">{link("#turn-"+case["offer"],"Jump to the offer")}
          · {link("#turn-"+case["stop"],"Read the reply")}</div>
          <p class="note">{e(cohort)}<br>Forecast through utterance {e(case["through"])}<br>
          {link(index, "Back to the study cases")}</p>
        </div>
      </div>
    </header>"""


def representation(case, rec, turns, factors, data):
    forecast, later = defaultdict(list), defaultdict(list)
    for name in ("cue", "signal"):
        for factor, refs in trace.pilot.codes(case[name]).items():
            for ref in refs:
                forecast[ref].append(factor)
    for item in rec["items"]:
        later[item["turn"]].extend(item["facts"])
    for item in rec["standards"]["observations"]:
        later[item["turn"]].append(item["signal"])
    rows = []
    for row in turns:
        t = row["turn"]
        if not (row["codingNote"] or forecast[t] or later[t]):
            continue
        offer = t == case["offer"]
        rows.append([f'<span id="input-{e(t)}">' + turn_link(t) + " · " + SPEAKER[row["speaker"]] + "</span>", e(row["codingNote"]),
                     "Offer" if offer else tokens(forecast[t]), "Offer" if offer else tokens(later[t])])
    options = []
    for old, new in zip(factors["options"], data["full"]["situation"]["menu"], strict=True):
        if old["key"] != new["key"]:
            raise ValueError("Different action keys")
        key = new["key"]
        options.append([e(key + " · " + ACTION[key]), tokens(old["routes"]), tokens(new["routes"])])
    raw = "".join(f'<h4>{title}</h4>' + code(json.dumps(value, indent=2))
                  for title, value in [("Earlier statements", data["early"]),
                                       ("Including the stated reason", data["full"])])
    return section("2 · Extracted inputs",
        '<p>Codex translated statements into codes. The original forecast and the later reconstruction used '
        'different vocabularies. Follow a turn number to check the wording. A dash means no code was supplied.</p>'
        + table(["Turn", "Reading of the passage", "Forecast", "Reconstruction"], rows, stack=True)
        + '<h3>Assumptions about the two actions</h3>'
          '<p>G gives a positive amount. K gives zero today. The study assigns each option possible ways to serve a goal. '
          'The same assignments are used across cases.</p>'
        + table(["Option", "Forecast routes", "Reconstruction routes"], options, stack=True)
        + program_input(factors)
        + '<h3>Inputs for the two reconstruction runs</h3>'
        + table(["Evidence window", "Facts", "Direct signals"], [
            [label, tokens(data[phase]["situation"]["facts"]), tokens(data[phase]["evidence"]["signals"])]
            for phase, label in (("early", "Through turn " + case["through"]), ("full", "Add reasons at " + case["stop"]))
        ], stack=True)
        + '<p>Repeated facts enter once. The translation ends here. The inputs contain no proposed reasoning chain, '
          'ranking or decision.</p><p class="note">The later study was retrospective. The reader could see the answer '
          'while coding, even though the rules run without it.</p>'
        + details("Inspect both reconstruction inputs without either answer", raw), "representation")


def original_rules(f, run):
    rows = []
    for cue, goals in zip(f["cues"], run["cues"], strict=True):
        rows.append(["<code>suggests</code>", tokens([cue]), tokens(goals)])
    for key in f["options"]:
        for route in key["routes"]:
            rows.append(["<code>serves</code>", e(key["key"]) + " · " + tokens([route]), tokens(dict(run["routes"])[route])])
    for goal, options in run["goals"]:
        rows.append(["<code>predict</code>", tokens([goal]), direction(options)])
    for motive, options in run["motives"]:
        rows.append(["<code>comparePriorities</code>", tokens([motive]), direction(options)])
    rows.append(["<code>evidenceContrast</code>", "All distinguishing reasons", direction(run["kept"])])
    return ('<p>The original forecast asks which goal a clue suggests and which actions could serve it. '
            'It assumes both actions are available. A possible goal can distinguish them even if the recipient never stated it.</p>'
            + table(["Lean function", "Applied to", "Returns"], rows, stack=True)
            + details("Inspect the forecast rules", lean_excerpt("DecisionPrinciples/Evidence.lean","suggests")
                      + lean_excerpt("DecisionPrinciples/Evidence.lean","serves")
                      + lean_excerpt("DecisionPrinciples/Evidence.lean","predict")
                      + lean_excerpt("../../pages/CaseTrace.lean","evidenceContrast")))


def paths(run):
    rows = []
    for c, contributes in zip(run["chains"], run["chainDirections"], strict=True):
        path = c["path"]
        evidence = tokens(c["anchors"]) if c["anchors"] else "No supporting clue"
        reasoning = (f'<strong>{e(words(c["principle"]).capitalize())}</strong><br>'
                     + " → ".join(e(words(path[k])) for k in ("motive", "goal", "route")))
        gaps = '<ul class="pfg-gaps">' + "".join(f"<li>{e(x)}</li>" for x in c["gaps"]) + "</ul>" if c["gaps"] else "None listed"
        if c["blockers"]:
            gaps += "<br>Blocked by " + tokens(c["blockers"])
        result = direction(contributes)
        if c["kept"] and not contributes:
            result = e(kept(c["kept"])) + " fits, but the chain does not count."
        rows.append([evidence, reasoning, gaps, result])
    return table(["Clue", "Possible motive → goal → route", "Missing premises", "Result"], rows, stack=True)


def standards(runs, plans):
    full = runs["full"]
    inherited = [tokens([fact]) + " → " + tokens(signals) for fact, signals in full["inherited"] if signals]
    rows = []
    for phase, label in (("early","Earlier"),("full","With the reason")):
        run = runs[phase]
        for test, contribution in zip(run["tests"], run["testDirections"], strict=True):
            rows.append([label, e(PRINCIPLE[test["rule"]]) + "<br>" + tokens(test["basis"]),
                         e(TEST_STATUS[test["status"]]), direction(test["kept"]), direction(contribution)])
        if not run["tests"]:
            rows.append([label, "No test triggered", "—", "—", direction(run["additional"])])
    body = ('<p><code>Standards.supplement</code> derives these signals from the facts.</p>'
            + ('<p class="pfg-equation">' + " &nbsp; · &nbsp; ".join(inherited) + '</p>' if inherited else ""))
    trust = next((t for t in full["tests"] if t["rule"] == "trustRequirement"), None)
    if trust:
        body += ('<p>The verification rule in <code>Standards.tests</code> requires both <code>checkRequired</code> '
                 'and <code>unverified</code>, with no contrary report of completion. Only then does it require deferral.</p>')
        if trust["status"] == "conditional":
            roles = {True:"acts now", False:"defers", None:"has an unknown role"}
            actions = " and ".join(f'<strong>{e(p["key"])}</strong> {roles[p["participates"]]}' for p in plans)
            body += (f'<p>Under the supplied plan definitions, {actions}. '
                     f'<code>chooseByRequirement</code> therefore keeps <strong>{direction(trust["kept"])}</strong> '
                     'for this rule alone.</p>')
    return (body + table(["Window", "Rule and signals", "Status", "Options kept", "Counts toward"], rows, stack=True)
            + '<p>Only a conditional rule that keeps one action contributes. This separate test leaves the missing '
              'premises in the candidate chains unchanged.</p>'
            + details("Inspect the standards and the choice rule", lean_excerpt("DecisionPrinciples/Standards.lean","supplement")
                      + lean_excerpt("DecisionPrinciples/Standards.lean","tests")
                      + lean_excerpt("DecisionPrinciples/Standards.lean","comparePlans")
                      + lean_excerpt("DecisionPrinciples/Requirement.lean","chooseByRequirement")))


def derivation(case, f, view):
    runs = view["runs"]
    early, full = runs["early"], runs["full"]
    same = early["chains"] == full["chains"]
    earlier = ""
    if view["earlier"]:
        checks = []
        for name in ["early", *view["earlier"]]:
            program = view["requests"][name]
            checks.append([tokens(program["situation"]["facts"]), tokens(program["evidence"]["signals"]),
                           direction(runs[name]["combined"])])
        earlier = ('<h3 id="early-check">Which earlier fact changes the prediction?</h3>'
                   '<p>Keep the reconstruction rules, options and cutoff fixed. Start with the complete earlier input, '
                   'then remove evidence and rerun Lean. No row uses the reply.</p>'
                   + table(["Earlier facts", "Direct signals", "Combined directions"], checks, stack=True))
    return section("3 · Apply the library rules",
        '<p>Building this page runs Lean on the inputs above. The functions and possible chains are defined in '
        '<code>DecisionPrinciples.V1</code>. Expand any step to inspect the code.</p>'
        + '<h3>A. Original forecast through turn ' + e(case["through"]) + '</h3>'
        + original_rules(f, view["prediction"])
        + '<h3>B. Reconstruct possible reasons at the same cutoff</h3>'
          '<p>Start again from the earlier turns, this time with the broader coding. '
          '<code>Abduction.hypotheses</code> looks up candidate reasons in a fixed list. '
          '<code>Abduction.generate</code> checks both actions against each candidate using <code>Motives.paths</code>.</p>'
        + paths(early)
        + '<p><code>Abduction.directions</code> counts a chain only when it has a supporting clue and keeps one action. '
          'It allows missing premises. Each row assumes its reason takes priority.</p>'
        + details("Inspect the candidate rules", lean_excerpt("DecisionPrinciples/Abduction.lean","hypotheses")
                  + lean_excerpt("DecisionPrinciples/Motives.lean","paths")
                  + lean_excerpt("DecisionPrinciples/Abduction.lean","generate")
                  + lean_excerpt("DecisionPrinciples/Abduction.lean","directions"))
        + '<h3>C. Add the reason given at turn ' + turn_link(case["stop"]) + '</h3>'
        + (f'<p>The facts passed to the candidate rules are unchanged. The standards test also reads '
           f'{tokens(view["requests"]["full"]["evidence"]["signals"])} from the reply.</p>'
           if same else paths(full))
        + standards(runs, view["requests"]["full"]["plans"])
        + '<h3>D. Combine the two tests</h3>'
          '<p>The study takes the union of the two lists. A second reason for the same action adds no vote. '
          'A requirement can settle its own test while a rival explanation survives in the other test.</p>'
        + table(["Window", "Candidate chains", "Standards", "Combined"], [
            [label, direction(r["baseline"]), direction(r["additional"]), direction(r["combined"])]
            for label, r in (("Earlier", early), ("With the reason", full))], stack=True)
        + earlier
        + details("Inspect the exact Lean calls and the union", lean_excerpt("../../pages/DonationTrace.lean","forward")),
        "derivation")


def comparison(case, score, view):
    runs, trials, grades = view["runs"], view["trials"], view["grades"]
    record = trials["full"]
    observed = record["recorded"]
    chat = CHOICE_LABEL[record["position"]]
    label = {
        "bothSides": "Both actions survive. The rules do not recover a unique choice.",
        "alignedOnly": "Only the recorded action has a supporting path.",
        "rivalOnly": "Only the opposite action has a supporting path.",
        "noAnchor": "No supported path distinguishes the actions.",
    }
    results = [["Original forecast", direction(view["prediction"]["kept"]), "—", FIT[score["fit"]]]]
    for key, title in (("early", "Reconstruction before the reply"), ("standard", "Standards alone with the reason"),
                       ("full", "All paths with the reason")):
        results.append([title, direction(trials[key]["result"]["combined"]), FIT[grades[key]["position"]], FIT[grades[key]["recorded"]]])
    controls = [[tokens(name.split(" + ")), direction(runs[name]["baseline"]), direction(runs[name]["additional"]),
                 direction(runs[name]["combined"])] for name in view["changes"]]
    full = runs["full"]
    controls.insert(0, ["Nothing", direction(full["baseline"]), direction(full["additional"]), direction(full["combined"])])
    return section("4 · Did Lean reach the same decision?",
        f'<p>Now compare the outputs with the recipient’s {link("#turn-"+case["stop"],"chat reply")} '
        f'(<strong>{e(chat)}</strong>) and the donation field <code>donation_ee</code> (<strong>{direction([observed])}</strong>). '
        'The original study scored only the donation field.</p>'
        + table(["Run", "Result before scoring", "Against chat", "Against donation"], results, stack=True)
        + '<aside class="limit"><strong>' + e(label[grades["full"]["recorded"]]) + '</strong>'
        + ('<p>The standards test reaches the recorded choice on its own. The combined test has no rule giving '
           'that consideration priority over the rival. A match here cannot establish the recipient’s motive.</p>'
           if grades["standard"]["recorded"] == "alignedOnly" and grades["full"]["recorded"] == "bothSides" else "")
        + '</aside>'
        + '<h3>Which inputs change the result?</h3>'
          '<p>Each row starts again with the full reconstruction. Remove the named input and rerun Lean, '
          'including any signals derived from the remaining facts. These are tests of the code.</p>'
        + table(["Input removed", "Candidate chains", "Standards", "Combined"], controls, stack=True)
        + '<p><strong>Change only the answer.</strong> With the donation key changed to '
        + e(trials["opposite"]["recorded"]) + ', the forecast still returns ' + direction(view["prediction"]["kept"])
        + ' and its score becomes “' + e(FIT[score["flipped"]]) + '”. The combined result stays '
        + direction(full["combined"]) + ' and scores “' + e(FIT[grades["opposite"]["recorded"]])
        + '”. This artificial key is never counted as an observation.</p>', "comparison")


def rerun(factors, view):
    def command(payload, driver="DonationTrace"):
        arg = shlex.quote(json.dumps(payload, separators=(",", ":")))
        return f"printf '%s\\n' {arg} | lake env lean --run ../../pages/{driver}.lean --forward"
    # Pass the actual forward output to the scorer, even after a reader edits the input.
    trial = view["trials"]["full"]
    calculate = 'result=$(' + command(view["requests"]["full"]) + ')\nprintf \'%s\\n\' "$result"'
    labels = f'"position":{json.dumps(trial["position"])}, "recorded":{json.dumps(trial["recorded"])}'
    score = ('printf ' + shlex.quote('{"result":%s, ' + labels + '}\\n')
             + ' "$result" | lake env lean --run ../../pages/DonationTrace.lean --score')
    return section("Replay the calculation",
        '<p>Start at the repository root and use the same shell throughout. The first three runs use only the '
        'structured inputs. The last command passes Lean’s computed result to the scorer with the two recorded answers.</p>'
        + details("Copy the commands in order", code("cd lib/decision-principles\nlake build DecisionPrinciples.V1")
            + '<h4>Original forecast</h4>' + code(command(factors, driver="CaseTrace"))
            + '<h4>Reconstruction before the reply</h4>' + code(command(view["requests"]["early"]))
            + '<h4>Reconstruction with the stated reason</h4>' + code(calculate)
            + '<h4>Score the combined result</h4>' + code(score))
        + details("Replay the input removals", "".join(
            '<h4>' + e("Before the reply, remove " + name.removeprefix("early without ")
                       if name in view["earlier"] else "With the reply, remove " + name)
            + '</h4>' + code(command(view["requests"][name])) for name in view["earlier"] + view["changes"]))
        + details("Inspect the Lean outputs before scoring", code(json.dumps(
            {k:view["runs"][k] for k in ("early","full")}, indent=2)))
        + details("Inspect the scoring function", lean_excerpt("../../pages/DonationTrace.lean","compareWithRecords")
                  + lean_excerpt("DecisionPrinciples/Standards.lean","score"))
        + details("Conversation source and offline builds",
                  '<p>The original turns come from the study’s checksum-verified PersuasionForGood archive, '
                  '<code>persuasionforgood_corpus/utterances.jsonl</code>. Only the speaker role, turn number '
                  'and message text appear here. Set <code>DECISIONDSL_PFG_ARCHIVE</code> to the local ZIP path '
                  'before building if it is outside the default corpus directory. Builds without an archive use '
                  'labeled paraphrases. The Lean inputs are identical in both builds.</p>')
        + bar([("#conversation","Back to the conversation"), ("#representation","Review the inputs")]), "rerun")


def walkthrough(turns, case, forecast, score, rec, answer, cohort, index, check=None):
    trace.validate_turns(turns, case, rec)
    view = trace.replay(case, forecast, score, rec)
    return (source(case, turns, answer, rec, cohort, index, check)
            + representation(case, rec, turns, forecast["factors"], view["requests"])
            + derivation(case, forecast["factors"], view)
            + comparison(case, score, view)
            + (verification.check_case(check, turns=True, earlier_test=bool(view["earlier"])) if check else "")
            + (verification.evidence_check(check, rec) if check and "earlier" in check else "")
            + rerun(forecast["factors"], view))
