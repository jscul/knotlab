"""Does a set's hidden information grow as it fixes the same few old names? (Design: the stand-in advisor's, 2026-12-10.)

S is names 100 to 115 (the law's names). For an order of a stage's knots, a prefix is a leading run of it; names of S not
yet in a prefix are free. On a prefix:
  S's bits = 16 − log2|R| (R is S's words), exact, and never falling along an order (an added knot only removes words);
  H_k = log2|C_k(R)| − log2|R| for k = 2..8, S's facts beyond k-name parts (C_k: the words agreeing with every k-name part);
  for a set B of outside names, i(B) (the bits B's word fixes in S) and E_m(B) = log2|C_m(R)| − log2|∪_b C_m(R(b))|, m = 2..4
  (the given-busy-names study's union form); rho4 = H_4 − E_4(F4).
F4 is the four names S's word fixes most on the whole 1,200-name stage (the same stage in every order), F4' the names ranked
5 to 8: every name's share of S's words under which it is forced is estimated on up to SAMPLE words of R (one per flip pair,
seeded), the TOP names by that share and every name tied with the last are read exactly, i(x) = log2|R| − log2|R(x=0)|, and
the four (then the next four) with the largest exact i are taken, ties to the older.
Orders: the law's (start, then accepted knots); two re-readings of the 1,200-name stage by random peeling and one by the
pair rule (the order-free study's frozen re-order code, reorder.py, copied unchanged). Reads in each order:
  the name grid, prefixes with at most 150, 300, 600 and 1,200 names (i(F4) is read on a prefix whose R is full only at
  600 names; E is 0 there by the bound E_m <= H_m);
  matched S-bits: the shortest prefix whose S's bits reach t times the final stage's, t = 1/2 and 3/4 (bisection on
  prefix length).
At the final stage: the share of pairs of words of R differing in one name of S whose sets of allowed F4 words are disjoint.
Run from the repository root:
  .venv/bin/python -B research/FIX-RATE-20261210-001/fixrate.py HISTORY.json.gz OUT.json
"""
from itertools import combinations
from math import log2
from pathlib import Path
import gzip
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/EMERGENT-RATE-20261210-001'))
import reorder as RO   # noqa: E402
import windows as WN   # noqa: E402

S = list(range(100, 116))
M = len(S)
FULL = 1 << M
SIZES = (150, 300, 600, 1200)
TARGETS = (0.5, 0.75)
KS = tuple(range(2, 9))
SAMPLE = 64
TOP = 12
PARTS = {k: [(T, tuple(2 if M - 1 - a in T else 1 for a in range(M))) for T in combinations(range(M), k)] for k in KS}


def prefix_by_names(order, N):
    seen, out = set(), []
    for k in order:
        new = seen | set(k)
        if len(new) > N:
            break
        seen = new; out.append(k)
    return out


class Stage:
    def __init__(self, knots):
        self.knots = knots
        self.names = sorted({v for k in knots for v in k})
        self.s = Solver(name='cadical153')
        for k in knots:
            self.s.add_clause([v + 1 for v in k]); self.s.add_clause([-(v + 1) for v in k])
        self.nv = max(self.names + S) + 2
        nm = set(self.names)
        self.present = [j for j, v in enumerate(S) if v in nm]

    def act(self):
        self.nv += 1
        return self.nv

    def count(self, assume=(), limit=None):
        """How many words S takes with `assume` held (absent names of S free), stopping above `limit`."""
        a = self.act()
        P = self.present
        n = 0
        mult = 1 << (M - len(P))
        while self.s.solve(assumptions=list(assume) + [a]):
            m = self.s.get_model()
            n += 1
            if limit is not None and n * mult > limit:
                break
            self.s.add_clause([-a] + [-(S[j] + 1) if m[S[j]] > 0 else (S[j] + 1) for j in P])
        self.s.add_clause([-a])
        return n * mult

    def words(self, assume=()):
        """S's words with `assume` held (absent names of S free), as ints with S[j] at bit j."""
        a = self.act()
        P = self.present
        out = []
        while self.s.solve(assumptions=list(assume) + [a]):
            m = self.s.get_model()
            w = sum(1 << j for j in P if m[S[j]] > 0)
            out.append(w)
            self.s.add_clause([-a] + [-(S[j] + 1) if (w >> j) & 1 else (S[j] + 1) for j in P])
        self.s.add_clause([-a])
        for j in range(M):
            if j not in P:
                out = out + [w | (1 << j) for w in out]
        return np.array(sorted(out), dtype=np.int64)

    def forced_share(self, R, rng):
        """For every name outside S, the share of sampled words of R under which it is forced."""
        P = self.present
        reps = sorted({min(int(w), int(w) ^ (FULL - 1)) for w in R})
        sample = reps if len(reps) <= SAMPLE else rng.sample(reps, SAMPLE)
        cand = [v for v in self.names if v not in set(S)]
        forced = {v: 0 for v in cand}
        for w in sample:
            assume = [(S[j] + 1) if (w >> j) & 1 else -(S[j] + 1) for j in P]
            assert self.s.solve(assumptions=assume)
            m = self.s.get_model()
            val = {v: m[v] > 0 for v in cand}
            free = set()
            for v in cand:
                if v in free:
                    continue
                if self.s.solve(assumptions=assume + [-(v + 1) if val[v] else (v + 1)]):
                    m2 = self.s.get_model()
                    for u in cand:
                        if (m2[u] > 0) != val[u]:
                            free.add(u)
                else:
                    forced[v] += 1
        return {v: forced[v] / len(sample) for v in cand}, len(sample)


