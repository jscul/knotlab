"""Stress-test the copying claim on archived strict, gate-passing changed starts."""
import argparse
import json
from collections import Counter
from time import perf_counter

from readings import Stage, PATTERNS, gate, grow
from recount import HERE, OUT, read


def test(pilot):
    rows={}
    for path in sorted([*OUT.glob('near_*.json'),*OUT.glob('layer_*.json')]):
        data=read(path)
        cover=PATTERNS[data['pattern']]
        selected=[]
        for i,r in enumerate(data['rows']):
            tied=r.get('joining kept', r.get('copies tied',0))
            if tied and r['strict'] and r['faithful']:
                selected.append((i,r))
        if not selected: continue
        comparisons=[]
        for i,r in (selected[:1] if pilot else selected):
            knots=tuple(map(tuple,r.get('knots list',r['knots'])))
            made=grow(cover,knots,'copy')
            with Stage(made,3,{1:cover,2:knots}) as s:
                result=s.read(need_sets=False)
                comparisons.append({'row':i, 'top bound':result['top bound'],'knots':len(made),
                                    'knots needed':result['knots needed at the top'],'crossings':result['crossings'],
                                    'strict':result['strict'],'gate if strict':gate(made) if result['strict'] else None})
        rows[path.name]=comparisons
    return rows


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pilot',action='store_true')
    pilot=cli.parse_args().pilot
    t=perf_counter()
    results=test(pilot)
    summary={p:{'tested':len(v),'top bound':sum(r['top bound'] for r in v),'strict':sum(r['strict'] for r in v),
                'strict and gate':sum(bool(r['gate if strict']) for r in v)} for p,v in results.items()}
    answer={'summary':summary,'rows':results,'seconds':round(perf_counter()-t,3)}
    (HERE/('copy_claim_pilot.json' if pilot else 'copy_claim.json')).write_text(json.dumps(answer,indent=1)+'\n')
    print(summary,answer['seconds'])
