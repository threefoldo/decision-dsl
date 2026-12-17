"""Supply the second pass with measured features and reason sets from the first."""
from inputs import read, programs, engine, check
import experiment as first

POLICIES = (
    "change",
    "retain",
    "coexist",
    "protect",
    "routine",
    "satisfied",
    "verify",
    "delay",
    "partial",
    "interest",
    "caution",
    "request",
    "current",
    "specific",
    "extended",
    "sequence",
    "familiar",
)
FROM_FIRST = ("original", "context", "habit", "situated")
VALUES = {"present": True, "absent": False, "unknown": None, "possible": None}
MARK = {"yes": True, "unknown": False}


def leaders(row):
    prior = {}
    for r in row["attempts"]:
        if r["name"] in FROM_FIRST:
            ready = r["result"]["first"]
            prior[r["name"]] = [
                [reason["name"], reason["supports"]] for reason in r["reasons"] if reason["name"] in ready
            ]
    return prior


def inputs(payloads, forecasts=None):
    changes, ratings, offers = map(read, ("changes", "ratings", "offers"))
    check(
        changes.keys() <= payloads.keys()
        and ratings.keys() <= payloads.keys()
        and offers.keys() == {k for k, p in payloads.items() if p["supplement"]["situation"] is not None}
        and not changes.keys() & (offers.keys() | ratings.keys())
        and not ratings.keys() & offers.keys(),
        "Unlinked supplementary facts",
    )
    refs = {"PFG-" + k: c["offer"] for _, k, c in programs.donation_cases()}
    out = {}
    for k, p in payloads.items():
        prior = leaders(forecasts[k]) if forecasts is not None else {}
        ids = engine.keys(p["models"]["original"])
        pair = dict(
            keys=ids, **prior, revision=dict(event="absent", values=[None] * 2), invitation=None, rating=None
        )
        if k in changes:
            change = changes[k]
            pair["revision"] = dict(
                event=change["change"], values=[VALUES[change["feature" + i]] for i in ids]
            )
        if k in ratings:
            f = ratings[k]
            pair["rating"] = dict(
                stars=[int(f["rating" + i]) for i in ids],
                merit=MARK[f["merit"]],
                defect=MARK[f["defect"]],
                reputation=MARK[f["earlierReputation"]],
            )
        if k in offers:
            s = p["supplement"]
            check(offers[k]["turn"] == refs[k], k + " invitation")
            pair["invitation"] = dict(
                gives=[a["participates"] for a in s["plans"]],
                partialOffer=MARK[offers[k]["portionMentioned"]],
                own=s["recipient"],
                earlier=s["situation"]["facts"],
                norms=s["evidence"]["signals"],
            )
        out[k] = pair
    return out


def variants(p):
    a = p["invitation"]
    r = p["rating"]
    empty = {field: [] for field in FROM_FIRST}
    no_change = dict(event="absent", values=[None] * 2)
    yield "actual", p
    yield "remove", dict(
        p, revision=no_change, rating=None, invitation=dict(a, partialOffer=False) if a else None
    )
    yield "noEvidence", dict(
        p,
        **empty,
        revision=no_change,
        rating=None,
        invitation=dict(a, own=[], earlier=[], norms=[]) if a else None,
    )
    for op in ("reverse", "rename", "equal", "hideA", "hideB"):

        def change(xs, missing=None):
            if op == "reverse":
                return xs[::-1]
            if op == "equal":
                return [xs[0]] * 2
            if op.startswith("hide"):
                return [missing if idx == int(op == "hideB") else x for idx, x in enumerate(xs)]
            return xs

        keys = p["keys"]
        q = dict(p)
        if op == "reverse":
            q.update(keys=keys[::-1])
        elif op == "rename":
            q.update(keys=keys[::-1])
            swap = dict(zip(keys, keys[::-1]))
            q.update({field: [[rule, swap[key]] for rule, key in p[field]] for field in FROM_FIRST})
        else:
            q.update(empty)
        q.update(revision=dict(p["revision"], values=change(p["revision"]["values"])))
        if a:
            q.update(invitation=dict(a, gives=change(a["gives"])))
        if r:
            q.update(rating=None if op.startswith("hide") else dict(r, stars=change(r["stars"])))
        yield op, q


def forward(payloads, forecasts):
    added = inputs(payloads, forecasts)
    queries = {(k, name): q for k, p in added.items() for name, q in variants(p)}
    answers = dict(zip(queries, first.run(queries.values(), "forward", "Refine.lean"), strict=True))

    def output(row):
        check(tuple(t["name"] for t in row["attempts"]) == POLICIES, "Different policies")
        return {t["name"]: t["result"]["kept"] for t in row["attempts"]}

    out = {}
    for k, p in added.items():
        test = answers[k, "actual"]
        reference = output(test)
        keys = p["keys"]
        swap = dict(zip(keys, keys[::-1]))
        counter = output(answers[k, "remove"])
        base = {t["name"]: t["result"]["kept"] for t in forecasts[k]["attempts"]}
        check(
            counter["change"] == counter["familiar"] == counter["partial"] == base["situated"], k + " removal"
        )
        for name in ("reverse", "rename", "noEvidence", "equal", "hideA", "hideB"):
            result = output(answers[k, name])
            for label, kept in result.items():
                keep = reference[label]
                expected = (
                    keep[::-1] if name == "reverse" else [swap[x] for x in keep] if name == "rename" else keys
                )
                check(kept == expected, k + " " + name + " " + label)
        if test["event"]:
            check(test["opposite"] and test["event"][0][1] != test["opposite"][0][1], k + " opposite feature")
        out[k] = dict(
            case=k,
            details=added[k],
            **test,
            removed={n: vals for n, vals in counter.items() if vals != reference[n]},
        )
    return out
