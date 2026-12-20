"""First draw census, all companions and all one-choice rivals, core names only.
A mixed remainder of size at least two permits the witness toggles below:
for a double use opposed payers and fit the rest to their required sum; for one payer fit sign with that payer
and hold the other three (or five) mixed.  Thus sign feasibility suffices.
"""
from itertools import combinations, product
from collections import Counter
from math import comb
import json, sys

def census(m):
    d = [4] * (2*m) + [6]
    def table(a):
        for k in product(*([(1,2,0) if x else (1,2) for x in a])):
            yield tuple(y for v in k for y in (v%2,v//2)) + (k.count(0)%2,)
    def pairs(h, j, k):
        return {p for p in h if tuple(b ^ (i==j) ^ (i==k)
                                        for i,b in enumerate(p)) in h}
    records = {}
    for a in product([0,1], repeat=m):
        pos = set(table(a))
        assert len(pos) == 3**sum(a)*2**(m-sum(a))
        for i in range(m):
            if not a[i]:
                continue
            neg = set(table(a[:i]+(0,)+a[i+1:]))
            assert neg < pos
            census = Counter()
            for j,k in combinations(range(len(d)+1),2):
                k -= 1
                weight = comb(d[j],2) if j==k else d[j]*d[k]
                x,y = pairs(pos,j,k),pairs(neg,j,k)
                assert y <= x
                if not x:
                    continue
                event = 'use' if not y else 'erase' if x==y else 'still open'
                census[event] += weight
            count=sum(a)
            core = 6+8*count
            assert census == {'use':8*(core-8),'erase':16,
                              'still open':comb(core,2)+28*(m-count)-8*(core-8)-16}
            records[str(count)] = dict(census)
    return records
if __name__ == '__main__':
    print(json.dumps({m:census(m) for m in range(2,int(sys.argv[1])+1)},indent=2))
