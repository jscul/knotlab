"""Exact signs for arbitrary numbers of ordinary groups and paid sixes."""
from fractions import Fraction as F
from itertools import product

rho = F(999, 1000)


def ordinary(r, b, z):
    m = 6 + r + b + z
    reserve = 5 + F(3, 5)*b
    cost = F(3, 5)*(50*z + 4*b*(b-1))
    cost += r*(r-1)*(m-4-reserve) - (12*m-42)*reserve
    if r == 3:
        cost += 6*b*((m-4)/rho-reserve) + 6*z*reserve*(1/rho-1)
    return cost


def predicted(r, b, z):
    if r == 3:
        return -F(2, 1665)*(1993*b*b + 991*b*z + 82892*b + 19955*z + 274725)
    if r == 4:
        return -F(6, 5)*(4*b*b + 6*b*z + 87*b + 15*z + 315)
    return -F(2, 5)*(12*b*b + 18*b*z + 271*b + 25*z + 1025)


def paid(m, r, a, d, t):
    k, v, u = 12*m-42, r*(r-1), 2*(m-6-r)
    before = a*(m-8)+d
    unaltered = before + 4*a
    next_eight = F(2, 3)*(m-4)+F(11, 5)
    # An internal touch gets the continuation and a reward.
    return ((m*(m-1)-k)*4*a - k*before
            + u*((r-t)*(m-4-unaltered)+t*(next_eight-unaltered))
            + v*(2*(m-4)-unaltered))


def slack(j):
    n = j+3
    s = 10*n+8
    old = F(9, 13)*(s-6)+3
    new = F(22, 39)*(s-6)+4
    return (2*s*(s-1)*rho**2-12*n*old-18*n*new-15*rho*(s-4))


if __name__ == "__main__":
    # Both polynomials have degree at most two in each variable. These
    # evaluations prove the identities by interpolation, without fitting.
    for r, b, z in product(range(3, 6), range(3), range(3)):
        assert ordinary(r, b, z) == predicted(r, b, z) < 0
    for params in [(9, F(9, 13), 3, 0), (9, F(22, 39), 4, 5),
                   (8, F(2, 3), F(11, 5), 0)]:
        first = 16 if params[0] == 9 else 14
        x, y, z = [paid(m, *params) for m in range(first, first+3)]
        assert x < 0 and z-y == y-x < 0
        print("paid", params, "initial drift", x, "slope", y-x)
    for j in range(3):
        assert slack(j) == (F(974013, 65000)*j*j + F(2457939, 26000)*j
                            + F(651888639, 3250000)) > 0
    print("all ordinary coefficients and joint budgets pass")
