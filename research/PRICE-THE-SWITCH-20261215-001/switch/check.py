"""Certify the two polynomial inequalities in price.md over all nonnegative counts."""

from fractions import Fraction
from math import prod

import sympy as sp


k, q, u, v = sp.symbols("k q u v")
s = 7 * k + 4 * q
bill = 2 + sp.Rational(24, 455) * sp.Rational(43, 20)
early = sp.Rational(49, 50)
late = sp.Rational(51, 50)

# (rate in unordered pairs, decrease in guard count, increase in reserve count).
# A negative rate of change in stock may have an upper rather than lower count.
moves = [
    (28 * k + 10 * k * q, 1, 0),
    (15 * q + 18 * q * (q - 1), 0, -1),
    (2 * k * (k - 1), 2, 1),
    (12 * k * (k - 1), 2, 2),
    (18 * k * (k - 1), 2, 3),
    (30 * k * q, 1, 1),
]
shifts = [-7 * a + 4 * b for _, a, b in moves]
assert len(set(shifts)) == len(shifts)


def check_stage(n, balance, second_stage):
    """Clear the positive denominators wherever k >= 2 or q >= 1."""
    pairs = n * (n - 1) // 2
    total = (n * (8 * k + 5 * q) + pairs) * balance * 7 * k
    total -= 6 * n * k * bill * s
    total -= second_stage * pairs * 7 * k
    numerator = total * prod(s + shift for shift in shifts)
    for (count, a, b), shift in zip(moves, shifts):
        others = prod(s + other for other in shifts if other != shift)
        numerator += 28 * balance * count * (a * q + b * k) * others
    for name, substitution in [
        ("k>=1, q>=1", {k: u + 1, q: v + 1}),
        ("k>=2, q=0", {k: u + 2, q: 0}),
    ]:
        polynomial = sp.Poly(numerator.xreplace(substitution), u, v)
        coefficients = polynomial.coeffs()
        assert min(coefficients) > 0
        print(f"n={n}  {name}  terms={len(coefficients)}  least={min(coefficients)}")


if __name__ == "__main__":
    check_stage(6, early, late)
    check_stage(10, late, 0)
    last_one = 60 * bill / 153
    assert last_one < late
    slack = 91 * early - 36 * bill - 15 * last_one
    assert slack > 0
    print(f"k=1, q=0: late={last_one}  early slack={slack}")
    target = Fraction(early / bill)
    print(f"source probability <= {target}")
