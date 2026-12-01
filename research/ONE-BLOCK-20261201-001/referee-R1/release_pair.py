"""Check the changed-release witness record, including its ten pairs and needed laws."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver
from recount import read_stage

HERE = Path(__file__).resolve().parent


def exclusions(laws, triple):
    # At most one 1 in each block is precisely the equal 000 reading.
    zero = [[-a-1,-b-1] for block in triple for a,b in combinations(block,2)]
    raw = [[sign*(d+1) for d in law] for law in laws for sign in (1,-1)]
    effective = []
    for i in range(len(laws)):
        with Solver(bootstrap_with=zero+raw[:2*i]+raw[2*i+2:]) as sat:
            if sat.solve():
                effective.append(i)
    with Solver(bootstrap_with=zero+[raw[2*j+s] for j in effective for s in (0,1)]) as sat:
        alone=not sat.solve()
    return effective, alone


def run(pilot):
    start=perf_counter()
    records=json.loads((HERE.parent/'out/hold_witness.json').read_text())
    results={}
    for setting in (['RELEASE'] if pilot else ['RELEASE','HOLD']):
        r=records[setting]
        reading=read_stage(r['stage'])
        rosters=reading['triples']
        pairs=set()
        for a,b in combinations(rosters,2):
            if len(set(a)&set(b))==1 and len(set().union(*a)&set().union(*b))==3:
                pairs.add(tuple(sorted((a,b))))
        witness={}
        supplied=set()
        for e in r['pairs']:
            a,b=[tuple(sorted(map(tuple,e[k]))) for k in ('t1','t2')]
            supplied.add(tuple(sorted((a,b))))
            assert set(a)&set(b)=={tuple(e['X'])}
            for roster,need in ((a,e['N1']),(b,e['N2'])):
                if roster not in witness:
                    witness[roster]=exclusions(r['stage'],roster)
                assert witness[roster][0]==need
        assert supplied==pairs and len(pairs)==r['sign pairs'] and len(rosters)==r['strict triples']
        results[setting]=dict(laws=len(r['stage']), strict=len(rosters), sign=len(pairs),
                              participating_rosters=len(witness),
                              needed_laws_suffice=sum(sufficient for _,sufficient in witness.values()),
                              distribution_of_needed_sizes=dict(Counter(len(laws) for laws,_ in witness.values())))
    return dict(seconds=round(perf_counter()-start,3),conditions=results)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true')
    opt=p.parse_args()
    ans=run(opt.pilot)
    (HERE/('release_pair_pilot.json' if opt.pilot else 'release_pair.json')).write_text(json.dumps(ans,indent=2)+'\n')
    print(ans)
