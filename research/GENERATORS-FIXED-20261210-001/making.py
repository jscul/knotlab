"""What one more knot makes on a faithful stage: for an unwritten triple t, the unwritten triples u whose one-colour
states all have t one-colour (Mono(u) within Mono(t)); and whether S + t loses a mixed word anywhere (structural)."""
import json, sys, time
from itertools import combinations
import numpy as np
from pysat.solvers import Solver

def states_sat(K, n, cap=400000):
    s = Solver(name='cadical153')
    for a, b, c in K:
        s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    out = []
    while len(out) < cap and s.solve(assumptions=[-1]):
        m = s.get_model()
        out.append(sum(1 << v for v in range(n) if m[v] > 0))
        s.add_clause([-(v + 1) if m[v] > 0 else (v + 1) for v in range(n)])
    s.delete()
    return np.array(out, dtype=np.int64), len(out) >= cap

def analyse(K, n):
    K = [tuple(sorted(k)) for k in K]; Ks = set(K)
    S, capped = states_sat(K, n)
    S = np.concatenate([S, S ^ ((1 << n) - 1)])          # both flips
    bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    T = list(combinations(range(n), 3))
    code = (bits[:, [t[0] for t in T]] | (bits[:, [t[1] for t in T]] << 1) | (bits[:, [t[2] for t in T]] << 2))  # states x triples
    mono = (code == 0) | (code == 7)                       # states x triples
    unw = [i for i, t in enumerate(T) if t not in Ks]
    M = np.packbits(mono[:, unw].T, axis=1)                # unwritten x packed states
    # check faithful: every unwritten triple has a one-colour state
    assert mono[:, unw].any(axis=0).all(), 'not faithful'
    made = []
    for j, i in enumerate(unw):
        inside = ~((M & ~M[j]).any(axis=1))                # Mono(u) within Mono(t)
        inside[j] = False
        made.append(int(inside.sum()))
    return {'n': n, 'knots': len(K), 'states': int(len(S)), 'capped': capped, 'unwritten': len(unw),
            'made_hist': {str(k): int(v) for k, v in zip(*np.unique(made, return_counts=True))},
            'made_max': int(max(made)), 'made_mean': float(np.mean(made))}

if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); n = d['n']; lim = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    for K in d['stages'][:lim]:
        t0 = time.time(); r = analyse(K, n); r['secs'] = round(time.time() - t0, 1); print(json.dumps(r))
