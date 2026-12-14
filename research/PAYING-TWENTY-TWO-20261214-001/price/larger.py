"""Exact certificate for the remaining sizes, the earlier ledger and the larger marked tables."""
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
    if s<6 or s>22:
        assert (s+8)*u(s)>=s*a(s+4)
    if s>8:
        assert v(s)<=b(s)<=(s-8)*h["C"]
        assert all(b(s)>=b(i)+a(s-i) for i in range(8,s,2))
        if s>22:
            assert comb(s,2)*v(s)>=comb(s-6,2)*b(s+4)
    assert price(h,'F',s)<=u(s) and price(h,'R',s)<=v(s)

def test(items,discounts,offset):
    amounts={}
    for i,((c,ext),item) in enumerate(zip(items["sources"],discounts,strict=True),offset):
        if c+sum(ext)-4<=22:
            continue
        if item is None:
            amounts[i]=opening(h,0,c,ext)/rho
        else:
            k,size,others,fee,depth=item
            assert [i,c,ext]==[k,size,others] and 1<=depth<=2
            amounts[i]=F(fee)
        assert 0<amounts[i]<=h["T"],(i,amounts[i],float(amounts[i]/h["T"]))
    seen=set()
    counts=Counter()
    maxratio={True:0,False:0}
    gates=set()
    for row in items["tables"]:
        s=row["size"]
        if s<=22:
            continue
        if s<=28:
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
            assert budget>=debit,(s,old,row['representative'],float(debit/budget))
            maxratio[bool(old)]=max(maxratio[bool(old)],F(debit,budget))
            counts["protected" if old else "exterior"]+=1
    assert seen==set(amounts)
    print('types',len(seen),'rows',dict(counts),'largest ratios',*maxratio.values())
    return gates
if __name__=='__main__':
    print('ordinary partitions pass')
    book=[None]*112
    for row in read(here/"ledger.json"):
        assert book[row[0]] is None
        book[row[0]]=row
    assert sum(bool(x) for x in book)==106
    g=test(read(prior/"rows.json"),book,0)
    assert g=={(28,k) for k in [98,126,150,152,160,166,206,231,300]}|{(26,253),(24,210),(24,153),(24,110),(24,136),(24,96)}
    middle=read(here.parents[1]/'AFTER-TWENTY-20261214-001'/'ranks/remaining.json')['rows']
    assert test(middle,[None]*9,124)=={(24,60),(24,136)}

# Check the filters in three.cpp against the whole paid-pair distributions.
    earlier=read(prior/'rows.json')
    seen=set()
    for row in earlier['tables']+middle['tables']:
        if row['size']!=24:continue
        hist=Counter()
        for _,__,parts,n in row['exterior']:
            hist[tuple(sorted(parts))]+=n
        if hist[(28,)]==96:
            assert hist=={(28,):96,(6,22):144,(12,16):36}
            seen.add(96)
        if hist[(28,)]==60:
            assert hist=={(28,):60,(6,6,16):216}
            seen.add(60)
    assert seen=={60,96}
    more=read(here/'more.json')
    assert len(more['sources'])==16 and len(more["tables"])==4
    assert {sum(n for i,w,p,n in t["exterior"] if len(p)==1) for t in more["tables"]}=={105,121}

    # All sixteen new prices use the actual continuations at 26. Include
    # the third further service for two marks. No named deadline rebate here.
    folder=here.parent/'review/large'
    sys.path.insert(0,str(folder))
    from score import Prices
    scorer=Prices(here/'prices.txt',None,False)
    table_names=['134','139','142-extra','146']
    ext=[scorer.table(read(folder/(k+'.json'))) for k in table_names]
    assert sorted(k for t in ext for k in t['prices'])==list(range(134,150))
    assert [len(t["rows"]) for t in ext]==[4,5,4,4]
    assert all(F(r['ratio'])<=1 for t in ext for r in t['rows'])
    print('additional 16 types and 17 accounts pass. Largest ratio',max(F(r['ratio']) for t in ext for r in t['rows']))
