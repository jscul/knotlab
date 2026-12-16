"""Exact forward prices. Pool 18 names, then retain only new birth origins."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement,permutations
from math import comb
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FREE-EXPOSURE-20261215-001'))
from controls import law,parts,from_parity,payment

indices=tuple(range(3))
cells=tuple(combinations_with_replacement(indices,2))
images=[tuple(cells.index(tuple(sorted((p[i],p[j])))) for i,j in cells) for p in permutations(indices)]

def reset():
    for f in vars(law).values():
        if hasattr(f,'cache_clear'):f.cache_clear()
    del law.nodes[2:]

def initial(odd):
    h=from_parity(6,int(odd))
    mass=Q(1)
    for k in range(3):
        h,r=payment(h,(1+2*k,2+2*k),7+6*k)
        mass*=Q(r['probability'])*comb(6-2*k,2)
    assert mass==Q(2,1365) and list(map(len,parts(h)))==[18]
    return h

def pairs(step,origin,old):
    if not step or origin=='double':
        for k,(i,j) in enumerate(cells):
            x,y=old[i],old[j]
            n=comb(len(x),2) if i==j else len(x)*len(y)
            if n:yield k,(x[0],y[int(i==j)]),n
    else:
        for i,x in enumerate(old):
            if x:yield i,(x[0],25+6*(step-1)),6*len(x)

def prices(odd,origin,steps):
    reset()
    layer={6*(0,):(initial(odd),Q(1),6*(0,))}
    probs=[]
    for j in range(steps):
        nxt={}
        total=Q();off=Q()
        for _,(h,weight,code) in layer.items():
            g,d,n,m=law.menu(h)
            assert n==len(g)==18+4*j and all(d.values())
            old=tuple(tuple(i for i in range(7+6*k,13+6*k) if i in g) for k in indices)
            assert sum(map(len,old))==18-(2*j if origin=='double' or j==0 else j+1)
            if origin=='double':
                for k in indices:
                    assert len(old[k])==6-sum(t*pair.count(k) for t,pair in zip(code,cells))
            # A hidden six is used only to sum the prices, never to limit a draw.
            for group in old:
                assert len({(g[i]|(1<<i)) for i in group})<=1
            if j and origin=='issue':
                assert len({g[i]|(1<<i) for i in range(25+6*(j-1),25+6*j)})==1
            choice=Q()
            for i,p,mul in pairs(j,origin,old):
                nh,r=payment(h,p,25+6*j)
                x=Q(r['probability'])*mul
                if not nh:
                    assert not x
                    continue
                assert r['eligible']==n and r['pairs']==m
                choice+=x
                if origin=='double':
                    # Permute the three groups and simultaneous fresh issues.
                    a=tuple(t+int(i==k) for k,t in enumerate(code))
                    key=min(tuple(a[k] for k in perm) for perm in images)
                else:
                    # Merge only identical projected tables on the actual remaining slots.
                    key=nh
                    a=()
                root,oldmass,placement=nxt.get(key,(nh,Q(),a))
                nxt[key]=(root,oldmass+x*weight,placement)
                total+=x*weight
            assert choice<=1
            off+=(1-choice)*weight
        assert total+off==sum(w for _,w,_ in layer.values())
        probs.append(dict(step=j+1,states=len(nxt),mass=str(total),leaves_here=str(off)))
        layer=nxt
    return probs

if __name__=='__main__':
    pilot='--pilot' in sys.argv
    data={name:{key:prices(b,key,3 if pilot else n) for key,n in [('issue',8),('double',9)]}
          for name,b in [('odd',True),('even',False)]}
    print(json.dumps(data,sort_keys=True,indent=1))
