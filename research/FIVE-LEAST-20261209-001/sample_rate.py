"""A rate a run could see: how often short histories hold the five-name parity kind, by any cause.

Grow COUNT histories from the single knot under one law at 9/10 (seeds START .. START + COUNT - 1; law A by the one-law
chance study's grower, the walk law by the self-layer study's, as the parity-attachment sample does), each to the last read,
and read the stage exactly at each read birth for every five-name set of the kind (any of the three signed classes).
Histories that stall are kept and read where they stopped.

The states are kept as a list along the history (the advisor's design): a write with a fresh name z on a pair (x, y)
extends each state with z = not x when x = y, and with both values otherwise; a write with an old third removes the states
on which its three names are equal. A read with more than ROWCAP states is recorded as unread.
The reader: for each pair (a, b) and relation (a = b, a != b), the states with that relation; a triple (x, y, z) of other
names is a candidate when x ^ y ^ z ^ a is constant on them (prefiltered on up to 192 of those states, then checked on all).
A candidate set counts as the kind when its allowed words are exactly one class's 24 in the order (a, b, x, y, z) or, for
neq, (b, a, x, y, z). Candidates that are not the kind are counted too (some part not free, or more words missing).
Run from the repository root (one law per process, since the walk law patches the shared growth module):
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/sample_rate.py LAW START COUNT READS OUT [--rowcap 1000000]
READS is a comma-separated list of births.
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

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kind_sat as KS   # noqa: E402

CLASS_WORDS = {c: sorted(KS.allowed_words(c)) for c in ('eq_same', 'eq_opp', 'neq')}


class States:
    """The allowed states of a growing stage, one row per state, one column per name in order of first appearance."""

    def __init__(self, start):
        self.col = {}
        for k in start:
            for v in k:
                self.col.setdefault(v, len(self.col))
        n = len(self.col)
        idx = np.arange(1 << n, dtype=np.int64)
        X = ((idx[:, None] >> np.arange(n)) & 1).astype(np.uint8)
        for k in start:
            a, b, c = (self.col[v] for v in k)
            X = X[~((X[:, a] == X[:, b]) & (X[:, b] == X[:, c]))]
        self.X = X

    def write(self, k):
        new = [v for v in k if v not in self.col]
        assert len(new) <= 1
        X = self.X
        if new:
            z = new[0]; x, y = (self.col[v] for v in k if v != z)
            self.col[z] = len(self.col)
            eq = X[:, x] == X[:, y]
            ne = X[~eq]
            self.X = np.vstack([np.hstack([X[eq], 1 - X[eq][:, [x]]]),
                                np.hstack([ne, np.zeros((len(ne), 1), np.uint8)]),
                                np.hstack([ne, np.ones((len(ne), 1), np.uint8)])])
        else:
            a, b, c = (self.col[v] for v in k)
            self.X = X[~((X[:, a] == X[:, b]) & (X[:, b] == X[:, c]))]


def words_of(X, cols):
    code = np.zeros(len(X), dtype=np.int64)
    for c in cols:
        code = code * 2 + X[:, c]
    return sorted(format(int(v), f'0{len(cols)}b') for v in np.unique(code))


def bits(col):
    return int.from_bytes(np.packbits(col).tobytes(), 'big')


def kind_sets(names, X, rng):
    """Every five-name set of the kind on the states X (columns in the order of `names`), and the candidates that are not."""
    n = len(names)
    found = {}; other = set()
    for a, b in combinations(range(n), 2):
        for rel in (0, 1):
            R = X[(X[:, a] ^ X[:, b]) == rel]
            if len(R) < 2:
                continue
            D = R ^ R[:, [a]]
            D = D ^ D[0]
            P = D if len(D) <= 192 else D[rng.sample(range(len(D)), 192)]
            others = [v for v in range(n) if v not in (a, b)]
            cols = {v: bits(P[:, v]) for v in others}
            by = {}
            for v in others:
                by.setdefault(cols[v], []).append(v)
            for x, y in combinations(others, 2):
                for z in by.get(cols[x] ^ cols[y], ()):
                    if z <= y:
                        continue
                    key = tuple(sorted((a, b, x, y, z)))
                    if key in found or key in other:
                        continue
                    if (D[:, x] ^ D[:, y] ^ D[:, z]).any():
                        continue
                    hit = None
                    for first, second in ((a, b), (b, a)):
                        w = words_of(X, [first, second, x, y, z])
                        for cls, cw in CLASS_WORDS.items():
                            if w == cw and (cls == 'neq' or first < second):
                                hit = {'set': sorted(names[i] for i in key), 'class': cls, 'pair': [names[first], names[second]]}
                    if hit:
                        found[key] = hit
                    else:
                        other.add(key)
    return list(found.values()), len(other)


def main():
    ap = argparse.ArgumentParser()
    for f in ('law', 'start', 'count', 'reads', 'out'):
        ap.add_argument(f)
    ap.add_argument('--rowcap', type=int, default=1_000_000)
    a = ap.parse_args()
    start, count = int(a.start), int(a.count)
    reads = [int(c) for c in a.reads.split(',')]
    births = max(reads)
    if a.law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        grow = lambda s: grow_walk.grow(s, births, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        grow = lambda s: grow_chance.grow(s, births, 0.9)
    t0 = time.time(); stats = Counter(); rows = []
    for s in range(start, start + count):
        h = grow(s)
        st = [tuple(sorted(k)) for k in h['start']]; acc = [tuple(sorted(k)) for k in h['accepted']]
        stalled = h.get('stalled_after_births') is not None
        stats['histories'] += 1; stats['stalled'] += stalled
        tag = 'stalled' if stalled else 'growing'
        row = {'seed': s, 'stalled': stalled, 'births': len(acc), 'reads': {}}
        rng = random.Random(s)
        Q = States(st); done = 0; over = False
        for r in reads:
            while done < min(r, len(acc)) and not over:
                Q.write(acc[done]); done += 1
                over = len(Q.X) > a.rowcap
            if over:
                row['reads'][r] = {'unread': True}
                stats[f'unread_{r}_{tag}'] += 1
                continue
            names = sorted(Q.col, key=Q.col.get)
            ks, other = kind_sets(names, Q.X, rng)
            row['reads'][r] = {'birth': done, 'names': len(names), 'states': len(Q.X), 'sets': ks, 'other_candidates': other}
            stats[f'read_{r}_{tag}'] += 1
            stats[f'with_kind_{r}_{tag}'] += bool(ks)
            stats[f'other_candidates_{r}_{tag}'] += other
        if any(v.get('sets') for v in row['reads'].values()):
            row['knots'] = [list(k) for k in st + acc]
            rows.append(row)
    stats['seconds'] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps({'law': a.law, 'start': start, 'count': count, 'reads': reads, 'rowcap': a.rowcap,
                                       'stats': stats, 'histories_with_kind': rows}) + '\n')
    print(dict(stats), flush=True)


if __name__ == '__main__':
    main()
