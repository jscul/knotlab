"""Referee R1, claim 5: regrow law A with this referee's own generator and exact whole-stage gate.

Draw (as described in the brief and growth.py's Held.draw): Python random.Random(seed); per raw draw a uniform held
pair from the sorted list of distinct held pairs (rng.choice), then for the third rng.random() < 9/10 gives a uniform
present name rng.randrange(n), else the next fresh name n. A sorted triple with a repeated name or already written
spends the draw. Gate (exact, written here): the stage with the offer added must keep, on every triple of present
names, all eight words if the triple is unwritten and the six mixed words if it is written. No shortcut for fresh offers.

Coverage by a bank of full states (bit-packed per name), then one SAT call per (triple, word class) still uncovered.
Usage: r5_regrow.py SEED BIRTHS
"""
import gzip
import json
import random
import sys
import time
from pathlib import Path
from bisect import insort

import numpy as np
from pysat.solvers import Solver

STUDY = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / 'results'
MAXBANK = 256


class Gate:
    def __init__(self, knots, n):
        self.knots = list(knots)
        self.n = n
        self.rng = np.random.default_rng(7)
        self.bank = self._states(self.knots, n, 64)
        self.T = None

    def _solver(self, knots):
        s = Solver(name='m22')
        for a, b, c in knots:
            s.add_clause([a + 1, b + 1, c + 1])
            s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        return s

    def _states(self, knots, n, k):
        s = self._solver(knots)
        out = []
        for _ in range(k):
            ph = [(v + 1) * (1 if self.rng.random() < 0.5 else -1) for v in range(n)]
            s.set_phases(ph)
            assert s.solve()
            m = s.get_model()
            out.append(np.array([1 if (v < len(m) and m[v] > 0) else 0 for v in range(n)], dtype=np.uint8))
        s.delete()
        return out

    _cache = {}

    @classmethod
    def triples(cls, n):
        if n not in cls._cache:
            cls._cache.clear()
            a, b, c = np.array([t for t in __import__('itertools').combinations(range(n), 3)], dtype=np.int32).T
            cls._cache[n] = (a, b, c)
        return cls._cache[n]

    def check(self, t):
        """Exact verdict on the stage plus t; on acceptance the bank is kept for the new stage."""
        a0, b0, c0 = t
        n = max(self.n, c0 + 1)
        fresh = c0 >= self.n
        cand = []
        for st in self.bank:
            if fresh:
                x = np.zeros(n, dtype=np.uint8)
                x[:self.n] = st
                if st[a0] == st[b0]:
                    x[c0] = 1 - st[a0]
                    cand.append(x)
                else:
                    y = x.copy()
                    x[c0] = 0
                    y[c0] = 1
                    cand += [x, y]
            elif not (st[a0] == st[b0] == st[c0]):
                cand.append(st)
        knots = self.knots + [t]
        written = set(knots)
        A, B, C = self.triples(n)
        # required classes: class index 2*(xa^xb) + (xa^xc); class 0 is the all-equal pair of words
        need = np.ones((len(A), 4), dtype=bool)
        keys = A.astype(np.int64) * n * n + B.astype(np.int64) * n + C
        wkeys = np.array(sorted(x * n * n + y * n + z for x, y, z in written), dtype=np.int64)
        isw = np.isin(keys, wkeys)
        need[isw, 0] = False
        unc = need.copy()

        def cover(states):
            if not states:
                return
            M = np.array(states, dtype=np.uint8)        # m x n
            P = np.packbits(M.T, axis=1)                 # n x ceil(m/8), bits over states
            valid = np.packbits(np.ones(len(states), dtype=np.uint8))
            idx = np.flatnonzero(unc.any(axis=1))
            Xab = P[A[idx]] ^ P[B[idx]]
            Xac = P[A[idx]] ^ P[C[idx]]
            for cls in range(4):
                u, v = cls >> 1, cls & 1
                m1 = Xab if u else (~Xab & valid)
                m2 = Xac if v else (~Xac & valid)
                pres = (m1 & m2).any(axis=1)
                unc[idx[pres], cls] = False
        cover(cand)
        solver = None
        found = []
        # uncovered first on the offer's own names, so a refusal is found early
        rows = np.argwhere(unc)
        if len(rows):
            touch = np.isin(A[rows[:, 0]], t) | np.isin(B[rows[:, 0]], t) | np.isin(C[rows[:, 0]], t)
            rows = np.concatenate((rows[touch], rows[~touch]))
        for r, cls in rows:
            if not unc[r, cls]:
                continue
            if solver is None:
                solver = self._solver(knots)
            a, b, c = int(A[r]), int(B[r]), int(C[r])
            u, v = cls >> 1, cls & 1
            pins = [-(a + 1), (b + 1) if u else -(b + 1), (c + 1) if v else -(c + 1)]
            if not solver.solve(assumptions=pins):
                solver.delete()
                return False
            m = solver.get_model()
            st = np.array([1 if (vv < len(m) and m[vv] > 0) else 0 for vv in range(n)], dtype=np.uint8)
            found.append(st)
            cover([st])
        if solver is not None:
            solver.delete()
        bank = cand + found
        if len(bank) > MAXBANK:
            keep = self.rng.choice(len(bank), MAXBANK, replace=False)
            bank = [bank[i] for i in sorted(keep)]
        self.bank = bank
        self.knots = knots
        self.n = n
        return True


