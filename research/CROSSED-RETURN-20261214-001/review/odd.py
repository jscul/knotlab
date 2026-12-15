"""Force the odd entrance by two disjoint tests on a physical richer source."""

from fractions import Fraction
import json

from links import Cut, follow, offered, row, support, template, where


def run(rich):
    start,steps,watches,rivals,ids=template(False)
    q=ids["q"]
    before=next(i for i,r in enumerate(steps) if r[0]=="one")
    _,t=follow(start,steps[:before],watches,{"incoming":rivals["incoming"]} if rich else {})
    index=start.slot+before
    log=[]
    def take(pair):
        nonlocal t,index
        p=tuple(pair)
        answer=offered(t,p)
        log.append([p,answer])
        if answer!="yes":
            raise ValueError(answer)
        r=row(index,p)
        t=t+(r,)
        index+=1
        return r.fresh
    def demand(a):
        u=take(a[:2])
        c=take((a[2],u[0]))
        w=take((a[3],c[0]))
        v=take(a[4:])
        take((w[0],v[0]))
    try:
        a,b=take(q[:2]),take(q[2:4])
        demand(a)
        demand(b)
    except ValueError:
        assert not rich and len(log)==12
        return {"paid_or_refused":log}
    assert rich and len(log)==12
    assert where(t,q[4])==frozenset(q[4:])
    child=take(q[4:])
    assert where(t,child[0])==frozenset(child)
    assert support(Cut(t,index,Fraction(1)),child)=={0}
    return {"paid_or_refused":log,"final_older_pair":q[4:],"even_child":child}


if __name__=="__main__":
    print(json.dumps({"even":run(False),"richer":run(True)},indent=2))
