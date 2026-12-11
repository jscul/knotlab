"""Cross-check the separate reader, physical replay, and support calculation."""
from itertools import product
import json
from pathlib import Path
import sys

from pysat.solvers import Solver

from crosscheck import construct
from finite.reader import read_knots
from referee.replay import Trace


def check(m, core, missing):
    triples, _, obs, uses, *_ = construct(m, core)
    def solve_with(omitted, test):
        clauses = [[sign*u for u in triple] for triple in triples if triple != omitted
                   for sign in (1, -1)]
        with Solver(name='glucose4', bootstrap_with=clauses) as solver:
            return [''.join(w) for w in test if not solver.solve(
                assumptions=[u if b == '1' else -u for u, b in zip(obs, w, strict=True)])]
    assert solve_with(None, product('01', repeat=len(obs))) == missing
    for h,x in uses:
        # The index of the output may not be consecutive across other schedules.
        idx, = (i for i,k in enumerate(triples) if k[:2] == (h,x))
        for first in (idx, idx+1):
            assert not solve_with(triples[first], missing)
        origin, = (i for i,k in enumerate(triples) if k[2] == x)
        for first in (origin-1, origin):
            assert solve_with(triples[first], missing) == missing
    return dict(core=core, knots=len(triples), words=2**len(obs),
                lost=missing, source_omissions=2*len(uses), use_omissions=2*len(uses))


if __name__ == '__main__':
    m = int(sys.argv[1]) if len(sys.argv)>1 else 5
    target = next(r for r in json.loads(Path(__file__).with_name('projected.json').read_text())
                  if r['T'] == 2**m)
    trace = Trace().line(5,off_branch=True)
    assignment, = read_knots(trace.raw).assignments
    assert assignment.signals == {name:tag for tag,name in trace.names.items()}
    assert assignment.a == trace.a and assignment.b == trace.b
    print(json.dumps(dict(referee_knots=len(trace.raw), matched_names=len(assignment.signals),
                          literal_checks=[check(m,core,target['omitted']) for core in (5,6)]),
                     indent=2))
