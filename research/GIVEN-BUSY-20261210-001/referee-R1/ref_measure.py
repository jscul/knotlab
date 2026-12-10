"""Referee R1's own reader for GIVEN-BUSY-20261210-001 (imports none of the authors' modules).

Stage: the longest prefix of start + accepted knots with at most N distinct names. Each knot (a, b, c) allows the states
where its names are not all equal. S = names 100..115, a word is an int with S[j] at bit j.
  R          S's words on the allowed states
  C_m(X)     the words on S whose every m-name part occurs in X (computed from scratch for each m, from all 2^16 words)
  H_m        log2|C_m(R)| - log2|R|
  R(b)       S's words with B's word held at b, found by testing each word of R with b assumed (no enumeration under b)
  E_m(B)     log2|C_m(R)| - log2|U_b C_m(R(b))|
  i(B)       log2|R| + log2|R_B| - log2 sum_b |R(b)|
  D_m        H_m(R) - H_m(R'), R' = S's words with the name's knots deleted
Usage (from the repository root):
  .venv/bin/python -B research/GIVEN-BUSY-20261210-001/referee-R1/ref_measure.py HISTORY OUT.json names=a,b,c [order=k:n1,n2,..]
"""
from itertools import combinations
from math import log2
import gzip
import json
import sys
import time

import numpy as np
from pysat.solvers import Solver

S = list(range(100, 116))
NS = len(S)
MS = (2, 3, 4, 5)
ALL = np.arange(1 << NS, dtype=np.int64)
PARTS = {m: list(combinations(range(NS), m)) for m in MS}


def load_stage(path, N=1200):
    h = json.loads(gzip.open(path).read())
    knots = [tuple(k) for k in h['start']]
    names = {v for k in knots for v in k}
    for k in h['accepted']:
        if len(names | set(k)) > N:
            return h, knots, names
        names |= set(k)
        knots.append(tuple(k))
    raise SystemExit('history never passes N names')


def new_solver(knots):
    s = Solver(name='glucose4')
    for k in knots:
        s.add_clause([v + 1 for v in k])
        s.add_clause([-(v + 1) for v in k])
    return s


def enumerate_words(knots, W):
    """All words on W over the allowed states, by blocking clauses in a fresh solver."""
    s = new_solver(knots)
    out = []
    while s.solve():
        m = s.get_model()
        w = 0
        for j, v in enumerate(W):
            assert abs(m[v]) == v + 1
            if m[v] > 0:
                w |= 1 << j
        out.append(w)
        s.add_clause([-(v + 1) if (w >> j) & 1 else (v + 1) for j, v in enumerate(W)])
    s.delete()
    return np.array(sorted(out), dtype=np.int64)


def lits(W, w):
    return [(v + 1) if (w >> j) & 1 else -(v + 1) for j, v in enumerate(W)]


def closure(R, m):
    """From scratch: every word on S whose every m-name part occurs in R."""
    R = np.asarray(R, dtype=np.int64)
    cand = ALL
    for T in PARTS[m]:
        code_R = np.zeros(len(R), dtype=np.int64)
        code_c = np.zeros(len(cand), dtype=np.int64)
        for i, t in enumerate(T):
            code_R |= ((R >> t) & 1) << i
            code_c |= ((cand >> t) & 1) << i
        occurs = np.zeros(1 << m, dtype=bool)
        occurs[code_R] = True
        cand = cand[occurs[code_c]]
    return cand


def Hm(R):
    C = {m: closure(R, m) for m in MS}
    return {m: log2(len(C[m])) - log2(len(R)) for m in MS}, C


def held(s, R, B, RB):
    """R(b) for each word b of B: the words of R that are allowed with b."""
    out = {}
    for b in RB:
        lb = lits(B, int(b))
        out[int(b)] = np.array([w for w in R if s.solve(assumptions=lits(S, int(w)) + lb)], dtype=np.int64)
    return out


def explain(s, knots, R, CR, B):
    RB = enumerate_words(knots, B)
    Rb = held(s, R, B, RB)
    joint = sum(len(x) for x in Rb.values())
    E, U, seen = {}, {}, []
    Cb = {b: {m: closure(x, m) for m in MS} for b, x in Rb.items() if len(x)}
    for m in MS:
        u = np.unique(np.concatenate([Cb[b][m] for b in Cb]))
        U[m] = u
        E[m] = log2(len(CR[m])) - log2(len(u))
    for b in Cb:
        seen.append(NS - log2(len(Cb[b][2])))
    return {'words_of_B': int(len(RB)), 'joint': int(joint), 'sizes_Rb': {str(b): int(len(x)) for b, x in Rb.items()},
            'i': log2(len(R)) + log2(len(RB)) - log2(joint), 'E': E, 'seen_mean': float(np.mean(seen))}, U, Rb


