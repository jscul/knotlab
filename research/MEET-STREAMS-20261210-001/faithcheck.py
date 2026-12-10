"""Is the medium (no seeds) a faithful three-part stage on a W x W window? Find the split by SAT, then check that every
unwritten crossing triple can be one-colour (the family-shape criterion: a three-part stage is faithful iff so).
Random states (SAT with random phases) clear most triples; SAT settles the rest."""
import sys, random, time
from itertools import combinations, product
import numpy as np
from pysat.solvers import Solver
from bounce import Medium, solver_for

def split(K, n):
    s = Solver(name='cadical153'); var = lambda v, c: 3 * v + c + 1
    for v in range(n):
        s.add_clause([var(v, c) for c in range(3)])
        for c1, c2 in combinations(range(3), 2): s.add_clause([-var(v, c1), -var(v, c2)])
    for k in K:
        for x, y in combinations(k, 2):
            for c in range(3): s.add_clause([-var(x, c), -var(y, c)])
    s.add_clause([var(0, 0)])
    if not s.solve(): return None
    m = s.get_model(); return [next(c for c in range(3) if m[var(v, c) - 1] > 0) for v in range(n)]

if __name__ == '__main__':
    W = int(sys.argv[1]); seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    M = Medium(W); K = sorted(M.K); n = len(M.names)
    part = split(K, n); print('names', n, 'knots', len(K), 'three-part', part is not None, flush=True)
    P = [[v for v in range(n) if part[v] == c] for c in range(3)]
    Ks = set(K)
    todo = {t for t in product(*P)} ; todo = {tuple(sorted(t)) for t in todo} - Ks
    print('unwritten crossing triples', len(todo), flush=True)
    s = solver_for(K); rng = random.Random(1); t0 = time.time()
    for r in range(seeds):
        s.set_phases([v + 1 if rng.random() < 0.5 else -(v + 1) for v in range(n)])
        assert s.solve(); m = s.get_model(); val = [1 if m[v] > 0 else 0 for v in range(n)]
        todo = {t for t in todo if not (val[t[0]] == val[t[1]] == val[t[2]])}
    print('after random states', len(todo), round(time.time() - t0, 1), flush=True)
    implied = [t for t in todo if not (s.solve(assumptions=[t[0]+1, t[1]+1, t[2]+1]) or s.solve(assumptions=[-(t[0]+1), -(t[1]+1), -(t[2]+1)]))]
    print('implied unwritten crossing triples', len(implied), implied[:10], round(time.time() - t0, 1))
