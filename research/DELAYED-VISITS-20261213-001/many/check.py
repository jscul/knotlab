"""Exact finite arithmetic for the two-service and one-receipt controls."""

from fractions import Fraction as F


def main():
    cases = (6, 15, 24)
    earliest = sum(n * x for n, x in zip(cases, (60, 0, 33))) / F(45 * 91)
    time_share = 1 - F(7, 2) / 2**5 + F(5, 2) / 2**7
    pooled_lower = earliest * time_share * F(15, 16)
    assert (earliest, time_share, pooled_lower) == (F(128, 455), F(233, 256), F(699, 2912))

    chance_three = F(6, 14)
    chance_four = F(12, 12 + 8 * 3)
    first = (F(7, 11), chance_four, chance_three)
    one_upper = F(5, 9) * sum(n * x for n, x in zip(cases, first)) / 45
    another = F(18, 26)
    second = (
        60 + 31 * another,
        6 * another + 40 * chance_three + 45 * chance_four,
        3 * another + 33 + 55 * chance_three,
    )
    tight_upper = F(5, 9) * F(7, 11) * sum(n * x for n, x in zip(cases, second)) / (45 * 91)
    assert (one_upper, tight_upper) == (F(1471, 6237), F(24679, 117117))
    assert tight_upper < one_upper < pooled_lower
    print(f"pooled two-service lower {pooled_lower}, one high for all time at most {one_upper}")
    print(f"second-pair refinement {tight_upper}, one-high mean at most {F(1,3)+F(1,7)+F(5,14)}")


if __name__ == "__main__":
    main()
