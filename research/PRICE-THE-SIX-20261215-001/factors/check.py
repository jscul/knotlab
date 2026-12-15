"""Check both rate inequalities for every even complement size b >= 4."""

from fractions import Fraction as F


P = F(3, 4)
CONSTANT = [0, F(11, 20), 2, F(29, 4), 11]
PER_NAME = [0, F(9, 80), F(27, 100), F(1, 2), F(27, 40)]


def slacks(stage, h, b):
    pairs_twice = h * (h - 1)
    if stage < 3:
        refusals_twice = 0
    elif stage == 3 and h > 12:
        refusals_twice = pairs_twice - 30
    else:
        refusals_twice = pairs_twice

    next_increment = min(F(h + 4, 2), b)
    if stage + 1 < len(CONSTANT):
        next_increment = min(next_increment, CONSTANT[stage + 1],
                             PER_NAME[stage + 1] * b)
    deadline = 2 * (h + b - 1)
    denominator = pairs_twice + 2 * h * b + deadline
    numerator = (pairs_twice * next_increment
                 + refusals_twice * max(0, b - P - next_increment)
                 - deadline * P)
    flat = CONSTANT[stage] * denominator - numerator
    linear = PER_NAME[stage] * (b * denominator - 4 * b * (b - 1)) - numerator
    return flat, linear


def verify():
    for stage in range(len(CONSTANT)):
        for h in range(4, 6 + 4 * stage + 1, 2):
            for b in range(4, 65, 2):
                assert min(slacks(stage, h, b)) >= 0, (stage, h, b)
            at_64 = slacks(stage, h, 64)
            at_66 = slacks(stage, h, 66)
            assert all(after >= before for before, after in zip(at_64, at_66))
            # The formula is affine or quadratic above 64, with these
            # coefficients of b^2. Thus its forward differences cannot fall.
            assert PER_NAME[stage] * (2 * h - 2) >= 0
    print("Both inequalities hold at five stages for every even b >= 4.")


if __name__ == "__main__":
    verify()
