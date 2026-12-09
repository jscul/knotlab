"""Referee rerun of the short-history sample (brief items 5 and 6) with a reader written here.

Histories are regrown with the same growers and seeds (law A: ONE-LAW-CHANCE grow_chance.grow(seed, 60, 0.9); walk law:
SELF-LAYER-LAW grow_walk.grow(seed, 60, 0.9, 0.5)), or read from stored knots (--stored FILE: the authors' sample output,
whose histories_with_kind carry every accepted write).

States at a read: built name by name from the whole read stage (each name doubles the rows, then every knot whose largest
name it is removes its all-equal rows), independent of the write order; compared with a write-order state list (fresh
third: z = not x where x = y, both values elsewhere; old third: filter), which also gives the authors' 'unread' rule
(more than 10^6 states after some write up to the read; sticky).

Reader: for each pair {a, b} and sign r, the parities u with a in u, b not in u, |u| = 4 that are constant on the states
with that sign are found from the GF(2) null space of 160 sampled difference rows (a superset), then checked on every
state with that sign. Each such five-name set is classified by its full projection (all states) against every labelling
of the three classes; other_candidates counts the distinct candidate sets that are not of the kind.

Usage: ref_sample.py LAW START COUNT OUT.json [--extcap ROWS] | ref_sample.py --stored FILE OUT.json
"""
from itertools import combinations
from pathlib import Path
from collections import Counter
import argparse
import json
import random
import sys
import time

import numpy as np

from ref_common import classify

ROOT = Path(__file__).resolve().parents[3]
READS = (20, 40, 60)
ROWCAP = 1_000_000


def build_states(knots, n, cap):
    """Name by name. Returns uint8 array (rows x n) or None if any step passes cap rows."""
    bymax = {}
    for k in knots:
        bymax.setdefault(max(k), []).append(k)
    X = np.zeros((1, 0), dtype=np.uint8)
    for v in range(n):
        m = len(X)
        X = np.vstack([np.hstack([X, np.zeros((m, 1), np.uint8)]), np.hstack([X, np.ones((m, 1), np.uint8)])])
        for a, b, c in bymax.get(v, ()):
            X = X[~((X[:, a] == X[:, b]) & (X[:, a] == X[:, c]))]
        if len(X) > cap:
            return None
    return X


class WriteOrder:
    """The write-order state list, kept only to apply the authors' sticky cap rule."""

    def __init__(self, start):
        names = sorted({v for k in start for v in k})
        self.n = len(names)
        assert names == list(range(self.n))
        self.X = build_states(start, self.n, 10**9)
        self.over = False

    def write(self, k):
        if self.over:
            return
        new = [v for v in k if v >= self.n]
        if new:
            assert len(new) == 1 and new[0] == self.n
            x, y = [v for v in k if v != new[0]]
            X = self.X
            eq = X[:, x] == X[:, y]
            A = np.hstack([X[eq], 1 - X[eq][:, [x]]])
            ne = X[~eq]
            B = np.vstack([np.hstack([ne, np.zeros((len(ne), 1), np.uint8)]), np.hstack([ne, np.ones((len(ne), 1), np.uint8)])])
            self.X = np.vstack([A, B]); self.n += 1
        else:
            a, b, c = k
            self.X = self.X[~((self.X[:, a] == self.X[:, b]) & (self.X[:, a] == self.X[:, c]))]
        if len(self.X) > ROWCAP:
            self.over = True; self.X = None


def nullspace(D):
    """GF(2) null space of D (m x n, uint8) as a list of int bitmasks."""
    A = D.copy() & 1
    m, n = A.shape
    piv = []; r = 0
    for c in range(n):
        if r == m:
            break
        nz = np.flatnonzero(A[r:, c])
        if len(nz) == 0:
            continue
        p = r + nz[0]
        if p != r:
            A[[r, p]] = A[[p, r]]
        rows = np.flatnonzero(A[:, c]); rows = rows[rows != r]
        A[rows] ^= A[r]
        piv.append(c); r += 1
    pivset = set(piv)
    basis = []
    for f in range(n):
        if f in pivset:
            continue
        v = 1 << f
        for i, pc in enumerate(piv):
            if A[i, f]:
                v |= 1 << pc
        basis.append(v)
    return basis


def span(basis):
    V = np.zeros(1, dtype=np.int64)
    for b in basis:
        V = np.concatenate([V, V ^ np.int64(b)])
    return V


def popcount(V):
    V = V.copy(); c = np.zeros(len(V), dtype=np.int64)
    while V.any():
        c += V & 1; V >>= 1
    return c


