"""Price an existing marked catalogue without any global cap on future rewards."""
from pathlib import Path
from fractions import Fraction as F
import sys
from functools import cache
from math import comb
import json

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'review/large'))
from plan import Planner, C, read, scan, opening, subgroups
from score import Prices

def one(entry,gates,p,depth):
    pre=entry.acting
    W=frozenset(entry.paid.output)
    c,rest=opening(entry.children,W)
    groups=pre.transpositions
    plan=Planner(gates,max(pre.names|W)+1,True)
    @cache
    def value(i):
        size,inside,events=plan.nodes[i]
        base=p.base(size,inside)
        if not events:return base
        assert size<36
        assert sum(n for n,_,_ in events)==comb(size-6*inside,2)
        amount=0
        for n,keep,award in events:
            v=sum(value(k) for k in keep)
            if award:
                s,ext=award
                v+=p.cap if s==-1 else min(p.cap,p.initial(s,ext)/p.rho)
            amount+=n*v
        return min(base,F(amount)/(comb(size,2) if inside else (size+8)*(size-1)//2))

    raw=p.initial(c,rest)
    fee=0
    for k in entry.children:
        sub=subgroups(groups,entry.paid,k)
        term=value(plan.plan(k,sub,W,pre,1,depth))
        fee+=term if W<=k.names else term*p.discount(c,len(k.names))
    assert 0<=fee<=raw
    plan.children.cache_clear()
    return [entry.number,c,list(rest),str(max(F(1),fee/p.rho)),depth]

if __name__=='__main__':
    records=read(here.parent/'reaches/discovery.json')['candidates']
    gates={(len(r['prepayment_names']),r['prepayment_missing_count']) for r in records}
    _,book=C.seed()
    p=Prices(here/'prices.txt',None,True)
    indices=[i for i in range(112) if len(records[i]['prepayment_names'])>22]
    if '--pilot' in sys.argv:indices=[4,5]
    result=[]
    for n in indices:
        e=scan.actual_candidate(book.entries[0],records[n])
        assert n==e.number
        result.append(one(e,gates,p,2 if 4<=n<=8 else 1))
    print(json.dumps(result,indent=2))
