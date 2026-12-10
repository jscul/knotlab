"""A set's words as a union of fixing patterns.

S is names 100 to 115. Hold the word b of every name outside S. Each knot with one name s of S and two outside names u, w
that b sets equal (to v) forces s to the other value; each knot with two names s, s' of S and one outside name u refuses
s = s' = (u's value under b); a knot within S refuses its all-equal words. So S's words under b form a set P(b) fixed by its
pairs (a two-name condition set), and S's words R are the union of the distinct P(b) over the b the stage allows.
The pattern of b is (for each name of S: forced to 0, forced to 1, or free; for each knot with two names of S: its outside
name's value). Distinct patterns are enumerated with the solver: indicator literals for "forced to 0" and "forced to 1"
(each an or of and-pairs over the name's knots), the stage's clauses, and a blocking clause over the pattern per pattern.
Statistics of the distinct patterns, each counted once:
  n (how many), sizes |P|, the union bound 16 − log2 Σ|P| (a floor for S's bits, exact when the patterns are disjoint),
  the overlap log2 Σ|P| − log2|R|, and the fixed names per pattern.
Run from the repository root:
  .venv/bin/python -B research/FIX-PATTERNS-20261210-001/patterns.py HISTORY.json.gz OUT.json [LIMIT]
"""
from math import log2
from pathlib import Path
import gzip
import json
import sys
import time

import numpy as np
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/EMERGENT-RATE-20261210-001'))
import windows as WN   # noqa: E402

S = list(range(100, 116))
M = len(S)
FULL = 1 << M
IDX = {v: j for j, v in enumerate(S)}
ALLW = np.arange(FULL, dtype=np.int64)
BITS = [((ALLW >> j) & 1).astype(bool) for j in range(M)]


def lit(v, val):
    return (v + 1) if val else -(v + 1)


def patterns(knots, limit=200000):
    Ss = set(S)
    names = sorted({v for k in knots for v in k})
    s = Solver(name='cadical153')
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    nv = [max(names + S) + 2]

    def new():
        nv[0] += 1
        return nv[0]
    one = {v: [] for v in S}
    two, three = [], []
    for k in knots:
        inS = [v for v in k if v in Ss]
        out = [v for v in k if v not in Ss]
        if len(inS) == 1:
            one[inS[0]].append(tuple(out))
        elif len(inS) == 2:
            two.append((inS[0], inS[1], out[0]))
        elif len(inS) == 3:
            three.append(tuple(inS))
    z = {}
    for v in S:
        for val in (0, 1):
            # z[v, val]: some knot of v has both outside names at 1 - val (forcing v to val)
            zs = new()
            ands = []
            for u, w in one[v]:
                a = new()
                s.add_clause([-a, lit(u, 1 - val)]); s.add_clause([-a, lit(w, 1 - val)])
                s.add_clause([a, lit(u, val), lit(w, val)])
                s.add_clause([-a, zs])
                ands.append(a)
            s.add_clause([-zs] + ands)
            z[v, val] = zs
    keys = [z[v, val] for v in S for val in (0, 1)] + [u + 1 for _, _, u in two]
    pats = []
    while s.solve():
        if len(pats) >= limit:
            break
        m = s.get_model()
        bits = [m[x - 1] > 0 for x in keys]
        pats.append(bits)
        s.add_clause([-x if b else x for x, b in zip(keys, bits)])
    s.delete()
    return pats, two, three, len(pats) >= limit


def pattern_set(bits, two, three):
    mask = np.ones(FULL, dtype=bool)
    fixed = 0
    for j, v in enumerate(S):
        f0, f1 = bits[2 * j], bits[2 * j + 1]
        if f0 and f1:
            return None, None
        if f1:
            mask &= BITS[j]; fixed += 1
        elif f0:
            mask &= ~BITS[j]; fixed += 1
    for t, (a, b, u) in enumerate(two):
        uv = bits[2 * M + t]
        ja, jb = IDX[a], IDX[b]
        if uv:
            mask &= ~(BITS[ja] & BITS[jb])
        else:
            mask &= (BITS[ja] | BITS[jb])
    for a, b, c in three:
        ja, jb, jc = IDX[a], IDX[b], IDX[c]
        mask &= ~((BITS[ja] & BITS[jb] & BITS[jc]) | ~(BITS[ja] | BITS[jb] | BITS[jc]))
    return mask, fixed


def words(knots):
    s = Solver(name='cadical153')
    names = {v for k in knots for v in k}
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    P = [j for j, v in enumerate(S) if v in names]
    out = []
    while s.solve():
        m = s.get_model()
        w = sum(1 << j for j in P if m[S[j]] > 0)
        out.append(w)
        s.add_clause([-(S[j] + 1) if (w >> j) & 1 else (S[j] + 1) for j in P])
    s.delete()
    for j in range(M):
        if j not in P:
            out = out + [w | (1 << j) for w in out]
    return np.array(sorted(out), dtype=np.int64)


def read(knots, limit=200000):
    t0 = time.time()
    pats, two, three, cut = patterns(knots, limit)
    R = words(knots)
    union = np.zeros(FULL, dtype=bool)
    sizes, fixed = [], []
    for bits in pats:
        mask, f = pattern_set(bits, two, three)
        if mask is None:
            continue
        union |= mask
        sizes.append(int(mask.sum())); fixed.append(f)
    Rm = np.zeros(FULL, dtype=bool); Rm[R] = True
    tot = sum(sizes)
    return {'knots': len(knots), 'two_name_knots': len(two), 'three_name_knots': len(three), 'patterns': len(sizes),
            'cut': cut, 'words': int(len(R)), 'union_equals_R': bool((union == Rm).all()) if not cut else None,
            'S_bits': M - log2(len(R)), 'union_bound_bits': M - log2(tot) if tot else None,
            'overlap_bits': log2(tot) - log2(len(R)) if tot else None,
            'fixed_mean': float(np.mean(fixed)) if fixed else None,
            'fixed_hist': np.bincount(fixed, minlength=M + 1).tolist() if fixed else None,
            'size_median': float(np.median(sizes)) if sizes else None,
            'seconds': round(time.time() - t0, 1)}


def main():
    hp, outp = sys.argv[1], sys.argv[2]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 200000
    h = json.loads(gzip.open(hp).read())
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    full, _ = WN.prefix(start, acc, 1200)
    law = start + acc[:len(full) - len(start)]
    out = {'arm': h['arm'], 'seed': h['seed'], 'reads': {}}
    for N in (300, 600, 1200):
        kn = WN.prefix(start, acc, N)[0]
        out['reads'][f'law {N}'] = r = read(kn, limit)
        print(f'law {N}', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != 'fixed_hist'}, flush=True)
    Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
