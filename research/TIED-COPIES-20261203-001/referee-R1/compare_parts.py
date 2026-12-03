"""Compare pool support and copy completeness on the replayed positive samples."""
from collections import Counter
from time import perf_counter
import argparse
import json

from recount import HERE, OUT, P6, children, read


def compare(pilot):
    copies = {p: children([p], P6) for p in P6}
    fixed = [set.union(*(v for p,v in copies.items() if p[0]==i)) for i in range(3)]
    eligible=Counter()
    by_size=Counter()
    examples=[]
    member=None
    stage_sets=set()
    observed=read(HERE/'samples.json')['copy readings']
    for file, raw in observed.items():
        rows=read(OUT/file)['rows']
        portion=list(raw.items())[:1] if pilot else raw.items()
        for index, names in portion:
            knots=frozenset(map(tuple,rows[int(index)]['knots list']))
            stage_sets.add(knots)
            allowed=[]
            for i,pair in enumerate(fixed):
                if pair<=knots and all(a//3!=i and b//3!=i+3 for a,b,c in knots-pair):
                    allowed.append(i)
            eligible[str(allowed)]+=1
            if 2 in allowed and member is None:
                member=[file,int(index),rows[int(index)]['groups']]
            for p,ks in copies.items():
                if str(p) in names:
                    n=len(ks&knots)
                    by_size[n]+=1
                    if n!=6:
                        examples.append([file,int(index),p,n])
    return {'compatible first-pair choices for the frozen pair':dict(eligible),
            'actual mixed-pool fixed pair index':2,
            'strict joined member in the actual mixed pool':member,
            'unrestricted copies by number of original knots kept':dict(by_size),
            'unrestricted incomplete copies':examples, 'distinct exact knot sets':len(stage_sets)}


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pilot',action='store_true')
    pilot=cli.parse_args().pilot
    t=perf_counter(); result=compare(pilot)
    result['seconds']=round(perf_counter()-t,4)
    (HERE/('compare_parts_pilot.json' if pilot else 'compare_parts.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result['seconds'])
