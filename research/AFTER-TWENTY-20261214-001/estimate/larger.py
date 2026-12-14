"""Exact certificate for the remaining sizes, the earlier ledger and the three new tables."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
from collections import Counter
import sys

here=Path(__file__).resolve().parent
prior=here.parents[1]/"OFFERED-RETURNS-20261214-001"/"checks"
sys.path.insert(0,str(prior))
from bill import opening,read,price
h={k:int(v) for k,v in (s.split() for s in (here/"prices.txt").read_text().splitlines())}
rho=F(h["rho"],1000)
assert min(h.values())>0 and rho==F(999,1000)
u=lambda q:price(h,"U",q)
v=lambda q:price(h,"V",q)
a=lambda q:h[f"A{q}"] if q<36 else h["C"]*q
b=lambda q:h[f"B{q}"] if 8<q<36 else h["C"]*(q-8)
for s in range(2,36,2):
    assert u(s)<=a(s)<=s*h["C"]
    assert all(a(s)>=a(i)+a(s-i) for i in range(2,s,2))
    if s<6 or s>20:
        assert (s+8)*u(s)>=s*a(s+4)
    if s>8:
        assert v(s)<=b(s)<=(s-8)*h["C"]
        assert all(b(s)>=b(i)+a(s-i) for i in range(8,s,2))
        if s>20:
            assert comb(s,2)*v(s)>=comb(s-6,2)*b(s+4)
    assert price(h,'F',s)<=u(s) and price(h,'R',s)<=v(s)

def test(items,discounts,offset,follow=None):
    amounts={}
    for i,((c,ext),item) in enumerate(zip(items["sources"],discounts,strict=True),offset):
        if c+sum(ext)-4<=20:
            continue
        if item is None or item["bound"] is None:
            d=opening(h,0,c,ext)
            assert d<=rho*h["T"],(i,c,ext,float(d/(rho*h["T"])))
            amounts[i]=d/rho
        else:
            assert item['type']==i
            amounts[i]=min(opening(h,0,c,ext),F(item["bound"])*h["T"])/rho
        assert 0<amounts[i]<=h["T"]
    seen=set()
    counts=Counter()
    maxratio={True:0,False:0}
    gates=set()
    for row in items["tables"]:
        s=row["size"]
        if s<=20:
            continue
        if s<=24:
            gates.add((s,sum(n for _,__,e,n in row["exterior"] if len(e)==1)))
        for old,events in [([],row["exterior"]),*row["old"]]:
            assert sum(e[-1] for e in events)==comb(s-len(old),2)
            debit=0
            for target,c,ext,n in events:
                assert c+sum(ext)==s+4 and bool(c)==bool(old)
                if target>=0:
                    seen.add(target)
                added=amounts[target] if target>=0 and not (c==6 and len(ext)==1) else 0
                debit+=n*(added+(0 if c==6 else v(c)+sum(map(u,ext))))
            budget=comb(s,2)*v(s) if old else (s+8)*(s-1)*u(s)//2
            if follow is not None and row['representative']==124:
                trial=follow.pop(tuple(sorted(old)))
                assert trial["budget"]==budget and sum(r[1] for r in trial["events"])==comb(s-len(old),2)
                assert F(trial["debit"])==sum(n*(F(w)+F(p)) for pair,n,c,e,w,p in trial["events"])
                print('22 receipt',old,'initial',F(debit,budget),'sharper',F(trial['debit'])/budget)
                debit=F(trial["debit"])
            assert budget>=debit,(s,old,row['representative'],float(debit/budget))
            maxratio[bool(old)]=max(maxratio[bool(old)],F(debit,budget))
            counts["protected" if old else "exterior"]+=1
    assert seen==set(amounts)
    print('types',len(seen),'rows',dict(counts),'largest ratios',*maxratio.values())
    return gates
if __name__=='__main__':
    print('ordinary partitions pass')
    g=test(read(prior/"rows.json"),read(prior/"price.json"),0)
    assert g=={(22,171),(24,210),(24,153),(24,110),(24,136),(24,96)}
    assert test(read(here/"additional.json"),[None]*3,124)=={(22,75),(24,60),(24,136)}
    extra=read(here.parent/'ranks'/'remaining.json')['rows']
    follow={tuple(x["earlier"]):x for x in read(here/'follow.json')}
    assert len(follow)==4
    assert test(extra,[None]*9,124,follow)=={(22,75),(24,60),(24,136)}
    assert not follow
