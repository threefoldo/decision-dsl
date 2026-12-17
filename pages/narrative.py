"""Display the frozen development sample, two independent readings and both Lean traces."""
import csv
import json

from research import (STUDIES, bar, code, details, e, fmt, kept, link, load, problem_statement, program_input,
                      rule_source, section, table, tabulate, words)
import verification

BASE = STUDIES/"narrative-pilot"
FAMILY = {"E":"Stack Exchange", "R":"Reddit SHP", "A":"Amazon"}
FIT = {"single":"Recorded action only", "contrary":"Rival only", "open":"Open"}
GRADE = {"alignedOnly":"Recorded action only", "rivalOnly":"Rival only",
         "bothSides":"Opposing paths", "noAnchor":"No distinction"}
REVIEW = {"unusable":"Invalid second reading", "primaryOnly":"Primary alone found a pair",
          "secondOnly":"Second alone found a pair", "neither":"Neither found a pair"}
STATUS = {"reported":"Reported choice", "pending":"Unresolved", "otherActor":"Other actor",
          "noActor":"No decision maker", "noPair":"No explicit pair", "many":"More than two actions",
          "forced":"Access blocked"}


def data(name, base=BASE):
    with (base/(name+".psv")).open() as fp:
        return {r["key"]:r for r in csv.DictReader(fp, delimiter="|")}


def source(r):
    label = e(r["source"])
    if r["url"] != "-":
        license_name = r["license"] if r["license"] != "-" else "License absent from source metadata"
        label = link(r["url"],r["source"])+" · "+e(license_name)
    return '<span class="source-id">'+label+'</span>'


def comparison(a):
    if a["state"] != "both":
        return REVIEW[a["state"]]
    different = [label for field,label in (("sameActions","action lines"),("sameCompletion","completion"),
                                            ("samePurpose","purpose present")) if not a[field]]
    return "Differ on " + ", ".join(different) if different else "Both found a pair with matching markers"


def reading_entry(c,f,answer,second):
    primary = "No pair"
    if c:
        primary = (f'{c["first"]} / {c["second"]} · {answer["line"] if answer else "–"}'
                   f' · {f["purpose"].replace("-","–")}')
    refs = second["refs"]
    if refs is None:
        other = "Unusable"
    elif not refs["first"]:
        other = "No pair"
    else:
        other = f'{refs["first"]} / {refs["second"]} · {refs["completed"] or "–"} · {refs["purpose"] or "–"}'
    return primary,other,comparison(second)


def context(k,c,forecast):
    labels = {key:c["one" if pos==1 else "two"] for key,pos in forecast["labels"].items()}
    key = " · ".join(e(a)+" = "+e(label) for a,label in labels.items())
    return ('<div class="problem-return">'+link("#case","↑ Problem statement · "+k)+'</div>'
            + '<div class="option-key">'+key+'</div>')


def goals_run(back,record,score):
    factors = record["factors"]
    trace = record["tests"]["original"]["goals"]
    cues = [(words(c),fmt(ends)) for c,ends in zip(factors["cues"],trace["cues"],strict=True)]
    goals = [(words(goal),kept(xs)) for goal,xs in trace["goals"]]
    body = (back + '<p><code>evidenceContrast</code> tests each stated purpose and each goal suggested '
            'by a cue. A goal can distinguish the actions only if one survives alone.</p>')
    if cues:
        body += tabulate(["Situation cue","Goals suggested"],cues)
    if trace["routes"]:
        body += tabulate(["Route","Possible ends"],[(words(r),fmt(xs)) for r,xs in trace["routes"]])
    body += (tabulate(["Goal tested","Surviving actions"],goals) if goals else
             "<p>No earlier cue or stated purpose supplied a goal for this test.</p>")
    body += (f'<p><strong>Surviving options · {e(kept(trace["kept"]))}</strong> · {e(words(trace["state"]))}</p>'
             f'<p>Check against the decision · {e(FIT[score["fit"]] if score else "Unscored")}</p>')
    return section("1 · Which goals distinguish the actions?",body +
                   rule_source(("Evidence","suggests"),("Evidence","serves"),("Evidence","predict")), "goals")


