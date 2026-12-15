"""Exact upper bounds, counting every later family payment as a candidate."""
from fractions import Fraction as F
from math import prod


def completion(v, k):
    # Positions in 0..k-1 have three equiprobable named marks of mass 2/N each.
    def miss(t):
        return prod(F(v + 4*i - 2*t, v + 4*i) for i in range(k))
    return 1 - 3*miss(1) + 3*miss(2) - miss(3)


def totals(v, stop):
    # y[j-1] bounds the chance of an available target on family turn j.
    q = [F(0)] * 3 + [F(1)]
    y = []
    for j in range(stop):
        y.append(q[0])
        if j <= 15:
            assert q[0] == completion(v, j)
        a = F(2, v + 4*j)
        q = [(1-i*a)*q[i]+((i+1)*a*q[i+1] if i < 3 else 0) for i in range(4)]
        assert sum(q) == 1 and min(q) >= 0
    return y


if __name__ == "__main__":
    y = totals(10, 80)
    print("through 11 and 12", sum(y[:11]), sum(y[:12]))
    assert sum(y[:11]) < 1 < sum(y[:12])
    x = F(82, 125)
    b = sum(w*x**j for j, w in enumerate(y, 1)) + x**81/(1-x)
    print("discounted total", float(b))
    assert b < F(36542, 1000000)
    assert F(36542, 1000000)**1000 < x**7849
    print("implied lower limit exceeds 7.849")
    for v in (10, 12, 14, 20, 36, 68, 132):
        y = totals(v, 120)
        j = next(j for j in range(1, 121) if sum(y[:j]) >= 1)
        print(v, j-1, float(sum(y[:j-1])), float(sum(y[:j])))
