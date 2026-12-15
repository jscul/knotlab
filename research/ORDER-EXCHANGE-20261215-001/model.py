"""The normalized intermediate proposal. No hidden crossing values are supplied."""
import sys
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from itertools import combinations_with_replacement as cwr

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'OLD-MEETS-NEW-20261212-001'/'bound'))
from normalized import C,P,Q,T,expand
from trees import on_tree


def node(kind,*args,free=0):
    return free+sum(a[0] for a in args),kind,free,args


def odd(n):
    return node(P,*[node(C,free=n)]*4)


def terminal(code):
    if code.startswith("T"):
        return node(T,*[terminal(code[1:])]*3)
    if code=='pair':
        return node(P,free=2)
    if code=='two':
        return node(Q,*[node(P,free=2)]*2)
    if code in ('m','n'):
        return node(Q,node(P,free=2),node(C,free=6 if code=='m' else 4))
    return node(C,free=6 if code=='six' else 4)


def norm(shape):
    sizes,kinds,graph=expand(shape)
    entries,mass=on_tree(sizes,kinds,graph)
    return {p:(F(*d),F(*u)) for p,(d,u,e) in entries.items()},mass,sizes


def probe(a,b,L,swap,real=False):
    left,right=(5,3) if swap else (3,5)
    parts=[terminal(a),odd(left),terminal(b),odd(right)]
    arm=node(P,node(C,free=5),node(C,free=5),node(C,free=6)) if real else terminal('pair')
    branch=node(Q,*([arm]*(L-2)+[terminal('pair')]*2))
    core=node(P,node(Q,*parts[:2]),node(Q,*parts[2:]),branch)
    data,mass,sizes=norm(core)
    # identify arms by their content rather than position
    names=[]
    for part,tag in zip(parts+[branch],['a',str(left),'b',str(right),'c']):
        n=len([x for x in expand(part)[0] if x])
        names.extend((tag,i) for i in range(n))
    index=dict(zip([i for i,e in enumerate(sizes) if e],names,strict=True))
    output={tuple(sorted([index[x],index[y]])):v for (x,y),v in data.items()}
    return output,mass


def check(a,b,L,real=False,diag=False):
    spect=node(P,node(C,free=3),node(C,free=5),node(C,free=5),node(C,free=6),node(C,free=6),free=1)
    side=set(p[0] for p in norm(spect)[0].values())|{F(1,2),F(0)}
    x,m=probe(a,b,L,False,real)
    y,n=probe(a,b,L,True,real)
    assert m==n and x.keys()==y.keys() and all(x[p][1]==y[p][1] for p in x)
    changed={}
    for p in x:
        v,w=x[p][0],y[p][0]
        if v!=w:
            changed.setdefault((v,w),p)
    invariant={x[p][0] for p in x if x[p][0]==y[p][0]}|side
    pairs=list(changed)+[(k,k) for k in invariant]
    if diag:
        print('fixed',sorted((round(float(k),6),str(k)) for k in invariant))
        for (v,w),p in changed.items():
            print(p, round(float(v),6),round(float(w),6))
    for v,w in changed:
        for k,l in pairs:
            if (v<k)!=(w<l) or (v==k)!=(w==l):
                if diag:print('fail',changed[v,w], (v,w), (k,l))
                return False
    assert changed
    return True


if __name__=='__main__':
    print(check(sys.argv[1],sys.argv[2],int(sys.argv[3]),'real' in sys.argv,'diag' in sys.argv))
