"""Reverse the six variable payments at one word, retaining both orientations."""
from functools import cache
from itertools import product
from collections import Counter
import json,sys

def bits(n):
    return product((0,1),repeat=n)

def par(w):
    return sum(w)%2

def flags(w):
    return par(w),len(set(w))==2

counts=Counter(flags(w) for w in bits(4))
@cache
def restore(copy,b,c,x,y,z,u,v,d):
    entries=set()
    for i,j,k,l,m,n in bits(6):
        # F uses one of its two possible old orientations
        a3,a4,a5,a6=l,m,n,n^1^d
        xx=(x[0]^l^u^m^v,x[1] or (l^u)!=(m^v) or (l^u)==0)
        # A constant remainder stands for 0000 by complement symmetry.
        if not xx[1]:return None
        if copy:
            ab=(i,i^1^xx[0]);bb=(j,k);cc=(j^1^y,k^1^z)
        else:
            ab=(i,k^1^z);bb=(i^1^xx[0],k);cc=(j,j^1^y)
        aa=ab+(a3,a4,a5,a6)
        if not flags(aa)[1] or not(b[1] or any(bb)) or not(c[1] or any(cc)):return None
        row=(par(aa),b[0]^par(bb),c[0]^par(cc))
        if all(row):return None
        entries.add(1^par(row))
    assert len(entries)==1
    return entries.pop()

def run(pilot):
    out={}
    for copy in [True] if pilot else [True,False]:
        rows=[[],[]]
        for b,c,x in product(counts,repeat=3):
            for y,z,u,v,d in bits(5):
                h=restore(copy,b,c,x,y,z,u,v,d)
                q=x[0]^u^v
                t=q^b[0]^c[0]^y^z^d^1
                ok=b[1] and x[1] and ((c[1] and d<=(q^d)<=t) if copy else
                    (not d and (c[1] or not y) and (1^c[0]^y)<=t))
                assert h==(t if ok else None)
                if h is not None:
                    w=counts[b]*counts[c]*counts[x]*30**(5-y-z-u-v-d)*32**(y+z+u+v+d)
                    rows[h].append(((b[0],c[0],x[0],y,z,u,v,d),w))
        for h,R in enumerate(rows):
            vals=[sorted({s[i] for s,_ in R}) for i in range(8)]
            assert vals[:-1]==[[0,1]]*7 and vals[-1]==([0,1] if copy and h else [0])
            out[f'{copy=} {h=}']={'counts_even_odd_D':[sum(w for s,w in R if s[-1]==d) for d in range(2)],
              'companion_signs':vals[:-1]}
    return out

if __name__=='__main__':print(json.dumps(run('--pilot' in sys.argv),indent=2))
