"""Referee R1 for KIND-RATE-20261209-001: an independent exact reader of the five-name parity kind on regrown histories.

Written without importing the study's modules. The growers are imported (allowed by the brief), one law per process.
The reader is exact by construction:
- a pool of states is sampled with Glucose4 under random phases (a different solver and sampler from the study's);
- for every pair (a, b) and relation rel (a ^ b = rel), the pool's states with that relation are topped up to at least
  MIN_ROWS by solving under the relation; if none can be found, one plain solve under the relation must be UNSAT
  (the relation is then impossible and no set can be pinned there), otherwise the run stops with an error;
- a triple (x, y, z) is a candidate when x ^ y ^ z ^ a is constant on those states (a projection of the states onto
  at most 64 rows gives a superset, which is then checked on all the states); a forced parity is constant on every
  state, so every set of the kind is a candidate under its own pin;
- every candidate five-name set is graded once, by its own allowed words, against all 40 (class, pin) patterns (no set
  is skipped because it failed under another pin): a pool prefilter drops a set only when its sampled words are already
  more than 24 or fit no pattern (sound, since the true words contain the sampled ones), and the rest are graded by
  Minisat22 with 32 solves.
Usage (repository root): .venv/bin/python -B research/KIND-RATE-20261209-001/referee-R1/ref_rate.py LAW SEEDS OUT.json
  SEEDS is a comma-separated list; LAW is A or walk.
"""
from itertools import combinations, permutations, product
from pathlib import Path
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Glucose4, Minisat22

ROOT = Path(__file__).resolve().parents[3]
SIZES = (40, 70, 100, 150)
POOL = 600
MIN_ROWS = 24
W5 = list(product((0, 1), repeat=5))


def _rule(cls):
    if cls == 'eq_same':
        return lambda a, b, x, y, z: not (a == b and (x ^ y ^ z) != a)
    if cls == 'eq_opp':
        return lambda a, b, x, y, z: not (a == b and (x ^ y ^ z) == a)
    return lambda a, b, x, y, z: not (a != b and (x ^ y ^ z) != a)


PATTERNS = {}   # frozenset of words (tuples over the sorted five positions) -> (class, pa, pb) in positions
for _cls in ('eq_same', 'eq_opp', 'neq'):
    for _pa, _pb in permutations(range(5), 2):
        if _cls != 'neq' and _pa > _pb:
            continue
        _rest = [p for p in range(5) if p not in (_pa, _pb)]
        _f = _rule(_cls)
        PATTERNS[frozenset(w for w in W5 if _f(w[_pa], w[_pb], *(w[p] for p in _rest)))] = (_cls, _pa, _pb)
assert len(PATTERNS) == 40
PAT_LIST = list(PATTERNS)


def clauses(knots):
    out = []
    for k in knots:
        out.append([v + 1 for v in k]); out.append([-(v + 1) for v in k])
    return out


def prefix(st, acc, N):
    """Longest prefix (number of accepted births) whose names number at most N, and its name count."""
    names = {v for k in st for v in k}
    for i, k in enumerate(acc):
        new = names | set(k)
        if len(new) > N:
            return i, len(names), True
        names = new
    return len(acc), len(names), False


