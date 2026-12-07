"""Reconstruct the distant switch on the archived ready lower with a different order of births."""
from itertools import combinations
import json
from time import perf_counter

from check import C, cover, holders, read
from retained import board, pins


def tested(radius):
    base=list(map(tuple,read(C/'module.json')['source_module']['base']))
    t=2*radius+3
    terminal=4*radius+8
    def bridge(i,c,forward):
        return tuple(3*(i+int((k==c)==forward))+k for k in range(3))
    def row(i,c,forward):
        return tuple(sorted(bridge(i,c,forward)))
    slots={row(i,c,f) for i in range(terminal)
           for c in range(3) for f in (True,False)
           if i!=t or (f and c!=2) or (not f and c==2)}
    mapping={0:4,1:33}
    stage=base[:]
    def physical(raw):
        return tuple(sorted(mapping[k] for k in raw))
    def child(tr,require_old=False):
        p=[mapping[k] for k in tr if k in mapping]
        h=holders(stage)
        assert any(tuple(sorted(v)) in h for v in combinations(p,2))
        if require_old:assert len(p)==3
        if len(p)==2:
            new,=set(tr)-mapping.keys()
            mapping[new]=len(base_names)+len(mapping)-2
        law=physical(tr)
        assert law not in stage
        if len(p)==3:
            with board(stage) as before:
                assert before.solve(assumptions=pins(law,'000'))
        stage.append(law)
        return len(p)==3
    base_names={v for r in base for v in r}
    moves=old=0
    while slots:
        h=holders(stage)
        chosen=next(tr for tr in sorted(slots)
                    if any(u in mapping and v in mapping and tuple(sorted((mapping[u],mapping[v]))) in h
                           for u,v in combinations(tr,2)))
        old+=child(chosen);slots.remove(chosen);moves+=1
    q=(0,4,3*terminal+2);d=row(t,2,True);target=(0,1,3*terminal+2)
    old+=child(q,True);moves+=1
    d=physical(d);req=physical(target);x0=physical((0,1,2))
    st=stage+[req];sd=stage+[d];std=sd+[req]
    def neighbourhood(rows,reach):
        named=set(req)
        for _ in range(reach):
            last=named.copy()
            named.update(k for law in rows if last.intersection(law) for k in law)
        return named,{r for r in rows if set(r)<=named}
    assert neighbourhood(stage,radius)==neighbourhood(sd,radius)
    assert all(tuple(sorted(p)) in holders(stage) for p in [(4,33),tuple(mapping[k] for k in (3*t,3*t+1))])
    for rows in [stage,sd]:
        with board(rows) as before:
            assert before.solve(assumptions=pins(req,'000'))
    steps=next(h for h in range(terminal) if neighbourhood(stage,h)[0]&set(d))
    terminal_checks=[]
    for rows in [st,sd]:
        terminal_checks.append(cover(rows)['direct_incident_or_open_triples'])
    with board(std) as failed:
        assert not failed.solve(assumptions=pins(x0,'000'))
        assert not failed.solve(assumptions=pins(x0,'111'))
    assert x0 not in std
    return dict(radius=radius,lower=len(base_names),prefix_writes=moves,old_prebirths_with_both_constant_words=old,
                distant_write=d,marked_offer=req,distance_to_change=steps,prior_accepted_ternary_covers=terminal_checks,
                missing_on_retained_test=[x0,'000','111'])


if __name__=='__main__':
    t=perf_counter()
    print(json.dumps([tested(r) for r in [0,1]],indent=2))
    import sys
    print(f'{perf_counter()-t:.3f}s',file=sys.stderr)
