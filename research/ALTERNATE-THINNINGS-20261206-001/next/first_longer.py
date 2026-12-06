"""First longer missing-word certificate on a still-unresolved branch, without new growth."""
from itertools import product
from pathlib import Path
import gzip
import json
import time

from pysat.solvers import Minisat22

from check import HERE, SCOPE, ROOT, prior_frame, written_inside
from two_knots import load

def final_branch(node, omitted):
    if 'stop' in node:
        return (node['stop'],omitted)
    if 'branches' in node:
        for r,sub in zip(node['conflict'][:2],node['branches']):
            found=final_branch(sub,omitted|{r})
            if found:
                return found
    return None


def find_word(raw, active, axes):
    guard = lambda idx: 90+idx
    cnf=[[-guard(i),*(sig*(x+1) for x in raw[i-1])] for i in active for sig in (-1,1)]
    with Minisat22(bootstrap_with=cnf) as board:
        for index in range(min(1024,1<<(len(axes)-1))):
            g=index^(index>>1)
            w=[(x, (g>>j)&1) for j,x in enumerate(reversed(axes))]
            pins=[(x+1)*(1 if b else -1) for x,b in w]
            if board.solve(assumptions=[*(guard(i) for i in active),*pins]):
                continue
            core=board.get_core()
            support=sorted(l-90 for l in core if l>90)
            pins=sorted([l for l in core if abs(l)<=81],key=abs)
            for cut in support[:]:
                q=[i for i in support if i!=cut]
                if not board.solve(assumptions=[*(guard(i) for i in q),*pins]):
                    support=q
            for literal in pins[:]:
                q=[l for l in pins if l!=literal]
                if not board.solve(assumptions=[*(guard(i) for i in support),*q]):
                    pins=q
            assert len(support)>2 and len(pins)>0
            # Validate both signs with the stated rows alone; each omitted knot reopens the same word.
            literal_claims=[]
            for cut in [None]+support:
                stay=[raw[i-1] for i in support if i!=cut]
                with Minisat22(bootstrap_with=[[sig*(x+1) for x in row] for row in stay for sig in (-1,1)]) as check:
                    for flip in (1,-1):
                        f=[flip*l for l in pins]
                        assert check.solve(assumptions=f) == (cut is not None)
                        if cut is not None:
                            state={l-1 for l in check.get_model() if l>0}
                            assert all(len(set(s)&state) in (1,2) for s in stay)
                    if cut is not None:
                        literal_claims.append(cut)
            return dict(ordinal=index+1,support=support,raw_rows=[raw[i-1] for i in support],
                        pins=[(abs(l)-1,int(l>0)) for l in pins],both_signs_verified=True,
                        individual_omissions_reopen_both_signs=literal_claims)
    return None


def main():
    frame=prior_frame()
    cases={c.structural_rank:c for c in frame.residual}
    input_rows=load(HERE/'two_knots.json.gz')['rows']
    seen=[]; found=None; start=time.monotonic()
    for item in input_rows:
        if item['already_excluded_with_its_sources'] or item['original']['proved'] or item['same_sources']['proved']:
            continue
        c=cases[item['eligible_rank']]
        stop,omit=final_branch(item['same_sources']['tree'],written_inside(frame.raw,set(c.physical_axes)))
        if stop!='no_remaining_two_knot_certificate':
            continue
        active=[i for i in range(1,len(frame.raw)+1) if i not in omit]
        result=find_word(frame.raw,active,c.physical_axes)
        seen.append(c.structural_rank)
        if result:
            found=dict(rank=c.structural_rank,raw_rows_for_this_relaxation=len(active),
                       omitted_raw_positions=sorted(omit),physical_axes=c.physical_axes,certificate=result)
            break
    report=dict(enrollment='Inherited order of the seventeen unresolved physical cases with a branch free of one- and two-knot exclusions. At most 1024 signed original words on each; stop at the first longer certificate.',seen=seen,found=found,elapsed_s=time.monotonic()-start)
    (HERE/'first_longer.json').write_text(json.dumps(report,indent=2)+'\n')
    print(seen,found and found['certificate'],round(report['elapsed_s'],4))
if __name__=='__main__':
    main()
