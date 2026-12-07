"""Claim 4: the referee's own A461 upper with its own exact whole-stage gate.

Draw: a uniform distinct held pair; with chance 9/10 a uniform present name (payer endpoints
included), otherwise the next fresh name. An endpoint third, an already written knot or a refused
gate spends the draw and leaves the stage unchanged.
Gate (exact): after the write every written triple keeps its six mixed words and every other
triple of present names all eight. A pool of models (bitsets, 64 per word) covers triple-words;
every required triple-word the pool does not cover gets its own SAT call. For an old write the
triples meeting the new knot are scanned first (a refusal there ends the check); acceptance
always scans every triple. For a fresh write only triples containing the fresh name can change
(every earlier state extends to the new name), and those are scanned.

Modes:
  sim.py --seed S --births B [--every 50]           grow and record offers and checkpoints
  sim.py --replay RUN.json --births B               check an author's accepted sequence with this gate
Run from the repository root under a memory cap, e.g.
  prlimit --as=8589934592 -- .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/referee-R1/sim.py --seed 101 --births 600
"""
from argparse import ArgumentParser
from collections import Counter
from math import comb
from time import perf_counter
import json
import random

import numpy as np
from pysat.solvers import Solver

import nae

NMAX = 420
ACT0 = NMAX + 10


def colex(n):
    """All triples i<j<k<n in colex order (sorted by k, then j, then i)."""
    out = np.empty((comb(n, 3), 3), dtype=np.int32)
    p = 0
    for k in range(2, n):
        for j in range(1, k):
            out[p:p + j, 0] = np.arange(j)
            out[p:p + j, 1] = j
            out[p:p + j, 2] = k
            p += j
    return out


TRI = colex(NMAX)


def tindex(t):
    i, j, k = sorted(t)
    return comb(k, 3) + comb(j, 2) + i


