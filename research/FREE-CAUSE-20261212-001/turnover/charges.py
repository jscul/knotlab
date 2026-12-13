"""Rational checks of the slot charges in ten.md. No draw is simulated."""
from fractions import Fraction as F
from math import comb


def bounds(untouched, bonus):
    q = [F(1)] * 3
    for r in range(3, 6):
        closest = (comb(r, 2) * q[r-2] + bonus[r]) / (
            comb(r+untouched, 2) + 3 * (r+untouched-1))
        farthest = r * q[r-1] / (r+untouched+3)
        q.append(max(closest, farthest))
    return q


def separate(z):
    return F(z*(z-1), (z+5)*(z+12)) * (1 + F(60, (z+9)*(z+16)))


ten = bounds(10, [0]*6)
six = bounds(6, [30*v for v in ten])
assert ten[3:] == [F(3,16), F(3,65), F(1,78)]
assert six[3:] == [F(1,4), F(4,39), F(10,273)]
V = [F(0), F(1,8), F(1,4), F(3,8), F(7,24), F(1,4), F(41,208)]


def slack(r, c, cap):
    dual, single, stop = r*(r-1), 2*r*(c-r), 6*(c-1)
    cost = single * (min(six[r-1], cap)/2 + V[r-1])
    if dual:
        cost += dual * (min(six[r-2], cap) + V[r-2])
    return (dual + single + stop) * V[r] - cost


for r in range(1, 7):
    for c in range(2, 80, 2):
        if c >= r:
            assert slack(r, c, separate(c-2)) >= 0
    # With the weaker constant cap, slack is affine in c.
    assert slack(r, 82, F(1)) >= slack(r, 80, F(1)) >= 0
out6 = 4 * (V[6] + F(1,20))
out10 = V[4] + 6*V[6] + six[4] + (F(2,5) + 6*F(1,5))/4
assert out6 == out10 / 2 == F(257, 260)
print("Upper bounds per unit starting weight", out6, out10/2)
