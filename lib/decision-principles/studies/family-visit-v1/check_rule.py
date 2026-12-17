"""Check the family visit proposals on stdin without rewriting the frozen study."""
import csv
import gzip
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "layered-context-v1"))
import apply_cases as ac

TRIALS = ("narrow", "wide", "priority")
LABELS = {"single": "match", "contrary": "wrong", "open": "undecided"}

def read_proposals(policies):
    data = json.load(sys.stdin)
    if not isinstance(data, dict) or set(data) != {"routes", *TRIALS}:
        raise ValueError("expected routes, narrow, wide and priority")
    routes = data.pop("routes")
    if not isinstance(routes, list) or not routes or not all(isinstance(r, str) and r.strip() for r in routes):
        raise ValueError("expected a nonempty list of route names")
    narrow, wide, ranked = (data[name] for name in TRIALS)
    if set(narrow) != {"defaults", "reasons", "priorities"} or narrow["priorities"] != []:
        raise ValueError("narrow needs defaults and reasons without priorities")
    if any(not isinstance(e["defaults"], list) or not e["defaults"] for e in (narrow, wide)):
        raise ValueError("expected nonempty default lists")
    if wide != dict(narrow, defaults=wide["defaults"]) or ranked != dict(narrow, priorities=ranked["priorities"]):
        raise ValueError("wide may only change defaults and priority may only change priorities")
    rule, = narrow["reasons"]
    reason = rule["name"]
    edge, = ranked["priorities"]
    existing = {r["name"] for p in policies for r in p["reasons"]}
    if (not isinstance(edge, list) or len(edge) != 2 or edge[0] != reason
            or reason in existing or edge[1] not in existing):
        raise ValueError("expected the new reason ahead of one shipped reason")
    return set(routes), data, reason, set(edge)

def contexts(routes):
    with gzip.open(ac.PROGRAMS_GZ, "rt") as programs:
        for row in map(json.loads, programs):
            case, program = row["case"], row["program"]
            ctx = ac.build_observed_context(case, program)
            options = program["library"]["views"]["evidence"]["options"]
            coded = {o["key"]: o.get("routes") for o in options}
            for option in ctx["options"]:
                paths = coded.get(option["key"])
                flag = None if paths is None else bool(routes.intersection(paths))
                option["flags"].append(["supports_connection", flag])
            yield case, ac.compact({"context": ctx})

def forward(inputs, hierarchy, policies, edit=None):
    if edit:
        hierarchy = dict(hierarchy, rules=hierarchy["rules"] + edit["defaults"])
        policies = [dict(p, reasons=p["reasons"] + edit["reasons"],
                         policyPriorities=p["policyPriorities"] + edit["priorities"]) for p in policies]
    header = ac.compact(dict(hierarchy=hierarchy, policies=policies))
    return dict(zip(inputs, ac.run_lean(["--short"], [header, *inputs.values()]), strict=True))

def score(run, answers, frozen):
    lines = [ac.compact(dict(keys=frozen[c]["keys"], observed=a, forecasts=run[c])) for c, a in answers.items()]
    rows = ac.run_lean(["--score"], lines)
    return {c: [LABELS[g["grade"]] for g in row] for c, row in zip(answers, rows, strict=True)}

def totals(grades):
    return "/".join(str(grades.count(label)) for label in LABELS.values())

def main():
    hierarchy = json.loads((ac.HERE / "hierarchy.json").read_text())
    policies = json.loads((ac.HERE / "policies.json").read_text())
    routes, edits, reason, pair = read_proposals(policies)
    inputs = dict(contexts(routes))
    base = forward(inputs, hierarchy, policies)
    with gzip.open(ac.HERE / "forecasts.jsonl.gz", "rt") as f:
        frozen = {r["case"]: r for r in map(json.loads, f)}
    if base != {c: r["forecasts"] for c, r in frozen.items()}:
        raise ValueError("shipped forecasts differ from the frozen study")
    runs = {name: forward(inputs, hierarchy, policies, edits[name]) for name in TRIALS}

    # Finish every forecast before reading any answer.
    with ac.CASES_PSV.open() as f:
        answers = {r["case"]: r["observed"] for r in csv.DictReader(f, delimiter="|") if r["observed"] != "-"}
    before = score(base, answers, frozen)
    print(f"Verified {len(base)} cases × {len(policies)} policies. Scoring {len(answers)} choices.")
    print("Before and after show match/wrong/undecided. Both = votes from both reasons.")
    print("Edit      Policy             Before       After        Votes      Both  Changed")
    for name, run in runs.items():
        after = score(run, answers, frozen)
        for i, p in enumerate(policies):
            if p["name"] not in ("2_domain_equal", "4_priors_ordered"):
                continue
            old, new = ([scores[c][i] for c in answers] for scores in (before, after))
            changes = [f"{c} {a}→{b}" for c, a, b in zip(answers, old, new) if a != b]
            votes = {c: set(run[c][i]["priorVotes"] + run[c][i]["observedVotes"]) for c in answers}
            voters = [c for c in answers if reason in votes[c]]
            count = f"1 {voters[0]}" if len(voters) == 1 else str(len(voters))
            both = sum(pair <= names for names in votes.values())
            print(f"{name:9} {p['name']:18} {totals(old):12} {totals(new):12} {count:10} {both:<5} "
                  f"{len(changes)} {', '.join(changes)}".rstrip())

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, RuntimeError) as error:
        sys.exit(f"Cannot check the proposals. {error}")
