"""Small exhaustive atom checks. A duplicate reading is included explicitly."""
from itertools import combinations,product
from collections import Counter
from fractions import Fraction
import json,sys

def words(sizes):
    return [sum(w << sum(sizes[:i]) for i,w in enumerate(z))
            for z in product(*(range(2) if n==1 else range(1,2**n-1) for n in sizes))]

def check(sizes, length):
    base = words(sizes)
    masks = range(1,1<<sum(sizes))
    parity = {m:[(w&m).bit_count()%2 for w in base] for m in masks}
    result = []
    for r in range(1,length+1):
        minimum = Fraction(1)
        cases = 0
        for indices in combinations(masks,r):
            counts = Counter(zip(*(parity[m] for m in indices)))
            v = Fraction(min(counts.values()),len(base))
            minimum = min(minimum,v)
            assert v >= Fraction(1,4**r)
            cases += 1
        result.append(dict(number=r, systems=cases, minimum=str(minimum)))
    # Add a dependent total and repeat it. Conditioning preserves the bound.
    for m in masks:
        c=Counter(zip(parity[m],parity[masks[-1]],parity[masks[-1]]))
        assert min(c.values())*16>=len(base)
    return dict(sizes=sizes, words=len(base), results=result)

if __name__=='__main__':
    checks = [check((2,3),2)]
    if '--pilot' not in sys.argv:
        checks += [check(s,3) for s in ((1,2,3),(3,3),(6,),(2,2,2))]
    # One shared bit, t private ones, one independent bit to set total.
    t=7
    H=[w for w in range(1<<(t+1)) if (w&1)==0 or w==1]
    assert len(H)==2**t+1
    assert all(any(w in H and w^(1<<i) not in H for w in H) for i in range(1,t+1))
    print(json.dumps(dict(atoms=checks, shared_support=[len(H),2**(t+1)]),indent=2))
