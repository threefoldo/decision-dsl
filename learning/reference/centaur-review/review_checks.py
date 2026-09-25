"""Algebra checks for the local Centaur paper review; no model or human-data experiment."""
from fractions import Fraction as F
from itertools import product
import json


def dot(weights, values):
    return sum(w * x for w, x in zip(weights, values))


def main():
    # Local PDF page 10: scientific-regret-minimization score before softmax.
    ttb = [F(1), F(1, 2), F(1, 4), F(1, 8)]
    equal = [F(1)] * 4
    count = 0
    for sigma in [F(i, 10) for i in range(11)]:
        combined = [sigma * t + (1 - sigma) * e for t, e in zip(ttb, equal)]
        for a, b in product(list(product([0, 1], repeat=4)), repeat=2):
            mixed_difference = (sigma * (dot(ttb, a) - dot(ttb, b))
                                + (1 - sigma) * (dot(equal, a) - dot(equal, b)))
            assert mixed_difference == dot(combined, a) - dot(combined, b)
            count += 1

    a, b = [1, 0, 0, 1], [0, 1, 1, 1]  # Fig. 5c's displayed conflict.
    assert dot(equal, a) - dot(equal, b) == -1
    assert dot(ttb, a) - dot(ttb, b) == F(1, 4)
    # Mixed difference = sigma/4 - (1-sigma) = 5*sigma/4 - 1.
    assert F(5, 4) * F(4, 5) - 1 == 0
    assert F(5, 4) * F(9, 10) - 1 == F(1, 8)

    # Manually transcribed and visually checked in Extended Data Table 1, PDF p. 18.
    reported_exceptions = {
        "Horizon task": {"centaur_nll": 0.4032, "cognitive_nll": 0.3595},
        "Grammar judgement": {"centaur_nll": 1.4355, "cognitive_nll": 1.4127},
    }
    for row in reported_exceptions.values():
        assert row["centaur_nll"] > row["cognitive_nll"]
    print(json.dumps({
        "kind": "deterministic review calculations, not an empirical replication",
        "score_equivalence_checks": count,
        "example": {"A": a, "B": b, "EW_favors": "B", "TTB_favors": "A",
                    "mixed_score_favors_A_when_sigma_exceeds": "4/5",
                    "mixed_A_minus_B_at_sigma_9_over_10": "1/8"},
        "printed_table_exceptions": reported_exceptions,
    }, indent=2))


if __name__ == "__main__":
    main()