class Gate:
    def __init__(self, base, seed):
        self.rng = random.Random(seed ^ 0x5EED)
        self.knots = [tuple(sorted(k)) for k in base]
        self.written = set(self.knots)
        self.n = max(max(k) for k in self.knots) + 1
        self.s = Solver(name='g4', bootstrap_with=nae.clauses(self.knots))
        self.act = ACT0
        self.B = np.zeros((NMAX, 1), dtype=np.uint64)  # bit j of B[v, c] = value of v in model 64c+j
        self.valid = np.zeros(1, dtype=np.uint64)
        self.wmask = np.zeros(comb(NMAX, 3), dtype=bool)
        for k in self.knots:
            self.wmask[tindex(k)] = True
        self.stats = Counter()
        for _ in range(64):
            self.s.set_phases([(v + 1) if self.rng.random() < 0.5 else -(v + 1) for v in range(self.n)])
            assert self.s.solve()
            self.add_model(self.s.get_model())

    # ---- pool
    def add_model(self, model, values=None):
        bits = np.array([1 if (v < len(model) and model[v] > 0) else 0 for v in range(self.n)], dtype=np.uint64) \
            if values is None else values
        free = ~self.valid
        if not free.any():
            self.B = np.concatenate([self.B, np.zeros((NMAX, 1), dtype=np.uint64)], axis=1)
            self.valid = np.concatenate([self.valid, np.zeros(1, dtype=np.uint64)])
            free = ~self.valid
        c = int(np.nonzero(free)[0][0])
        f = int(free[c])
        j = (f & -f).bit_length() - 1
        one = np.uint64(1 << j)
        self.B[:self.n, c] = (self.B[:self.n, c] & ~one) | (bits[:self.n] * one)
        self.B[self.n:, c] &= ~one
        self.valid[c] |= one

    def cap_pool(self, cap_words=6):
        # keep at most 64*cap_words models: drop random ones beyond that (only speed is affected)
        if len(self.valid) > cap_words:
            self.B = self.B[:, :cap_words]
            self.valid = self.valid[:cap_words]

    # ---- coverage
    def uncovered(self, tri, req_written, good):
        """Required triple-words not covered by the 'good' pool models. tri: (m,3) array."""
        BI, BJ, BK = self.B[tri[:, 0]], self.B[tri[:, 1]], self.B[tri[:, 2]]
        miss = []
        for w in range(8):
            x = (BI if w & 4 else ~BI) & (BJ if w & 2 else ~BJ) & (BK if w & 1 else ~BK) & good
            cov = (x != 0).any(axis=1)
            need = ~cov
            if w in (0, 7):
                need &= ~req_written
            idx = np.nonzero(need)[0]
            if len(idx):
                miss.append(np.stack([idx, np.full(len(idx), w)], axis=1))
        return np.concatenate(miss) if miss else np.zeros((0, 2), dtype=np.int64)

    def resolve(self, tri, miss, extra):
        """SAT each uncovered required triple-word under 'extra' assumptions; return (ok, models, witness)."""
        models = []
        if len(miss) == 0:
            return True, models, None
        alive = np.ones(len(miss), dtype=bool)
        T = tri[miss[:, 0]]
        W = miss[:, 1]
        for p in range(len(miss)):
            if not alive[p]:
                continue
            t = tuple(int(v) for v in T[p])
            w = int(W[p])
            lits = [(v + 1) if (w >> (2 - q)) & 1 else -(v + 1) for q, v in enumerate(t)]
            self.stats['sat_calls'] += 1
            if not self.s.solve(assumptions=lits + extra):
                return False, models, (t, format(w, '03b'))
            m = self.s.get_model()
            vals = np.array([1 if (v < len(m) and m[v] > 0) else 0 for v in range(self.n + 1)], dtype=np.int64)
            models.append(m)
            rest = np.nonzero(alive)[0]
            words = (vals[T[rest, 0]] << 2) | (vals[T[rest, 1]] << 1) | vals[T[rest, 2]]
            alive[rest[words == W[rest]]] = False
        return True, models, None

    # ---- offers
    def try_write(self, t, fresh):
        t = tuple(sorted(t))
        a, b, c = t
        self.act += 1
        act = self.act
        self.s.add_clause([a + 1, b + 1, c + 1, -act])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -act])
        if fresh:
            f = c  # the fresh name is the largest
            old_n = self.n
            self.n += 1
            # extend every pool model to f: forced when the other two agree, else random
            Bf = np.zeros(self.B.shape[1], dtype=np.uint64)
            same = ~(self.B[a] ^ self.B[b])
            rnd = np.array([self.rng.getrandbits(64) for _ in range(self.B.shape[1])], dtype=np.uint64)
            Bf = (same & ~self.B[a]) | (~same & rnd)
            self.B[f] = Bf
            lo, hi = comb(old_n, 3), comb(self.n, 3)
            tri = TRI[lo:hi]
            reqw = np.zeros(hi - lo, dtype=bool)
            reqw[tindex(t) - lo] = True
            miss = self.uncovered(tri, reqw, self.valid)
            ok, models, wit = self.resolve(tri, miss, [act])
            if not ok:
                self.n = old_n
                self.B[f] = 0
                self.s.add_clause([-act])
                self.stats['fresh_refused'] += 1
                return False, wit
        else:
            eq = ~(self.B[a] ^ self.B[b]) & ~(self.B[a] ^ self.B[c])
            good = self.valid & ~eq
            # local triples first: those containing a, b or c
            names = np.arange(self.n)
            loc = TRI[:comb(self.n, 3)]
            near = (np.isin(loc[:, 0], t) | np.isin(loc[:, 1], t) | np.isin(loc[:, 2], t))
            tri_l = loc[near]
            reqw_l = self.wmask[:comb(self.n, 3)][near].copy()
            reqw_l[np.nonzero((tri_l[:, 0] == a) & (tri_l[:, 1] == b) & (tri_l[:, 2] == c))[0]] = True
            miss = self.uncovered(tri_l, reqw_l, good)
            ok, models, wit = self.resolve(tri_l, miss, [act])
            if ok:
                for m in models:
                    self._add_temp(m, good_list := None)
                tri = loc
                reqw = self.wmask[:comb(self.n, 3)].copy()
                reqw[tindex(t)] = True
                good2 = self.valid & ~(~(self.B[a] ^ self.B[b]) & ~(self.B[a] ^ self.B[c]))
                miss = self.uncovered(tri, reqw, good2)
                ok, models2, wit = self.resolve(tri, miss, [act])
                models = models2
            if not ok:
                self.s.add_clause([-act])
                for m in models:
                    self.add_model(m)  # models of the larger stage are models of this one
                self.stats['old_refused'] += 1
                return False, wit
            # accepted: drop pool models violating the new knot
            bad = self.valid & ~(~(~(self.B[a] ^ self.B[b]) & ~(self.B[a] ^ self.B[c])))
            self.valid &= ~(~(self.B[a] ^ self.B[b]) & ~(self.B[a] ^ self.B[c]))
        # accept
        self.s.add_clause([act])
        self.knots.append(t)
        self.written.add(t)
        self.wmask[tindex(t)] = True
        for m in models:
            self.add_model(m)
        self.cap_pool()
        self.stats['fresh_accepted' if fresh else 'old_accepted'] += 1
        return True, None

    def _add_temp(self, m, _):
        # a model of the larger stage found on local triples: it satisfies the new knot, so it is
        # valid for both stages; adding it to the pool before the full scan only saves SAT calls
        self.add_model(m)


