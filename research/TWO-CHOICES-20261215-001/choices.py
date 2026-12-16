"""Two prescribed choices with no restriction on the sampler. Print ordered receipts."""
import sys
from pathlib import Path
from itertools import product, combinations_with_replacement
from functools import cache
from fractions import Fraction as F
from math import comb
base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base/'FREE-PERMISSION-20261215-001'), str(base/'JOINT-PAYMENT-20261215-001')]
from cuts import (seed, box, stride, sections, types, changes, sub, replace,
                  fresh, prices, multiplicity)
from prices import inside, pair, single, change

test = ((0,0),(0,0),(0,1),(0,2))
other = test[:3] + ((0,1),)
bits = tuple(product(range(2),repeat=2))
arms = ('CC','CO','OC','OO')
setup = [(1,2),(3,9),(4,10)]

def slot(g,t):
    return tuple(sorted(next(i for i,u in enumerate(g) if a in u) for a in t))

def pay(state,payers):
    n,h,g=state
    p=slot(g,payers)
    options={a:sections(h,n,a) for a in types(n)}
    options={a:xy for a,xy in options.items() if any(xy)}
    dist=prices(n,options)
    x,y=options[p]
    m=multiplicity(n,p)
    r=sub(n,p)
    assert len(set(payers))==2
    count=sum(multiplicity(n,a) for a in options)
    degree=[sum(n[j]-(i==j) for j in range(len(n)) if tuple(sorted([i,j])) in options)
            for i in range(len(n))]
    eligible=sum(z for z,d in zip(n,degree) if d)
    d,e=(degree[i] for i in p)
    prob=dist[p]/m
    assert prob==(F(1,d)+F(1,e))/eligible
    print('named',*payers,'eligible',eligible,'pairs',count,'degrees',d,e,'chance',prob)
    return (r+(6,),fresh(x,y,len(n)),replace(g,payers,9+6*(len(n)-1))),prob

def sections_at_receivers(state):
    n,h,g=state
    q,p=slot(g,(15,16)),slot(g,(17,18))
    r=sub(sub(n,q),p)
    # Obtain the actual orientation intersections before either receiver pays.
    e={}
    for a,b in bits:
        v=sections(h,n,q)[a]
        e[a,b]=sections(v,sub(n,q),p)[b]
    w={}
    for t,bmask in e.items():
        rows=set()
        for z in product(*(range(i+1) for i in r)):
            offset=sum(a*b for a,b in zip(stride,z))
            if bmask>>offset & 1:
                rows.add(z)
        assert len(rows)==bmask.bit_count()
        w[t]=rows
    print('outer sizes',*r,'witness weight tuples',*(len(w[t]) for t in bits))
    return r,w,e

def prepare(arm,order):
    print('preparation',arm,order)
    st=seed()
    stem=F(1)
    for p in setup:
        st,cost=pay(st,p)
        stem*=cost
    path=F(1)
    names={'X':(5,19 if arm[0]=='C' else 21),'Y':(11,20 if arm[1]=='C' else 22)}
    for a in order:
        n,h,g=st
        i='XY'.index(a)
        for receiver in range(15,19):
            assert (not changes(h,n,slot(g,(names[a][1],receiver))))==(arm[i]=='C')
        print('partner',names[a][1],'interchangeable with each receiver',arm[i]=='C')
        st,cost=pay(st,names[a])
        path*=cost
    early=path
    r,w,masks=sections_at_receivers(st)
    assert r[2]==arm.count('O')
    for p in [(15,16),(17,18)]:
        st,cost=pay(st,p)
        path*=cost
    n,h,g=st
    rebuilt=0
    for i,j in bits:
        for u,v in product(range(1,6),repeat=2):
            if (u%2,v%2)==(i,j):
                rebuilt |= masks[i,j]<<(u*stride[6]+v*stride[7])
    assert rebuilt==h and n==r+(6,6)
    print('named to 20',stem,'early from 20',early,'all four from 20',path,'to 36 from seed',stem*path)
    return r,w,path,stem*path

def offers(r,w,stages,tests):
    # Factors 0,1 hold descendants of the two issues. Factor 2 holds all others.
    f=[inside(t[:k]) for t,k in zip(tests,stages)]
    active=[t for t in bits if w[t] and all(f[k][1][t[k]] for k in (0,1))]
    assert active
    n={(k,i):a for k,sizes in enumerate([f[0][0],f[1][0],r])
       for i,a in enumerate(sizes) if a}
    def legal(x,y):
        (k,i),(l,j)=x,y
        if k==l:
            if k==2:
                return any(pair(w[t],i,j,r) for t in active)
            sizes,m=f[k]
            return any(pair(m[t[k]],i,j,sizes) for t in active)
        if not single(f[k][1],i):
            return False
        if l==2:
            return any(single((w[t],w[change(t,k,1-2*t[k])]),j) for t in active)
        return single(f[l][1],j) and any(w[t]&w[1-t[0],1-t[1]] for t in active)
    d=dict.fromkeys(n,0)
    choices={}
    for x,y in combinations_with_replacement(sorted(n),2):
        qty=comb(n[x],2) if x==y else n[x]*n[y]
        if qty and legal(x,y):
            choices[x,y]=qty
            d[x]+=n[y]-(x==y)
            if x!=y:
                d[y]+=n[x]
    eligible=sum(n[x] for x in n if d[x])
    assert eligible==36+4*sum(stages)
    dist={(x,y):F(count,eligible)*(F(1,d[x])+F(1,d[y])) for (x,y),count in choices.items()}
    assert sum(dist.values())==1
    return d,eligible,sum(choices.values()),dist

def trial(r,w,seq,alt=False):
    mass=F(1)
    away=F(0)
    tests=(other if alt else test,test)
    stages=[0,0]
    print('record',seq,'substitute' if alt else 'standard')
    for step,tag in enumerate(seq,1):
        k='QP'.index(tag)
        d,eligible,total,dist=offers(r,w,stages,tests)
        a,b=((k,i) for i in tests[k][stages[k]])
        cost=dist.get((a,b),F(0))
        print(step,'eligible',eligible,'pairs',total,'degrees',d[a],d[b],'chance',cost,'reach',mass)
        if cost==0:
            assert step==8 and not alt
        away+=mass*(1-cost)
        mass*=cost
        stages[k]+=1
    assert away+mass==1
    print('end',mass,'departure',away,'stop',0)
    return mass

def run(pilot=False):
    results={}
    for arm in (('CO',) if pilot else arms):
        a=prepare(arm,'XY')
        if not pilot:
            b=prepare(arm,'YX')
            assert a==b
        r,w,from20,from8=a
        qs=trial(r,w,'QQQQ')
        ps=trial(r,w,'PPPP')
        assert qs and ps
        both=trial(r,w,'QQQQPPPP')
        assert bool(both)==bool(w[1,1])
        if pilot:
            return
        subbed=trial(r,w,'QQQQPPPP',True)
        assert subbed
        results[arm]=(bool(both),r[2])
        print('summary',arm,'either early order separately',from20,from8,'Q',qs,'P',ps,
              'ordered',both,'with named prefix from20',from20*both,'from8',from8*both,
              'substituted',subbed)
    for i in range(2):
        assert any(results[s][0]!=results[s[:i]+'O'+s[i+1:]][0] for s in arms if s[i]=='C')
    print('final offer, companions',results)

if __name__=='__main__':
    run('--pilot' in sys.argv)
