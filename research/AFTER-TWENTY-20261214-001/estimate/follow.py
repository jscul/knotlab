"""Two further actual services in each daughter of the new twenty-two."""
import sys,json
from fractions import Fraction as F
from math import comb
from larger import here,h,v,u,rho,read,opening
from rows import C
roster=read(here.parent/'reached'/'reachable.json')
gates={(len(item['prepayment_names']),item['prepayment_missing_count']) for item in roster['candidates']}
gates.add((24,5289216))
_,seed=C.seed()
factors=seed.entries[0].children
for step in roster['candidates'][124]['correspondence'][:-1]:
    r=C.R.step('entry',step['paid'],step['issued'][0])
    p=next(x for x in factors if set(r.pair)<=x.names)
    factors=tuple(x for x in factors if x is not p)+C.split(p.advance(r))
pre=next(x for x in factors if len(x.names)==22)
assert pre.count==1275840
initial=roster['candidates'][124]['correspondence'][-1]['issued'][0]
def groups(table,old,other=()):
    parts={}
    for group in table.transpositions:
        for x in group:
            if x in old:continue
            ident=(group,next(i for i,g in enumerate(other) if x in g) if other else ())
            parts.setdefault(ident,[]).append(x)
    return C.orbits(table.projected(table.names-set(old)) if set(old)&table.names else table,list(parts.values()))
def account(n,inside):return v(n) if inside else u(n)
def record(children,old):
    w=next((len(x.names) for x in children if old and set(old)<=x.names),0)
    sizes=[len(x.names) for x in children]
    if w:sizes.remove(w)
    return w,sizes

def later(table,W,issuer=None,depth=1):
    s=len(table.names)
    inside=bool(set(W)&table.names)
    assert not inside or set(W)<=table.names
    if inside and s<=8:return F(0)
    bill=F(0); total=0
    for pair,m in groups(table,W,issuer.transpositions if issuer else ()):
        total+=m
        row=C.R.step("later",pair,initial+6*(2-depth))
        children=C.split(table.advance(row))
        w,sizes=record(children,W)
        val=0 if w==6 else v(w)+sum(map(u,sizes))
        if w!=6 and depth:
            val=sum(later(x,W,depth=depth-1) for x in children)
        if len(children)>1 and (s<=20 or (s,table.count) in gates):
            watches=[p for p in C.birth_loss(table,row,children) if set(p).isdisjoint(W)]
            if watches and issuer is not None:
                alt=issuer.advance(row)
                watches=alt and any(issuer.offers(p) and alt.offers(p) for p in watches)
            if watches:
                c,ext=record(children,row.output)
                val+=min(h['T'],opening(h,0,c,ext)/rho) if s<=20 else h['T']
        bill+=m*val
    assert total==comb(s-6*inside,2)
    return min(account(s,inside),F(bill,comb(s,2) if inside else (s+8)*(s-1)//2))

def next_row(W,depth):
    budget=v(22)*231 if W else u(22)*315
    account_sum=F(0); total=0
    events=[]
    for pair,m in groups(pre,W):
        total+=m
        row=C.R.step('test',pair,initial)
        children=C.split(pre.advance(row))
        w,ext=record(children,W)
        cnt=0 if w==6 else sum(later(x,W,depth=depth) for x in children)
        award=F(0)
        if any(set(p).isdisjoint(W) for p in C.birth_loss(pre,row,children)):
            c,others=record(children,row.output)
            for x in children:
                y=later(x,row.output,pre,depth)
                s=len(x.names)
                if set(row.output).isdisjoint(x.names) and c>8:
                    y*=1-F(4*c-34,(c-1)*(s+c))
                award+=y
            award/=rho
            assert award<=h['T']
        events.append([pair,m,w,ext,cnt,award])
        account_sum+=m*(cnt+award)
    assert total==comb(16 if W else 22,2)
    return dict(earlier=sorted(W),events=events,debit=account_sum,budget=budget,ratio=account_sum/budget)
if __name__=='__main__':
    old=[set()]+[set(g) for g in pre.transpositions if len(g)==6]
    if '--pilot' in sys.argv:old=old[:1]
    assert len(old)==4 or '--pilot' in sys.argv
    depth=int('--one' not in sys.argv)
    result=[next_row(w,depth) for w in old]
    if depth:assert all(x["debit"]<=x["budget"] for x in result)
    print(json.dumps(result,indent=2,default=str))
