"""Assemble binary programs with the original translators. Read answers only in records()."""
import csv
from decimal import Decimal
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parent
for folder in ("persuasion-pilot", "standards-transfer", "narrative-pilot"):
    sys.path.insert(0, str(STUDIES / folder))

from replay import factors as donation_input
from transfer import forward as transfer_input
from pilot import inputs as narrative_input

DONATIONS = ("persuasion-pilot", "persuasion-50", "persuasion-final")
TRANSFER = {"standards-transfer": "transfer", "priority-transfer": "priority"}
NARRATIVES = {"narrative-pilot": "narrative", "narrative-review": "review"}
FAMILIES = {"H": "HappyDB", "S": "Scruples", "A": "Amazon", "E": "Stack Exchange", "R": "Reddit SHP"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(study, name, key="key"):
    with (STUDIES / study / (name + ".psv")).open() as stream:
        items = list(csv.DictReader(stream, delimiter="|"))
    keyed = {r[key]: r for r in items}
    check(len(items) == len(keyed) and all(None not in r and all(r.values()) for r in items), study + "/" + name)
    return keyed


def load(study, name):
    return json.loads((STUDIES / study / (name + ".json")).read_text())


def donation_cases():
    for study in DONATIONS:
        cases = rows(study, "development" if study == "persuasion-final" else "cases", "root")
        if study == "persuasion-pilot":
            for k, fix in rows(study, "eligibility", "root").items():
                cases[k].update(fix)
        for k, c in cases.items():
            if c["menu"] == "control":
                continue
            check(c["menu"] in ("explicit", "request"), k)
            yield study, k, c


def menus():
    for study, k, c in donation_cases():
        yield dict(case="PFG-" + k, study=study, dataset="PersuasionForGood", menu=c["menu"],
                   page="case-pfg-" + k + ".html", actions={"G": "Give", "K": "Keep"},
                   factors=donation_input(c))
    for study, prefix in TRANSFER.items():
        for k, case in rows(study, "cases").items():
            roles, _, f = transfer_input(case)
            yield dict(case=k, study=study, dataset=FAMILIES[k[0]], menu=case["menu"],
                       page=f"case-{prefix}-{k}.html", roles=roles,
                       actions={a: case[role] for a, role in roles.items()}, factors=f)
    for study, prefix in NARRATIVES.items():
        sample, cases, coding = (rows(study, name) for name in ("sample", "cases", "factors"))
        check(cases.keys() == coding.keys(), study)
        for k, case in cases.items():
            roles, f, _ = narrative_input(sample[k], coding[k])
            yield dict(case=k, study=study, dataset=FAMILIES[k[0]], menu=case["access"],
                       page=f"case-{prefix}-{k}.html", roles=roles,
                       actions={a: case["one" if role == 1 else "two"] for a, role in roles.items()}, factors=f)


def programs():
    items = list(menus())
    check(len({item["factors"]["source"] for item in items}) == len({item["case"] for item in items})
          == len(items), "Repeated menu or source")
    return {item["case"]: item for item in items}


def records(items, forecasts):
    """Verify the complete archived traces before returning the independent observation keys."""
    answers, fits = {}, {}

    def validate(k, f, trace, key, score):
        check(f == items[k]["factors"] and trace == forecasts[k]["baseline"], k + " archived forecast")
        if key is not None:
            check(key == score["observed"], k + " action key")
            answers[k], fits[k] = key, score["fit"]

    for study in DONATIONS:
        name = "development-forward" if study == "persuasion-final" else "forward"
        baseline = {p["factors"]["source"]: p for p in load(study, name)}
        scores = {"PFG-" + s["root"]: s for s in load(study, "scores")}
        amounts = load(study, "amounts")
        for k, item in items.items():
            if item["study"] != study:
                continue
            p, s = baseline[k], scores[k]
            amount = Decimal(amounts[k.removeprefix("PFG-")])
            check(amount >= 0 and amount == Decimal(s["amount"]), k + " donation")
            validate(k, p["factors"], p["trace"], "G" if amount > 0 else "K", s)
    for study in TRANSFER:
        results = load(study, "results")
        for k, choice in rows(study, "choices").items():
            r = results[k] if study == "standards-transfer" else results[k]["comparison"]
            roles = items[k]["roles"]
            check(roles == r["roles"] and study == items[k]["study"], k + " roles")
            key = next(a for a, role in roles.items() if role == choice["observed"])
            validate(k, r["base"]["factors"], r["baseline"]["forward"], key,
                     dict(observed=r["base"]["observed"], fit=r["baseline"]["fit"]))
    for study in NARRATIVES:
        choices, scores = rows(study, "choices"), load(study, "scores")
        check(scores.keys() == choices.keys(), study + " reported choices")
        for k, p in load(study, "forward").items():
            roles = items[k]["roles"]
            check(roles == p["labels"] and study == items[k]["study"], k + " roles")
            key = next(a for a, role in roles.items() if role == int(choices[k]["position"])) if k in choices else None
            validate(k, p["factors"], p["tests"]["original"]["goals"], key, scores.get(k))
    return answers, fits
