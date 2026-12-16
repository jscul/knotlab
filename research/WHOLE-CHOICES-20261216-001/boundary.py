"""Reproduce the small service and unequal-minimum controls by explicit projected words."""
from check_counts import move,seed
from fractions import Fraction as Q
import sys
from itertools import combinations


def price(H,n,i,j):
    offers=[(a,b) for a,b in combinations(range(n),2)
            if any(w^(1<<a)^(1<<b) in H for w in H)]
    d=[sum(i in pair for pair in offers) for i in range(n)]
    assert all(d)
    return (Q(1,d[i])+Q(1,d[j]))/n if (i,j) in offers else Q(0)


def common():
    after=move(seed(4,2),4,(0,1),4)
    assert price(after,6,0,1)==Q(1,3) and price(after,6,2,3)==Q(1,9)
    for pair in [(0,1),(2,3)]:
        G=move(after,6,pair,4)
        ext=seed(4,2) if pair==(0,1) else {a|b<<2 for a in (1,2) for b in (1,2)}
        assert G=={a|b<<4 for a in ext for b in seed(4,2)}
        assert bool(price(G,8,0,2))==(pair==(0,1))
    print('Common quartet 1/18 and 1/54')


def different():
    # The original four names in each of two groups come first.
    for H in [seed(8,4),move(seed(6,1),6,(0,1),4)]:
        n=8
        prices=[]
        for j in range(3):
            pair=(0,4-j)
            prices.append(price(H,n,*pair))
            H=move(H,n,pair,4)
            assert bool(prices[-1])==bool(H)
            n+=2
        print('Unequal',*[str(x) for x in prices])


if __name__=='__main__':
    common()
    if '--pilot' not in sys.argv:
        different()
