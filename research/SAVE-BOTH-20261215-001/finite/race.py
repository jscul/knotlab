"""Exact order-statistic check of the ordinary full-spending race."""

from decimal import Decimal, localcontext
from fractions import Fraction
from math import comb, prod


def spending_transform(power):
    # Four single uses at remaining sizes 6, 5, 4, 3, then one joint payment.
    return prod(Fraction(rate, rate + power) for rate in (6, 5, 4, 3, 1))


def win(remaining):
    # Y with >=3 survivors when W clears: integrate its binomial survival.
    return sum(
        comb(remaining, j) * (-1)**k * comb(remaining - j, k) * spending_transform(j + k)
        for j in range(3, remaining + 1)
        for k in range(remaining - j + 1)
    )


def growth_polynomial(value):
    return value**4 + 30*value**3 + 272*value**2 + 288*value - 5760


def eigen_bracket(iterations):
    low, high = Fraction(3), Fraction(4)
    assert growth_polynomial(low) < 0 < growth_polynomial(high)
    for _ in range(iterations):
        mid = (low + high) / 2
        if growth_polynomial(mid) < 0:
            low = mid
        else:
            high = mid
    return low, high


def name_masses(value):
    component = {6: Fraction(1)}
    for s in (5, 4, 3):
        component[s] = 2*(s+1)*component[s+1]/(value + 2*s)
    return [s*component[s] for s in (3, 4, 5, 6)]


def averages(iterations=130):
    low, high = eigen_bracket(iterations)
    # Every size-weighted component is non-increasing in lambda.
    smaller, larger = name_masses(high), name_masses(low)
    freq_lo = [m / sum(larger) for m in smaller]
    freq_hi = [m / sum(smaller) for m in larger]
    probabilities = [win(r) for r in range(2, 6)]
    rho_low = sum(f*p for f,p in zip(freq_lo,probabilities,strict=True))
    rho_high = sum(f*p for f,p in zip(freq_hi,probabilities,strict=True))
    initial_low = 2*rho_low/(2-freq_lo[0])
    initial_high = 2*rho_high/(2-freq_hi[0])
    return (low, high), list(zip(freq_lo,freq_hi,strict=True)), (rho_low,rho_high), (initial_low,initial_high)


def display(x):
    return str(Decimal(x.numerator)/Decimal(x.denominator))


def main():
    result = [win(r) for r in range(2, 6)]
    assert result == [Fraction(0), Fraction(5,168), Fraction(8,105), Fraction(17,132)]
    print("r=2,3,4,5:", list(map(str,result)))
    with localcontext() as ctx:
        ctx.prec = 45
        eigen, frequency, renewal, sampled_source = averages()
        for name, bracket in [("lambda",eigen), *((f"q_{s}",b) for s,b in enumerate(frequency,3)),
                              ("next named triple partner",renewal), ("either endpoint is triple",sampled_source)]:
            assert bracket[0] < bracket[1]
            print(name,*map(display,bracket))


if __name__ == "__main__":
    main()