def held_pairs(knots):
    ps = set()
    for x, y, z in knots:
        ps |= {(x, y), (x, z), (y, z)}
    return ps


def summary(g, V, births, t0):
    ps = held_pairs(g.knots)
    return {'births': births, 'n': g.n, 'P': len(ps), 'touching_original': sum(1 for x, y in ps if x < V or y < V),
            'mixed': sum(1 for x, y in ps if (x < V) != (y < V)), 'pool_words': len(g.valid),
            'sat_calls': g.stats['sat_calls'], 'seconds': round(perf_counter() - t0, 1)}


def grow(seed, births, every):
    base, _, _, _ = nae.lowers()
    V = 47
    rng = random.Random(seed)
    g = Gate(base, seed)
    pairs = sorted(held_pairs(g.knots))
    pairset = set(pairs)
    offers = Counter()
    accepted = []
    checkpoints = []
    raw = 0
    t0 = perf_counter()
    while len(accepted) < births:
        raw += 1
        u, v = pairs[rng.randrange(len(pairs))]
        if rng.random() < 0.9:
            z = rng.randrange(g.n)
            fresh = False
        else:
            z = g.n
            fresh = True
        kind = 'fresh' if fresh else 'old'
        if z in (u, v):
            offers[(kind, 'endpoint')] += 1
            continue
        t = tuple(sorted((u, v, z)))
        if t in g.written:
            offers[(kind, 'repeat')] += 1
            continue
        k = sum(x < V for x in t)
        ok, wit = g.try_write(t, fresh)
        offers[(kind, k, int(ok))] += 1
        if ok:
            accepted.append((t, kind))
            for p in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])):
                if p not in pairset:
                    pairset.add(p)
                    pairs.append(p)
            if len(accepted) % every == 0:
                checkpoints.append(summary(g, V, len(accepted), t0))
                print(json.dumps(checkpoints[-1]), flush=True)
    return {'seed': seed, 'births': births, 'raw_draws': raw, 'offers': [[list(map(str, k)), c] for k, c in sorted(offers.items(), key=str)],
            'checkpoints': checkpoints, 'accepted': [[list(t), k] for t, k in accepted], 'stats': dict(g.stats),
            'seconds': round(perf_counter() - t0, 1)}


def replay(path, births):
    base, _, _, _ = nae.lowers()
    d = json.loads(open(path).read())
    g = Gate(base, 7)
    t0 = perf_counter()
    bad = []
    for i, (t, kind) in enumerate(d['accepted'][:births], 1):
        t = tuple(sorted(t))
        fresh = t[-1] == g.n
        assert (kind == 'fresh') == fresh, (i, t, kind, g.n)
        ok, wit = g.try_write(t, fresh)
        if not ok:
            bad.append({'birth': i, 'knot': t, 'missing': wit})
            break
        if i % 100 == 0:
            print(i, g.n, round(perf_counter() - t0, 1), flush=True)
    return {'run': str(path), 'births_checked': births if not bad else bad[0]['birth'], 'refused_by_referee_gate': bad,
            'stats': dict(g.stats), 'seconds': round(perf_counter() - t0, 1)}


if __name__ == '__main__':
    p = ArgumentParser()
    p.add_argument('--seed', type=int)
    p.add_argument('--births', type=int, required=True)
    p.add_argument('--every', type=int, default=50)
    p.add_argument('--replay')
    a = p.parse_args()
    if a.replay:
        out = replay(a.replay, a.births)
        name = f"replay_{a.replay.split('/')[-1].replace('.json', '')}_{a.births}.json"
    else:
        out = grow(a.seed, a.births, a.every)
        name = f'sim_47_s{a.seed}_b{a.births}.json'
    (nae.HERE / name).write_text(json.dumps(out) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k not in ('accepted', 'checkpoints')}))