def standards_run(back,record,score):
    trace = record["tests"]["original"]["standards"]
    problem = record["problem"]
    roles = [x["key"] for x in problem["plans"] if x["participates"]]
    body = back + ('<p><code>Standards.tests</code> checks prior commitments, guidance from others, fairness, '
                   'perceived cost and trust. Only conditional paths with a single surviving action count toward a direction.</p>')
    if roles:
        body += '<p>Action that follows the proposal or practice · '+e(kept(roles))+'. Signals · '+e(fmt(problem["evidence"]["signals"]))+'</p>'
    else:
        body += '<p>Neither action has a coded role in a proposal or practice. No signal was supplied.</p>'
    for t in trace["tests"]:
        body += (f'<h3>{e(t["aim"])}</h3><p>{e(words(t["rule"]))} · {e(t["status"])} · {e(fmt(t["basis"]))}</p>'
                 f'<p>{e(t["implication"])}</p><p>Required assumptions · {e(" ".join(t["assumptions"]))}</p>'
                 f'<p>Kept by <code>comparePlans</code> · {e(kept(t["kept"]))}</p>')
    body += ('<p><strong>Distinguishing directions · '+e(kept(trace["directions"]) if trace["directions"] else "None")
             +'</strong></p><p>Check against the decision · '+e(GRADE[score["grade"]] if score else "Unscored")+'</p>')
    if score and score["without"]:
        body += tabulate(["Remove one signal","Directions left"],
                         [(words(name),kept(xs) if xs else "None") for name,xs in score["without"]])
        body += (f'<p>Applying the paths in listed order keeps {e(kept(score["priority"]))}. '
                 f'Reversing that order keeps {e(kept(score["reversePriority"]))}. '
                 'The account supplies no ranking between these paths.</p>')
    return section("2 · What do the five principles require?", body+
                   rule_source(("Standards","comparePlans"),("Standards","directions"),("Standards","score")), "standards")


def challenges(back,record,score):
    labels = {"original":"Original", "withoutStated":"Remove stated goals", "withoutCues":"Remove situation cues",
              "empty":"Remove all clues and signals", "equal":"Give both the same routes and role",
              "missing":"Hide A’s routes and role", "reverse":"Reverse menu order", "rename":"Exchange key names"}
    rows = []
    for key,label in labels.items():
        t = record["tests"][key]
        ds = t["standards"]["directions"]
        rows.append([label,kept(t["goals"]["kept"]),kept(ds) if ds else "None"])
    body = (back + '<p>All rows are checks on the same inputs. In the last row A denotes the previous B and B denotes the previous A. '
            'When a route list is unknown the equal-routes check leaves both unknown.</p>'
            +table(["Change","Surviving goal options","Five-principle directions"],rows,stack=True))
    if score:
        swap = score["swappedCheck"]
        body += (f'<p>Changing only the answer preserved both predictions. With the opposite answer the software check '
                 f'returns “{e(FIT[swap["fit"]])}” for goals and “{e(GRADE[swap["grade"]])}” for the five principles. '
                 'This check adds no observation.</p>')
    else:
        body += '<p>The decision is unresolved. Neither test received an answer.</p>'
    return section("Does changing the inputs matter?",body,"challenge")


def pilot_panel(reading):
    return details("Source check · "+reading[2],
                   '<p>Action lines · decision line · purpose lines. A dash indicates no reference.</p>'
                   +tabulate(["Primary","Second"],[reading[:2]])
                   +'<p>See '+link("run-narrative.html#review","all 90 readings")+' for exclusions and disagreements.</p>')


