"""Lossless expansion of the study's compact, source-indexed inputs. No inference."""
from collections import defaultdict
from hashlib import sha256
import json
import sys

from select_pilot import HERE, STUDIES, digest, rows
from vocabulary import CLASSES, COSTS, GOALS

ORIGINAL = STUDIES / "narrative-graph-v2"
sys.path.insert(0, str(ORIGINAL))
import evaluate as ev

EVENTS = {
    "P": "initial_plan",
    "R": "changed_mind",
    "D": "actual_action",
    "F": "later_feeling",
    "O": "later_outcome",
}
FEELINGS = {"positive": "felt_good", "negative": "felt_bad", "mixed": "mixed"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def index(data, key):
    items = {r[key]: r for r in data}
    check(len(items) == len(data), "Duplicate " + key)
    return items


def node(pred, args, ref, kind="storyFact", phase="before"):
    return dict(atom=dict(pred=pred, args=args), source=ref, kind=kind, phase=phase, depth=0)


def tokens(text):
    return [] if text == "-" else text.split()


def event_node(code, actor, ref):
    tag, *args = code.split(":")
    phase = "before" if tag == "P" else "after" if tag in ("F", "O") else "decision"
    return node(EVENTS[tag], [actor, *args], ref, phase=phase)


def expand(token, actor, ref, kind):
    op, *args = token.split(":")
    if op in ("A", "B", "G", "K"):
        (value,) = args
        if value in ("blocked", "feasible"):
            return node(value, [actor, op], ref, kind)
        check(value in CLASSES + COSTS, "Unrecognized option code " + token)
        return node("instance_of" if value in CLASSES else "has_property", [op, value], ref, kind)
    if op == "g":
        check(args[0] in GOALS, "Unrecognized goal " + token)
    if op in ("s", "t", "g", "u", "r"):
        names = {"s": "detail", "t": "at_decision", "g": "has_goal", "u": "unmet", "r": "requires_before"}
        return node(names[op], [actor, *args], ref, kind, "decision" if op == "t" else "before")
    names = {"o": "occasion", "i": "instance_of", "f": "fulfills"}
    return node(names[op], args, ref, kind)


def program(key, dataset, batch, actor, options, proposed, source, context, events, ref, event_refs=None):
    """Encode both options symmetrically. Proposed contrasts condition the whole menu."""
    check(len(options) == 2 and len(set(options)) == 2, key + " option keys")
    check(proposed in [*options, "-", "pair"], key + " menu provenance")
    dots = [node("actor", [actor], ref + "/actor")]
    ctx = []
    k = "storyFact" if proposed == "-" else "assumption"
    menu = dots if proposed == "-" else ctx
    origin = ref + ("/menu" if proposed == "-" else "/comparison")
    for opt in options:
        menu.append(node("option", [opt], origin, k))
    for opt, other in (options, options[::-1]):
        menu.append(node("avoids", [opt, other], origin, k))
    for seq, kind, out in [(source, "storyFact", dots), (context, "assumption", ctx)]:
        for token in seq:
            out.append(expand(token, actor, f"{ref}/{kind}/{token}", kind))
    tags = []
    for i, code in enumerate(events):
        locator = event_refs[i] if event_refs is not None else f"{ref}/events/{code}"
        e = event_node(code, actor, locator)
        tags.append(e["atom"]["pred"])
        dots.append(e)
    return dict(
        id=key,
        dataset=dataset,
        domain=dataset,
        batch=batch,
        title="",
        targets=tags,
        dots=dots,
        context=ctx,
        bridges=[],
    )


def pilot(texts=None, stress=False):
    folder = HERE / "stress" if stress else HERE
    group = "stress" if stress else "pilot"
    agenda = index(rows(folder / "queue.psv"), "key")
    outside = index(rows(folder / "unscored.psv"), "key")
    stories = index(rows(folder / "stories.psv"), "episode")
    facts = index(rows(folder / "facts.psv"), "episode")
    check(list(stories) == list(facts), "Source and coding inventories differ")
    spans = defaultdict(list)
    for e in rows(folder / "events.psv"):
        spans[e["episode"]].append(e)
    check(list(spans) == list(stories), "Unexpected or missing source events")
    seen = defaultdict(int)
    cases = []
    for key, row in stories.items():
        sid, number = key.split(".")
        seen[sid] += 1
        check(int(number) == seen[sid] and sid in agenda, "Out of sequence " + key)
        check(digest(key + "/" + row["A"]) < digest(key + "/" + row["B"]), key + " menu order")
        codes = [e["event"] for e in spans[key]]
        check(codes == tokens(row["events"]), "Changed event inventory " + key)
        labels = []
        for e in spans[key]:
            start, end = int(e["start"]), int(e["end"])
            check(0 <= start < end and len(e["sha256"]) == 64, key + " invalid range")
            if texts is not None:
                check(
                    end <= len(texts[sid]) and digest(texts[sid][start:end]) == e["sha256"],
                    key + " source span mismatch",
                )
            labels.append(f"{sid}/chars/{start}-{end}")
        record = [e[2:] for e in codes if e.startswith("D:")]
        check(row["proposed"] not in record and len(record) <= 1, key + " proposed choice")
        codes_row = facts[key]
        s = program(
            key,
            "HappyDB" if sid[0] == "H" else "Scruples",
            group,
            row["actor"],
            ["A", "B"],
            row["proposed"],
            tokens(codes_row["source"]),
            tokens(codes_row["context"]),
            codes,
            group + "/stories/" + key,
            labels,
        )
        # Match complete atoms (including actor and object), even for repeated tags.
        s["inventory"] = [
            dict(pred=EVENTS[c[0]], args=[row["actor"], *c.split(":")[1:]]) for c in tokens(row["events"])
        ]
        cases.append(s)
    check(
        set(seen).isdisjoint(outside) and set(seen) | set(outside) == set(agenda),
        "Missing or duplicated source group",
    )
    return cases


def independent(row, code, model):
    """Compile one model's codes without inserting reference observations."""
    facts = ["g:" + g for g in code["goals"]]
    for option in ["A", "B"]:
        facts.extend(option + ":" + flag for flag in code[option])
    events = []
    plan, act = code["plan"], code["action"]
    if plan != "?":
        events.append("P:" + plan)
    if code["revision"]:
        check(plan != "?" and act != "?" and plan != act, "invalid_revision")
        events.append(f"R:{plan}:{act}")
    if act != "?":
        events.append("D:" + act)
    if code["feeling"] != "?":
        events.append("F:" + FEELINGS[code["feeling"]])
    if code["other_result"]:
        events.append("O:reported_result")
    key = row["episode"]
    return program(
        key,
        "HappyDB" if key[0] == "H" else "Scruples",
        model,
        row["actor"],
        ["A", "B"],
        row["proposed"],
        facts,
        [],
        events,
        model + "/" + key,
    )


def translations(texts=None, checklist=False):
    folder = HERE / ("checklist" if checklist else "translations")
    from translate import MODELS, protocol, request_fields, validate
    system, params = protocol(checklist)
    m = json.loads((folder / "manifest.json").read_text())
    check(
        m["models"] == MODELS and m["settings"] == params and m["prompt"] == digest(system),
        "Changed translation protocol",
    )
    check(m["inventory"] == sha256((HERE / "stories.psv").read_bytes()).hexdigest(), "Changed inventory")
    source = index(rows(HERE / "stories.psv"), "episode")
    inputs = {}
    results = {}
    for model in MODELS:
        records = index(
            list(map(json.loads, (folder / (model + ".jsonl")).read_text().splitlines())), "episode"
        )
        check(list(records) == list(source), "Incomplete model run " + model)
        output, failures = {}, {}
        for key, record in records.items():
            row = source[key]
            check(inputs.setdefault(key, record["input"]) == record["input"], key + " divergent prompts")
            if texts is not None:
                raw = request_fields(row, texts[key.split(".")[0]])
                check(record["input"] == digest(json.dumps(raw, ensure_ascii=False)), key + " prompt drift")
            if "failure" in record:
                failures[key] = record["failure"]
                continue
            code = validate(record["code"])
            try:
                output[key] = independent(row, code, model)
            except ValueError as error:
                failures[key] = str(error)
        results[model] = output, failures
    return results


def reviewed():
    """One corrected input per source episode, shared by both benchmark views."""
    previous = index(ev.load_cases(), "id")
    table = rows(HERE / "reviewed.psv")
    check({x["story"] for x in table} == set(previous), "Curated story roster changed")
    records = {}
    for row in table:
        key = row["episode"]
        dataset = previous[row["story"]]["dataset"]
        check(key not in records, key + " duplicate episode")
        records[key] = program(
            key,
            dataset,
            "source-review",
            row["actor"],
            list(row["options"]),
            row["proposed"],
            tokens(row["source"]),
            tokens(row["context"]),
            tokens(row["events"]),
            row["reference"],
        )
        records[key]["inventory"] = [
            dict(pred=EVENTS[c[0]], args=[row["actor"], *c.split(":")[1:]]) for c in tokens(row["events"])
        ]
    return records


def observation(case):
    actions = [d["atom"]["args"][1] for d in case["dots"] if d["atom"]["pred"] == "actual_action"]
    check(len(actions) <= 1, case["id"] + " multiple actions")
    return actions[0] if actions else None


def options(case):
    return [
        n["atom"]["args"][0]
        for n in case["dots"] + (case.get("context") or [])
        if n["atom"]["pred"] == "option"
    ]


def payload(case):
    """Only structured Lean fields. Source text, scores and display metadata stay out."""
    return {
        k: case[k]
        for k in ("id", "dataset", "domain", "batch", "dots", "targets", "bridges", "context", "inventory")
        if k in case
    } | {"title": ""}
