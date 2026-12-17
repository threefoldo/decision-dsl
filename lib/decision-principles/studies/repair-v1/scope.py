"""Third pass on the same menus. Supply narrower observations without case identifiers."""
from inputs import read, codes, check
import experiment as first
from followup import VALUES

POLICIES = (
    "binding",
    "plans",
    "uptake",
    "report",
    "pending",
    "attribute",
    "burden",
    "variety",
    "scoped",
    "preserve",
    "replace",
    "grounded",
    "involvement",
    "converge",
    "combined",
)
FIELDS = ("original", "context", "situated", "revised", "event")


def additions():
    reviews, exchanges, extra = (read(n) for n in ("checks", "exchanges", "contrasts"))
    chat = read("dialogues")
    check(exchanges.keys() <= chat.keys() and extra.keys() <= read("accounts").keys(), "out of scope")
    expected = {
        k
        for k, r in chat.items()
        if {"checkCondition", "researchPlan"} & {v.split("@")[0] for v in codes(r["recipient"])}
    }
    check(expected == reviews.keys(), "missing check scope")
    for k, r in reviews.items():
        refs = codes(chat[k]["recipient"])
        check(
            any(tag + "@" + r["turn"] in refs for tag in ("checkCondition", "researchPlan")),
            k + " check location",
        )
        check(
            (r["status"] == "outstanding")
            == ("checkPending@" in chat[k]["recipient"] or "noReplyToCheck@" in chat[k]["fundraiser"]),
            k + " pending evidence",
        )
    for k, e in exchanges.items():
        for n, (col, field) in enumerate(
            (("question", "topic"), ("reply", "answer"), ("response", "reaction"))
        ):
            loc = e[col]
            check(
                (loc == "-") == (e[field] == "unknown")
                and (loc == "-" or int(loc) == int(e["question"]) + n),
                k + " exchange",
            )
    result = {}
    for k in chat.keys() | read("accounts").keys():
        i, e, c = reviews.get(k), exchanges.get(k), extra.get(k)
        result[k] = dict(
            inquiry=dict(scope=i["scope"], outstanding={"outstanding": True, "unknown": False}[i["status"]])
            if i
            else None,
            exchange={name: e[name] for name in ("topic", "answer", "reaction")} if e else None,
            contrast=dict(kind=c["kind"], features=[VALUES[c["feature" + x]] for x in "AB"]) if c else None,
        )
    return result


def directions(attempt):
    return [[r["name"], r["supports"]] if isinstance(r, dict) else r for r in attempt["reasons"]]


def prepare(forecasts, refinements, extra=None):
    if extra is None:
        extra = additions()
    check(extra.keys() == forecasts.keys() == refinements.keys(), "different keys")
    assembled = {}
    for k, r in refinements.items():
        prior = r["details"]
        stages = {v["name"]: directions(v) for v in forecasts[k]["attempts"]}
        event = [["event." + prior["revision"]["event"], key] for _, key in r["event"]] + r["ratings"]
        a, fields = prior["invitation"], extra[k]
        appeal = (
            dict(
                gives=a["gives"],
                own=a["own"],
                facts=a["earlier"],
                inquiry=fields["inquiry"],
                exchange=fields["exchange"],
            )
            if a
            else None
        )
        assembled[k] = dict(
            keys=prior["keys"],
            **{n: prior[n] for n in FIELDS[:3]},
            revised=stages["revised"],
            event=event,
            appeal=appeal,
            contrast=fields["contrast"],
        )
    return assembled


def variants(p):
    a, c, keys = p["appeal"], p["contrast"], p["keys"]
    yield "actual", p
    yield "remove", dict(p, contrast=None, appeal=dict(a, inquiry=None, exchange=None) if a else None)
    yield "noEvidence", dict(
        p,
        **{n: [] for n in FIELDS},
        contrast=None,
        appeal=dict(a, inquiry=None, exchange=None, own=[], facts=[]) if a else None,
    )
    if a:
        yield "noReaction", dict(
            p, appeal=dict(a, exchange=dict(a["exchange"], reaction="unknown") if a["exchange"] else None)
        )
        yield "noTiming", dict(p, appeal=dict(a, inquiry=None))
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
            appeal=dict(a, gives=permute(a["gives"])) if a else None,
            contrast=dict(c, features=permute(c["features"])) if c else None,
        )
        if op != "reverse":
            for field in FIELDS:
                q[field] = [[r, swap[x]] for r, x in p[field]] if op == "rename" else []
        yield op, q


def forward(forecasts, refinements):
    inputs = prepare(forecasts, refinements)
    queries = {(k, n): q for k, p in inputs.items() for n, q in variants(p)}
    rows = dict(zip(queries, first.run(queries.values(), "forward", "Scope.lean"), strict=True))

    def output(r):
        check(tuple(v["name"] for v in r["attempts"]) == POLICIES, "changed scope policies")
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
            if name == "actual":
                continue
            other = rows[k, name]
            if name in ("noReaction", "noTiming", "remove"):
                if name == "noReaction":
                    check(not other["signals"]["reception"], k + " reaction")
                if name == "noTiming":
                    check(
                        not any(other["signals"][t] for t in ("binding", "planned", "practical")),
                        k + " scope",
                    )
                if name == "remove":
                    check(not other["attribute"] and not other["signals"]["report"], k + " removal")
                removed[name] = {n: v for n, v in output(other).items() if v != reference[n]}
            else:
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
