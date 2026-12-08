"""Known-answer control for the stock census: every four-name set on names 0 to N - 1 of one history at one read, read by
brute force (no pinning). A bank of sampled states skips sets that show all 16 words; every other set is read in full by
SAT and kept when it is an implied knot (every three-name part free) with two or more missed pairs. The census restricted
to those names must give the same list.

Run from the repository root:
  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/brute.py HISTORY READ N OUT [--bank 4096] [--seed 7]
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import argparse
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Cadical195

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stock import lit, missing, signed, stage_at   # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('history'); ap.add_argument('read', type=int); ap.add_argument('n', type=int); ap.add_argument('out')
    ap.add_argument('--bank', type=int, default=4096); ap.add_argument('--seed', type=int, default=7)
    a = ap.parse_args()
    t0 = time.time()
    kn = stage_at(a.history, a.read)
    names = sorted({v for k in kn for v in k})
    S0 = [v for v in names if v < a.n]
    s = Cadical195()
    for k in kn:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    rng = random.Random(a.seed)
    X = np.zeros((a.bank, len(S0)), dtype=np.uint8)
    for r in range(a.bank):
        s.set_phases([lit(v, rng.random() < 0.5) for v in names])
        assert s.solve()
        m = s.get_model()
        X[r] = [1 if m[v] > 0 else 0 for v in S0]
    sets = np.array(list(combinations(range(len(S0)), 4)), dtype=np.int32)
    todo = []
    for i in range(0, len(sets), 4000):
        ch = sets[i:i + 4000]
        codes = X[:, ch[:, 0]] * 8 + X[:, ch[:, 1]] * 4 + X[:, ch[:, 2]] * 2 + X[:, ch[:, 3]]
        seen = np.zeros(len(ch), dtype=np.int32)
        for c in range(16):
            seen += (codes == c).any(axis=0)
        todo += [tuple(S0[j] for j in row) for row in ch[seen < 16].tolist()]
    rows = []
    for S in todo:
        m = missing(s, list(S))
        if len(m) < 4:
            continue
        if all(not missing(s, [v for v in S if v != u]) for u in S):
            rows.append({'set': list(S), 'pairs': len(m) // 2, 'missing': m, 'class': signed(m)})
    s.delete()
    res = {'history': a.history, 'read': a.read, 'n': a.n, 'sets': len(sets), 'read_in_full': len(todo), 'kept': len(rows),
           'by_pairs': dict(Counter(r['pairs'] for r in rows)), 'seconds': round(time.time() - t0, 1), 'rows': rows}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res) + '\n')
    print(a.history, a.read, a.n, {k: v for k, v in res.items() if k not in ('rows', 'history')})


if __name__ == '__main__':
    main()
