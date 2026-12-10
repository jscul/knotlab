"""How much a far set still hides from its pairs once a reference set's word is held.

For the fixed set S (names 100 to 115) on a stage and a reference set B of ten names outside S, R(b) is the set of words S
takes on the stage's allowed states with B's word held at b, and C_k(b) the words on S agreeing with every k-name part of
R(b). What S hides from its pairs given b is log2|C_2(b)| − log2|R(b)|, split exactly by the part size that first shows a
fact, as in the emergent-rate study's reader (windows.py); unheld, it is that study's hidden_from_pairs.

Reference sets, ten names each, none in S:
  busy old    the ten names born before S with the most knots (ties to the older);
  first ten   names 0 to 9;
  quiet old   the ten names born before S with the fewest knots (ties to the older);
  busy young  the ten names born after S with the most knots;
  near        the ten names one step from S (sharing a knot with a name of S), not in busy old, with the most knots;
  random      three draws of ten names uniform outside S (seeded by the history's seed).
B's words are read in full; S's words under each are read for every b when B has at most SAMPLE words, else for SAMPLE b
drawn uniformly from B's words (equal weight on B's words; seeded). Each b's bits are kept, and the means are reported under
two weightings: equal weight on B's words, and equal weight on the words of S and B together (weight |R(b)|).
Also recorded: the knots joining S and B, and how many parts the stage falls into once B's names are removed, by how many
names of S each part holds.
Run from the repository root:
  .venv/bin/python -B research/GIVEN-BUSY-20261210-001/given.py HISTORY.json.gz OUT.json [N]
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
SAMPLE = 64
M = len(S)


def solver(knots):
    s = Solver(name='cadical153')
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    return s


def words(s, W, assume=()):
    """Every word W takes on the allowed states with the literals `assume` held, as ints with W[j] at bit j.
    Blocking clauses carry an activation literal so the solver is left as it was."""
    act = s.nof_vars() + 1 if hasattr(s, 'nof_vars') else None
    act = max(act or 0, NV[0]) + 1
    NV[0] = act
    out = []
    while s.solve(assumptions=list(assume) + [act]):
        m = s.get_model()
        w = [1 if m[v] > 0 else 0 for v in W]
        out.append(sum(b << j for j, b in enumerate(w)))
        s.add_clause([-act] + [-(v + 1) if b else (v + 1) for v, b in zip(W, w)])
    s.add_clause([-act])
    return np.array(sorted(out), dtype=np.int64)


NV = [0]


def split(R, m=M):
    """Exact split of what the words R on m names hide, as in windows.py; candidates filtered part by part."""
    cand = np.arange(1 << m, dtype=np.int64)
    rbits = [(R >> j) & 1 for j in range(m)]
    sizes = {}
    for k in (2, 3, 4, 5):
        for T in combinations(range(m), k):
            table = np.zeros(1 << k, dtype=bool)
            table[sum(rbits[t] << i for i, t in enumerate(T))] = True
            cand = cand[table[sum(((cand >> t) & 1) << i for i, t in enumerate(T))]]
        sizes[k] = int(len(cand))
    c = sizes; lr = log2(len(R))
    return {'words': int(len(R)), 'seen_by_pairs': m - log2(c[2]), 'three': log2(c[2]) - log2(c[3]),
            'four': log2(c[3]) - log2(c[4]), 'five': log2(c[4]) - log2(c[5]), 'wider': log2(c[5]) - lr,
            'hidden': log2(c[2]) - lr, 'total': m - lr}


def parts_without(knots, B):
    """The parts the stage falls into once B's names are removed (names joined by a knot outside B), by names of S held."""
    par = {}

    def find(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    Bs = set(B)
    for k in knots:
        rest = [v for v in k if v not in Bs]
        for a in rest:
            find(a)
        for a, b in zip(rest, rest[1:]):
            ra, rb = find(a), find(b)
            if ra != rb:
                par[ra] = rb
    count = {}
    for v in S:
        count[find(v)] = count.get(find(v), 0) + 1
    return sorted(count.values(), reverse=True)


def references(knots, names, rng):
    deg = {}
    for k in knots:
        for v in k:
            deg[v] = deg.get(v, 0) + 1
    Ss = set(S)
    old = [v for v in names if v < S[0]]
    young = [v for v in names if v > S[-1]]
    near = sorted({u for k in knots if Ss & set(k) for u in k} - Ss)
    refs = {'busy old': sorted(old, key=lambda v: (-deg[v], v))[:10],
            'first ten': list(range(10)),
            'quiet old': sorted(old, key=lambda v: (deg[v], v))[:10],
            'busy young': sorted(young, key=lambda v: (-deg[v], v))[:10]}
    refs['near'] = sorted([v for v in near if v not in refs['busy old']], key=lambda v: (-deg[v], v))[:10]
    pool = [v for v in names if v not in Ss]
    for i in range(3):
        refs[f'random {i + 1}'] = sorted(rng.sample(pool, 10))
    return {k: sorted(v) for k, v in refs.items()}, deg


def main():
    hp, outp = sys.argv[1], sys.argv[2]
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
    h = json.loads(gzip.open(hp).read())
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    rng = random.Random(h['seed'])
    t0 = time.time()
    kn, births = WN.prefix(start, acc, N)
    names = sorted({v for k in kn for v in k})
    NV[0] = max(names) + 1
    s = solver(kn)
    R = words(s, S)
    base = split(R)
    refs, deg = references(kn, names, rng)
    rec = {'arm': h['arm'], 'seed': h['seed'], 'N': N, 'births': births, 'knots': len(kn), 'unheld': base, 'references': {}}
    for name, B in refs.items():
        t1 = time.time()
        RB = words(s, B)
        bs = list(RB) if len(RB) <= SAMPLE else sorted(rng.sample(list(RB), SAMPLE))
        per = []
        cache = {}
        for b in bs:
            assume = [(v + 1) if (b >> j) & 1 else -(v + 1) for j, v in enumerate(B)]
            Rb = words(s, S, assume)
            key = Rb.tobytes()
            if key not in cache:
                cache[key] = split(Rb)
            per.append({'b': int(b), **cache[key]})
        w = np.array([p['words'] for p in per], dtype=float)
        mean = lambda f, wt: float(np.average([p[f] for p in per], weights=wt))
        fields = ('seen_by_pairs', 'three', 'four', 'five', 'wider', 'hidden', 'total')
        rec['references'][name] = {
            'names': B, 'knots_of_names': [deg[v] for v in B], 'words_of_B': int(len(RB)), 'read': len(bs),
            'knots_joining_S': sum(1 for k in kn if set(k) & set(S) and set(k) & set(B)),
            'parts_without_B': parts_without(kn, B),
            'mean_by_B_words': {f: mean(f, None) for f in fields},
            'mean_by_joint_words': {f: mean(f, w) for f in fields},
            'per_word': per, 'seconds': round(time.time() - t1, 1)}
        print(name, len(RB), len(bs), round(rec['references'][name]['mean_by_B_words']['hidden'], 3),
              round(time.time() - t1, 1), flush=True)
    rec['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(rec) + '\n')
    print(h['arm'], h['seed'], 'unheld hidden', round(base['hidden'], 3), rec['seconds'], flush=True)




ORDER_SAMPLE = 32


def orders(knots, names, deg, rng):
    """Reference orders for the curves: names added one at a time."""
    Ss = set(S)
    old = [v for v in names if v < S[0]]
    young = [v for v in names if v > S[-1]]
    near = sorted({u for k in knots if Ss & set(k) for u in k} - Ss)
    od = {'busy old': sorted(old, key=lambda v: (-deg[v], v)),
          'quiet old': sorted(old, key=lambda v: (deg[v], v)),
          'busy young': sorted(young, key=lambda v: (-deg[v], v)),
          'near': sorted(near, key=lambda v: (-deg[v], v))}
    rj = near[:]; rng.shuffle(rj); od['random near'] = rj
    ru = [v for v in names if v not in Ss]; rng.shuffle(ru); od['random'] = ru
    return {k: v[:10] for k, v in od.items()}


def curves():
    hp, outp = sys.argv[2], sys.argv[3]
    N = int(sys.argv[4]) if len(sys.argv) > 4 else 1200
    h = json.loads(gzip.open(hp).read())
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    rng = random.Random(h['seed'] + 1)
    t0 = time.time()
    kn, births = WN.prefix(start, acc, N)
    names = sorted({v for k in kn for v in k})
    NV[0] = max(names) + 1
    deg = {}
    for k in kn:
        for v in k:
            deg[v] = deg.get(v, 0) + 1
    s = solver(kn)
    base = split(words(s, S))
    rec = {'arm': h['arm'], 'seed': h['seed'], 'N': N, 'unheld': base, 'orders': {}}
    cache = {}
    for name, od in orders(kn, names, deg, rng).items():
        pts = []
        for k in range(1, len(od) + 1):
            B = od[:k]
            RB = words(s, B)
            bs = list(RB) if len(RB) <= ORDER_SAMPLE else sorted(rng.sample(list(RB), ORDER_SAMPLE))
            per = []
            for b in bs:
                assume = [(v + 1) if (b >> j) & 1 else -(v + 1) for j, v in enumerate(B)]
                Rb = words(s, S, assume)
                key = Rb.tobytes()
                if key not in cache:
                    cache[key] = split(Rb)
                per.append(cache[key])
            pts.append({'k': k, 'added': B[-1], 'knots_of_added': deg[B[-1]], 'words_of_B': int(len(RB)), 'read': len(bs),
                        'per_word': [{f: p[f] for f in ('words', 'seen_by_pairs', 'three', 'four', 'five', 'wider', 'hidden', 'total')} for p in per]})
        rec['orders'][name] = {'names': od, 'points': pts}
        print(name, [round(float(np.mean([p['hidden'] for p in q['per_word']])), 2) for q in pts], flush=True)
    rec['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(rec) + '\n')
    print(h['arm'], h['seed'], 'curves', rec['seconds'], flush=True)


if __name__ == '__main__':
    curves() if sys.argv[1] == 'curves' else main()
