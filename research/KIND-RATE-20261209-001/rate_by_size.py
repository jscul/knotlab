"""The five-name parity kind's rate by size and law: how often a growing history holds the kind at 40, 60, 80 and 100 names.

Grow COUNT histories from the single knot under one law at 9/10 (law A by the one-law chance study's grower, the walk law by
the self-layer study's, seeds START onward), each until it has the largest read size in names or stalls. At each read size N,
the stage read is the longest prefix with at most N names (the stage just before the (N+1)-th name is born).
The reader is exact:
- 1,500 states are sampled by SAT under random assumptions (eight names fixed at random each call); any (pair, relation)
  with fewer than 16 sampled states is topped up to 16 by solving under that relation (the advisor's guard), and the least
  count per read is stored;
- for each pair (a, b) and relation (a = b, a != b), a triple (x, y, z) of other names is a candidate when x ^ y ^ z ^ a is
  constant on the sampled states with that relation (a forced relation is constant on every state, so none is missed);
- each candidate set is then kept only if SAT shows its allowed words are exactly one signed class's 24 (eq_same, eq_opp, or
  neq with (a, b) in either order; `FIVE-LEAST-20261209-001/kind_sat.py`).
Recorded per history and read: names, knots, births, the kind sets found (class, pinned pair), and the candidates that were
not the kind. Then every set found at any read is read directly by SAT at every read of that history (exactly its 24 words
or not), so formation and ending are exact and a set the reader missed would show. Histories that stall are kept and read where they stopped.
Run from the repository root (one law per process, since the walk law patches the shared growth module):
  .venv/bin/python -B research/KIND-RATE-20261209-001/rate_by_size.py LAW START COUNT SIZES OUT [--maxbirths 450]
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
import kind_sat as KS   # noqa: E402

CLASS_WORDS = {c: sorted(KS.allowed_words(c)) for c in ('eq_same', 'eq_opp', 'neq')}


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def read_kind(knots, rng, samples=1500):
    names = sorted({v for k in knots for v in k}); n = max(names) + 1
    s = Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    rows = []
    tries = 0
    while len(rows) < samples and tries < samples * 4:
        tries += 1
        if s.solve(assumptions=[lit(v, rng.random() < 0.5) for v in rng.sample(names, min(8, len(names)))]):
            m = s.get_model(); rows.append([1 if m[v] > 0 else 0 for v in range(n)])
    X = np.array(rows, dtype=np.uint8)[:, names]
    least_rows = None

    def words(S):
        return sorted(''.join(map(str, w)) for w in product((0, 1), repeat=5)
                      if s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)]))
    found = {}; other = set()
    for ia, ib in combinations(range(len(names)), 2):
        for rel in (0, 1):
            R = X[(X[:, ia] ^ X[:, ib]) == rel]
            if len(R) < 16:
                extra = []
                for t_ in range(64):
                    va = t_ % 2
                    ass = [lit(names[ia], va), lit(names[ib], va ^ rel)] + \
                          [lit(v, rng.random() < 0.5) for v in rng.sample(names, min(6, len(names)))]
                    if s.solve(assumptions=ass):
                        m = s.get_model(); extra.append([1 if m[v] > 0 else 0 for v in names])
                    if len(R) + len(extra) >= 16:
                        break
                if extra:
                    R = np.vstack([R, np.array(extra, dtype=np.uint8)]) if len(R) else np.array(extra, dtype=np.uint8)
            least_rows = len(R) if least_rows is None else min(least_rows, len(R))
            if len(R) < 2:
                continue
            D = R ^ R[:, [ia]]
            D = D ^ D[0]
            others = [v for v in range(len(names)) if v not in (ia, ib)]
            col = {v: int.from_bytes(np.packbits(D[:, v]).tobytes(), 'big') for v in others}
            by = {}
            for v in others:
                by.setdefault(col[v], []).append(v)
            for x, y in combinations(others, 2):
                for z in by.get(col[x] ^ col[y], ()):
                    if z <= y:
                        continue
                    key = tuple(sorted((ia, ib, x, y, z)))
                    if key in found or key in other:
                        continue
                    a, b = names[ia], names[ib]
                    hit = None
                    for first, second in ((a, b), (b, a)):
                        w = words([first, second, names[x], names[y], names[z]])
                        for cls, cw in CLASS_WORDS.items():
                            if w == cw and (cls == 'neq' or first < second):
                                hit = {'set': sorted(names[i] for i in key), 'class': cls, 'pair': [first, second]}
                    if hit:
                        found[key] = hit
                    else:
                        other.add(key)
    s.delete()
    return list(found.values()), len(other), len(X), least_rows


def direct(knots, S):
    s = Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    n = sum(1 for w in product((0, 1), repeat=5) if s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)]))
    s.delete()
    return n


def main():
    ap = argparse.ArgumentParser()
    for f in ('law', 'start', 'count', 'sizes', 'out'):
        ap.add_argument(f)
    ap.add_argument('--maxbirths', type=int, default=450)
    a = ap.parse_args()
    start, count = int(a.start), int(a.count)
    sizes = [int(x) for x in a.sizes.split(',')]
    if a.law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        grow = lambda s: grow_walk.grow(s, a.maxbirths, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        grow = lambda s: grow_chance.grow(s, a.maxbirths, 0.9)
    t0 = time.time(); stats = Counter(); rows = []
    for sd in range(start, start + count):
        h = grow(sd)
        st = [tuple(sorted(k)) for k in h['start']]; acc = [tuple(sorted(k)) for k in h['accepted']]
        stalled = h.get('stalled_after_births') is not None
        stats['histories'] += 1; stats['stalled'] += stalled
        row = {'seed': sd, 'stalled': stalled, 'births': len(acc), 'reads': {}}
        rng = random.Random(sd)
        seen_names = set(v for k in st for v in k)
        cut = {}
        for i, k in enumerate(acc):
            seen_names |= set(k)
            for N in sizes:
                if N not in cut and len(seen_names) > N:
                    cut[N] = i
        for N in sizes:
            if N not in cut:
                if stalled or len(seen_names) < N:
                    stats[f'short_{N}'] += 1
                    row['reads'][N] = {'short': True, 'names': len(seen_names)}
                    continue
            kn = st + acc[:cut.get(N, len(acc))]
            ks, other, nrows, least = read_kind(kn, rng)
            row['reads'][N] = {'births': cut.get(N, len(acc)), 'names': len({v for k in kn for v in k}), 'knots': len(kn),
                               'sets': ks, 'other_candidates': other, 'sampled': nrows, 'least_rows': least}
            stats[f'read_{N}'] += 1; stats[f'with_kind_{N}'] += bool(ks); stats[f'sets_{N}'] += len(ks)
            for x in ks:
                stats[f'class_{N}_{x["class"]}'] += 1
        allsets = sorted({tuple(x['set']) for v in row['reads'].values() for x in v.get('sets', [])})
        if allsets:
            row['direct'] = {}
            for N, v in row['reads'].items():
                if 'sets' not in v:
                    continue
                kn = st + acc[:v['births']]
                row['direct'][N] = {' '.join(map(str, S)): direct(kn, list(S)) for S in allsets}
                listed = {tuple(x['set']) for x in v['sets']}
                stats['direct_24_not_listed'] += sum(1 for S in allsets if row['direct'][N][' '.join(map(str, S))] == 24 and S not in listed)
        rows.append(row)
        if len(rows) % 10 == 0:
            print(sd, dict(stats), round(time.time() - t0, 1), flush=True)
    stats['seconds'] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps({'law': a.law, 'start': start, 'count': count, 'sizes': sizes, 'stats': stats,
                                       'rows': rows}) + '\n')
    print(dict(stats), flush=True)


if __name__ == '__main__':
    main()
