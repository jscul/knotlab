"""Actual projected missing words vs the ordinary living-group control."""
from itertools import permutations,product
from fractions import Fraction as Q
from pathlib import Path
import json,sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import law,parts,birth,ordinary,products

starts=(27,33,39,45)
issues=(51,57,63,69)
initial=[(1,2),(3,9),(4,10),(5,11),(6,12),(15,21),(16,22)]


def outside(path,selected):
    p=list(path)
    for s in selected:
        y=17 if len(p)==11 else 9+6*(len(p)-1)
        p.append((s,y))
    return p


def history(order):
    h=initial+[(starts[i],starts[i]+1) for i in order]
    return outside(h,[a+j for a in starts for j in [2,3]])


def step(groups,links,p,new):
    # Only these histories are tested. Cohort numbers implement the partition
    # into living siblings. A link refers to those groups, not to their ages.
    gs,t=ordinary(groups,p,new)
    if not Q(t['named']):
        return gs,links,t
    live=set().union(*gs)
    a,b=map(birth,p)
    links=links.copy()
    def cohort(i):
        return {j for j in live if birth(j)==i}
    def release(sub):
        if sub:
            idx=next(i for i,g in enumerate(gs) if sub<=g)
            assert sub!=gs[idx]
            gs[idx]=gs[idx]-sub
            gs.append(frozenset(sub))
    if a==b and len(cohort(a))==4:
        assert a not in links and a not in links.values()
        links[a]=birth(new)
    else:
        for w in {a,b}:
            old_group=next((i for i,v in links.items() if v==w),None)
            if old_group is not None:
                assert a!=b and old_group not in {a,b}
                del links[old_group]
                if len(cohort(old_group))==2:
                    release(cohort(old_group))
            r=cohort(w)
            if w in links:
                assert a!=b and links[w] not in {a,b}
                if len(r)==1:
                    release(cohort(links.pop(w)))
            elif len(r)==2:
                release(r)
    return gs,links,t


class Replay:
    def __init__(self):
        self.data={(): (law.seed(),[frozenset(range(1,9))],{},[])}
    def run(self,path):
        q=tuple(path)
        if q not in self.data:
            h,gs,links,rows=self.run(path[:-1])
            if not h:
                return h,gs,links,rows
            new=9+6*(len(q)-1)
            p=q[-1]
            u,t=law.step(h,p,new)
            g,l,z=step(gs,links,p,new)
            assert t==z and set(p)<=set(law.labels(h))
            t.update(before=sorted(map(len,gs)),suppliers=sorted(map(birth,p)))
            if u:
                g.sort(key=min)
                assert parts(u)==g
            self.data[q]=(u,g,l,rows+[t])
        return self.data[q]


def compact(rows):
    return dict(**products(rows),steps=len(rows),last=rows[-1])


def run(pilot):
    checked={}
    reference=None
    common_prices=None
    signatures=set()
    controls=set()
    for j,order in enumerate(permutations(range(4))):
        if pilot and j: break
        replay=Replay()
        p=history(order)
        h,g,l,rows=replay.run(p)
        assert h and len(l)==4 and len(rows)==19
        summary=[(s['named'],s['origins'],s['offers'],s['before']) for s in rows]
        if reference is None:
            reference=g
            common_prices=summary
            base=rows
        assert g==reference and summary==common_prices
        trial={}
        signature=[]
        for i,u in enumerate(issues):
            for k,a in enumerate(starts):
                suffix=outside(p,[u,a+4])
                v,_,_,t=replay.run(suffix)
                assert len(t)==21 and bool(v)==(order[i]!=k)
                signature.append(int(bool(v)))
                trial[str(i)+str(k)]=compact(t)
        signatures.add(tuple(signature))
        active=outside(p,[51,63])
        control,_,pending,t=replay.run(outside(p,issues))
        assert control and len(t)==23 and not pending
        controls.add(control)
        item=dict(tests=trial,discharge=compact(t))
        if set(order[:2])=={0,1}:
            item['pairs']=rows[7:11]
            u,s,_,t=replay.run(active)
            assert u
            item['active']=compact(t)
            item['after']=[sorted(b) for b in s]
            for label,path in [('joint',active+[(37,49)]),('singles',outside(active,[37,49]))]:
                v,_,_,t=replay.run(path)
                assert bool(v)==(order==(0,1,2,3))
                item[label]=compact(t)
                item[label]['probes']=t[len(active):]
        checked[''.join(map(str,order))]=item
        law.menu.cache_clear()
        law.pay.cache_clear()
        law.common.cache_clear()
        law.differs_once.cache_clear()
        law.fixes.cache_clear()
        law.intersect.cache_clear()
    assert len(controls)==1 and len(signatures)==len(checked)
    return dict(common=base,ready=compact(base),active_parts=[sorted(z) for z in reference],
                distinct_signatures=len(signatures),after_discharge=len(controls),orders=checked)


if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),sort_keys=True,separators=(',',':')))
