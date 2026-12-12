"""Target-masked Hilbig trials and the existing DecisionDSL search adapter."""
from functools import cache
import hashlib
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "corpus/psych-101/raw/train/prompts_training.jsonl"
SOURCE_SHA = "7a370a94084acd6f73f20d6559214683cfadcab8a1f69e369df285ba75ccef01"
ENGINE = ROOT / ".claude/skills/decision-rule-stage/scripts/search.py"
spec = importlib.util.spec_from_file_location("decision_search", ENGINE)
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
FAMILY = "hilbig2014generalized/exp1.csv"
POLICIES = ("tally", "priority")
CRITERIA = {"tally": "positives", "priority": "validityOrder"}
RULES = {"tally": "countVotes", "priority": "firstDifference"}
TRIAL = re.compile(r"Product (\w+) ratings: \[([01](?: [01]){3})\]\. Product (\w+) ratings: \[([01](?: [01]){3})\]\. You press <<(\w+)>>\.")


def digest(data):
    return hashlib.sha256(data).hexdigest()


@cache
def split():
    # Participant 0 was inspected during design and belongs to development.
    # The original sampling frame is IDs 0..72. IDs have gaps. Use only
    # actual metadata identifiers, without decoding any responses.
    roster = set()
    with SOURCE.open("rb") as stream:
        for line in stream:
            if FAMILY.encode() in line[-200:]:
                match = re.search(rb'"participant"\s*:\s*"(\d+)"', line[-200:])
                if match:
                    roster.add(int(match[1]))
    if 0 not in roster or len(roster) != 73:
        raise ValueError("unexpected participant roster")
    others = sorted(roster.intersection(range(1, 73)),
                    key=lambda i: digest(f"ratings-v1:{i}".encode()))
    return {"development": [0] + others[:9], "promotion": others[9:14],
            "protected": others[14:29]}


def cases(participants):
    """Read only the requested participants' transcripts. Disclose targets to the scorer separately."""
    found = {}
    with SOURCE.open("rb") as stream:
        for line in stream:
            if FAMILY.encode() not in line[-200:]:
                continue
            # Read the identifier before decoding a transcript.
            tail = re.search(rb'"participant"\s*:\s*"(\d+)"', line[-200:])
            if not tail or int(tail[1]) not in participants:
                continue
            source = json.loads(line)
            pid = int(source["participant"])
            header, trials = source["text"].strip().split("\n\n", 1)
            rows = trials.splitlines()
            # Two predetermined trials independent of ratings or choice.
            found[pid] = []
            for index in (0, 1):
                match = TRIAL.fullmatch(rows[index])
                if not match:
                    raise ValueError(f"unsupported transcript for {pid}, trial {index+1}")
                a, x, b, y, answer = match.groups()
                if a == b or answer not in (a, b):
                    raise ValueError("invalid option binding")
                masked = {"id": f"{pid}/{index+1}", "participant": pid, "trial": index+1,
                          "header": header, "stimulus": rows[index].split(" You press ")[0],
                          "options": [a, b], "ratings": [list(map(int, s.split())) for s in (x,y)],
                          "source_line_sha256": digest(line)}
                found[pid].append((masked, answer))
            if len(found) == len(participants):
                break
    if set(found) != set(participants):
        raise ValueError("participant missing from corpus")
    return [row for pid in participants for row in found[pid]]


def witnesses(case):
    left, right = case["ratings"]
    counts = [sum(left), sum(right)]
    first = next((i for i in range(4) if left[i] != right[i]), None)
    differences = {"tally": counts[0]-counts[1],
                   "priority": 0 if first is None else left[first]-right[first]}
    return {p: {"option": case["options"][int(delta < 0)] if delta else None,
                "evidence": {"positive_counts": counts} if p == "tally" else
                            {"first_differing_expert": None if first is None else first+1}}
            for p, delta in differences.items()}


def baseline(case):
    # Same two conditional strategies. The existing positive-rule engine consumes
    # pre-evaluated, traceable comparisons and enumerates every supported head.
    document = {"schema": {"predicates": {}}, "templates": [], "facts": [], "cases": [case["id"]]}
    schema = document["schema"]["predicates"]
    schema["favors"] = {"arguments": ["policy", "option"], "role": "outcome", "scope_arguments": [0]}
    comparisons = witnesses(case)
    for policy, info in comparisons.items():
        schema[policy] = {"arguments": ["option"]}
        atom = {"predicate": policy, "arguments": ["x"]}
        document["templates"].append({"id": policy, "meaning": f"conditional on {policy}",
            "parameters": [{"name": "x", "type": "option"}], "premises": [atom],
            "head": {"predicate": "favors", "arguments": [{"type": "policy", "value": policy}, "x"]}})
        if info["option"] is not None:
            document["facts"].append({"id": policy, "case_id": case["id"],
                "atom": {"predicate": policy, "arguments": [{"type": "option", "value": info["option"]}]},
                "evidence_ids": [case["id"] + ":" + case["stimulus"]]})
    result = engine.search(document)
    if result["status"] != "complete":
        raise RuntimeError(result["errors"])
    trace = result["cases"][0]
    conclusions = {}
    for fact in trace["facts"]:
        if fact["atom"]["predicate"] == "favors":
            policy, option = [a["value"] for a in fact["atom"]["arguments"]]
            conclusions[policy] = dict(comparisons[policy], option=option)
    return conclusions, trace["search"]
