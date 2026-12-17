"""The narrative source contract. Pure data checks shared at the handoff.

Reading a source and interpreting decisions belong to separate callers.
A digest checks which reviewed record was supplied, never its truth.
"""
import hashlib
import json
import re

SCHEMA = "narrative-source/1"
RELEASE = "narrative-release/1"
EVENTS = {"plan", "revision", "choice", "feeling", "outcome"}
FIELDS = {
    "before": {
        "circumstance",
        "occasion",
        "occasion_category",
        "meets_expectation",
        "goal",
        "goal_condition",
        "requirement",
        "missing",
        "satisfied",
        "option_feature",
        "option_category",
        "available",
        "unavailable",
        "plan",
        "effect",
        "possible_effect",
        "negative_effect",
    },
    "decision": {"choice", "revision", "disclosure"},
    "after": {"feeling", "outcome"},
}
OPTION_FIELDS = {
    "meets_expectation",
    "option_feature",
    "option_category",
    "requirement",
    "effect",
    "possible_effect",
    "negative_effect",
}
KEY_FIELDS = {"available", "unavailable", "choice", "revision", "plan"}


def require(valid, message):
    if not valid:
        raise ValueError(message)


def read(path):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "duplicate JSON key")
        return dict(pairs)

    def invalid_number(token):
        raise ValueError("invalid JSON number " + token)

    return json.loads(
        path.read_text(encoding="utf-8"), object_pairs_hook=unique, parse_constant=invalid_number
    )


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fingerprint(obj):
    return sha(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False))


def symbol(x):
    return isinstance(x, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", x) is not None


def digest(x):
    return isinstance(x, str) and re.fullmatch(r"[a-f0-9]{64}", x) is not None


def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()), "missing or unexpected source fields")


def validate(row):
    fields(row, "schema episode source sourceSha256 actor reporter window menu claims")
    require(row["schema"] == SCHEMA, "unknown source schema")
    require(all(symbol(row[k]) for k in ("episode", "source", "actor", "reporter")), "invalid identity")
    require(digest(row["sourceSha256"]), "invalid original digest")
    require(isinstance(row["window"], str) and row["window"].strip(), "missing window")
    require(isinstance(row["menu"], list), "missing menu")
    origins = {}
    for option in row["menu"]:
        fields(option, "key meaning origin")
        k = option["key"]
        require(symbol(k) and k not in origins and k != row["actor"], "duplicate or invalid key")
        require(isinstance(option["meaning"], str) and option["meaning"].strip(), "missing option meaning")
        require(option["origin"] in ("reported", "proposed"), "unknown menu origin")
        origins[k] = option["origin"]
    require(isinstance(row["claims"], list), "claims must be a list")
    facts = set()
    events = {}
    for c in row["claims"]:
        fields(c, "time field subject values span sha256")
        kind, who, vs = c["field"], c["subject"], c["values"]
        require(
            symbol(kind) and symbol(c["time"]) and kind in FIELDS.get(c["time"], set()),
            "unexpected field or time",
        )
        require(
            isinstance(vs, list)
            and all(symbol(x) for x in vs)
            and len(vs) == (2 if kind in ("goal_condition", "revision", "occasion_category") else 1),
            "invalid values",
        )
        require(symbol(who), "invalid subject")
        if kind in OPTION_FIELDS:
            require(origins.get(who) == "reported", "unreported option or action")
        else:
            require(who == row["actor"], "wrong actor")
        if kind in KEY_FIELDS:
            require(all(origins.get(x) == "reported" for x in vs), "unknown or proposed event option")
        else:
            require(not set(vs).intersection(origins), "menu key used as evidence label")
        if kind in ("goal_condition", "revision", "occasion_category"):
            require(vs[0] != vs[1], "identical endpoints")
        span = c["span"]
        require(
            isinstance(span, list)
            and len(span) == 2
            and all(type(x) is int for x in span)
            and 0 <= span[0] < span[1]
            and digest(c["sha256"]),
            "invalid evidence range",
        )
        token = (kind, who, *vs)
        require(token not in facts, "duplicate claim")
        facts.add(token)
        if kind in ("choice", "revision", "plan"):
            require(kind not in events, "split multiple decisions or plans into windows")
            events[kind] = vs
    occasions = {fact[2] for fact in facts if fact[0] == "occasion"}
    require(row["actor"] not in occasions, "actor used as occasion")
    for kind, _, *values in facts:
        if kind == "occasion_category":
            require(values[0] in occasions and values[1] not in occasions, "invalid occasion reference")
    for left, right in (
        ("missing", "satisfied"),
        ("available", "unavailable"),
        ("effect", "negative_effect"),
        ("effect", "possible_effect"),
        ("negative_effect", "possible_effect"),
    ):
        require(not any(k == left and (right, *args) in facts for k, *args in facts), "conflicting claims")
    if "revision" in events:
        x, y = events["revision"]
        require(
            events.get("plan", [x]) == [x] and events.get("choice", [y]) == [y],
            "revision disagrees with event",
        )


def occurrences(row):
    return [
        [c["field"], c["subject"], *c["values"], *c["span"]] for c in row["claims"] if c["field"] in EVENTS
    ]


def require_reviewed(row, release):
    """Match exact evidence to a separately maintained register. Never edit the evidence."""
    validate(row)
    fields(release, "schema version records")
    require(release["schema"] == RELEASE and symbol(release["version"]), "unknown release")
    require(isinstance(release["records"], dict), "invalid register")
    entry = release["records"].get(row["episode"])
    require(isinstance(entry, dict) and entry.get("status") == "reviewed", "source review required")
    fields(entry, "status recordSha256 events basis")
    require(isinstance(entry["basis"], str) and entry["basis"].strip(), "missing review basis")
    # Compare JSON types too. Python equality alone would admit false in place of offset zero.
    require(
        fingerprint(occurrences(row)) == fingerprint(entry["events"]),
        "event inventory mismatch, return to extraction",
    )
    require(fingerprint(row) == entry["recordSha256"], "source record changed, return to extraction")
    return entry
