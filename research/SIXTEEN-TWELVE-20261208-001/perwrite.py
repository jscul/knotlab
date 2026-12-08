"""Per-write census: for each old write (x, y, z) of a tape's upper births, every four-name set S holding two names of the
write that has all 16 words before the write and misses exactly two complementary pairs after it, with every three-name part
of S free after it (S is then a four-name implied knot born at that write, 16 words to 12).

Why only these sets (the advisor's cheapest form, 2026-12-08): a write removes a word exactly when the word forces its three
names equal. On S = (a, b, c, d) with (a, b) two names of the write and t its third, only words with a = b can go, and by
the global flip it suffices to read Q = P and a = b = 0 and t = 1 (P the stage before). Two pairs go at once exactly when Q
excludes two values of (c, d) and forces neither c nor d (else a part is constrained): Q forces c xor d. So the census lists
the implied equivalences of Q among the other names. Candidates come from sampled states of Q (random phases); each is
verified by SAT, so the list is exact for this form. Sets holding one or no name of the write are not read here.

Run from the repository root:
  .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/perwrite.py TAPE BIRTHS OUT [--samples 192] [--seed 1]
TAPE is a stored 94 tape (.json) or a one-law history (.json.gz, whose start knot is the base).
"""
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/READER-GUARD-20261208-001'))
from guard import load   # noqa: E402


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def nae(k):
    return [[v + 1 for v in k], [-(v + 1) for v in k]]


def signed(miss):
    flip = str.maketrans('01', '10')
    reps = sorted({min(w, w.translate(flip)) for w in miss})
    return [min(w.count('1'), 4 - w.count('1')) for w in reps], reps


def words(s, S):
    return [''.join(map(str, bits)) for bits in product((0, 1), repeat=len(S)) if not s.solve(assumptions=[lit(v, b) for v, b in zip(S, bits)])]


def part_free(s, S):
    return all(not words(s, [v for v in S if v != u]) for u in S)


def census(base, upper, births, samples, seed):
    rng = random.Random(seed)
    before = Cadical195(bootstrap_with=[c for k in base for c in nae(k)])
    names = {v for k in base for v in k}
    out, stats = [], {'writes': 0, 'old_writes': 0, 'pairs_read': 0, 'q_unsat': 0, 'candidates': 0, 'verified': 0}
    for i, K in enumerate(upper[:births]):
        stats['writes'] += 1
        if set(K) <= names:
            stats['old_writes'] += 1
            after = Cadical195(bootstrap_with=[c for k in base + upper[:i + 1] for c in nae(k)])
            pool = sorted(names - set(K))
            col = {v: j for j, v in enumerate(pool)}
            for a, b in combinations(K, 2):
                t = next(v for v in K if v not in (a, b))
                stats['pairs_read'] += 1
                ass = [lit(a, 0), lit(b, 0), lit(t, 1)]
                if not before.solve(assumptions=ass):
                    stats['q_unsat'] += 1
                    continue
                X = np.zeros((samples, len(pool)), dtype=np.uint8)
                for r in range(samples):
                    before.set_phases([lit(v, rng.random() < 0.5) for v in pool])
                    assert before.solve(assumptions=ass)
                    m = before.get_model()
                    X[r] = [1 if m[v] > 0 else 0 for v in pool]
                canon = {}
                for v in pool:
                    c = X[:, col[v]]
                    if c.min() == c.max():
                        continue   # constant in every sample: forced or nearly, a part would be constrained
                    key = (c ^ c[0]).tobytes()
                    canon.setdefault(key, []).append(v)
                for grp in canon.values():
                    for c, d in combinations(grp, 2):
                        stats['candidates'] += 1
                        k = int(X[0, col[c]] ^ X[0, col[d]])
                        # Q forces c xor d = k when both values with c xor d = 1 - k have no state under Q
                        if before.solve(assumptions=ass + [lit(c, 0), lit(d, 1 - k)]) or before.solve(assumptions=ass + [lit(c, 1), lit(d, k)]):
                            continue
                        if not before.solve(assumptions=ass + [lit(c, 0)]) or not before.solve(assumptions=ass + [lit(c, 1)]):
                            continue
                        stats['verified'] += 1
                        S = sorted((a, b, c, d))
                        if words(before, S):
                            continue   # not full before
                        miss = words(after, S)
                        if len(miss) != 4 or not part_free(after, S):
                            out.append({'birth': i, 'write': list(K), 'set': S, 'missing_after': miss, 'kept': False,
                                        'why': 'not exactly two pairs' if len(miss) != 4 else 'a part constrained'})
                            continue
                        cls, reps = signed(miss)
                        out.append({'birth': i, 'write': list(K), 'pair': [a, b], 'third': t, 'set': S, 'missing_after': miss,
                                    'signed_class': sorted(cls), 'kept': True})
            after.delete()
        before.add_clause([v + 1 for v in K]); before.add_clause([-(v + 1) for v in K])
        names |= set(K)
    before.delete()
    return out, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tape'); ap.add_argument('births', type=int); ap.add_argument('out')
    ap.add_argument('--samples', type=int, default=192); ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    if a.tape.endswith('.json.gz'):
        # a one-law history: the start knot is the base, every accepted birth an upper write; BIRTHS counts births
        import gzip
        h = json.loads(gzip.decompress((ROOT / a.tape).read_bytes()))
        base, upper = [tuple(k) for k in h['start']], [tuple(k) for k in h['accepted']]
    else:
        V, base, upper = load(ROOT / a.tape)
    t0 = time.time()
    rows, stats = census(base, upper, a.births, a.samples, a.seed)
    seen = {}
    for r in rows:
        if r['kept']:
            seen.setdefault(tuple(r['set']), r)
    res = {'tape': a.tape, 'births': a.births, 'samples': a.samples, 'seed': a.seed, 'stats': stats, 'seconds': round(time.time() - t0, 1),
           'falls': rows, 'distinct_sets': len(seen)}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1) + '\n')
    print(a.tape, stats, 'kept', sum(r['kept'] for r in rows), 'distinct', len(seen), res['seconds'], 's')


if __name__ == '__main__':
    main()