def masks(R, ks=KS):
    rbits = [(R >> j) & 1 for j in range(M)]
    mask = np.ones((2,) * M, dtype=bool)
    out = {}
    for k in ks:
        for T, sh in PARTS[k]:
            table = np.zeros(1 << k, dtype=bool)
            table[sum(rbits[t] << i for i, t in enumerate(T))] = True
            if table.all():
                continue
            mask &= table.reshape(sh)
        out[k] = mask.reshape(-1).copy() if k <= 4 else int(mask.sum())
    return out


def explain(st, R, CR, B, classes=False):
    """i(B) and E_m(B) for m = 2..4; with classes, also each word of R's allowed words of B."""
    B = [v for v in B if v in set(st.names)]
    if not B:
        return {'names': [], 'words_of_B': 1, 'i': 0.0, 'E': {m: 0.0 for m in (2, 3, 4)}}
    a = st.act()
    Bw = []
    while st.s.solve(assumptions=[a]):
        m = st.s.get_model()
        w = [m[v] > 0 for v in B]
        Bw.append(w)
        st.s.add_clause([-a] + [-(v + 1) if b else (v + 1) for v, b in zip(B, w)])
    st.s.add_clause([-a])
    union = {m: np.zeros(FULL, dtype=bool) for m in (2, 3, 4)}
    joint = 0
    member = np.zeros((FULL, len(Bw)), dtype=bool) if classes else None
    for c, w in enumerate(Bw):
        Rb = st.words([(v + 1) if b else -(v + 1) for v, b in zip(B, w)])
        joint += len(Rb)
        if classes:
            member[Rb, c] = True
        if len(Rb) < FULL:
            cm = masks(Rb, ks=(2, 3, 4))
        else:
            cm = {m: np.ones(FULL, dtype=bool) for m in (2, 3, 4)}
        for m in (2, 3, 4):
            union[m] |= cm[m]
    E = {m: log2(int(CR[m].sum())) - log2(int(union[m].sum())) for m in (2, 3, 4)}
    out = {'names': B, 'words_of_B': len(Bw), 'i': log2(len(R)) + log2(len(Bw)) - log2(joint), 'E': E}
    if classes:
        out['_member'] = member
    return out


def read(knots, F, read_i=True):
    """Full read of one prefix: S's bits, H_2..H_8, and F4 and F4' (i, E_2..E_4)."""
    t0 = time.time()
    st = Stage(knots)
    R = st.words()
    rec = {'names': len(st.names), 'knots': len(knots), 'present_of_S': len(st.present), 'words': int(len(R)),
           'S_bits': M - log2(len(R))}
    if len(R) == FULL:
        rec['H'] = {k: 0.0 for k in KS}
        for key in ('F4', "F4'"):
            if read_i:
                CR = {m: np.ones(FULL, dtype=bool) for m in (2, 3, 4)}
                rec[key] = explain(st, R, CR, F[key])
            else:
                rec[key] = {'names': F[key], 'i': None, 'E': {m: 0.0 for m in (2, 3, 4)}}
        rec['seconds'] = round(time.time() - t0, 1)
        return rec
    C = masks(R)
    cnt = {k: (int(C[k].sum()) if k <= 4 else C[k]) for k in KS}
    rec['H'] = {k: log2(cnt[k]) - log2(len(R)) for k in KS}
    for key in ('F4', "F4'"):
        rec[key] = explain(st, R, C, F[key])
    rec['rho4'] = rec['H'][4] - rec['F4']['E'][4]
    rec['seconds'] = round(time.time() - t0, 1)
    return rec


