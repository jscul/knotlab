"""Exact clock and supplier bounds for the released pair and the sixteen."""

from fractions import Fraction
from math import prod


def weighted_success(factors):
    """Each dict denotes a finite sum of coefficient times exp(-rate*T)."""
    terms = {0: Fraction(1)}
    for factor in factors:
        result = {}
        for rate, coefficient in terms.items():
            for extra_rate, multiplier in factor.items():
                key = rate + extra_rate
                result[key] = result.get(key, 0) + coefficient * multiplier
        terms = result

    def laplace(rate):
        return prod(Fraction(a, a + rate) for a in (2, 6, 10, 14))

    return Fraction(24, 455) * sum(c * laplace(r) for r, c in terms.items())


def supplier_six(deadline):
    values = [Fraction(1)] * 3
    for remaining in range(3, 7):
        values.append(
            max(
                ((2 * remaining - 2 * d) * values[remaining - 1]
                 + d * values[remaining - 2])
                / (2 * remaining + deadline - d)
                for d in (0, 2 * (remaining // 2))
            )
        )
    return values[-1]


quiet = {16: 1}
one_safe = {16: Fraction(5, 3), 20: -Fraction(2, 3)}
touch = {0: 1, 6: -1}
touch_private = {0: 1, 6: -Fraction(7, 9), 28: -Fraction(2, 9)}
original = weighted_success([quiet, touch, touch, touch])
improved = weighted_success([one_safe, touch_private, touch_private, touch_private])
single = weighted_success([one_safe, touch])
assert original == Fraction(22381, 288219360)
assert improved == Fraction(1878683949436339049623, 13292644259023567061738400)
assert single == Fraction(4925, 21237216)

v6 = supplier_six(16)
assert v6 == Fraction(3, 55)
r16 = v6 * (1 + Fraction(6, 12))
r8 = Fraction(3184058743, 11481880410)
pair = Fraction(2, 3) * Fraction(2, 18) * r16 + Fraction(1, 3) * Fraction(2, 10) * r8
g4, g5 = Fraction(4, 21), Fraction(25, 154)
l5 = Fraction(3, 7) + Fraction(1, 7) * (1 + Fraction(9, 4))
principal = (20 * (l5 + g5) + 50 * g4) / 120
assert principal == Fraction(1415, 5544)
assert pair == Fraction(4227866053, 172228206150)
assert principal + pair == Fraction(192743290837, 688912824600)
assert principal + r8 / 5 < Fraction(310694, 1000000)

for label, value in (
    ("Joint expiry and short renewal", improved),
    ("One grandparent expiry and short renewal", single),
    ("Every direct target in sixteen", principal),
    ("Every direct target in pair family", pair),
    ("Every direct target in both families", principal + pair),
    ("Three distinct direct children required", (principal + pair) / 3),
):
    print(f"{label}  {value}  {float(value):.10f}")