def case_page(k,s,c,f,answer,record,score,panel,*,study="narrative",access_lines=None,supplement=""):
    back = context(k,c,record)
    observed = (score["observed"]+" · "+answer["decision"] if answer
                else "Unresolved. No recorded choice for this comparison.")
    index = "cases.html#"+study
    run = f"run-{study}.html"
    links = [(index,"All comparisons"),("#inputs","Evidence"),("#goals","Goals"),("#verification","Library check"),("#attempts","Further tests"),("#properties","Task settings"),
             ("#standards","Five principles"),("#challenge","Checks"),("#replay","Replay")]
    if supplement:
        links.insert(-1, ("#sensitivity","Source review"))
    body = (f'<header class="lead" id="case"><div class="eyebrow">{e(FAMILY[k[0]])} · {k} · {source(s)}</div>'
            f'<h1>{e(c["question"])}</h1><div class="problem-panel" id="problem"><h2>Problem statement</h2>'
            +problem_statement(c["situation"],observed,"" if c["after"]=="-" else c["after"],False)
            +'</div>'+bar(links)+'</header>')
    rows, headings = [], ["Key","Action line","Coded routes"]
    if access_lines:
        headings.append("Access lines")
    for o in record["factors"]["options"]:
        name = "first" if record["labels"][o["key"]]==1 else "second"
        row = [o["key"],c[name],fmt(o["routes"])]
        if access_lines:
            lines = access_lines["accessOne" if name=="first" else "accessTwo"]
            row.append(lines if lines!="-" else "Unknown")
        rows.append(row)
    access = "Both actions available" if c["access"]=="confirmed" else "Availability of both actions is uncertain"
    purpose = "No purpose line marked."
    if f["purpose"] != "-":
        purpose = "Purpose lines · " + e(f["purpose"].replace(",", ", ")) + "."
        if not record["factors"]["stated"]:
            purpose += " The reader assigned no matching goal code to the marked purpose."
    body += section("Situation factors", back+f'<p><strong>{access}.</strong> {e(c["limit"])}</p>'
                    +tabulate(headings,rows)
                    +f'<p>Evidence lines · {e(f["evidence"].replace(",", ", "))}. {purpose}</p>'
                     f'<p>Situation cues · {e(fmt(record["factors"]["cues"]))}. '
                     f'Stated purposes with a matching code · {e(fmt(record["factors"]["stated"]))}.</p>'
                    +'<p class="note">Both tests assume both options are possible. A route describes a possible means. '
                     'Effects are uncertain. The recorded action enters only after the forward run.</p>'
                    +program_input(record["factors"])
                    +details("Five principles input", code(json.dumps(record["problem"], indent=2)))+panel,
                    "inputs")
    check = verification.record(k,record["factors"],record["tests"]["original"]["goals"],score)
    body += goals_run(back,record,score) + verification.check_case(check)
    body += standards_run(back,record,score)+challenges(back,record,score)
    if supplement:
        body += section("What changes under another reading?", back+supplement,"sensitivity")
    script = "narrative-pilot/pilot.py" if study=="narrative" else "narrative-review/replay.py"
    command = f"python3 lib/decision-principles/studies/{script} --case {k}"
    body += section("Replay this comparison",back+code(command)
                    +details("Frozen inputs and outputs before scoring",code(json.dumps(record,indent=2)))
                    +(details("Checks against the reported choice",code(json.dumps(score,indent=2))) if score else "")
                    +bar([(run+"#lean","Lean code"),(run+"#replay","Replay study"),(index,"Case index")]),"replay")
    return body


def matched_subsets(answers,scores,study="narrative"):
    rows = []
    for label,field,unique,hit in (
        ("Goals","fit",{"single","contrary"},"single"),
        ("Five principles","grade",{"alignedOnly","rivalOnly"},"alignedOnly"),
    ):
        keys = [k for k in answers if scores[k][field] in unique]
        links = ", ".join(link(f"case-{study}-{k}.html",k) for k in keys)
        counts = [len(keys),sum(scores[k][field]==hit for k in keys)]
        counts.extend(sum(answers[k]["position"]==p for k in keys) for p in ("1","2"))
        rows.append([label,links,*map(str,counts)])
    return table(["Test","One direction","Cases","Test matches","First matches","Second matches"],rows,stack=True)


def totals(result,answers,scores):
    rows,queues,readings = [],[],[]
    for prefix,name in FAMILY.items():
        x = result["study"][prefix]["all"]
        rows.append([name,x["n"],x["completed"]["n"],x["confirmed"]["n"],x["status"]["pending"],x["n"]-x["comparisons"]])
        sp = result["splits"][prefix]
        queues.append([name,sp["records"],sp["splits"]["reserve"],sp["developmentHits"],sp["added"],
                       sp["additionalGroups"],sp["candidates"]["queued"]])
        audit = result["readings"][prefix]
        st = audit["states"]
        readings.append([name,st["both"],st["neither"],st["primaryOnly"],st["secondOnly"],st["unusable"],
                         audit["agreements"]["sameActions"]])
    performance = []
    for key,name in (("confirmed","Both available"),("unknown","Access uncertain"),("completed","All reported")):
        r = result["study"]["all"]["all"][key]
        performance.append([name,r["n"]," / ".join(str(r["goals"].get(x,0)) for x in FIT),
                            " / ".join(str(r["standards"].get(x,0)) for x in GRADE),
                            " / ".join(str(r["position"].get(x,0)) for x in ("1","2"))])
    def grid(head,items):
        return table(head,[[e(v) for v in row] for row in items],stack=True)
    return ('<h3>Which accounts supplied a comparison?</h3>'
            +grid(["Source","Read","Reported","Both available","Unresolved","Excluded"],rows)
            +'<p>Availability is a subset of reported choices. The two tests use identical actions. A conditional comparison with uncertain access cannot establish which action someone preferred.</p>'
            +'<h3>Reported choices only</h3>'
            +'<p>Goal counts show recorded only / rival only / open. The five principles show recorded only / rival only / opposing paths / no distinction. The mention baselines always choose the first or second action in the account.</p>'
            +grid(["Access","Scored","Goals","Five principles","First / second matches"],performance)
            +'<h3>What if we always took the first or second action mentioned?</h3>'
            +'<p>This additional check uses exactly the reported choices where each test gave a single direction. These small subsets were selected after the run. Access was uncertain in every one.</p>'
            +matched_subsets(answers,scores)
            +'<p>Giving the rival equal means reopened all four unique goal results. Removing all clues left no distinguishing path in either test.</p>'
            +'<h3>What did the search miss?</h3>'
            +'<p>Each source contributed 20 development hits and ten misses. One reported choice and two unresolved comparisons came from misses. A single new screen used paired questions, stopping and conditional prices. It found all three examples used to design it. The queue contains one record per remaining group across both screens.</p>'
            +grid(["Source","Inventory","Reserved records","Original development hits","Added records","Added groups","Groups queued"],queues)
            +'<h3 id="readings">How often did the readings agree?</h3>'
            +'<p>A separate local translation marked action, completion and purpose lines without seeing the primary coding or the tests. Both readers saw the account, which may name the choice. The second reading did not supply Lean inputs. Exact line matches can miss equivalent wording and cannot establish accuracy.</p>'
            +grid(["Source","Both found a pair","Neither","Primary only","Second only","Unusable","Same action lines"],readings)
            +'<p>Of 30 pairs found by both, completion status agreed in 17 and presence of a purpose in 14. Three of the four exact action-line matches differed on completion. Independent adjudication is outstanding.</p>')


