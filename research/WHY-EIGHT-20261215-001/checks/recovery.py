"""Small exact controls for the single-erasure optimization and the odd bound."""
from itertools import product
from math import comb
from collections import Counter
import json, sys, time


def independent(H,r):
    return all((x^(1<<i)) not in H for x in H for i in range(r))


def optimal(r,reverse):
    # Branch on a word, remove its forbidden neighbours. This does not use the optimum.
    universe = (1<<r)-1
    pool = {frozenset((x,x^universe) if reverse else (x,)) for x in range(1<<r)}
    counts=Counter()
    winners=[]
    peak=0
    def visit(pool,H):
        nonlocal winners,peak
        if not pool:
            if 0 < len(H) < (1<<(r-1)):
                counts[len(H)]+=1
                if len(H)>peak:
                    winners=[]
                    peak=len(H)
                if len(H)==peak:
                    winners.append(H)
            return
        x=min(pool,key=min)
        rest=pool-{x}
        visit(rest,H)
        visit({s for s in rest if independent(s|x,r)},H|x)
    visit(pool,frozenset())
    for H in winners:
        assert independent(H,r)
        for i in range(r):
            recovered=sum(((x in H) != ((x ^ (1<<i)) in H)) for x in range(1<<r))//2
            assert recovered==peak
        if not reverse or not r%2:
            assert len({w.bit_count()%2 for w in H})==1
    assert peak==bound(r,reverse)
    return dict(r=r,reversal=reverse,best=peak,optimizers=len(winners),eligible=sum(counts.values()))


def bound(r,reverse):
    if not reverse:
        return 2**(r-1)-1
    if r%2==0:
        return 2**(r-1)-2
    return 2*sum(comb(r-1,i) for i in range((r-1)//2))


def symmetric(r):
    valid=[]
    for choose in product((0,1),repeat=1+r//2):
        F={i for i in range(r+1) if choose[min(i,r-i)]}
        if not F or any(i+1 in F for i in F):
            continue
        H={w for w in range(2**r) if w.bit_count() in F}
        assert independent(H,r)
        if len(H)<2**(r-1):
            valid.append((len(H),sorted(F)))
    peak=max(t[0] for t in valid)
    assert peak==bound(r,True)
    return dict(r=r,best=peak,weights=[v for n,v in valid if n==peak])


if __name__=='__main__':
    t=time.perf_counter()
    tasks=[(3,False),(4,True)] if 'pilot' in sys.argv else [
        (3,False),(4,False),(5,False),(3,True),(4,True),(5,True),(6,True)]
    # Adjacent missing words leave an impossible setting after erasure.
    assert not independent({0,1},3)
    assert bound(8,True)==126 and not independent({0,3,5,7},3)
    print(json.dumps(dict(small=[optimal(*a) for a in tasks],
                          symmetric=[symmetric(r) for r in range(3,12)]),indent=2))
    print(time.perf_counter()-t,file=sys.stderr)