class Reader:
    def __init__(self, knots, rng):
        self.knots = knots
        self.n = max(max(k) for k in knots) + 1
        assert sorted({v for k in knots for v in k}) == list(range(self.n)), 'names not consecutive'
        cl = clauses(knots)
        self.samp = Glucose4(bootstrap_with=cl)
        self.grade = Minisat22(bootstrap_with=cl)
        self.rng = rng

    def close(self):
        self.samp.delete(); self.grade.delete()

    def one(self, ass=()):
        n, r = self.n, self.rng
        self.samp.set_phases([(v + 1) if r.random() < 0.5 else -(v + 1) for v in range(n)])
        if self.samp.solve(assumptions=list(ass)):
            m = self.samp.get_model()
            return np.fromiter((1 if m[v] > 0 else 0 for v in range(n)), dtype=np.uint8, count=n)
        return None

    def words(self, S):
        out = set()
        for w in W5:
            if self.grade.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)]):
                out.add(w)
        return frozenset(out)

    def read(self):
        n = self.n
        pool = [self.one() for _ in range(POOL)]
        pool = [p for p in pool if p is not None]
        assert pool, 'stage unsatisfiable'
        X = np.array(pool, dtype=np.uint8)
        extra_rows = []
        stats = {'pool': len(X), 'min_rows': None, 'impossible_relations': 0, 'candidate_triples': 0}
        cand = set()
        pins_seen = {}   # five-name set -> the pins (a, b) under which it was a candidate
        slices_seen = {}   # five-name set -> [a, b, rel, states in that slice] for each slice that made it a candidate
        for a, b in combinations(range(n), 2):
            rel_of = X[:, a] ^ X[:, b]
            for rel in (0, 1):
                R = X[rel_of == rel]
                if len(R) < MIN_ROWS:
                    add = []
                    for t in range(4 * MIN_ROWS):
                        va = self.rng.random() < 0.5
                        row = self.one([(a + 1) if va else -(a + 1), (b + 1) if (va ^ rel) else -(b + 1)])
                        if row is None:
                            break
                        add.append(row)
                        if len(R) + len(add) >= MIN_ROWS:
                            break
                    if add:
                        extra_rows.extend(add)
                        R = np.vstack([R, np.array(add, dtype=np.uint8)]) if len(R) else np.array(add, dtype=np.uint8)
                if len(R) == 0:
                    if self.samp.solve(assumptions=[a + 1, (b + 1) if rel else -(b + 1)]):
                        raise RuntimeError(f'relation possible but no row found: {a} {b} {rel}')
                    stats['impossible_relations'] += 1
                    continue
                stats['min_rows'] = len(R) if stats['min_rows'] is None else min(stats['min_rows'], len(R))
                V = R ^ R[0]                      # each column relative to its first row: constant means all zero
                B = V[1:65]
                if len(B):
                    wts = (np.uint64(1) << np.arange(len(B), dtype=np.uint64))
                    h = np.bitwise_or.reduce(B.astype(np.uint64) * wts[:, None], axis=0)
                else:
                    h = np.zeros(n, dtype=np.uint64)
                t = h ^ h[a]
                others = np.array([v for v in range(n) if v != a and v != b])
                tt = t[others]
                P = tt[:, None] ^ tt[None, :]
                hit = np.isin(P, tt)
                hit = np.triu(hit, 1)
                ii, jj = np.nonzero(hit)
                if len(ii) == 0:
                    continue
                pos = {}
                for idx, val in enumerate(tt.tolist()):
                    pos.setdefault(val, []).append(idx)
                for i, j in zip(ii.tolist(), jj.tolist()):
                    for k in pos.get(int(P[i, j]), ()):
                        if k <= j:
                            continue
                        x, y, z = others[i], others[j], others[k]
                        if not (V[:, x] ^ V[:, y] ^ V[:, z] ^ V[:, a]).any():
                            stats['candidate_triples'] += 1
                            S5 = tuple(sorted((a, b, int(x), int(y), int(z))))
                            cand.add(S5)
                            pins_seen.setdefault(S5, set()).add((a, b))
                            slices_seen.setdefault(S5, []).append([a, b, rel, int(len(R))])
        allrows = np.vstack([X] + ([np.array(extra_rows, dtype=np.uint8)] if extra_rows else []))
        found = []
        graded = 0
        for S in sorted(cand):
            proj = {tuple(int(c) for c in row) for row in np.unique(allrows[:, list(S)], axis=0)}
            if len(proj) > 24 or not any(proj <= P for P in PAT_LIST):
                continue
            graded += 1
            w = self.words(S)
            lab = PATTERNS.get(w)
            if lab:
                cls, pa, pb = lab
                pair = [S[pa], S[pb]]
                found.append({'set': list(S), 'class': cls, 'pair': pair})
                # a kind set that was also a candidate under another pin, earlier in the order of pairs: the case in
                # which a reader that skips a set already failed under one pin would never grade it under its own pin
                own = tuple(sorted(pair))
                if any(p < own for p in pins_seen[S] if p != own):
                    stats['kind_seen_first_under_wrong_pin'] = stats.get('kind_seen_first_under_wrong_pin', 0) + 1
                    stats.setdefault('wrong_pin_events', []).append({'set': list(S), 'class': cls, 'pin': pair,
                                                                     'slices': slices_seen[S]})
        stats['candidate_sets'] = len(cand); stats['graded'] = graded
        return found, stats


def direct_count(knots, S):
    s = Minisat22(bootstrap_with=clauses(knots))
    c = sum(1 for w in W5 if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)]))
    s.delete()
    return c


def main():
    law, seeds, out = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        grow = lambda s: grow_walk.grow(s, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        grow = lambda s: grow_chance.grow(s, 650, 0.9)
    rows = []
    t0 = time.time()
    for sd in seeds:
        t1 = time.time()
        h = grow(sd)
        st = [tuple(sorted(k)) for k in h['start']]; acc = [tuple(sorted(k)) for k in h['accepted']]
        stalled = h['stalled_after_births'] is not None
        row = {'seed': sd, 'stalled': stalled, 'births': len(acc), 'reads': {}}
        rng = random.Random(1_000_003 * sd + 17)
        for N in SIZES:
            i, nm, cut = prefix(st, acc, N)
            if not cut and (stalled or nm < N):
                row['reads'][N] = {'short': True, 'names': nm}
                continue
            kn = st + acc[:i]
            rd = Reader(kn, rng)
            found, stats = rd.read()
            rd.close()
            row['reads'][N] = {'births': i, 'names': nm, 'knots': len(kn), 'sets': found, **stats}
        allsets = sorted({tuple(x['set']) for v in row['reads'].values() for x in v.get('sets', [])})
        row['direct'] = {}
        for N, v in row['reads'].items():
            if 'sets' in v:
                kn = st + acc[:v['births']]
                row['direct'][N] = {' '.join(map(str, S)): direct_count(kn, S) for S in allsets}
        row['seconds'] = round(time.time() - t1, 1)
        rows.append(row)
        print(sd, stalled, {N: (v.get('names'), len(v['sets']) if 'sets' in v else 'short', v.get('candidate_sets'),
                                v.get('graded'), v.get('min_rows')) for N, v in row['reads'].items()}, row['seconds'],
              flush=True)
        Path(out).write_text(json.dumps({'law': law, 'rows': rows}) + '\n')
    print('total seconds', round(time.time() - t0, 1))


if __name__ == '__main__':
    main()
