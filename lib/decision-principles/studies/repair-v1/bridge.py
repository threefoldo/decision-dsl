"""Reapply CaseTrace using broader and narrower relationships or a different route menu."""
from inputs import read, merge, engine, check, V1
from experiment import run, compact, jsonlines, digest
from scope import directions

POLICIES = (
    "withhold",
    "expanded",
    "narrow",
    "sharedRoute",
    "supplement",
    "extend",
    "reroute",
    "alternate",
    "alongside",
    "sharedFirst",
)
STYLES = ("broad", "precise", "shared")
EXPECTED = ("expanded", "narrow", "sharedRoute")


def versions(payloads):
    links = read("connections")
    check(links.keys() <= read("accounts").keys(), "unlinked relationship")
    out = {}
    for k, p in payloads.items():
        f = p["models"]["original"]
        s = p["supplement"]["situation"]

        def revised(style):
            v = f if not s or style == "broad" else p["models"]["revised"]
            if s:
                check(engine.keys(v) == [x["key"] for x in s["menu"]], k + " expanded menu")
                updated = []
                for a, r in zip(v["options"], s["menu"], strict=True):
                    added = r["routes"] + (["screenClaims"] if style == "shared" else [])
                    updated.append(dict(a, routes=merge(a["routes"], added)))
                return dict(v, options=updated)
            if k not in links:
                return v
            r = links[k]
            close = r["tie"] in ("partner", "family", "friend")
            check(close or r["tie"] in ("former", "household", "colleague", "neighbour"), k + " relationship")
            if style != "broad" and not close:
                return v
            check(v["signal"] is None, k + " additional signal")
            revision = dict(
                v,
                signal="relationship",
                signalRef=v["source"] + "/tie/" + r["lines"],
                basis="shared" if v["cues"] or v["stated"] else "additional",
            )
            if style == "shared":
                return dict(
                    revision,
                    options=[
                        dict(a, routes=merge(a["routes"], ["contact"])) if a["routes"] is not None else a
                        for a in v["options"]
                    ],
                )
            return revision

        out[k] = {n: revised(n) for n in STYLES}
    return out


def forward(payloads, last):
    cases = versions(payloads)
    versions_by_key = {
        (k, n, op): x
        for k, m in cases.items()
        for n, f in dict(m, original=payloads[k]["models"]["original"]).items()
        for op, x in engine.variants(f).items()
    }
    unique = {compact(f): f for f in versions_by_key.values()}
    outputs = dict(zip(unique, engine.trace(unique.values(), "forward"), strict=True))
    runs = {key: outputs[compact(x)] for key, x in versions_by_key.items()}
    frozen = {x["factors"]["source"]: x for x in jsonlines(V1 / "forecasts.jsonl")}
    requests = {}
    for k, m in cases.items():
        base = payloads[k]["models"]["original"]
        archived = frozen[base["source"]]
        check(runs[k, "original", "original"] == archived["baseline"], k + " prior trace")
        (incumbent,) = [directions(t) for t in last[k]["attempts"] if t["name"] == "opportunity"]
        swap = dict(zip(engine.keys(base), engine.keys(base)[::-1]))
        for op in engine.variants(base):
            prior = incumbent
            if op == "rename":
                prior = [[n, swap[x]] for n, x in prior]
            elif op not in ("original", "anonymous", "reverse"):
                prior = []
            inputs = {s: {n: runs[k, s, op][n] for n in ("goals", "motives")} for s in (*STYLES, "original")}
            requests[k, op] = dict(
                keys=engine.keys(versions_by_key[k, "original", op]),
                incumbent=prior,
                withheld=archived["withheldCare"],
                **inputs,
            )
    result = dict(zip(requests, run(requests.values(), "forward", "Bridge.lean"), strict=True))
    forecasts = {}
    for k, m in cases.items():
        f = payloads[k]["models"]["original"]
        keys = engine.keys(f)
        swap = dict(zip(keys, keys[::-1]))
        row = result[k, "original"]
        actual = {t["name"]: t["result"]["kept"] for t in row["attempts"]}
        check(
            tuple(actual) == POLICIES and actual["withhold"] == frozen[f["source"]]["candidate"]["kept"],
            k + " verification-v1 trial",
        )
        checks = {}
        for op in engine.variants(f):
            other = {t["name"]: t["result"]["kept"] for t in result[k, op]["attempts"]}
            for style, policy in zip(STYLES, EXPECTED, strict=True):
                check(runs[k, style, op]["kept"] == other[policy], k + " CaseTrace variant " + style)
            if op in ("original", "anonymous"):
                check(result[k, op] == row, k + " locator")
            else:
                for n, v in actual.items():
                    want = v[::-1] if op == "reverse" else [swap[x] for x in v] if op == "rename" else keys
                    check(other[n] == want, k + " " + op + " " + n)
            checks[op] = digest(other)
        forecasts[k] = dict(
            case=k, models=m, traces={s: runs[k, s, "original"] for s in STYLES}, controls=checks, **row
        )
    return forecasts
