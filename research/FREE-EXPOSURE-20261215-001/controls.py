"""Prepared finite controls for the distinction between availability and exposure."""
from pathlib import Path
from itertools import product,combinations
from fractions import Fraction as Q
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import parts,law
from sections import check

def wordlist(n,values):
    if not values:return 0
    if n==0:return 1
    a,b=({x[:-1] for x in values if x[-1]==i} for i in '01')
    return law.node(n,wordlist(n-1,a),wordlist(n-1,b))

def payment(h,pair,new):
    i,j=pair
    g,d,n,m=law.menu(h)
    assert i in g and j in g
    ok=bool(g[i]>>j&1)
    w=(Q(1,d[i])+Q(1,d[j]))/n if ok else Q(0)
    newh=law.pay(h,i,j,new)
    assert bool(newh)==ok
    return newh,dict(pair=pair,eligible=n,pairs=m,probability=str(w))

def prepared():
    h={a+a+b+b+'01' for a,b in product('01',repeat=2)}|{'0101'+c+c for c in '01'}
    sets=[h,h-{'111101'}]
    first=[wordlist(6,g) for g in sets]
    assert law.menu(first[0])==law.menu(first[1])
    assert law.menu(first[0])[3]==3
    checks=[check(6,g) for g in sets]
    assert all(z['is_knot'] for z in checks)
    v=[]
    for i in (1,3,5):
        a,b=(payment(g,(i,i+1),7) for g in first)
        assert a[1]==b[1] and Q(a[1]['probability'])==Q(1,3)
        row={'first':a[1],'identical':a[0]==b[0]}
        assert row['identical']==(i==5)
        if i!=5:
            row['test']=[payment(g[0],(4-i,5-i),13)[1] for g in [a,b]]
            assert [Q(x['probability']) for x in row['test']]==[Q(1,4),Q(0)]
        v.append(row)
    return dict(canonical=checks,rows=v)

def from_parity(m,b):
    return law.place(tuple(int(i%2==b and 0<i<m) for i in range(m+1)),m)

def pay_list(h,m,pairs):
    out=[]
    for step,p in enumerate(pairs):
        h,r=payment(h,p,m+1+step*6)
        out.append(r)
        if not h:break
    return dict(steps=out,did_finish=bool(h))

def doubles(m):
    h0,h1=[from_parity(m,b) for b in (0,1)]
    start=[check(m,{format(w,'0'+str(m)+'b') for w in range(1,(1<<m)-1) if w.bit_count()%2==b})
           for b in (0,1)]
    assert all(t['is_knot'] for t in start)
    ss=[(i,i+1) for i in range(1,m,2)]
    out=[]
    for h in [h0,h1]:
        mass=Q(1)
        for j,p in enumerate(ss):
            h,r=payment(h,p,m+1+j*6)
            mass*=Q(r['probability'])*((m-2*j)*(m-2*j-1)//2)
            assert h
        out.append(dict(origin_price=str(mass),parts=[len(a) for a in parts(h)]))
    connect=[(m+j,m+1+6*j) for j in range(1,m//2)]
    parallel=[(m+j,m+6+j) for j in range(1,m//2)]
    for e,h in zip(out,[h0,h1]):
        for k,t in [('connect',connect),('parallel',parallel)]:
            e[k]=pay_list(h,m,ss+t)
    assert out[1]['connect']['did_finish'] and not out[0]['connect']['did_finish']
    assert m==4 or all(e['parallel']['did_finish'] for e in out)
    return dict(canonical=start,even=out[0],odd=out[1])

if __name__=='__main__':
    print(json.dumps(dict(erasure=prepared(),pure={m:doubles(m) for m in ([4] if '--pilot' in sys.argv else [4,6,8])}),indent=1,sort_keys=True))