def matched(order, target_bits):
    """The shortest prefix (in knots) whose S's bits reach target_bits; bits never fall along an order."""
    limit = FULL * 2 ** (-target_bits)
    lo, hi = 1, len(order)          # bits(prefix(hi)) >= target; find least such length
    while lo < hi:
        mid = (lo + hi) // 2
        if Stage(order[:mid]).count(limit=limit) <= limit:
            hi = mid
        else:
            lo = mid + 1
    return lo


def main():
    hp, outp = sys.argv[1], sys.argv[2]
    h = json.loads(gzip.open(hp).read())
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    t0 = time.time()
    full, _ = WN.prefix(start, acc, SIZES[-1])
    st = Stage(full)
    R = st.words()
    C = masks(R)
    f, n = st.forced_share(R, random.Random(h['seed'] * 11 + 5))
    ranked = sorted(f, key=lambda v: (-f[v], v))
    cut = f[ranked[TOP - 1]]
    cands = [v for v in ranked if f[v] >= cut]
    ex = {v: log2(len(R)) - log2(len(st.words([-(v + 1)]))) for v in cands}
    by_i = sorted(cands, key=lambda v: (-ex[v], v))
    F = {'F4': by_i[:4], "F4'": by_i[4:8]}
    fin = explain(st, R, C, F['F4'], classes=True)
    member = fin.pop('_member')
    pos = {int(w): k for k, w in enumerate(R)}
    pairs = disjoint = 0
    for w in R:
        for j in range(M):
            u = int(w) ^ (1 << j)
            if u > int(w) and u in pos:
                pairs += 1
                disjoint += not np.any(member[int(w)] & member[u])
    out = {'arm': h['arm'], 'seed': h['seed'], 'F': F,
           'top': [{'name': v, 'forced_share': f[v], 'i': ex[v]} for v in by_i], 'sampled_words': n,
           'flip_pairs': pairs, 'flip_pairs_disjoint_F4': disjoint, 'final_S_bits': M - log2(len(R)), 'orders': {}}
    print('F', F, 'flip pairs', pairs, disjoint, round(time.time() - t0, 1), flush=True)
    law = start + acc[:len(full) - len(start)]
    assert law == full
    orders = {'law': law}
    for r in range(2):
        o = RO.random_order(full, random.Random(h['seed'] * 101 + r + 1))
        orders[f'peeling {r + 1}'] = o
    orders['pair rule'] = RO.pair_order(full, random.Random(h['seed'] * 103 + 7))
    fb = out['final_S_bits']
    for name, order in orders.items():
        if order is None:
            out['orders'][name] = None
            print(name, 'none', flush=True)
            continue
        assert sorted(order) == sorted(full)
        grid = {}
        for N in SIZES:
            kn = prefix_by_names(order, N)
            grid[str(N)] = read(kn, F, read_i=(N in (600, 1200)))
        mt = {}
        for t in TARGETS:
            L = matched(order, t * fb)
            rec = read(order[:L], F)
            rec['length'] = L
            mt[str(t)] = rec
        out['orders'][name] = {'grid': grid, 'matched': mt}
        print(name, [(N, round(grid[str(N)]['S_bits'], 2), round(grid[str(N)]['H'][4], 2)) for N in SIZES],
              {t: (mt[t]['knots'], round(mt[t]['F4']['i'], 2), round(mt[t]['H'][4], 2), round(mt[t]['F4']['E'][4], 2)) for t in mt},
              round(time.time() - t0, 1), flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(out) + '\n')
    print(h['arm'], h['seed'], 'done', out['seconds'], flush=True)


if __name__ == '__main__':
    main()
