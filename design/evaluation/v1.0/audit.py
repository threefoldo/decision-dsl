"""Reproduce mechanical review counts. Heuristics flag review work, not semantic defects."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[3]


def audit():
    path = ROOT / "learning/reference/inventory/v0.6/PROBLEMS.json"
    problems = json.loads(path.read_text())["problems"]
    complete = [p for p in problems if p.get("account")]
    equal = [p["id"] for p in complete if p["account"]["question"] == p["title"]]
    top = [c for p in complete for c in p["account"]["conclusions"]]
    stages = [c for p in complete for s in p["account"].get("chapter_stages", []) for c in s["conclusions"]]
    labels = Counter(c["execution_obligation"] for c in top)
    required = [p for p in complete if any(c["execution_obligation"] == "required_for_supplied_reasoning" for c in p["account"]["conclusions"])]
    has_digit = lambda v: bool(re.search(r"\d", " ".join(v)))
    numeric = [p for p in required if has_digit(p["account"].get("givens", []))]
    no_numeric_conclusion = [p["id"] for p in numeric if not has_digit([c["meaning"] for c in p["account"]["conclusions"]])]
    checks = [v for p in complete for v in p["account"]["meaning_checks"]]
    counts = Counter(checks)
    return {
        "inventory_version": "0.6", "input_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "counting_policy": "Top-level account fields unless explicitly labelled chapter stages; digit presence is only triage. A question equal to its title needs review but is not necessarily answer leakage.",
        "problem_records": len(problems), "accounts": len(complete),
        "question_equals_title_count": len(equal), "question_equals_title_ids": equal,
        "legacy_obligation_labels": dict(sorted(labels.items())),
        "distinct_legacy_obligation_labels": len(labels),
        "singleton_obligation_labels": sum(v == 1 for v in labels.values()),
        "top_level_conclusions": len(top), "additional_chapter_stage_conclusions": len(stages),
        "required_for_supplied_reasoning_records": len(required),
        "required_records_with_digit_in_givens": len(numeric),
        "numeric_flagged_without_digit_in_conclusion_count": len(no_numeric_conclusion),
        "numeric_flagged_without_digit_in_conclusion_ids": no_numeric_conclusion,
        "meaning_check_entries": len(checks), "distinct_meaning_check_entries": len(counts),
        "singleton_meaning_check_entries": sum(v == 1 for v in counts.values()),
        "meaning_check_entries_per_account": len(checks) / len(complete),
        "sentence_segmentation_performed": False,
        "empty_reasoning_accounts": [p["id"] for p in complete if not p["account"]["reasoning"]],
        "records_with_any_verdict": sum(any(p[k] is not None for k in ("representation_verdict", "back_translation_verdict", "execution_verdict")) for p in problems),
        "automatic_semantic_admissions": 0,
        "accounts_using_variants_instead_of_givens": [p["id"] for p in complete if "givens" not in p["account"]],
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
