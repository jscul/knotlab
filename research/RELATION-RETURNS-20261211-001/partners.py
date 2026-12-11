"""Test swapping the two newly finished signals using the joint earlier observations."""
from itertools import product
from whole import Trace, compare, exclusions, physical, read_knots, selected
from pysat.solvers import Solver
import json
import sys


def check(core,m):
    t=2**m
    tr=Trace(cyclic=core==5).line(m+1,off_branch=True)
    name=tr.name
    x=name(selected(t)[2])
    y=name(('A',2,8))
    h=name(('H',t,0))
    earlier=name(('H',t//2,0))
    order=sorted((k for k in tr.raw if max(k)<=x-2),key=max)
    order.extend(tr.birth[('A',2,8)].knots)
    order.extend(tr.birth[selected(t)[2]].knots)
    # Use chronological names. Every choice is independently checked on unordered knots.
    labels={1:1,2:2}
    history=[]
    for i,(u,v,w) in enumerate(order):
        assert u in labels and v in labels and w not in labels
        labels[w]=i+3
        pair=(labels[u],labels[v])
        if i:
            assert frozenset(pair) in read_knots(history,seed_count=core).pairs
        history.append((*pair,labels[w]))
    r=read_knots(history,seed_count=core)
    assert len(r.assignments)==1
    px,py,ph=labels[x],labels[y],labels[h]
    assert py+2==px
    assert frozenset((ph,px)) in r.pairs
    assert frozenset((ph,py)) not in r.pairs
    old=[tr.a,name(('H',1,0))]
    for n in range(m):
        p=2**n
        g,j,k=selected(p)
        old.append(name(k))
        old.extend(name(('R'+str(g),p+i,(j//p)*(p-i))) for i in (1,2) if i<p)
    prev=[labels[u] for u in [*old,earlier,h]]
    assert len(set(prev+[px,py]))==len(prev)+2
    counts=[0,0]
    with Solver(name='glucose4',bootstrap_with=physical(history)) as solver:
        for w in product(*[(i,-i) for i in prev]):
            results=[solver.solve(assumptions=[*w,sx*px,sy*py])
                     for sx,sy in product((1,-1),repeat=2)]
            assert len(set(results))==1,(w,results)
            counts[int(results[0])]+=1
    assert counts[0] and counts[1]
    return dict(start=core,T=t,knots=len(history),joint_observation=prev,old_admitted=counts[1],
                old_excluded=counts[0],all_four_extensions=counts[1],offered=[ph,px],refused=[ph,py])


if __name__=='__main__':
    m=int(sys.argv[1]) if len(sys.argv)>1 else 4
    print(json.dumps([check(c,k) for c in (5,6) for k in range(2,m+1)],indent=2))
