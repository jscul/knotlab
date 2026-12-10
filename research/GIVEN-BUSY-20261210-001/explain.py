"""Which names' words bring a far set's wide facts into its small parts.

S = names 100 to 115 on a stage at N names; R its words on the stage's allowed states; C_m(R) the words on S agreeing with
every m-name part of R; H_m = log2|C_m(R)| − log2|R|, the bits of S's facts beyond m-name parts (H_2 is the hidden_from_pairs
of the emergent-rate reader). For a set B of names outside S and each word b of B, R(b) is S's words with B's word held at b.
What B's word explains beyond m-name parts (the stand-in advisor's union form, 2026-12-10):
    E_m(B) = log2|C_m(R)| − log2|∪_b C_m(R(b))|,
the bits of S's own refused words that m-name parts see once B's word is known. R ⊆ ∪_b C_m(R(b)) ⊆ C_m(R), so
0 ≤ E_m ≤ H_m; E_m never falls as names are added to B; every word of B is read (no sample). Holding b can also make facts
that S does not have (explaining away); E_m does not count them, since it counts only words outside R.
The bits B's word fixes in S (support information): i(B) = log2|R| + log2|R_B| − log2 Σ_b |R(b)|.
Two reads:
  scan    single names x: the 40 names one step from S (sharing a knot with a name of S) with most knots, 40 more drawn
          with equal weight from the other one-step names, 20 drawn with equal weight from the names farther away, and the
          busiest name born before S; for each, its knots, its knots holding one and two names of S, i, E_2..E_5, and the
          deletion D_m = H_m(R) − H_m(R without x's knots).
  orders  names added one at a time while B has at most CAP words: busy old (born before S, most knots first), quiet old
          (fewest first), busy young (born after S, most first), near young (one step from S, born after S, most first),
          random (equal weight outside S); i and E_2..E_5 at each point.
Run from the repository root:
  .venv/bin/python -B research/GIVEN-BUSY-20261210-001/explain.py HISTORY.json.gz OUT.json [N]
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

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/EMERGENT-RATE-20261210-001'))
import windows as WN   # noqa: E402

S = list(range(100, 116))
M = len(S)
CAP = 128
MS = (2, 3, 4, 5)
PARTS = {k: list(combinations(range(M), k)) for k in MS}
NV = [0]


def solver(knots):
    s = Solver(name='cadical153')
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    return s


def words(s, W, assume=()):
    """Every word W takes with the literals `assume` held (ints, W[j] at bit j); blocking clauses are switched off after."""
    NV[0] += 1
    act = NV[0]
    out = []
    while s.solve(assumptions=list(assume) + [act]):
        m = s.get_model()
        w = [1 if m[v] > 0 else 0 for v in W]
        out.append(sum(b << j for j, b in enumerate(w)))
        s.add_clause([-act] + [-(v + 1) if b else (v + 1) for v, b in zip(W, w)])
    s.add_clause([-act])
    return np.array(sorted(out), dtype=np.int64)


SHAPES = {k: [(T, tuple(2 if M - 1 - a in T else 1 for a in range(M))) for T in PARTS[k]] for k in MS}


def closure_masks(R):
    """For m = 2..5, the words on S agreeing with every m-name part of R, as boolean masks over the 2^16 words.
    Two exact methods give the same masks: filter candidates part by part (fast for few words), or AND each part's table
    into a 16-fold array of bits (fast for many)."""
    rbits = [(R >> j) & 1 for j in range(M)]
    out = {}
    if len(R) <= 1000:
        cand = np.arange(1 << M, dtype=np.int64)
        for k in MS:
            for T in PARTS[k]:
                table = np.zeros(1 << k, dtype=bool)
                table[sum(rbits[t] << i for i, t in enumerate(T))] = True
                cand = cand[table[sum(((cand >> t) & 1) << i for i, t in enumerate(T))]]
            mask = np.zeros(1 << M, dtype=bool); mask[cand] = True
            out[k] = mask
        return out
    mask = np.ones((2,) * M, dtype=bool)
    for k in MS:
        for T, sh in SHAPES[k]:
            table = np.zeros(1 << k, dtype=bool)
            table[sum(rbits[t] << i for i, t in enumerate(T))] = True
            if table.all():
                continue
            mask &= table.reshape(sh)
        out[k] = mask.reshape(-1).copy()
    return out


def beyond(R, masks):
    return {m: log2(int(masks[m].sum())) - log2(len(R)) for m in MS}


def explain(s, B, R, CR, cache):
    """i and E_m for holding B's word, or None when B has more than CAP words."""
    RB = words(s, B)
    if len(RB) > CAP:
        return {'words_of_B': int(len(RB)), 'over_cap': True}
    union = {m: np.zeros(1 << M, dtype=bool) for m in MS}
    joint = 0
    seen = []
    for b in RB:
        assume = [(v + 1) if (int(b) >> j) & 1 else -(v + 1) for j, v in enumerate(B)]
        Rb = words(s, S, assume)
        joint += len(Rb)
        key = Rb.tobytes()
        if key not in cache:
            cache[key] = closure_masks(Rb)
        cm = cache[key]
        for m in MS:
            union[m] |= cm[m]
        seen.append(M - log2(int(cm[2].sum())))
    E = {m: log2(int(CR[m].sum())) - log2(int(union[m].sum())) for m in MS}
    return {'words_of_B': int(len(RB)), 'over_cap': False, 'joint_words': int(joint),
            'i': log2(len(R)) + log2(len(RB)) - log2(joint), 'E': E,
            'seen_by_pairs_mean': float(np.mean(seen))}


