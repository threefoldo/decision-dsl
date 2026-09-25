"""Reviewer-derived oracle checks, not a DSL implementation or acceptance result."""
from fractions import Fraction as F


def diagnosis(prior, tests):
    """Maximize correct diagnosis after either result; equal error costs, free tests."""
    if prior is None or any(v is None for rates in tests.values() for v in rates):
        return {"status": "insufficient_inputs", "winner": None}
    p = F(prior)
    if not 0 <= p <= 1:
        raise ValueError("Prior outside [0, 1]")
    traces = {}
    for name, rates in tests.items():
        a, b = map(F, rates)  # P(positive | disease C), P(positive | disease E)
        if not (0 <= a <= 1 and 0 <= b <= 1):
            raise ValueError("Conditional probability outside [0, 1]")
        plus = (p * a, (1 - p) * b)
        minus = (p * (1 - a), (1 - p) * (1 - b))
        traces[name] = {
            "positive_joint_mass": list(map(str, plus)),
            "negative_joint_mass": list(map(str, minus)),
            "positive_choice": "C" if plus[0] > plus[1] else "E" if plus[1] > plus[0] else "tie",
            "negative_choice": "C" if minus[0] > minus[1] else "E" if minus[1] > minus[0] else "tie",
            "accuracy": str(max(plus) + max(minus)),
        }
    best = max(F(t["accuracy"]) for t in traces.values())
    winners = [k for k, t in traces.items() if F(t["accuracy"]) == best]
    return {"status": "computed", "winner": winners[0] if len(winners) == 1 else "tie",
            "without_test_accuracy": str(max(p, 1 - p)), "tests": traces}


BASE = {"T": ("9/10", "1/5"), "S": ("1/10", "9/10")}
CHANGED = {"T": ("9/10", "1/20"), "S": ("1/10", "9/10")}
BASE_GOLD = {
    "status": "computed", "winner": "S", "without_test_accuracy": "4/5",
    "tests": {
        "T": {"positive_joint_mass": ["18/25", "1/25"],
              "negative_joint_mass": ["2/25", "4/25"],
              "positive_choice": "C", "negative_choice": "E", "accuracy": "22/25"},
        "S": {"positive_joint_mass": ["2/25", "9/50"],
              "negative_joint_mass": ["18/25", "1/50"],
              "positive_choice": "E", "negative_choice": "C", "accuracy": "9/10"},
    },
}


def check_evidence(base, changed, removed):
    """Exact output checks include intermediates and a boundary-crossing intervention.

    This is only the numerical part of a judge. Matching these fixtures cannot prove that
    a candidate used a real trace; protocol v1.0 also requires inspecting dependencies.
    """
    return (base == BASE_GOLD
            and changed.get("winner") == "T"
            and changed.get("tests", {}).get("T", {}).get("accuracy") == "91/100"
            and changed.get("tests", {}).get("T", {}).get("negative_joint_mass") == ["2/25", "19/100"]
            and removed == {"status": "insufficient_inputs", "winner": None})


def run_checks():
    import copy
    actual = diagnosis("4/5", BASE)
    changed = diagnosis("4/5", CHANGED)
    missing = diagnosis(None, BASE)
    wrong_numbers = copy.deepcopy(actual)
    wrong_numbers["tests"]["T"]["accuracy"] = "4/5"
    wrong_numbers["tests"]["S"]["accuracy"] = "17/20"
    checks = {
        "base_matches_exact_branch_and_total_targets": actual == BASE_GOLD,
        "changed_false_positive_rate_changes_winner": changed["winner"] == "T" and changed["tests"]["T"]["accuracy"] == "91/100",
        "missing_prior_blocks_this_numeric_benchmark": missing["status"] == "insufficient_inputs",
        "missing_likelihood_blocks_this_numeric_benchmark": diagnosis("4/5", {"T": BASE["T"], "S": (None, "9/10")})["status"] == "insufficient_inputs",
        "correct_evidence_accepted": check_evidence(actual, changed, missing),
        "constant_answer_control_rejected": not check_evidence(actual, actual, actual),
        "right_option_wrong_numbers_control_rejected": not check_evidence(wrong_numbers, changed, missing),
        "always_unknown_control_rejected": not check_evidence(missing, missing, missing),
    }
    return {"status": "passed" if all(checks.values()) else "failed",
            "scope": "Same-author reviewer-derived reference arithmetic and checker controls only; not DSL execution, source-blind reconstruction, or independent validation.",
            "assumptions": ["Equal diagnostic error costs", "Choose the more probable disease after each result", "No test-cost difference"],
            "source_result": "The source favors S by its error-rate comparison; it does not print these accuracy totals.",
            "base": actual, "changed_premise": changed, "missing_prior": missing,
            "checks": checks, "dsl_evaluated": False, "independent_review": False}


if __name__ == "__main__":
    import json
    result = run_checks()
    print(json.dumps(result, indent=2))
    raise SystemExit(result["status"] != "passed")
