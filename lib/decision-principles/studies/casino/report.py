"""Compare the saved trial outputs and the pre-scoring qualitative audit."""
import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(relative):
    with (HERE/relative).open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def balanced(rows):
    return [r for r in rows if r["status"] == "scored" and json.loads(r["stage_sizes"])[1]]


dev = balanced(read("development/trials.tsv"))
check = balanced(read("check/trials.tsv"))
frequency = Counter(r["actual"] for r in dev)
common = sorted(frequency, key=lambda k: (-frequency[k], k))[:2]
audit = read("reason-audit.tsv")
assert [r["id"] for r in audit] == [r["id"] for r in check[:12]]
print(json.dumps({
    "eligible_check": len(check),
    "development_baseline_offers": common,
    "baseline_hits": sum(r["actual"] in common for r in check),
    "balanced_priority_hits": sum(json.loads(r["stage_hits"])[1] for r in check),
    "audited_dialogues": len(audit),
    "audit_priority_evidence": Counter(r["priority_exchange"] for r in audit),
    "audit_even_division_evidence": Counter(r["near_even_residual"] for r in audit),
    "audit_repayment_evidence": Counter(r["reciprocity"] for r in audit),
    "audited_actual_inside_pair": sum(json.loads(r["stage_hits"])[1] for r in check[:12]),
}, indent=2))
