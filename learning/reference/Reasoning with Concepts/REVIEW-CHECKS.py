"""Reproduce three mathematical checks in REVIEW.md using only the stdlib.

These are reviewer-constructed calculations, not empirical replications or
implementations of the book's complete models. Run: python3 REVIEW-CHECKS.py
"""

import json
import math
from fractions import Fraction


def coherence_for_symmetric_points(points):
    """Equal salience, zero means/cross-moment, normalized weights 2/3 and 1/3."""
    count = len(points)
    assert sum(x for x, _ in points) == 0
    assert sum(y for _, y in points) == 0
    assert sum(x * y for x, y in points) == 0
    eigenvalues = sorted(
        (
            Fraction(sum(x * x for x, _ in points), count),
            Fraction(sum(y * y for _, y in points), count),
        ),
        reverse=True,
    )
    proportions = [value / sum(eigenvalues) for value in eigenvalues]
    score = Fraction(2, 3) * proportions[0] + Fraction(1, 3) * proportions[1]
    return {
        "eigenvalues": [str(value) for value in eigenvalues],
        "variance_proportions": [str(value) for value in proportions],
        "score_exact": str(score),
        "score_decimal": float(score),
    }


def main():
    # Three pairwise distances of 1 are realizable by an equilateral triangle.
    distance_xy = distance_xz = distance_yz = 1.0
    a, b, sensitivity = 2.0, 1.0, 1.0
    log_equation_7_1 = math.log(
        (distance_xy * distance_xz**a * distance_yz**b) ** -1
    )
    equation_7_2_rhs = (
        math.exp(-sensitivity * distance_xy)
        + a * math.exp(-sensitivity * distance_xz)
        + b * math.exp(-sensitivity * distance_yz)
    )
    assert not math.isclose(log_equation_7_1, equation_7_2_rhs)

    diagnosticity_lower_typicality = Fraction(1, -2)
    diagnosticity_higher_typicality = Fraction(2, -2)
    assert diagnosticity_higher_typicality < diagnosticity_lower_typicality

    narrow = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    broad = narrow + [(-10, 0), (10, 0)]
    narrow_score = coherence_for_symmetric_points(narrow)
    broad_score = coherence_for_symmetric_points(broad)
    assert broad_score["score_decimal"] > narrow_score["score_decimal"]

    print(json.dumps({
        "chapter_7_p110": {
            "log_equation_7_1": log_equation_7_1,
            "equation_7_2_rhs": equation_7_2_rhs,
            "equivalent": False,
        },
        "chapter_2_p30_and_chapter_6_p95": {
            "fixed_superordinate_typicality": -2,
            "diagnosticity_at_typicality_1": str(diagnosticity_lower_typicality),
            "diagnosticity_at_typicality_2": str(diagnosticity_higher_typicality),
            "increases_with_typicality": False,
        },
        "chapter_9_pp166_168": {
            "narrow": narrow_score,
            "broad": broad_score,
            "broader_set_has_lower_coherence": False,
        },
    }, indent=2))


if __name__ == "__main__":
    main()
