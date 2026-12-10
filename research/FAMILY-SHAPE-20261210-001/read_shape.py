"""Read the shape of drawn members of the family with no common name.

For each stage: knots m; knots per name (sorted); how many knots each pair of names lies in; tau exact (the fewest names
such that every knot holds one of them, by integer programming); whether some split of the names into three parts puts
one name of each part in every knot (SAT); the number of allowed states (brute force over 2^(n-1) up to the global flip
for n <= 26, else SAT enumeration up to a cap); the GF(2) dimension of the states' differences (is the state set an
affine space?); and the agreement of names across states.
Usage: python read_shape.py DRAW.json OUT.json [CAP]
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys

import numpy as np
from pysat.solvers import Solver
from scipy.optimize import Bounds, LinearConstraint, milp


def tau_exact(K, n):
    A = np.zeros((len(K), n))
    for i, k in enumerate(K):
        A[i, list(k)] = 1
    r = milp(c=np.ones(n), constraints=LinearConstraint(A, lb=np.ones(len(K)), ub=np.inf), integrality=np.ones(n),
             bounds=Bounds(0, 1))
    return int(round(r.fun)), [int(v) for v in np.flatnonzero(r.x > 0.5)]


def three_part(K, n):
    s = Solver(name='cadical153')
    var = lambda v, c: 3 * v + c + 1
    for v in range(n):
        s.add_clause([var(v, c) for c in range(3)])
        for c1, c2 in combinations(range(3), 2):
            s.add_clause([-var(v, c1), -var(v, c2)])
    for a, b, c in K:
        for x, y in ((a, b), (a, c), (b, c)):
            for col in range(3):
                s.add_clause([-var(x, col), -var(y, col)])
    ok = s.solve()
    s.delete()
    return ok


def states_brute(K, n):
    """All allowed states with name 0 at 0 (the flip gives the rest), as an array of ints."""
    idx = np.arange(1 << (n - 1), dtype=np.int64) << 1   # bit 0 (name 0) is 0
    ok = np.ones(len(idx), dtype=bool)
    for a, b, c in K:
        x = (idx >> a) & 1; y = (idx >> b) & 1; z = (idx >> c) & 1
        ok &= ~((x == y) & (y == z))
    return idx[ok]


def states_sat(K, n, cap):
    s = Solver(name='cadical153')
    for a, b, c in K:
        s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    out = []
    while len(out) < cap and s.solve(assumptions=[-1]):
        m = s.get_model()
        w = sum(1 << v for v in range(n) if m[v] > 0)
        out.append(w)
        s.add_clause([-(v + 1) if m[v] > 0 else (v + 1) for v in range(n)])
    s.delete()
    return np.array(out, dtype=np.int64), len(out) >= cap


def gf2_rank(vals):
    rows = [int(v) for v in vals]
    basis = []
    for r in rows:
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
    return len(basis)


def read(K, n, cap):
    deg = Counter(v for k in K for v in k)
    pair = Counter()
    for k in K:
        for p in combinations(sorted(k), 2):
            pair[p] += 1
    pd = Counter(pair.get(p, 0) for p in combinations(range(n), 2))
    t, cover = tau_exact(K, n)
    rec = {'n': n, 'knots': len(K), 'degrees': sorted(deg.values(), reverse=True), 'pair_knots_histogram': dict(sorted(pd.items())),
           'tau': t, 'cover': cover, 'three_part': three_part(K, n)}
    if n <= 26:
        S = states_brute(K, n); capped = False
    else:
        S, capped = states_sat(K, n, cap)
    rec['states_up_to_flip'] = int(len(S)); rec['states_capped'] = capped
    if len(S):
        rec['state_difference_rank'] = gf2_rank(S ^ S[0]) if len(S) <= 200000 else None
        bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.int8)
        rec['ones_share_by_name'] = [round(float(x), 3) for x in bits.mean(0)]
        agree = (bits[:, :, None] == bits[:, None, :]).mean(0)
        iu = np.triu_indices(n, 1)
        a = agree[iu]
        rec['pair_agreement'] = {'min': round(float(a.min()), 3), 'max': round(float(a.max()), 3), 'mean': round(float(a.mean()), 3),
                                 'share_above_0.9': round(float((a > 0.9).mean()), 3), 'share_below_0.1': round(float((a < 0.1).mean()), 3)}
    return rec


def main():
    d = json.loads(Path(sys.argv[1]).read_text())
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 200000
    n = d['n']
    out = [read([tuple(k) for k in K], n, cap) for K in d['stages']]
    Path(sys.argv[2]).write_text(json.dumps({'n': n, 'reads': out}) + '\n')
    for r in out[:6]:
        print(n, r['knots'], 'tau', r['tau'], 'deg', r['degrees'][:4], r['degrees'][-3:], 'pairs', r['pair_knots_histogram'],
              'three-part', r['three_part'], 'states', r['states_up_to_flip'], 'rank', r.get('state_difference_rank'),
              'agree', r.get('pair_agreement'))


if __name__ == '__main__':
    main()
