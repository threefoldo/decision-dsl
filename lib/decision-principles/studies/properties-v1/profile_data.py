"""Validate the declarative model and serialize its parameters. All inference runs in Lean."""
from copy import deepcopy
import json
from pathlib import Path

PROFILES = Path(__file__).resolve().parent / "profiles"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def fields(item, required, optional=""):
    check(
        isinstance(item, dict)
        and set(required.split()) <= set(item) <= set((required + " " + optional).split()),
        "expected " + required + (" with optional " + optional if optional else ""),
    )


def natural(x):
    return type(x) is int and x >= 0


def name(value):
    check(isinstance(value, str) and value.strip(), "empty or invalid name")
    return value


def names(items):
    check(
        isinstance(items, list) and all(name(x) for x in items) and len(items) == len(set(items)),
        "invalid name list",
    )
    return items


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "duplicate field")
    return obj


def part(label):
    check(label in ("shared", "comparison"), "unknown profile")
    return json.loads((PROFILES / (label + ".json")).read_text(), object_pairs_hook=unique)


def profile(label):
    if isinstance(label, dict):
        return label
    data = part("shared")
    if label != "shared":
        extension = part(label)
        check(not (data["parameters"].keys() & extension["parameters"].keys()), "repeated parameter")
        for key, value in extension.items():
            if key == "outputs":
                data[key] = value
            else:
                data[key] = data[key] | value if key == "parameters" else data[key] + value
    return data


def gate(value):
    fields(value, "", "all any unlessPresent")
    for key in ("all", "any", "unlessPresent"):
        value.setdefault(key, [])
    for items in (value.get("all", []), value.get("unlessPresent", []), *value.get("any", [])):
        names(items)


def criterion(value):
    fields(value, "field test", "gate limit")
    name(value["field"])
    name(value["test"])
    if "limit" in value:
        name(value["limit"])
    gate(value.setdefault("gate", {}))


def model(label):
    """Validate the transport shape. Lean checks scope, types and dependency order."""
    raw = deepcopy(profile(label))
    fields(
        raw,
        "facts flags measures parameters rules steps outputs",
        "definitions requirements families externalReasons",
    )
    for key in ("facts", "flags", "measures", "outputs"):
        names(raw[key])
    raw.setdefault("definitions", [])
    names(raw.setdefault("externalReasons", []))
    check(label == "comparison" or not raw["externalReasons"], "unavailable library reasons")
    raw.setdefault("families", [])
    raw.setdefault("requirements", [])
    params = raw["parameters"]
    check(
        isinstance(params, dict)
        and all(name(k) and (type(v) is bool or natural(v)) for k, v in params.items()),
        "parameters require booleans or nonnegative integers",
    )
    for d in raw.get("definitions", []):
        fields(d, "name gate")
        name(d["name"])
        gate(d["gate"])
    for c in raw.get("requirements", []):
        criterion(c)
    reasons = set(raw["externalReasons"])
    for f in raw["families"]:
        fields(f, "bindings criteria", "gate")
        gate(f.setdefault("gate", {}))
        for item in f["bindings"]:
            fields(item, "fact name group")
            name(item["fact"])
            name(item["group"])
            reasons.add(name(item["name"]))
        for c in f["criteria"]:
            criterion(c)
    for r in raw["rules"]:
        fields(r, "name group criteria", "gate")
        name(r["group"])
        reasons.add(name(r["name"]))
        gate(r.setdefault("gate", {}))
        for c in r["criteria"]:
            criterion(c)
    for step in raw["steps"]:
        fields(step, "name op inputs", "gate only drop revisable ordered")
        name(step["name"])
        name(step["op"])
        names(step["inputs"])
        gate(step.setdefault("gate", {}))
        for field in ("only", "drop", "revisable"):
            step.setdefault(field, [])
        step.setdefault("ordered", False)
        check(type(step.get("ordered", False)) is bool, "ordered must be boolean")
        refs = names(step.get("only", [])) + names(step.get("revisable", []))
        for rule in step.get("drop", []):
            fields(rule, "names gate")
            refs += names(rule["names"])
            gate(rule["gate"])
        check(set(refs) <= reasons, "unknown reason in selection")
    body = {k: v for k, v in raw.items() if k != "parameters"}
    body["switches"] = [k for k, v in sorted(params.items()) if type(v) is bool]
    body["limits"] = [k for k, v in sorted(params.items()) if natural(v)]
    return body, params


def settings(defaults, supplied):
    check(isinstance(supplied, dict) and supplied.keys() <= defaults.keys(), "unknown parameter")
    p = defaults | supplied
    check(
        all(type(v) is type(defaults[k]) and (type(v) is bool or natural(v)) for k, v in p.items()),
        "incorrect parameter type",
    )
    return dict(
        switches=[[k, v] for k, v in sorted(p.items()) if type(v) is bool],
        limits=[[k, v] for k, v in sorted(p.items()) if natural(v)],
    )