def main():
    hp, outp = sys.argv[1], sys.argv[2]
    opts = dict(a.split('=', 1) for a in sys.argv[3:])
    t0 = time.time()
    h, knots, names = load_stage(hp)
    deg = {}
    for k in knots:
        for v in k:
            deg[v] = deg.get(v, 0) + 1
    busiest_old = sorted((v for v in names if v < 100), key=lambda v: (-deg[v], v))[0]
    s = new_solver(knots)
    R = enumerate_words(knots, S)
    H, CR = Hm(R)
    rec = {'history': hp, 'knots': len(knots), 'names': len(names), 'words': int(len(R)), 'H': H,
           'busiest_old': busiest_old, 'busiest_old_knots': deg[busiest_old],
           'busy_old_order_first14': sorted((v for v in names if v < 100), key=lambda v: (-deg[v], v))[:14],
           'C2_is_all': bool(len(CR[2]) == 1 << NS), 'complement_closed': bool(set(R.tolist()) == {(~w) & 0xFFFF for w in R.tolist()})}
    Rset = set(R.tolist())
    hidden4 = np.setdiff1d(CR[4], R)
    rec['scan'] = []
    for x in [int(v) for v in opts.get('names', '').split(',') if v]:
        t1 = time.time()
        ex, U, Rb = explain(s, knots, R, CR, [x])
        # checks: 0 <= E_m <= H_m, R inside the union, union inside C_m(R); E counts only words outside R
        for m in MS:
            assert set(R.tolist()) <= set(U[m].tolist()) and set(U[m].tolist()) <= set(CR[m].tolist())
        explained4 = np.setdiff1d(CR[4], U[4])
        ex['explained4_words'] = int(len(explained4))
        ex['explained4_inside_R'] = int(len(np.intersect1d(explained4, R)))
        ex['symmetric_halves'] = bool(len(Rb) == 2 and set(Rb[1].tolist()) == {(~w) & 0xFFFF for w in Rb[0].tolist()})
        # deletion
        kd = [k for k in knots if x not in k]
        Rd = enumerate_words(kd, S)
        Hd, Cd = Hm(Rd)
        removed = np.intersect1d(hidden4, Rd)            # S's hidden words (beyond 4-name parts) that become allowed
        still = np.setdiff1d(hidden4, Rd)                # still refused, and still hidden (C4 only grows)
        new_hidden = np.setdiff1d(np.setdiff1d(Cd[4], Rd), hidden4)
        ex.update({'name': x, 'knots': deg[x], 'born_before_S': x < 100,
                   'D': {m: H[m] - Hd[m] for m in MS}, 'words_without': int(len(Rd)),
                   'hidden4_words': int(len(hidden4)), 'hidden4_removed_by_deletion': int(len(removed)),
                   'hidden4_still_hidden': int(len(still)), 'new_hidden4_after_deletion': int(len(new_hidden)),
                   'explained4_also_removed_by_deletion': int(len(np.intersect1d(explained4, removed))),
                   'seconds': round(time.time() - t1, 1)})
        rec['scan'].append(ex)
        print('name', x, round(ex['i'], 4), {m: round(v, 3) for m, v in ex['E'].items()},
              {m: round(v, 3) for m, v in ex['D'].items()}, ex['seconds'], flush=True)
    for spec in [o for k, o in opts.items() if k.startswith('order')]:
        label, nl = spec.split(':')
        B = [int(v) for v in nl.split(',')]
        t1 = time.time()
        ex, U, Rb = explain(s, knots, R, CR, B)
        ex.pop('sizes_Rb')
        ex.update({'label': label, 'B': B, 'seconds': round(time.time() - t1, 1)})
        rec.setdefault('orders', []).append(ex)
        print('order', label, len(B), ex['words_of_B'], round(ex['i'], 4), {m: round(v, 3) for m, v in ex['E'].items()},
              ex['seconds'], flush=True)
    rec['seconds'] = round(time.time() - t0, 1)
    open(outp, 'w').write(json.dumps(rec) + '\n')
    print('H', {m: round(v, 3) for m, v in H.items()}, 'words', len(R), rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
