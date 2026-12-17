"""Prepare earlier, unlabelled programs. These functions have no score-file input."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
V1 = HERE.parent / "verification-v1"
sys.path.insert(0, str(V1))
import programs
import engine
import donations

check = engine.require
COMPARISONS = ("original", "evidence", "routes", "revised")
ACTOR = {
    "approval",
    "methodQuestion",
    "impactAssessment",
    "sameCausePast",
    "otherGiving",
    "repeatedGiving",
    "otherService",
    "otherFocus",
    "limitedBudget",
    "researchPlan",
    "specificConcern",
    "sectorConcern",
    "helpValue",
    "infrequent",
    "checkCondition",
    "payConcern",
    "context",
    "information",
    "boundary",
    "cashAlternative",
    "activeAim",
    "serviceQuestion",
    "checkPending",
}
OTHER = {"peerHistory", "peerPlan", "noReplyToCheck"}
HEADERS = {
    "questions": "case|missing",
    "connections": "case|lines|tie",
    "inquiries": "case|turn|question|reply|information",
    "checks": "case|turn|scope|status",
    "exchanges": "case|question|topic|reply|answer|response|reaction",
    "contrasts": "case|lines|kind|featureA|featureB|feature|limit",
    "offers": "case|turn|portionMentioned",
    "changes": "case|lines|change|featureA|featureB|feature|limit",
    "ratings": "case|lines|ratingA|ratingB|merit|defect|earlierReputation",
    "accounts": "case|lines|addCues|removeCues|addGoals|signal|routeA|routeB|basis|featureA|featureB|feature|limit",
    "dialogues": "case|recipientTurns|recipient|fundraiser",
}


def read(name):
    with (HERE / (name + ".psv")).open() as f:
        reader = csv.DictReader(f, delimiter="|")
        check(reader.fieldnames == HEADERS[name].split("|"), name + " schema")
        table = list(reader)
    keyed = {r["case"]: r for r in table}
    check(len(keyed) == len(table) and all(None not in r and all(r.values()) for r in table), name)
    return keyed


def codes(s):
    return [] if s == "-" else s.split(",")


def merge(x, y):
    return list(dict.fromkeys(x + y))


def unpack(row, cutoff):
    out = {}
    for col, vocab in (("recipient", ACTOR), ("fundraiser", OTHER)):
        raw = codes(row[col])
        pairs = [v.split("@") for v in raw]
        check(
            len(set(raw)) == len(raw)
            and all(
                len(p) == 2
                and p[0] in vocab
                and p[1].isdigit()
                and int(row["case"][4:]) <= int(p[1]) <= cutoff
                for p in pairs
            ),
            row["case"] + " " + col,
        )
        out[col] = pairs
    check(bool(out["recipient"]) == (int(row["recipientTurns"]) > 0), row["case"] + " speaker")
    return out


def dialogue(f, row, auxiliary, cutoff):
    refs = unpack(row, cutoff)
    actor = merge([], [c for c, _ in refs["recipient"]])
    other = merge([], [c for c, _ in refs["fundraiser"]])
    evidence = auxiliary["situation"]["facts"]
    # Separate questions about allocations from expressed doubts and checks.
    cues = list(f["cues"])
    doubts = {"specificConcern", "sectorConcern", "checkCondition", "researchPlan"}
    if doubts.intersection(actor) or "verifyFirst" in evidence:
        cues = merge(cues, ["sourceDoubt"])
    elif "distrust" not in evidence:
        cues = [c for c in cues if c != "sourceDoubt"]
    stated = merge(f["stated"], ["care"] if "activeAim" in actor else [])
    add = [name + "@" + n for name, n in refs["recipient"] if name in doubts | {"activeAim"}]
    ev = dict(
        f, cues=cues, stated=stated, evidenceRef=f["evidenceRef"] + ("/" + ",".join(add) if add else "")
    )
    # These are separately testable route assumptions, never asserted effects.
    plans = auxiliary["plans"]
    opts = []
    for option, plan in zip(f["options"], plans, strict=True):
        check(option["key"] == plan["key"], "donation plan order")
        extra = []
        if not plan["participates"] and (
            {"researchPlan", "checkCondition"}.intersection(actor) or "verifyFirst" in evidence
        ):
            extra.append("screenClaims")
        if plan["participates"] and "room" in evidence:
            extra.append("reserve")
        opts.append(dict(option, routes=merge(option["routes"], extra)))
    return ev, opts, dict(recipient=actor, fundraiser=other, basis="none", features=["unknown"] * 2)


def account(f, row):
    check(engine.keys(f) == ["A", "B"], "Unexpected action order")
    locs = row["lines"].split(",")
    check(len(locs) == len(set(locs)) and all(n.isdigit() and int(n) > 0 for n in locs), "lines")
    remove = set(codes(row["removeCues"]))
    check(remove <= set(f["cues"]) and not remove.intersection(codes(row["addCues"])), "removed cue")
    cues = merge([x for x in f["cues"] if x not in remove], codes(row["addCues"]))
    ev = dict(f, cues=cues, stated=merge(f["stated"], codes(row["addGoals"])))
    ref = f["source"] + "/review/" + row["lines"]
    if ev != f:
        ev["evidenceRef"] = f["evidenceRef"] + "+" + ref
    if row["signal"] != "-":
        check(f["signal"] is None, "Overwriting signal")
        ev.update(
            signal=row["signal"], signalRef=ref, basis="shared" if f["cues"] or f["stated"] else "additional"
        )
    opts = []
    for option in f["options"]:
        delta = row["route" + option["key"]]
        value = option["routes"]
        if delta != "-":
            value = None if delta == "?" else merge(value or [], codes(delta))
            check(value != option["routes"], row["case"] + " redundant route")
        opts.append(dict(option, routes=value))
    # These observations are exposed only by the separate disclosure audit.
    if row["basis"] in ("atGoal", "atFear", "atAvoid"):
        return ev, opts, dict(recipient=[], fundraiser=[], basis="none", features=["unknown"] * 2)
    return (
        ev,
        opts,
        dict(recipient=[], fundraiser=[], basis=row["basis"], features=[row["featureA"], row["featureB"]]),
    )


def menus():
    items = programs.programs()
    old = {"PFG-" + k: p for k, p, _ in donations.earlier()}
    cutoffs = {"PFG-" + k: int(c["through"]) for _, k, c in programs.donation_cases()}
    receipts, accounts = read("dialogues"), read("accounts")
    check(
        receipts.keys() == cutoffs.keys() == old.keys() and accounts.keys() == items.keys() - old.keys(),
        "Different cases",
    )
    claims = programs.rows("priority-transfer", "claims")
    transfer = {
        k: programs.transfer_input(c)[1]
        for d in programs.TRANSFER
        for k, c in programs.rows(d, "cases").items()
    }
    narratives = {}
    for study in programs.NARRATIVES:
        sample = programs.rows(study, "sample")
        for k, c in programs.rows(study, "factors").items():
            narratives[k] = programs.narrative_input(sample[k], c)[2]
    payloads = {}
    for k, item in items.items():
        f = item["factors"]
        if k in old:
            library = old[k]
            ev, opts, extra = dialogue(f, receipts[k], library, cutoffs[k])
        else:
            library = dict((transfer | narratives)[k], situation=None)
            ev, opts, extra = account(f, accounts[k])
        gs = {
            name: variant
            for name, variant in zip(
                COMPARISONS, (f, ev, dict(f, options=opts), dict(ev, options=opts)), strict=True
            )
        }
        for model in gs.values():
            engine.batch.validate(model, "forward")
        prior = [{field: claims[k][field] for field in ("kind", "first", "second")}] if k in claims else []
        payloads[k] = dict(models=gs, supplement=dict(**library, **extra, claims=prior))
    return items, payloads
