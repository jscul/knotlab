"""Check the finite-stage generator directly and add the opening bills."""
from fractions import Fraction as F


RESERVE = F(3, 4)
CAP = (0, F(11, 20), 2, F(29, 4), 11)
SLOPE = (0, F(9, 80), F(27, 100), F(1, 2), F(27, 40))


def extra(stage, h, b):
    basic = min(F(h, 2), b)
    if stage == len(CAP):
        return basic
    return min(basic, CAP[stage], SLOPE[stage] * b)


def drift(stage, h, b):
    old = extra(stage, h, b)
    after_h = extra(stage + 1, h + 4, b)
    after_b = extra(stage, h, b + 4)
    hh = h * (h - 1)
    bb = b * (b - 1)
    possibly_fixing = hh if stage >= 3 else 0
    if stage == 3 and h > 12:
        possibly_fixing -= 30
    across = 2 * h * b
    expiration = 2 * (h + b - 1)

    return (hh * (after_h - old)
            + possibly_fixing * max(0, b - RESERVE - after_h)
            + bb * (after_b - old) - across * old
            - expiration * (RESERVE + old))


rows = 0
for i in range(5):
    for h in range(4, 6 + 4 * i + 1, 2):
        for b in range(4, 131, 2):
            rows += 1
            assert drift(i, h, b) <= 0
        # Here all three min expressions in drift are constant in b,
        # BB contributes zero, and the fixing upper term is positive affine.
        # Hence the direct drift continues as this same affine function.
        assert extra(i, h, 128) == extra(i, h, 130)
        assert extra(i + 1, h + 4, 128) == extra(i + 1, h + 4, 130)
        assert 128 > RESERVE + extra(i + 1, h + 4, 128)
        assert drift(i, h, 130) <= drift(i, h, 128)
print(f'{rows} direct upper drifts nonpositive, plus affine tails.')

T, G, U = 200, 120, 300
d = F(3, 4) * (U + F(T, 2))
e = T + F(U, 2)
c = (45 * F(8 * T, 5) + 28 * F(4 * T, 3)
     + 15 * F(4 * T, 3) + 66 * T) / 170 + F(T, 2) + F(9 * U, 10)
w = F(2 * T, 5)
assert F(66, 100) * G < w
by_second_pair = (
    (15, ((6, c), (40, d), (45, F(8 * T, 5) + U + F(6 * T, 19)))),
    (6, ((30, c), (36, w + F(T, 2)), (24, e), (1, 3 * T + U))),
    (24, ((33, w + F(T, 2)), (3, e), (55, d))),
)
assert sum(count for count, row in by_second_pair) == 45
for _, row in by_second_pair:
    assert sum(count for count, _ in row) == 91
bill_t = 2 + F(3, 4 * 54 * 104) * sum(
    second * sum(count * cost for count, cost in row)
    for second, row in by_second_pair
)
bill_g = 1 + max(F(U, 4), F(T, 4) + F(3 * U, 14))
bill_u = 1 + T + F(3 * G, 4)
assert bill_t == 2 + F(1311307, 1343680) * T
for label, bill, limit in [('G', bill_g, G), ('U', bill_u, U), ('T', bill_t, T)]:
    assert bill < limit
    print(label, bill, '<', limit)
