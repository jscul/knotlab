"""An ordinary partition process. It knows only present co-membership.
For measuring an origin record, use the birth marks from the registered trial.
"""
import json,sys
from pathlib import Path
from fractions import Fraction as Q
from math import prod,comb
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'COMBINE-AGAIN-20261215-001'))
import words as law

def parts(h):
    g,d,n,count=law.menu(h)
    groups={frozenset([i,*law.positions(row)]) for i,row in g.items()}
    assert all(s=={j,*law.positions(g[j])} for s in groups for j in s)
    assert sum(map(len,groups))==len(g)==n
    return sorted(groups,key=min)

def birth(i):
    return (i-9)//6+1 if i>8 else 0

def ordinary(gs,p,new):
    i,j=p
    live=set.union(*map(set,gs))
    assert {i,j}<=live and i!=j
    a,b=(next(s for s in gs if k in s) for k in p)
    N=sum(len(t) for t in gs if len(t)>1)
    offers=sum(comb(len(t),2) for t in gs)
    g,r=({k for k in live if birth(k)==birth(x)} for x in p)
    assert g<=a and r<=b
    m=comb(len(g),2) if g==r else len(g)*len(r)
    price=Q(2,N*(len(a)-1)) if a==b else Q(0)
    row=dict(pair=p,eligible=N,offers=offers,degrees=[len(a)-1,len(b)-1],slots=m,
             named=str(price),origins=str(price*m),stop=int(N==0))
    if price:
        gs=[s if s!=a else (s-set(p))|set(range(new,new+6)) for s in gs]
    return gs,row

def products(rows):
    out={}
    for kind in ['named','origins']:
        pay=Q(1)
        leave=Q(0)
        for row in rows:
            q=Q(row[kind])
            assert not row['stop'] and 0<=q<=1
            leave+=pay*(1-q)
            pay*=q
        assert leave+pay==1
        out[kind]=str(pay)
    return out

def case(arm,kind):
    x,y,z=arm
    pairs=[(1,2),(3,9),(4,10),(5,19 if x=='C' else 21),(11,20 if y=='C' else 22),
           (15,16),(17,18),(39,40),(41,42),(43,51),(44,52 if kind=='upstream' else 57)]
    suffix=[(45,46),(47,75),(48,81),(49,50),(27,33),(28,34),
            (99,29 if z=='C' else 105),(31,32),(93,117)]
    h=law.seed()
    gs=[set(range(1,9))]
    base=[[],[]]
    for k,pair in enumerate(pairs):
        gs,v=ordinary(gs,pair,9+6*k)
        h,w=law.step(h,pair,9+6*k)
        assert h and Q(v['named'])
        base[0].append(w)
        base[1].append(v)
    matched=parts(h)
    initial=[sorted(s) for s in matched]
    methods=['logical','parts52','parts8']
    rows={name:[] for name in methods}
    for k,pair in enumerate(suffix):
        new=75+6*k
        g=law.menu(h)[0]
        same=all({j,*law.positions(g[j])}==block for block in matched for j in block)
        matched,a=ordinary(matched,pair,new)
        gs,b=ordinary(gs,pair,new)
        h,c=law.step(h,pair,new)
        a['same_full_menu']=same
        assert k==8 or all(Q(v['named']) for v in (a,b,c))
        if k==3:
            assert not set(range(45,51)).intersection(law.labels(h))
        for m,v in zip(methods,[c,a,b],strict=True):rows[m].append(v)
    assert rows['parts52'][0]['same_full_menu']
    ans=dict(menu52=initial,old_named=dict(logical=products(base[0])['named'],parts8=products(base[1])['named']))
    ans["old_origins"]=dict(logical=products(base[0])["origins"],parts8=products(base[1])["origins"])
    for m,tape in rows.items():
        all9=products(tape)
        ans[m]=dict(steps=tape,to84=products(tape[:-1]),from52=all9)
        if m!='parts52':ans[m]['from8']=str(Q(ans['old_named'][m])*Q(all9['origins']))
        if m!='parts52':
            ans[m]['from8_origins']=str(Q(ans['old_origins'][m])*Q(all9['origins']))
    return ans

if __name__=='__main__':
    chosen=[(a,k) for k in ('standard','upstream') for a in ('CCO','OOO','CCC','OOC')]
    if '--pilot' in sys.argv:chosen=chosen[:1]
    print(json.dumps({k+'-'+a:case(a,k) for a,k in chosen},indent=1,sort_keys=True))
