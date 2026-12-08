"""The stock of four-name facts with two or more missed pairs inside a window of names at a stage, read from the states.

A four-name implied knot (constrained as a whole, every three-name part free) misses even pairs only or odd pairs only, and
every one with two or more pairs has a pairing ab|cd for which pinning a = b, or a != b, forces c xor d while forcing neither
c nor d. A full parity class is forced both ways on every pairing. So: for every pair (a, b) of the window, pin a = b = 0
and then a = 0, b = 1 (the global flip covers the other signs), and list every pair (c, d) of the window whose exclusive-or
the pinned stage forces while forcing neither name. Candidates come from 192 sampled states (random phases); every window
name constant in the samples is checked by SAT, a state with its other value added when one exists; every candidate is
verified by SAT, so the list is exact. Each set found is then read in full (all 16 words, every three-name part) and kept
when it is an implied knot with two or more pairs. A set tied under both pinnings of one pair is a full parity class.

Run from the repository root:
  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/stock.py HISTORY READ LO OUT [--samples 192] [--seed 1]
The stage is every knot before name READ is born; the window is names LO to LO + 99.
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import argparse
import gzip
import json
import random
import time

import numpy as np
from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
FLIP = str.maketrans('01', '10')


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def stage_at(path, read):
    h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    cut = next((i for i, k in enumerate(kn) if max(k) >= read), None)
    assert cut is not None, f'no name reaches {read}'
    return kn[:cut]


def signed(miss):
    reps = sorted({min(w, w.translate(FLIP)) for w in miss})
    return [min(w.count('1'), 4 - w.count('1')) for w in reps]


def ties(s, pin, window, samples, rng, stats):
    """Pairs (c, d) of the pool, outside the pinned pair, whose xor the pinned stage forces while forcing neither; and the
    names of the pool the pinned stage forces."""
    pool = [v for v in window if v not in pin]
    forced = []
    ass = [lit(v, b) for v, b in pin.items()]
    if not s.solve(assumptions=ass):
        return None
    X = []
    for r in range(samples):
        s.set_phases([lit(v, rng.random() < 0.5) for v in pool])
        assert s.solve(assumptions=ass)
        m = s.get_model()
        X.append([1 if m[v] > 0 else 0 for v in pool])
    X = np.array(X, dtype=np.uint8)
    for j, v in enumerate(pool):
        col = X[:, j]
        if col.min() == col.max():
            stats['constant_checked'] += 1
            if s.solve(assumptions=ass + [lit(v, 1 - int(col[0]))]):
                stats['constant_not_forced'] += 1
                m = s.get_model()
                X = np.vstack([X, np.array([[1 if m[u] > 0 else 0 for u in pool]], dtype=np.uint8)])
            else:
                forced.append(v)
    groups = {}
    for j, v in enumerate(pool):
        c = X[:, j]
        if c.min() != c.max():
            groups.setdefault((c ^ c[0]).tobytes(), []).append(j)
    out = []
    for grp in groups.values():
        for i, j in combinations(grp, 2):
            c, d = pool[i], pool[j]
            k = int(X[0, i] ^ X[0, j])
            stats['candidates'] += 1
            if s.solve(assumptions=ass + [lit(c, 0), lit(d, 1 - k)]) or s.solve(assumptions=ass + [lit(c, 1), lit(d, k)]):
                continue
            out.append((c, d, k))
    return out, forced


def missing(s, S):
    return [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('history'); ap.add_argument('read', type=int); ap.add_argument('lo', type=int); ap.add_argument('out')
    ap.add_argument('--samples', type=int, default=192); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--wide', action='store_true', help='tie pairs over every name below the read, the pin still in the window')
    a = ap.parse_args()
    t0 = time.time()
    kn = stage_at(a.history, a.read)
    names = sorted({v for k in kn for v in k})
    window = [v for v in names if a.lo <= v < a.lo + 100]
    s = Cadical195()
    for k in kn:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    rng = random.Random(a.seed)
    stats = Counter()
    tied = {}   # set -> list of (pinned pair, 'eq' or 'ne', xor)
    pool = names if a.wide else window
    thirds = {}
    for k in kn:
        for i in range(3):
            pr = tuple(sorted((k[i], k[(i + 1) % 3])))
            thirds.setdefault(pr, set()).add(k[(i + 2) % 3])
    faith_bad, groups = [], Counter()
    for x, y in combinations(window, 2):
        for kind, pin in (('eq', {x: 0, y: 0}), ('ne', {x: 0, y: 1})):
            stats['pinnings'] += 1
            r = ties(s, pin, pool, a.samples, rng, stats)
            if r is None:
                stats['pin_unsat'] += 1
                continue
            r, forced = r
            # On a faithful stage the names forced under a = b are exactly the thirds of the knots on (a, b), and none under a != b.
            want = sorted(thirds.get((x, y), set()) & set(pool)) if kind == 'eq' else []
            if sorted(forced) != want:
                faith_bad.append([[x, y], kind, sorted(forced), want])
            parent = {}
            def root(v):
                while parent.get(v, v) != v:
                    v = parent[v]
                return v
            for c, d, k in r:
                tied.setdefault(tuple(sorted((x, y, c, d))), []).append([[x, y], kind, k])
                parent.setdefault(c, c); parent.setdefault(d, d); parent[root(c)] = root(d)
            sizes = Counter(root(v) for v in parent)
            for g in sizes.values():
                groups[g] += 1
    rows = []
    for S, how in sorted(tied.items()):
        m = missing(s, list(S))
        free = all(not missing(s, [v for v in S if v != u]) for u in S)
        both = {(tuple(p), kind) for p, kind, _ in how}
        full_by_pins = any((tuple(p), 'eq') in both and (tuple(p), 'ne') in both for p, _, _ in how)
        assert len(m) >= 4, (S, m)
        rows.append({'set': list(S), 'pairs': len(m) // 2, 'missing': m, 'parts_free': free, 'class': signed(m),
                     'tied_both_ways': full_by_pins, 'how': how, 'in_window': all(a.lo <= v < a.lo + 100 for v in S)})
    s.delete()
    kept = [r for r in rows if r['parts_free'] and r['pairs'] >= 2]
    assert stats['pin_unsat'] == 0
    for r in kept:
        assert r['tied_both_ways'] == (r['pairs'] == 4), r
    inw = [r for r in kept if r['in_window']]
    summary = {'stage_knots': len(kn), 'names': len(names), 'window': [a.lo, a.lo + 99], 'window_names': len(window), 'wide': a.wide,
               'sets_tied': len(rows), 'implied_two_plus': len(kept), 'in_window': len(inw),
               'by_pairs': dict(Counter(r['pairs'] for r in kept)), 'by_pairs_in_window': dict(Counter(r['pairs'] for r in inw)),
               'by_class': dict(Counter(f"{r['pairs']}:{r['class']}" for r in kept)),
               'by_class_in_window': dict(Counter(f"{r['pairs']}:{r['class']}" for r in inw)),
               'full_classes': [r for r in kept if r['pairs'] == 4],
               'tied_both_ways_not_kept': [r for r in rows if r['tied_both_ways'] and r not in kept],
               'faithfulness_mismatches': len(faith_bad), 'tie_group_sizes': dict(groups),
               'window_names_in_a_kept_set': len({v for r in kept for v in r['set'] if a.lo <= v < a.lo + 100})}
    res = {'history': a.history, 'read': a.read, 'lo': a.lo, 'samples': a.samples, 'seed': a.seed, 'stats': dict(stats),
           'summary': summary, 'faithfulness_mismatches': faith_bad[:50], 'seconds': round(time.time() - t0, 1), 'rows': kept}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res) + '\n')
    print(a.history, a.read, a.lo, {k: v for k, v in summary.items() if k not in ('full_classes', 'tied_both_ways_not_kept')},
          len(summary['full_classes']), res['seconds'], 's')


if __name__ == '__main__':
    main()
