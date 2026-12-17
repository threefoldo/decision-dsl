"""Separate the subject of the payment inquiry from the information in the reply."""
from inputs import read, codes, check
import experiment as first
from scope import directions

POLICIES = (
    "focused",
    "opportunity",
    "method",
    "channel",
    "amount",
    "service",
    "flexible",
    "affordable",
    "cautious",
    "wider",
    "fallback",
    "stable",
    "agree",
    "corroborate",
    "consensus",
)
FIELDS = (
    "scoped",
    "specific",
    "binding",
    "attribute",
    "reception",
    "original",
    "previous",
    "current",
    "broad",
)


def inquiries():
    table = read("inquiries")
    chats = read("dialogues")
    refs = {
        k: [x.split("@")[1] for x in codes(v["recipient"]) if x.startswith("methodQuestion@")]
        for k, v in chats.items()
        if "methodQuestion@" in v["recipient"]
    }
    check(table.keys() == refs.keys(), "inquiry coverage")
    for k, r in table.items():
        check(
            r["turn"] == max(refs[k], key=int) and int(r["turn"]) + 1 == int(r["reply"]),
            k + " inquiry timing",
        )
    return {k: {n: r[n] for n in ("question", "information")} for k, r in table.items()}


def prepare(refinements, narrower, questions=None):
    if questions is None:
        questions = inquiries()
    result = {}
    for k, x in narrower.items():
        prev = refinements[k]
        d = prev["details"]
        a = d["invitation"]
        offer = (
            dict(
                gives=a["gives"],
                inquiry=questions.get(k),
                portion=a["partialOffer"],
                observations=a["own"],
                facts=a["earlier"],
            )
            if a
            else None
        )
        stages = {v["name"]: directions(v) for v in prev["attempts"] + x["attempts"]}
        result[k] = dict(
            keys=d["keys"],
            offer=offer,
            scoped=stages["scoped"],
            specific=x["specific"],
            binding=x["signals"]["binding"],
            attribute=x["attribute"],
            reception=x["signals"]["reception"],
            original=d["original"],
            previous=stages["current"],
            current=x["local"],
            broad=stages["combined"],
        )
    return result


def variants(p):
    a, keys = p["offer"], p["keys"]
    empty = {n: [] for n in FIELDS}
    yield "actual", p
    yield "noEvidence", dict(
        p, **empty, offer=dict(a, inquiry=None, observations=[], facts=[]) if a else None
    )
    if a:
        yield "remove", dict(p, offer=dict(a, inquiry=None))
        yield "noPortion", dict(p, offer=dict(a, portion=False))
    swap = dict(zip(keys, keys[::-1]))
    for op in ("reverse", "rename", "equal", "hideA", "hideB"):

        def permute(values):
            if op == "reverse":
                return values[::-1]
            if op == "rename":
                return values
            if op == "equal":
                return [values[0]] * 2
            return [None if i == int(op == "hideB") else x for i, x in enumerate(values)]

        q = dict(
            p,
            keys=keys[::-1] if op in ("reverse", "rename") else keys,
            offer=dict(a, gives=permute(a["gives"])) if a else None,
        )
        if op != "reverse":
            for field in FIELDS:
                q[field] = [[r, swap[x]] for r, x in p[field]] if op == "rename" else []
        yield op, q


def forward(refinements, narrower):
    inputs = prepare(refinements, narrower)
    queries = {(k, n): q for k, p in inputs.items() for n, q in variants(p)}
    rows = dict(zip(queries, first.run(queries.values(), "forward", "Focus.lean"), strict=True))

    def output(r):
        check(tuple(v["name"] for v in r["attempts"]) == POLICIES, "changed focus policies")
        check(
            all(v["result"]["state"] in ("single", "noReason", "conflict") for v in r["attempts"]),
            "invalid result",
        )
        return {v["name"]: v["result"]["kept"] for v in r["attempts"]}

    reports = {}
    for k, p in inputs.items():
        row = rows[k, "actual"]
        reference = output(row)
        keys = p["keys"]
        swap = dict(zip(keys, keys[::-1]))
        removed = {}
        for name, _ in variants(p):
            other = rows[k, name]
            if name == "actual":
                continue
            if name in ("noPortion", "remove"):
                absent = (
                    ("feasible", "flexible")
                    if name == "noPortion"
                    else ("unresolved", "external", "execution", "clarified")
                )
                check(not any(other["evidence"][t] for t in absent), k + " " + name)
                removed[name] = {n: v for n, v in output(other).items() if v != reference[n]}
                continue
            for label, keep in output(other).items():
                actual = reference[label]
                wanted = (
                    actual[::-1]
                    if name == "reverse"
                    else [swap[x] for x in actual]
                    if name == "rename"
                    else keys
                )
                check(keep == wanted, k + " " + name + " " + label)
        reports[k] = dict(case=k, details=p, **row, removed=removed)
    return reports
