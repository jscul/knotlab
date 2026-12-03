"""Rebuild the old-output counterexample by identifying two names in the fresh holding."""
from argparse import ArgumentParser
from itertools import combinations
import json
from time import perf_counter

from pysat.solvers import Solver

from tower import parts
from witness_check import cover, laws


def recount(pilot):
    base, order, os, _ = parts()
    # Identify the compact holder's C output with its block's first raw member.
    merge = lambda x: 54 if x == os[2] else x
    join = tuple(sorted(map(merge,os)))
    births = list(dict.fromkeys(tuple(sorted(map(merge,t))) for t in order))
    births = [t for t in births if t not in set(base)]
    assert len(births) == 172
    t0 = perf_counter()
    _,gate = cover(base,births,pilot)
    formula = [cl for t in base + births for cl in laws(t)]
    raw_lits = [x+1 for x in join]
    true_top = []
    block = []
    next_id = max(x for t in base + births for x in t) + 2
    majority = []
    for start in (1,28,55):
        group = list(range(start,start+27))
        while len(group)>1:
            roots = []
            for i in range(0,len(group),3):
                out = next_id
                next_id += 1
                for a,b in combinations(group[i:i+3],2):
                    majority.extend(((-a,-b,out),(a,b,-out)))
                roots.append(out)
            group = roots
            if len(group) == 3:
                block.append(group[0])
        true_top.append(group[0])
    tests = base[:2] if pilot else base
    necessary = []
    for i,_ in enumerate(tests):
        with Solver(name='cd',bootstrap_with=formula[:2*i] + formula[2*i+2:] + majority) as s:
            if s.solve(assumptions=true_top):
                necessary.append(i)
    with Solver(name='cd',bootstrap_with=[cl for t in births for cl in laws(t)] + majority) as s:
        assert all(not s.solve(assumptions=[merge(o)+1,-b]) for o,b in zip(os,block))
    without_join = [t for t in births if t != join]
    needed_for_join = []
    for i,_ in enumerate(tests):
        with Solver(name='cd',bootstrap_with=[cl for t in base[:i]+base[i+1:]+without_join for cl in laws(t)]) as s:
            if s.solve(assumptions=raw_lits):
                needed_for_join.append(base[i])
    # Certify every earlier prefix against equal words on as-yet-unlaid knots.
    active = [cl for t in base for cl in laws(t)]
    with Solver(name='cd',bootstrap_with=active) as s:
        for t in births[:2] if pilot else births:
            assert s.solve(assumptions=[v+1 for v in t])
            for cl in laws(t):
                s.add_clause(cl)
    result = {'births':len(births),'words checked via complete assignments':gate,
              'individual tower deletions checked':len(tests),'necessary at top':len(necessary),
              'necessary for output implication without written knot':needed_for_join,
              'holding survives all original laws removed':True,
              'seconds':round(perf_counter()-t0,3)}
    if not pilot:
        assert len(necessary) == 148 and len(needed_for_join) == 4
    return result


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    print(json.dumps(recount(p.parse_args().pilot),indent=2))
