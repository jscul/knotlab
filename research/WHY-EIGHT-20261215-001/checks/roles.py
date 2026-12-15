"""A six-place control with two input roles and four output roles."""
from itertools import product, combinations
from time import perf_counter
import json, sys
from start import verdict
from holdout import check_slices

bits=(0,1)
words=lambda r: product(bits,repeat=r)


def S(u,twist):
    bad=(0,0,0,twist)
    return u not in (bad,tuple(1-v for v in bad))


def rule(w,twist):
    return sum(w)%2==0 and S(w[2:],twist)


def append(H,i,j,twist):
    r=len(next(iter(H)))
    remainders={w[:i]+w[i+1:j]+w[j+1:] for w in H}
    new=set()
    for z in remainders:
        for u in words(4):
            if all(z[:i]+(x,)+z[i:j-1]+(y,)+z[j-1:] in H or rule((x,y)+u,twist)
                   for x,y in words(2)):
                new.add(z+u)
    assert new
    return new


def offers(H):
    r=len(next(iter(H)))
    return {(i,j) for i,j in combinations(range(r),2) if any(
        w[:i]+(1-w[i],)+w[i+1:j]+(1-w[j],)+w[j+1:] in H for w in H)}


def control(twist,depth):
    H={w for w in words(6) if rule(w,twist)}
    assert verdict(6,H)['is_knot']
    # Pay the two distinguished starting roles. In each of two groups of
    # four pay its first ordinary slot, then its special slot, with the other group.
    counts=[len(H)]
    for pair in [(0,1),(0,4),(2,5)]:
        H=append(H,*pair,twist)
        check_slices(len(next(iter(H))),H)
        counts.append(len(H))
    assert H=={w for w in words(12) if w[0]!=w[1] and w[2]!=w[3]
               and S(w[4:8],twist) and S(w[8:],twist) and sum(w)%2==1}
    assert not any(i<2<=j or i<4<=j for i,j in offers(H))
    # Work inside one newly isolated pair. All exterior factors cancel.
    G=append({(0,1),(1,0)},0,1,twist)
    sizes=[len(G)]
    tests=[]
    for k in range(1,depth+1):
        r=2*k+2
        G=append(G,r-4,r-3,twist)
        check_slices(r+2,G)
        sizes.append(len(G))
        pairs=offers(G)
        if twist:
            assert pairs==set(combinations(range(r+2),2))
            def predicted(w):
                if not S(w[-4:],1):
                    return False
                p=sum(w[-4:])%2
                for i in range(len(w)-6,0,-2):
                    before=(sum(w[i:i+2])+1+p)%2
                    if p*before:
                        return False
                    p=before
                return (sum(w[:2])+p)%2==1
            assert G=={w for w in words(r+2) if predicted(w)}
        else:
            assert all(i//2==j//2 or i>=r-2 for i,j in pairs)
        tests.append(len(pairs))
    return dict(twist=twist,seed_missing=counts,isolated_missing=sizes,offer_counts=tests)


if __name__=='__main__':
    t=perf_counter()
    depth=1 if 'pilot' in sys.argv else 5
    print(json.dumps([control(1,depth),control(0,depth)],indent=2))
    print('seconds',perf_counter()-t,file=sys.stderr)
