"""Exact finite superset of roles admissible to payment, and logical fork obstructions."""
from collections import Counter
from dataclasses import asdict
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
from time import perf_counter
from unittest.mock import patch
import json
import sys

from pysat.solvers import Minisat22,Cadical195
from shared_right import fixed,object_sha,faithful_replay
from fast_ternary import HERE

engine=faithful_replay.search;menus=faithful_replay.menus
readout=sys.modules['readout']
prefix_class=sys.modules['paid_prefix'].PrefixChecks

def clauses(stage):
    return [q for t in stage for q in [[v+1 for v in t],[-v-1 for v in t]]]

def max_kept(n,base,side):
    limit=engine.BOUNDS['paid_parent_per_side_and_panel']
    cap=engine.BOUNDS['raw_parent_per_side_and_panel']
    pc=prefix_class(base);found=[];tried=set();counts=Counter()
    for source_index,k in enumerate(menus.parent_menu(base,side,n),1):
        if k in tried:continue
        if len(tried)>=cap:break
        tried.add(k);roles={f'lower_{i}':(i,None) for i in k.cuts}
        roles.update((f'birth_{i}',(None,i)) for i in k.ancestors)
        if refusal:=pc(base,k.moves,roles):
            counts['literal payer']+=1;continue
        raw=engine.parent_raw(n,base,k)
        if not raw['passes']:
            counts[raw['stage']]+=1;continue
        found.append((source_index,k))
        if len(found)==limit:break
    return found,dict(distinct_examined=len(tried),source_indices=[j for j,k in found],refusals=counts)

def relay(n,base,aa,bb,donors):
    # Map both root histories onto the registered first serial form. All other
    # orders give exactly these clauses up to relabeling disjoint fresh names.
    tape,sides=menus.together((aa,bb),(0,1),n)
    stage=base+menus.laws(tape)
    x,y=(s['output'] for s in sides)
    z=1+max(v for t in stage for v in t)
    encoded=clauses(stage+((x,y,z),))
    with Minisat22(bootstrap_with=encoded) as sat:
        for a,b in donors:
            for word in (1,0,3,2):
                pins=[-a-1,b+1 if word&2 else -b-1,z+1 if word&1 else -z-1]
                if not sat.solve(assumptions=pins):
                    with Cadical195(bootstrap_with=encoded) as chk:
                        assert not chk.solve(assumptions=pins)
                    return [a,b,z,word]
    return None

def main():
    now=perf_counter();bank,shared,spec,_=fixed();n=bank['n'];base=tuple(map(tuple,bank['base']))
    repeated=bank['roles'][4064]['proof'];sources,pins,_=menus.load_case(repeated,n,base)
    assert sources[0].replaced==sources[1].replaced==108
    cached=lru_cache(4096)(readout.exact_table)
    with patch.object(readout,'exact_table',cached):
        A,ma=max_kept(n,base,sources[0]);print('A',ma,round(perf_counter()-now,2),flush=True)
        B,mb=max_kept(n,base,sources[1]);print('B',mb,round(perf_counter()-now,2),flush=True)
    assert len(A)==len(B)==engine.BOUNDS['paid_parent_per_side_and_panel']
    donors=[tuple(v for v in t if v!=108) for t in base if 108 in t]
    local=sorted(set([v for pair in donors for v in pair]+list(pins)))
    all_pairs=sorted(set(donors)) + [p for p in combinations(local,2) if p not in donors]
    ok=[];open_pairs=[];use=Counter()
    for i,(ai,a) in enumerate(A):
        for j,(bj,b) in enumerate(B):
            gap=relay(n,base,a,b,all_pairs)
            if gap:
                ok.append([i,j,*gap]);use[tuple(gap[:2])]+=1
            else:open_pairs.append([i,j])
        print('row',i,'denied',len(ok),'open',len(open_pairs),round(perf_counter()-now,2),flush=True)
    out=dict(source=spec,common_signed_rows=shared,physical_third=4064,role_sha256=object_sha(repeated),base_sha256=bank['base_sha256'],
             stops=[ma,mb],rooted_source_ids=[sources[0].replaced,sources[1].replaced],possible_physical_parent_tapes=[[asdict(p) for _,p in q] for q in [A,B]],
             tested_original_pairs=all_pairs,independent_missing_complement_representatives=ok,unresolved_pairs=open_pairs,
             hinges={str(y):v for y,v in use.items()},seconds=round(perf_counter()-now,3))
    (HERE/'right_menu.json').write_text(json.dumps(out,indent=2)+'\n')
    print('TOTAL',len(ok),len(open_pairs),use,round(perf_counter()-now,2),flush=True)

if __name__=='__main__':main()
