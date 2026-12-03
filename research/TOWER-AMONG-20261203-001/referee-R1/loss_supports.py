"""Find named subsets of the outside knots sufficient for sampled growth losses."""
import argparse
import json
import time
from functools import lru_cache
from itertools import combinations, islice
from pathlib import Path
from pysat.solvers import Solver

from joint_censuses import COPY, UP, rows
from reader import digits, gate, neighborhoods, embed

HERE = Path(__file__).resolve().parent


def stops_one(h):
    n = 3**h
    return {embed(h, (g*n+i, 2*n+a, 2*n+b))
            for i,members in enumerate(neighborhoods(h)) for a,b in combinations(members,2)
            if all(x!=y for x,y in zip(digits(a,h),digits(b,h))) for g in (0,1)}


@lru_cache(maxsize=None)
def direct(added):
    return gate(UP+tuple(added))


def support(outside):
    # Check each one of the six separately recovered jointly lost pairs first.
    full = direct(outside)
    assert not full.kept
    # A missing mixed word persists under adding laws, so every minimal cause
    # of the same missing word is sufficient to prevent this layer from passing.
    if not full.other_bonds:
        return None
    s = Solver()
    for t in UP:
        s.add_clause([x+1 for x in t])
        s.add_clause([-x-1 for x in t])
    sel = max(max(t) for t in outside) + 2
    for j,t in enumerate(outside,sel):
        s.add_clause([-j]+[x+1 for x in t])
        s.add_clause([-j]+[-x-1 for x in t])
    try:
        for count in range(1,4):
            for ids in combinations(range(len(outside)),count):
                ts = tuple(outside[i] for i in ids)
                for word in full.other_bonds:
                    pins = [x+1 if v else -x-1 for x,v in word]
                    if not s.solve(assumptions=pins+[sel+i for i in ids]):
                        if direct(ts).kept:
                            continue
                        return {'knots':ts,'missing':word,
                                'proper_subsets_pass':all(direct(tuple(ts[i] for i in keep)).kept
                                for k in range(1,count) for keep in combinations(range(count),k)),
                                'outside_at_least_twice':sorted({x for t in ts for x in t if x>=27
                                and sum(x in u for u in ts)>1})}
    finally:
        s.delete()


def main(limit):
    records = {}
    certificate = json.loads((HERE/'joint_counts.json').read_text())['healed_by_laying']
    double = [frozenset(tuple(COPY[x] for x in t) for t in r['added']) for r in certificate]
    for h,file in [(1,'a_h1_before.jsonl'),(2,'a_h2_before_all.jsonl'),(3,'a_h3_before_all.jsonl')]:
        specials = stops_one(h)
        totals = {'failed':0, 'single':0,'at_least_one_joint_pair_among_failures_without_single':0,
                  'other':[]}
        for r in islice((r for r in rows(file) if not r['grown stage faithful']),limit):
            totals['failed']+=1
            ns=tuple(tuple(t) for t in r['neighbours'])
            if not specials.isdisjoint(ns):
                totals['single']+=1
            elif h==1 and any(ts.issubset(ns) for ts in double):
                totals['at_least_one_joint_pair_among_failures_without_single']+=1
            else:
                assert h==1
                totals['other'].append({'seed':r['seed'],'k':r['k'],'b':r['b'],'weighting':r['weighting'],
                                        'minimal_support':support(ns)})
        records[h] = totals
    return records


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--pilot',type=int)
    args=p.parse_args()
    begin=time.monotonic()
    out=main(args.pilot)
    if args.pilot:
        # Exercise the slow branch on a nontrivial failure in the exact configuration.
        row=next(r for r in rows('a_h1_before.jsonl') if r['seed']==20261203031 and
                 r['weighting']=='pair' and r['b']==.6 and r['k']==8)
        print(support(tuple(map(tuple,row['neighbours']))))
        print(time.monotonic()-begin)
    else:
        out['seconds']=round(time.monotonic()-begin,3)
        (HERE/'loss_counts.json').write_text(json.dumps(out,indent=2)+'\n')
