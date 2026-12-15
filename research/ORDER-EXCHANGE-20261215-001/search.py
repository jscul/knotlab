"""Necessary inter-arm comparisons. Search in increasing third sum L."""
from fractions import Fraction as F
from itertools import combinations
import sys
from time import monotonic


def branches():
    yield 'pair',F(1),F(1)
    for name,u in [('six',F(16,15)),('four',F(4,3)),('two',F(2)),('m',F(31,15)),('n',F(7,3))]:
        v=F(1)
        for j in range(4):
            yield 'T'*j+name,u,v
            v*= (2+1/u)/3
            u+=1/(3*u)


def scores(a,d,L,y,z):
    _,p,x=a
    _,q,t=d
    P,Q=1+p,1+q
    # first side has a and y, second side d and z
    return (x*y*(Q+L),x*z*(1+L),t*y*(1+L),t*z*(P+L),
            y*(1+Q),z*(1+P),
            x*t*(1+L),y*z*(1+L),x*(1+Q),t*(1+P),P+Q)


def collides(a,d,L,extra=False):
    y,z=F(2,3),F(14,15)
    values=scores(a,d,L,y,z)
    nxt=scores(a,d,L,z,y)
    after=tuple(nxt[i] for i in (1,0,3,2,5,4,6,7,8,9,10))
    if extra:
        factors=[F(14,15),F(30,31)]
        def extending(vals):
            return (vals+tuple(vals[i]*f for f in factors for i in [4,5,8,9,10])
                    +tuple(vals[10]*f*g for f in factors for g in factors))
        values,after=extending(values),extending(after)
    mapping={}
    for u,v in zip(values,after):
        if mapping.setdefault(u,v)!=v:
            return False
    return len(set(after))==len(mapping) and sorted(mapping.values())==[mapping[k] for k in sorted(mapping)]


if __name__=='__main__':
    t=monotonic()
    seen=set()
    for L in range(4,int(sys.argv[1])+1):
        for a,d in combinations(list(branches()),2):
            if a[2]==d[2] or (a[0],d[0],True) in seen:
                continue
            if collides(a,d,L):
                ok=collides(a,d,L,True)
                if (a[0],d[0],ok) not in seen:
                    print(a[0],d[0],L,ok)
                    seen.add((a[0],d[0],ok))
    print(round(monotonic()-t,3),file=sys.stderr)