def main():
    hp, outp = sys.argv[1], sys.argv[2]
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
    h = json.loads(gzip.open(hp).read())
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    rng = random.Random(h['seed'] * 7 + 3)
    t0 = time.time()
    kn, births = WN.prefix(start, acc, N)
    names = sorted({v for k in kn for v in k})
    NV[0] = max(names) + 1
    deg, one, two = {}, {}, {}
    Ss = set(S)
    for k in kn:
        inS = sum(1 for v in k if v in Ss)
        for v in k:
            deg[v] = deg.get(v, 0) + 1
            if v not in Ss and inS == 1:
                one[v] = one.get(v, 0) + 1
            if v not in Ss and inS == 2:
                two[v] = two.get(v, 0) + 1
    s = solver(kn)
    R = words(s, S)
    CR = closure_masks(R)
    H = beyond(R, CR)
    rec = {'arm': h['arm'], 'seed': h['seed'], 'N': N, 'births': births, 'knots': len(kn), 'words': int(len(R)), 'H': H}
    cache = {}
    # scan
    near = sorted({u for k in kn if Ss & set(k) for u in k} - Ss)
    far = [v for v in names if v not in Ss and v not in set(near)]
    top = sorted(near, key=lambda v: (-deg[v], v))[:40]
    rest = [v for v in near if v not in set(top)]
    pick = {v: 'top one-step' for v in top}
    for v in rng.sample(rest, min(40, len(rest))):
        pick[v] = 'equal one-step'
    for v in rng.sample(far, min(20, len(far))):
        pick[v] = 'farther'
    busiest_old = min((v for v in names if v < S[0]), key=lambda v: (-deg[v], v))
    pick.setdefault(busiest_old, 'busiest old')
    scan = []
    t1 = time.time()
    for x, why in pick.items():
        ex = explain(s, [x], R, CR, cache)
        Rd = words(solver([k for k in kn if x not in k]), S)
        Hd = beyond(Rd, closure_masks(Rd))
        scan.append({'name': x, 'chosen': why, 'busiest_old': x == busiest_old, 'knots': deg[x],
                     'knots_with_one_of_S': one.get(x, 0), 'knots_with_two_of_S': two.get(x, 0), **ex,
                     'D': {m: H[m] - Hd[m] for m in MS}, 'words_without_its_knots': int(len(Rd))})
    rec['scan'] = scan
    rec['scan_seconds'] = round(time.time() - t1, 1)
    print('scan', len(scan), rec['scan_seconds'], flush=True)
    # orders
    old = [v for v in names if v < S[0]]
    young = [v for v in names if v > S[-1]]
    od = {'busy old': sorted(old, key=lambda v: (-deg[v], v)), 'quiet old': sorted(old, key=lambda v: (deg[v], v)),
          'busy young': sorted(young, key=lambda v: (-deg[v], v)),
          'near young': sorted([v for v in near if v > S[-1]], key=lambda v: (-deg[v], v))}
    ru = [v for v in names if v not in Ss]; rng.shuffle(ru); od['random'] = ru
    rec['orders'] = {}
    for name, order in od.items():
        t1 = time.time()
        pts = []
        for k in range(1, len(order) + 1):
            ex = explain(s, order[:k], R, CR, cache)
            if ex['over_cap']:
                break
            pts.append({'k': k, 'added': order[k - 1], 'knots_of_added': deg[order[k - 1]], **ex})
        rec['orders'][name] = {'points': pts, 'seconds': round(time.time() - t1, 1)}
        print(name, len(pts), [round(p['E'][4], 2) for p in pts], round(time.time() - t1, 1), flush=True)
    rec['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(rec) + '\n')
    print(h['arm'], h['seed'], 'H', {m: round(v, 2) for m, v in H.items()}, rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