def kind_sets(X, rng):
    N, n = X.shape
    P = [np.packbits(X[:, v]) for v in range(n)]
    valid = np.packbits(np.ones(N, dtype=np.uint8))
    status = {}   # 5-set -> class list or None
    for a, b in combinations(range(n), 2):
        d = X[:, a] ^ X[:, b]
        dab = P[a] ^ P[b]
        for rel in (0, 1):
            idx = np.flatnonzero(d == rel)
            if len(idx) < 2:
                continue
            Mk = (dab if rel else (~dab & valid))
            samp = idx if len(idx) <= 160 else np.sort(np.array(rng.sample(range(len(idx)), 160)))
            if len(idx) > 160:
                samp = idx[samp]
            D = X[samp] ^ X[samp[0]]
            basis = nullspace(D)
            if len(basis) > 22:
                basis = nullspace(X[idx] ^ X[idx[0]])
            if len(basis) > 22:
                cand = []
                others = [v for v in range(n) if v not in (a, b)]
                for t in combinations(others, 3):
                    cand.append(t)
            else:
                V = span(basis)
                pc = popcount(V)
                sel = V[(pc == 4) & ((V >> a) & 1 == 1) & ((V >> b) & 1 == 0)]
                cand = [tuple(i for i in range(n) if (int(u) >> i) & 1 and i != a) for u in sel]
            for t in cand:
                key = tuple(sorted((a, b) + tuple(t)))
                if key in status:
                    continue
                par = P[a] ^ P[t[0]] ^ P[t[1]] ^ P[t[2]]
                pm = par & Mk
                if not (not pm.any() or np.array_equal(pm, Mk)):
                    continue
                code = np.zeros(N, dtype=np.int64)
                for v in key:
                    code = code * 2 + X[:, v]
                present = np.flatnonzero(np.bincount(code, minlength=32))
                words = {tuple((int(w) >> (4 - i)) & 1 for i in range(5)) for w in present}
                cl = classify(words, list(key)) if len(words) == 24 else []
                status[key] = cl or None
    found = [{'set': list(k), 'classes': [list(c) for c in v]} for k, v in status.items() if v]
    other = sum(1 for v in status.values() if v is None)
    return found, other


def read_history(seed, start, acc, stalled, extcap):
    row = {'seed': seed, 'stalled': stalled, 'births': len(acc), 'reads': {}}
    rng = random.Random(seed * 7 + 1)
    W = WriteOrder(start)
    done = 0
    for r in READS:
        while done < min(r, len(acc)):
            W.write(acc[done]); done += 1
        stage = start + acc[:done]
        n = max(max(k) for k in stage) + 1
        rec = {'birth': done, 'names': n, 'unread_by_rule': W.over}
        X = build_states(stage, n, extcap if W.over else 40 * ROWCAP)
        if X is None:
            rec['read'] = False
        else:
            rec['read'] = True; rec['states'] = int(len(X))
            if not W.over:
                wa = np.sort(W.X.astype(np.int64) @ (1 << np.arange(n, dtype=np.int64)))
                xb = np.sort(X.astype(np.int64) @ (1 << np.arange(n, dtype=np.int64)))
                rec['state_lists_agree'] = bool(np.array_equal(wa, xb))
            found, other = kind_sets(X, rng)
            rec['sets'] = found; rec['other_candidates'] = other
        row['reads'][r] = rec
    return row


def tally(rows):
    st = Counter()
    for row in rows:
        tag = 'stalled' if row['stalled'] else 'growing'
        st['histories'] += 1; st['stalled'] += row['stalled']
        for r, rec in row['reads'].items():
            if rec['unread_by_rule']:
                st[f'unread_{r}_{tag}'] += 1
                if rec.get('read'):
                    st[f'extended_read_{r}_{tag}'] += 1
                    st[f'extended_with_kind_{r}_{tag}'] += bool(rec['sets'])
                continue
            st[f'read_{r}_{tag}'] += 1
            st[f'with_kind_{r}_{tag}'] += bool(rec['sets'])
            st[f'other_candidates_{r}_{tag}'] += rec['other_candidates']
            st['state_list_disagreements'] += (rec.get('state_lists_agree') is False)
    return dict(st)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('args', nargs='+')
    ap.add_argument('--stored'); ap.add_argument('--extcap', type=int, default=0)
    a = ap.parse_args()
    t0 = time.time(); rows = []
    if a.stored:
        out = a.args[0]
        d = json.loads(Path(a.stored).read_text())
        for h in d['histories_with_kind']:
            kn = [tuple(sorted(k)) for k in h['knots']]
            start, acc = kn[:1], kn[1:]
            rows.append(read_history(h['seed'], start, acc, h['stalled'], max(a.extcap, ROWCAP * 4)))
            print(h['seed'], {r: (x.get('states'), [(s['set'], s['classes']) for s in x.get('sets', [])]) for r, x in rows[-1]['reads'].items()}, flush=True)
    else:
        law, s0, count, out = a.args[0], int(a.args[1]), int(a.args[2]), a.args[3]
        if law == 'walk':
            sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
            import grow_walk
            grow = lambda s: grow_walk.grow(s, max(READS), 0.9, 0.5)
        else:
            sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
            import grow_chance
            grow = lambda s: grow_chance.grow(s, max(READS), 0.9)
        for s in range(s0, s0 + count):
            h = grow(s)
            start = [tuple(sorted(k)) for k in h['start']]; acc = [tuple(sorted(k)) for k in h['accepted']]
            row = read_history(s, start, acc, h['stalled_after_births'] is not None, a.extcap)
            row['knots'] = [list(k) for k in start + acc]
            rows.append(row)
            if any(x.get('sets') for x in row['reads'].values()):
                print(s, {r: [(z['set'], z['classes']) for z in x.get('sets', [])] for r, x in row['reads'].items()}, flush=True)
    res = {'stats': tally(rows), 'seconds': round(time.time() - t0, 1), 'rows': rows}
    Path(out).write_text(json.dumps(res) + '\n')
    print(res['stats'], res['seconds'], flush=True)


if __name__ == '__main__':
    main()