def regrow(seed, births, start=((0, 1, 2),)):
    rng = random.Random(seed)
    knots = [tuple(sorted(k)) for k in start]
    n = max(max(k) for k in knots) + 1
    have = set(knots)
    pairs = []
    pairset = set()

    def hold(t):
        a, b, c = t
        for p in ((a, b), (a, c), (b, c)):
            if p not in pairset:
                pairset.add(p)
                insort(pairs, p)
    for k in knots:
        hold(k)
    gate = Gate(knots, n)
    accepted, payers, offers = [], [], {'fresh_ok': 0, 'fresh_no': 0, 'old_ok': 0, 'old_no': 0, 'repeat': 0}
    while len(accepted) < births:
        members = list(rng.choice(pairs))
        pair = tuple(members)
        nxt = n
        while len(members) < 3:
            if rng.random() < 0.9:
                members.append(rng.randrange(n))
            else:
                members.append(nxt)
                nxt += 1
        t = tuple(sorted(members))
        if len(set(t)) < 3 or t in have:
            offers['repeat'] += 1
            continue
        fresh = t[-1] >= n
        ok = gate.check(t)
        offers[('fresh' if fresh else 'old') + ('_ok' if ok else '_no')] += 1
        if ok:
            accepted.append(t)
            payers.append(pair)
            have.add(t)
            hold(t)
            n = max(n, t[-1] + 1)
    return accepted, payers, offers


def main():
    seed, births = int(sys.argv[1]), int(sys.argv[2])
    t0 = time.time()
    acc, pay, offers = regrow(seed, births)
    stored = json.loads(gzip.decompress((STUDY / 'histories' / f'A_s{seed}_b3000.json.gz').read_bytes()))
    sa = [tuple(k) for k in stored['accepted'][:births]]
    sp = [tuple(p) for p in stored['payers'][:births]]
    first_diff = next((i for i, (x, y) in enumerate(zip(acc, sa)) if x != y), None)
    pay_diff = next((i for i, (x, y) in enumerate(zip(pay, sp)) if x != y), None)
    res = {'seed': seed, 'births': births, 'identical_accepted': acc == sa, 'first_difference': first_diff,
           'identical_payers': pay == sp, 'first_payer_difference': pay_diff, 'offers': offers,
           'names': max(max(k) for k in acc) + 1, 'seconds': round(time.time() - t0, 1)}
    (OUT / f'r5_regrow_A_s{seed}_b{births}.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res))


if __name__ == '__main__':
    main()
