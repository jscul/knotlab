"""Upper prices through an independent deadline, by exact shorter lists."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from itertools import combinations_with_replacement


def prices(rate, pair):
    """Worst expenditure through a deadline of constant rate > 4."""
    values = [F(1), F(1)]
    for r in range(2, 7):
        def one(double_rate):
            single_rate = 2*(r-double_rate)
            end = pair if r == 2 else 0
            return (single_rate*values[r-1] + double_rate*values[r-2]
                    + rate*end) / (single_rate+double_rate+rate)
        values.append(max(one(0), one(2*(r//2))))
    return values


def bound(depth, rate, pair):
    v = prices(rate, pair)

    @lru_cache(None)
    def visit(free, groups):
        m = sum(groups) + free
        if min(groups) <= 2 or len(groups) >= 2+depth:
            return sum(v[r] for r in groups) + m*v[6]/(rate-4)
        sizes = (free, *groups)
        numerator = 0
        count = 0
        for i,j in combinations_with_replacement(range(len(sizes)), 2):
            ways = comb(sizes[i],2) if i==j else sizes[i]*sizes[j]
            if not ways:
                continue
            nxt = list(sizes)
            nxt[i] -= 1
            nxt[j] -= 1
            numerator += ways * visit(nxt[0], (*sorted(nxt[1:]),6))
            count += ways
        assert count == comb(m, 2)
        return F(m,m+rate)*numerator/count
    return visit(1, (5,6))


def upper(x):
    return -((-x.numerator * 10**6)//x.denominator)


if __name__ == "__main__":
    for depth in (0,3,8):
        for charge in (F(1,5), F(0), F(1)):
            slow,fast = (bound(depth,r,charge) for r in (8,24))
            receipt = (153*slow+31*fast)/184
            switched = (11*slow+12*fast)/23
            print(depth, charge, *map(upper,(slow,fast,receipt,switched)))
            if depth==8:
                if charge==F(1,5):
                    assert receipt<F(249,1000) and switched<F(15,100)
                if charge==0:
                    assert switched<F(111,1000)
