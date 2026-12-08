"""Part B: every four-name set whose reading a write (a, b, t) narrows to one parity on (c, d) given a = b, read from the
states with no reader.

A write removes a word of S = (a, b, c, d) exactly when the word forces a = b = t, so only words with a = b go. After the
write, the stage with a = b = 0 is Q = P and a = b = 0 and t = 1 (P the stage before). A full parity class on S allows,
with a = b = 0, exactly the two values of (c, d) of one parity, so when a write holding two of its names completes it, Q
forces c xor d. This census lists, for every old write, every pair (c, d) of names Q does not force on its own whose
exclusive-or Q forces: candidates come from sampled states of Q, every name constant in the samples is checked by SAT (a
state with its other value is added when one exists), and each candidate is verified by SAT, so the list is exact. For each
set, the words before and after are read in full. It is kept when every three-name part is free after the write. Its
pairs before and after are recorded; four pairs after is a full parity class formed at that write.

Run from the repository root:
  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/atwrite.py STAGE BIRTHS OUT [--samples 192] [--seed 1]
STAGE is a one-law history (.json.gz, its start knot the base) or a stored 94 tape (.json).
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import argparse
import gzip
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def nae(k):
    return [[v + 1 for v in k], [-(v + 1) for v in k]]


def words(s, S):
    return [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])]


def part_free(s, S):
    return all(not words(s, [v for v in S if v != u]) for u in S)


def census(base, upper, births, samples, seed):
    rng = random.Random(seed)
    before = Cadical195(bootstrap_with=[c for k in base for c in nae(k)])
    names = {v for k in base for v in k}
    rows = []
    stats = Counter()
    for i, K in enumerate(upper[:births]):
        stats['writes'] += 1
        if set(K) <= names:
            stats['old_writes'] += 1
            after = None
            pool = sorted(names - set(K))
            for a, b in combinations(K, 2):
                t = next(v for v in K if v not in (a, b))
                Q = [lit(a, 0), lit(b, 0), lit(t, 1)]
                if not before.solve(assumptions=Q):
                    stats['q_unsat'] += 1
                    continue
                X = []
                for r in range(samples):
                    before.set_phases([lit(v, rng.random() < 0.5) for v in pool])
                    assert before.solve(assumptions=Q)
                    m = before.get_model()
                    X.append([1 if m[v] > 0 else 0 for v in pool])
                X = np.array(X, dtype=np.uint8)
                for j, v in enumerate(pool):
                    col = X[:, j]
                    if col.min() == col.max():
                        stats['constant_checked'] += 1
                        if before.solve(assumptions=Q + [lit(v, 1 - int(col[0]))]):
                            stats['constant_not_forced'] += 1
                            m = before.get_model()
                            X = np.vstack([X, np.array([[1 if m[u] > 0 else 0 for u in pool]], dtype=np.uint8)])
                live = [j for j in range(len(pool)) if X[:, j].min() != X[:, j].max()]
                groups = {}
                for j in live:
                    c = X[:, j]
                    groups.setdefault((c ^ c[0]).tobytes(), []).append(pool[j])
                col = {v: j for j, v in enumerate(pool)}
                for grp in groups.values():
                    for c, d in combinations(grp, 2):
                        stats['candidates'] += 1
                        k = int(X[0, col[c]] ^ X[0, col[d]])
                        if before.solve(assumptions=Q + [lit(c, 0), lit(d, 1 - k)]) or before.solve(assumptions=Q + [lit(c, 1), lit(d, k)]):
                            continue
                        stats['verified'] += 1
                        if after is None:
                            after = Cadical195(bootstrap_with=[cl for kk in base + upper[:i + 1] for cl in nae(kk)])
                        S = sorted((a, b, c, d))
                        mb, ma = words(before, S), words(after, S)
                        if len(ma) == len(mb) or not part_free(after, S):
                            continue
                        stats['kept'] += 1
                        rows.append({'birth': i, 'write': list(K), 'pair': [a, b], 'third': t, 'set': S, 'xor': 1 - k,
                                     'pairs_before': len(mb) // 2, 'pairs_after': len(ma) // 2, 'missing_before': mb, 'missing_after': ma})
            if after is not None:
                after.delete()
        before.add_clause([v + 1 for v in K]); before.add_clause([-(v + 1) for v in K])
        names |= set(K)
    before.delete()
    return rows, dict(stats)


def load_stage(path):
    if path.endswith('.json.gz'):
        h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
        return [tuple(k) for k in h['start']], [tuple(k) for k in h['accepted']]
    sys.path.insert(0, str(ROOT / 'research/READER-GUARD-20261208-001'))
    from guard import load
    V, base, upper = load(ROOT / path)
    return base, upper


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage'); ap.add_argument('births', type=int); ap.add_argument('out')
    ap.add_argument('--samples', type=int, default=192); ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    base, upper = load_stage(a.stage)
    t0 = time.time()
    rows, stats = census(base, upper, a.births, a.samples, a.seed)
    steps = Counter(f"{r['pairs_before']}->{r['pairs_after']}" for r in rows)
    res = {'stage': a.stage, 'births': a.births, 'samples': a.samples, 'seed': a.seed, 'stats': stats, 'steps': dict(steps),
           'seconds': round(time.time() - t0, 1), 'rows': rows}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res) + '\n')
    print(a.stage, stats, dict(steps), res['seconds'], 's')


if __name__ == '__main__':
    main()