def case_row(dest,k,c,answer,score):
    return [link(dest,k),e(FAMILY[k[0]]),link(dest,c["question"]),
            e(answer["decision"] if answer else "Unresolved"),
            e(words(c["access"])),e(FIT[score["fit"]] if score else "Unscored"),
            e(GRADE[score["grade"]] if score else "Unscored")]


def case_grid(index):
    return table(["ID","Source","Question","Recorded choice","Access","Goals","Five principles"],index,stack=True)


def narrative_record(pages,supplements=None):
    sample,review,cases,factors,answers = map(data,("sample","review","cases","factors","choices"))
    forward,scores,audit,summary = [load(BASE/(n+".json")) for n in ("forward","scores","audit","summary")]
    if (sample.keys()!=review.keys() or sample.keys()!=audit.keys() or cases.keys()!=forward.keys()
            or cases.keys()!=factors.keys() or answers.keys()!=scores.keys()):
        raise ValueError("Incomplete narrative pilot")
    index, all_rows = [], {p:[] for p in FAMILY}
    for k,s in sample.items():
        c, answer, f = cases.get(k), answers.get(k), factors.get(k)
        dest = f"case-narrative-{k}.html"
        check = reading_entry(c,f,answer,audit[k])
        r = review[k]
        entry = (link(dest,k) if c else k)+" · "+e(s["screen"])
        note = e(r["note"])+"<br>Lines "+e(r["lines"].replace(",",", "))
        all_rows[k[0]].append([entry,source(s),e(STATUS[r["status"]]),note,*map(e,check)])
        if c:
            score = scores.get(k)
            pages[dest] = (k+" · "+c["question"], case_page(k,s,c,f,answer,forward[k],score,pilot_panel(check),
                           supplement=(supplements or {}).get(k,"")))
            index.append(case_row(dest,k,c,answer,score))
    grid = case_grid(index)
    title, current = pages["cases.html"]
    pages["cases.html"] = title, current + section(f"Narrative pilot · {len(index)} comparisons",
        bar([("run-narrative.html","Study results"),("run-narrative.html#review","All reviewed records")])+grid,"narrative")
    return (bar([("case-narrative-E08.html","Shared progress"),("case-narrative-R06.html","Uncertain access"),
                 ("case-narrative-E11.html","Rival only"),("#readings","Second reading"),("#review","All 90 accounts")])
            +totals(summary,answers,scores)+'<h3 id="cases">Inspect a comparison</h3>'+grid
            +'<h3 id="review">Every reviewed record</h3>'
            +'<p>Each entry lists the primary source check and its numbered lines. The last two readings show action lines · decision line · purpose lines. A dash means no reference. The local source checker reproduces these numbers. Stack Exchange links identify the original posts and licenses. All situations are paraphrased.</p>'
            +bar([("#review-"+p, name) for p,name in FAMILY.items()])
            +"".join(f'<h3 id="review-{p}">{e(name)}</h3>'
                     +table(["ID · screen","Source","Status","Source check","Primary","Second","Comparison"],
                            all_rows[p],stack=True) for p,name in FAMILY.items()))
