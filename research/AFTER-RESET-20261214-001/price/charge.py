"""Upper expectation for the common first set of disjoint sixes, exact arithmetic."""
from functools import cache
from fractions import Fraction as Q
import sys

EARLIER = 5  # distinct from 0..4 other unspent slots of the later change
PREMIUM = Q(16, 15)


def bounds(stop):
    @cache
    def value(i, b, d):
        if i == stop or b == 4 or d == 0:
            return Q(1)
        h = 6+4*i
        g = (3*(13-4*b)+1)//2
        next_birth = value(i+1, b, d)
        next_double = value(i, b+1, d)
        base = (h+4)*next_birth + 5*next_double
        if d == EARLIER:
            loss = 2 + Q(12*g, 6+g)
            v = base / (h+5+loss)
        else:
            loss = min(Q(16, 3), 6-Q(6, d+2+g))
            single = value(i, b, d-1)
            double = value(i, b, max(0, d-2))
            endpoints = [Q(0), Q(d*(d-1), d+1)]
            v = max((base+(2*d-2*j)*single+j*double) / (h+5+loss+2*d-j)
                    for j in endpoints)
            assert v <= single and v <= double
            for j in endpoints:
                assert ((h+4)*next_birth-h*v + 5*(next_double-v)
                        + (2*d-2*j)*(single-v) + j*(double-v) - loss*v) <= 0
        assert 0 < v <= next_double <= 1
        return v

    for i in range(stop):
        for b in range(4):
            for d in range(1, 6):
                value(i, b, d)
    return PREMIUM*value(0, 0, EARLIER), value(0, 0, 4), value


def ceiling(x, scale=10**6):
    return (x.numerator*scale+x.denominator-1)//x.denominator


def main():
    # At k=5 charge the whole D family for later awards. This can count
    # already paid-for descendants again. Early terms need no subtraction.
    a, x, _ = bounds(5)
    third = Q(6, 45)*Q(24, 91) + Q(24, 45)*Q(3, 91)
    assert third == Q(24, 455)
    survival = Q(6, 8)*Q(10, 12)*Q(14, 16)
    t3 = third * survival
    t4 = Q(1888, 23205) * survival * Q(18, 20)
    assert (t3, t4) == (Q(3, 104), Q(177, 4420))
    print("Third, fourth, earlier rivals (5+), later rival (5+): ceilings in millionths")
    print([ceiling(u) for u in (t3, t4, a, x)])
    full = a+x+t3+t4
    print("Total ceiling in millionths", ceiling(full))
    assert full < Q(988, 1000)

    # No fourth-service census needed in this second calculation. Only charge a
    # shortfall at service three and remove that part from both live accounts.
    a, x, v = bounds(4)
    minimum = Q(1144, 1425)
    for b in range(5):
        assert PREMIUM*v(3, b, EARLIER) >= minimum
        for d in range(5):
            assert v(3, b, d) >= minimum
    assert a+x+(1-minimum)*third < 1
    print("Second proof, ignoring 91 expiration for early shortfall",
          ceiling(a+x+(1-minimum)*third))


if __name__ == "__main__":
    if sys.argv[1:] == ["--pilot"]:
        print([ceiling(x) for x in bounds(1)[:2]])
    else:
        main()
