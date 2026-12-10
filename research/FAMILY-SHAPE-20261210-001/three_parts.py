"""For each drawn member: the fewest knots that miss a three-part split (one name of each part in every knot), by MaxSAT
(pysat RC2), with the best split's part sizes. Usage: python three_parts.py DRAW.json OUT.json"""
from itertools import combinations
from pathlib import Path
import json
import sys

from pysat.examples.rc2 import RC2
from pysat.formula import WCNF


def best_split(K, n):
    var = lambda v, c: 3 * v + c + 1
    nv = 3 * n
    w = WCNF()
    for v in range(n):
        w.append([var(v, c) for c in range(3)])
        for c1, c2 in combinations(range(3), 2):
            w.append([-var(v, c1), -var(v, c2)])
    w.append([var(0, 0)])       # break the symmetry of part names
    for k in K:
        nv += 1
        sel = nv                 # sel true = knot k is allowed to miss
        for x, y in combinations(k, 2):
            for col in range(3):
                w.append([-var(x, col), -var(y, col), sel])
        w.append([-sel], weight=1)
    with RC2(w) as r:
        model = r.compute()
        cost = r.cost
    part = {v: next(c for c in range(3) if model[var(v, c) - 1] > 0) for v in range(n)}
    sizes = sorted(sum(1 for v in part if part[v] == c) for c in range(3))
    return cost, sizes, [part[v] for v in range(n)]


def main():
    d = json.loads(Path(sys.argv[1]).read_text())
    n = d['n']
    out = []
    for K in d['stages']:
        cost, sizes, part = best_split([tuple(k) for k in K], n)
        out.append({'knots': len(K), 'missing_knots': cost, 'part_sizes': sizes, 'split': part})
    Path(sys.argv[2]).write_text(json.dumps({'n': n, 'splits': out}) + '\n')
    print(n, 'members', len(out), 'three-part exactly', sum(1 for o in out if o['missing_knots'] == 0),
          'missing knots', sorted(o['missing_knots'] for o in out), 'sizes', [o['part_sizes'] for o in out[:6]])


if __name__ == '__main__':
    main()
