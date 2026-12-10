"""For each drawn member that is exactly three-part: how many splits of the names into three parts (unordered) put one
name of each part in every knot? SAT enumeration with blocking, parts unordered by fixing the part of the least name
in each part order. Usage: python splits_count.py DRAW.json OUT.json [CAP]"""
from itertools import combinations
from pathlib import Path
import json
import sys

from pysat.solvers import Solver


def splits(K, n, cap):
    var = lambda v, c: 3 * v + c + 1
    s = Solver(name='cadical153')
    for v in range(n):
        s.add_clause([var(v, c) for c in range(3)])
        for c1, c2 in combinations(range(3), 2):
            s.add_clause([-var(v, c1), -var(v, c2)])
    for k in K:
        for x, y in combinations(k, 2):
            for col in range(3):
                s.add_clause([-var(x, col), -var(y, col)])
    # canonical part labels: part 0 holds name 0; part 1 holds the least name outside part 0
    s.add_clause([var(0, 0)])
    for v in range(1, n):
        # if v is in part 2 then some u < v is in part 1
        s.add_clause([-var(v, 2)] + [var(u, 1) for u in range(1, v)])
    found = []
    while len(found) < cap and s.solve():
        m = s.get_model()
        part = tuple(next(c for c in range(3) if m[var(v, c) - 1] > 0) for v in range(n))
        found.append(part)
        s.add_clause([-var(v, part[v]) for v in range(n)])
    s.delete()
    return found


def main():
    d = json.loads(Path(sys.argv[1]).read_text())
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    n = d['n']
    out = []
    for K in d['stages']:
        f = splits([tuple(k) for k in K], n, cap)
        sizes = [sorted(sum(1 for x in p if x == c) for c in range(3)) for p in f]
        out.append({'knots': len(K), 'splits': len(f), 'capped': len(f) >= cap, 'sizes': sizes[:5]})
    Path(sys.argv[2]).write_text(json.dumps({'n': n, 'members': out}) + '\n')
    three = [o for o in out if o['splits']]
    print(n, 'three-part members', len(three), 'of', len(out), 'splits per member', sorted(o['splits'] for o in three))


if __name__ == '__main__':
    main()
