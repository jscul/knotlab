"""Enclose the packed-bank limiting price with rational arithmetic."""

from fractions import Fraction as F
from math import factorial
from sys import argv


weights = (8, 6, 5, 4, 3, 1)
# Matrix in limit.md plus 28 times the identity, entirely nonnegative.
shifted = (
    (12, 0, 0, 0, 0, 0),
    (8, 22, 5, 4, 3, 1),
    (12, 12, 18, 0, 0, 0),
    (0, 0, 10, 20, 0, 0),
    (0, 0, 0, 8, 22, 0),
    (4, 0, 0, 0, 0, 26),
)
degree = 150
precision = 10**12


def denominators(panels):
    """Integers for the truncated denominator, then its grid differences."""
    head = (1, 0, 0, 0, 0, 0)
    coefficients = []
    scale = factorial(degree) * panels**degree
    for j in range(degree + 1):
        bj = sum(x * w for x, w in zip(head, weights))
        coefficients.append(bj * (scale // (factorial(j) * panels**j)))
        head = tuple(sum(coefficient * x for coefficient, x in zip(row, head))
                     for row in shifted)
    samples = []
    for i in range(degree + 1):
        value = 0
        for coefficient in reversed(coefficients):
            value = value * i + coefficient
        samples.append(value)
    differences = []
    while samples:
        differences.append(samples[0])
        samples = [y - x for x, y in zip(samples, samples[1:])]
    assert min(differences) > 0
    return scale, differences


def enclose(panels):
    assert panels >= degree
    largest_column = max(sum(col) for col in zip(*shifted))
    assert largest_column == 36
    tail = F(8 * 36**(degree + 1), factorial(degree + 1))
    tail *= F(degree + 2, degree + 2 - 36)
    assert tail < F(1, precision)
    scale, diffs = denominators(panels)
    assert scale % precision == 0
    low = high = 0
    for i in range(panels + 1):
        if i < panels:
            high += (72 * scale * precision + diffs[0] - 1) // diffs[0]
        if i:
            low += 72 * scale * precision // (diffs[0] + scale // precision)
        for j in range(degree):
            diffs[j] += diffs[j + 1]
    # Beyond t=1 the integrand is at most 9 exp(-12t).
    exp12 = sum(F(12**j, factorial(j)) for j in range(31))
    assert exp12 > 150000
    return F(low, panels * precision), F(high, panels * precision) + F(1, 200000)


if __name__ == "__main__":
    panels = int(argv[1]) if len(argv) > 1 else 65536
    lower, upper = enclose(panels)
    print(f"{panels} intervals: {lower} < p < {upper}")
    print(f"{float(lower):.9f} < p < {float(upper):.9f}")
    if panels == 65536:
        assert F(32059, 100000) < lower < upper < F(32076, 100000)
        full_price = 3 + F(24, 455) * F(43, 20)
        assert F(997, 1000) < lower * full_price < upper * full_price < 1
