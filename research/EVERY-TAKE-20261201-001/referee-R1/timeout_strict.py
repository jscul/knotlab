"""Recover structural readings for difficult departures without reconstructing deletion counts."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
from time import monotonic
from timeout_reads import planned
from replay_growth import grow
from lower import exclusions, indices, named, sign_counts
from crossing import stage_crossings

def strict_cross(rows,reverse=False,progress=False):
    labels=sorted({x for law in rows for x in law},reverse=reverse)
    ren={x:i for i,x in enumerate(labels)}
    rules=[tuple(ren[x] for x in law) for law in rows]
    start=monotonic()
    c,stats=exclusions(rules,len(labels),deletion=False)
    d0=monotonic()-start
    if progress: print('candidate rosters',len(c),'seconds',round(d0,2),flush=True)
    if c:
        strict,*_=named(len(labels),rules,c,False,infer_needed=False)
    else:
        strict=[]
    d1=monotonic()-start
    blocks={b:tuple(sorted(labels[j] for j in indices(b))) for row in strict for b in row}
    triples=[[blocks[b] for b in row] for row in strict]
    result=stage_crossings(triples)
    return dict(distinctions=len(labels),
                descending_names=reverse,triples=len(triples),sign_pairs=result['sign_pairs'],
                most_through_sign=result['max_through_sign'],binding=result['binding_sets'],
                disjoint_sign_pairs=result['disjoint_sign_block_pairs'],four_without_sign=result['four_without_sign'],
                seconds_projection=round(d0,3),seconds_lower=round(d1,3),seconds=round(monotonic()-start,3))

if __name__=='__main__':
    p=ArgumentParser(description=__doc__); p.add_argument('--case',type=int,required=True);p.add_argument('--out',type=Path)
    p.add_argument('--reverse',action='store_true');a=p.parse_args()
    print('process',os.getpid(),flush=True)
    r=planned()[a.case]
    st=grow(r['start'],mode='DEV',deviation=tuple(r['deviation'])).stages[12]
    s=dict(start=r['start'],history=r['history'],deviation=r['deviation'],**strict_cross(st.rows,a.reverse,True))
    print(json.dumps(s),flush=True)
    if a.out:a.out.write_text(json.dumps(s,indent=2)+'\n')
