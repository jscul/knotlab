"""Extra fee for the protected mixed 5+5+6 return."""
from fractions import Fraction as Q
from math import comb
from itertools import combinations_with_replacement
import bill

F, I = bill.F, bill.I
previous = bill.entry


def expanded(n, own):
    # Pay even where the output relation may not qualify.
    return 150000 if own and n == 16 else previous(n, own)


def cost():
    bill.entry = expanded
    try:
        bill.check()
    finally:
        bill.entry = previous
    high, low = 760000, 200000
    assert max(F(i)+6100 for i in range(2, 13, 2)) + 150000 <= high
    assert max(I(i)+6100 for i in range(6, 13, 2)) <= 150000
    assert F(2)+6100+150000 <= low
    v = [Q(high), Q(high)]
    for r in range(2, 7):
        v.append(max(((2*r-2*d)*v[-1]+d*v[-2]+8*low*(r == 2))/(2*r+8-d)
                     for d in (0, 2*(r//2))))
    assert v[2] >= low and all(x >= y for x,y in zip(v,v[1:]))
    def pay(groups, left):
        size = 6+sum(groups)
        if not left:
            return sum(v[r] for r in groups) + Q(size-8,4)*v[6]
        ans = 0
        for i,j in combinations_with_replacement(range(len(groups)), 2):
            ways = comb(groups[i], 2) if i == j else groups[i]*groups[j]
            if ways:
                nxt = tuple(s-(k == i)-(k == j) for k,s in enumerate(groups))+(6,)
                ans += ways*pay(nxt, left-1)
        return ans/comb(size, 2)
    result = pay((5,5), 2)
    print('additional protected entry', result, float(result))
    assert result < 143900


if __name__ == '__main__':
    cost()
