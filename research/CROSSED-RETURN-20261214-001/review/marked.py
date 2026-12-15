"""Independent incidence-based comparison of newest-six choices on one unmarked state."""

import argparse
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import permutations
import json

from links import offered,parts,payment_price,row,where


class Schedule:
    def __init__(self,k):
        self.slot=0
        self.prefix=[]
        self.pending=[]
        self.spares=[]
        self.bodies=[]
        full = [tuple(range(3,9)),self.issue((1,2))]
        for i in range(k-2):
            a,b,*full=full
            full.extend(self.issue((u,v)) for u,v in zip(a[:3],b[:3]))
        self.full=full

    def issue(self,p,pending=False):
        r=row(self.slot,tuple(p))
        self.slot+=1
        (self.pending if pending else self.prefix).append(r)
        return r.fresh


def short():
    s=Schedule(5)
    a,b,*pool=s.full
    pool.extend(s.issue((a[j],b[j])) for j in (0,1))
    c,d,*pool=pool
    pool.append(s.issue((c[0],d[0])))
    six,b1,b2,spare=pool
    s.spares=[spare]
    for p in (a[2:4],c[1:3],six[:2],(b1[0],b2[0])):
        s.issue(p,True)
    return s


def scale(k):
    s=Schedule(k)
    for i,q in enumerate(s.full,1):
        u=s.issue(q[:2])
        v=s.issue(q[2:4])
        last=s.issue((u[0],v[0]))
        l,r=u[1:],v[1:]
        body=[]
        for j in range(i):
            a=s.issue((l[0],r[0]))
            body += [l[1:],r[1:]]
            l,r=last[1:],a[1:]
            last=s.issue((last[0],a[0]),j+1==i)
        s.bodies.append([*body,l,r,last])
    return s


def complete(s,all_orders):
    tape=()
    cost=Fraction(1)
    for r in s.prefix:
        p=(r.x,r.y)
        assert offered(tape,p)=="yes"
        cost*=payment_price(tape,p)
        tape+=(r,)
    out=[]
    end=None
    count=0
    pending=tuple(s.pending)
    choices=(permutations(pending) if all_orders else
             (tuple(x for x in pending if x!=r)+(r,) for r in pending))
    for order in choices:
        t=tape
        w=cost
        for r in order:
            p=(r.x,r.y)
            assert offered(t,p)=="yes"
            w*=payment_price(t,p)
            t+=(r,)
        if end is None:
            end=t
        assert set(parts(t))==set(parts(end))
        count+=1
        out.append(w)
    return end,{"orders":count,"minimum_price":str(min(out)),"maximum_price":str(max(out))}


def prices(tape,last,depth):
    acc=defaultdict(Counter)

    def visit(t,marker,d,weight):
        old=where(t,marker[0])
        assert set(marker)<=old
        groups=defaultdict(list)
        for n in sorted(old-set(marker)):
            groups[0 if n<=8 else (n-9)//6+1].append(n)
        for g in groups.values():
            p=(marker[0],g[0])
            r=row(len(t),p)
            nxt=t+(r,)
            separated=sum(bool(old & part) for part in parts(nxt))>=2
            w=weight*6*len(g)*payment_price(t,p)
            acc[d]["service"]+=w
            if separated:
                acc[d]["loss"]+=w
            elif d<depth:
                visit(nxt,r.fresh,d+1,w)
    visit(tape,last,1,Fraction(1))
    return {str(d):{k:str(a) for k,a in c.items()} for d,c in acc.items()}


def run(pilot):
    s=short()
    end,details=complete(s,True)
    details["profiles"]=[prices(end,r.fresh,2 if pilot else 3) for r in s.pending]
    ref=prices(end,s.spares[0],2 if pilot else 3)
    assert details["profiles"][-1]==ref
    output={"finite":details}
    for k in ((3,) if pilot else (3,4,5)):
        s=scale(k)
        end,detail=complete(s,k<=4)
        n=sum(map(len,parts(end)))
        assert len(parts(end))==1 and n==4*k*k+28*k-12
        items=[]
        for i,(group,body_groups) in enumerate(zip(s.pending,s.bodies),1):
            last=group.fresh
            b={p for g in body_groups for p in g}
            first_loss=[]
            old=parts(end)[0]
            # Compare every individual older partner for a representative new slot.
            for z in sorted(old-set(last)):
                r=row(len(end),(last[0],z))
                next_parts=parts(end+(r,))
                loses=sum(bool(old & p) for p in next_parts)>=2
                assert loses==(z not in b)
                first_loss.append(loses)
            prof=prices(end,last,2)
            P=Fraction(12,n*(n-1))
            assert P*(n-6)==Fraction(prof["1"]["service"])
            assert P*(n-len(b))==Fraction(prof["1"]["loss"])
            # A size-four partner creates a susceptible triple. Every other permitted
            # partner is in a five and creates a four.
            later=Fraction(12,(n+4)*(n+3))
            S=sum(len(g)*(len(b)-6+(1 if len(g)==4 else 4)) for g in body_groups if g!=last)
            assert Fraction(prof["2"]["service"])-Fraction(prof["2"]["loss"])==P*later*S
            items.append({"body":len(b),"surviving_partners":len(b)-6,"two":prof})
        output[str(k)]={**detail,"N":n,"cells":items}
    return output


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--pilot",action="store_true")
    print(json.dumps(run(p.parse_args().pilot),indent=2))
