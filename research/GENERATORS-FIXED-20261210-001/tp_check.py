"""Are far-implying chain templates three-part (one name of each part in every knot of the chain)?"""
import json, sys
from itertools import combinations
from pysat.solvers import Solver
from chain2 import build

def three_part(K, n):
    s = Solver(name='cadical153'); var = lambda v, c: 3 * v + c + 1
    for v in range(n):
        s.add_clause([var(v, c) for c in range(3)])
        for c1, c2 in combinations(range(3), 2): s.add_clause([-var(v, c1), -var(v, c2)])
    for k in K:
        for x, y in combinations(k, 2):
            for c in range(3): s.add_clause([-var(x, c), -var(y, c)])
    ok = s.solve(); s.delete(); return ok

if __name__ == '__main__':
    rows = [json.loads(l) for l in open(sys.argv[1])][1:]
    L = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    tp = 0
    for r in rows:
        K = build([tuple(x) for x in r['in']], [tuple(x) for x in r['x']], r['b'], L)
        ok = three_part(K, r['b'] * L); tp += ok
        if not ok: print('not three-part:', r)
    print('far-implying templates', len(rows), 'three-part', tp)
