"""Read physical rows for the archived redundancy certificate and all of its attachments."""
from itertools import combinations, product
import json
from time import perf_counter
import sys

from pysat.solvers import Cadical195
from check import C, HERE, cover, fingerprint, holders, read


def clauses(rows):
    return [[s*(v+1) for v in row] for row in rows for s in (1,-1)]


def check_route(start, additions):
    rows=list(start)
    width=1+max(max(row) for row in start)
    old=fresh=0
    with Cadical195(bootstrap_with=clauses(rows)) as native:
        for row in additions:
            assert row not in rows and any(p in holders(rows) for p in combinations(row,2))
            if max(row)==width:
                fresh+=1; width+=1
            else:
                assert max(row)<width
                old+=1
                assert all(native.solve(assumptions=[s*(v+1) for v in row]) for s in (1,-1))
            for cl in clauses([row]):
                native.add_clause(cl)
            rows.append(row)
    result=cover(rows)
    return fresh,old,result["direct_incident_or_open_triples"]


def attached(start, iface, local):
    rename=dict(zip((0,2,3), iface))
    v=1+max(max(t) for t in start)
    out=[]
    for row in local:
        new=set(row)-rename.keys()
        assert len(new)<=1
        if new:
            x,=new; rename[x]=v;v+=1
        out.append(tuple(sorted(rename[x] for x in row)))
    return out


def main(pilot):
    start=list(map(tuple,read(C/"module.json")["source_module"]["base"]))
    path=HERE.parent/"redundancy/attachment.json"
    r=read(path); order=r["rerooted_order"]
    classifications=[CounterType() for _ in start]
    for trial in r["single_template_attachment_six_possible_orientations"][:1 if pilot else None]:
        idx=trial["original_index"]
        for entry in trial["identifications"]:
            extra=attached(start,entry["interface_order"],order)
            if entry["faithful"]:
                fresh,old,_=check_route(start,extra)
                assert fresh==7 and old==5
                classifications[idx].admitted+=1
            else:
                cert=entry["certificate"]; q=tuple(sorted(cert["physical_names"]))
                assert q not in start+extra or len(set(cert["physical_word"]))>1
                with Cadical195(bootstrap_with=clauses(start+extra)) as solver:
                    assert not solver.solve(assumptions=[(z+1)*(2*s-1) for z,s in zip(cert["physical_names"],cert["physical_word"])])
                classifications[idx].refused+=1
    if pilot:
        return {"pilot":True,"classified":sum(x.admitted+x.refused for x in classifications)}
    assert all(x.admitted+x.refused==6 for x in classifications)
    admitted=sum(x.admitted for x in classifications)
    assert (admitted,sum(x.admitted>0 for x in classifications))==(76,28)
    route=[]
    for entry in r["cumulative"]["attachments"]:
        if entry["status"]=="added":
            actions=entry["twelve_paid_writes"]
            for a in actions:
                assert tuple(a["payer"]) in holders(start+route)
                route.append(tuple(a["row"]))
    fresh,old,tests=check_route(start,route)
    assert (fresh,old)==(196,140)
    status=[]
    for i,row in enumerate(start):
        checks=[]
        for others in (route,start[:i]+start[i+1:]+route):
            with Cadical195(bootstrap_with=clauses(others)) as board:
                signs=[board.solve(assumptions=[s*(v+1) for v in row]) for s in (1,-1)]
            assert signs[0]==signs[1]
            checks.append(not signs[0])
        assert checks==[r["cumulative"]["semantic_upper_alone"][i]["upper_alone_implies_row"],
                        r["cumulative"]["individual_origin_omissions"][i]["redundant"]]
        status.append(checks)
    return {"source_sha256":fingerprint(path),"orientations_checked":324,"admitted":admitted,
            "eligible_originals":28,"cumulative_accepted_writes":len(route),"fresh":fresh,"old":old,
            "end_physical_triples":tests,"individually_redundant":sum(x[1] for x in status),
            "upper_alone_implies":sum(x[0] for x in status),"earlier_unselected_join":r["earlier_eligible_joins"]}


class CounterType:
    def __init__(self):
        self.admitted=self.refused=0


if __name__=="__main__":
    t=perf_counter();print(json.dumps(main("--pilot" in sys.argv),indent=2));print(f"{perf_counter()-t:.3f}s",file=sys.stderr)
