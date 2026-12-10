"""Referee R1, after the freeze (not in the study's design): orders of the names S's word fixes most, chosen by i alone.
Tests at the order level whether the busy old order's lead in E_2 at matched i belongs to age and knots or to how fully
S's word fixes each added name.
  1. i for every name outside S: for each word w of R, the values each name can take with w held (one model, then one call
     per name not yet seen at both values).
  2. Orders, names added while B has at most 128 words (E_2 and E_4 only):
       fixed young   born after S, highest i first
       fixed quiet   at most 20 knots, any age, highest i first
       fixed any     every name outside S, highest i first
       busy old      (the study's, first 7 names, for a cross-check)
  3. At each point: words of B, i, E_2..E_5 (R(b) found by enumerating, for each word w of R, the words of B allowed with w).
Usage: .venv/bin/python -B research/GIVEN-BUSY-20261210-001/referee-R1/ref_fixed_orders.py HISTORY OUT.json
"""
from math import log2
import json
import sys
import time

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ref_measure import S, NS, MS, load_stage, new_solver, enumerate_words, lits, closure, Hm  # noqa: E402  (my own reader)

CAP = 128


def all_i(s, R, others, nv):
    idx = {x: j for j, x in enumerate(others)}
    can0 = np.zeros(len(others), dtype=np.int64)
    can1 = np.zeros(len(others), dtype=np.int64)
    calls = 0
    for w in R:
        a = lits(S, int(w))
        assert s.solve(assumptions=a)
        m = np.array(s.get_model()[:nv])
        val = m[others] > 0
        p0, p1 = ~val, val.copy()
        for j, x in enumerate(others):
            if p0[j] and p1[j]:
                continue
            want = -(x + 1) if p1[j] else (x + 1)
            calls += 1
            if s.solve(assumptions=a + [want]):
                mm = np.array(s.get_model()[:nv])
                v = mm[others] > 0
                p0 |= ~v; p1 |= v
        can0 += p0; can1 += p1
    i = {}
    for x, j in idx.items():
        vals = int(can0[j] > 0) + int(can1[j] > 0)
        i[x] = log2(len(R)) + log2(vals) - log2(int(can0[j] + can1[j]))
    return i, calls


def explain_fast(s, R, CR, B, act0):
    """R(b) for every word b of B, by enumerating B's words allowed with each w of R (an activation literal per w)."""
    Rb = {}
    act = act0
    for w in R:
        act += 1
        a = lits(S, int(w)) + [act]
        while s.solve(assumptions=a):
            m = s.get_model()
            b = sum(1 << j for j, v in enumerate(B) if m[v] > 0)
            Rb.setdefault(b, []).append(int(w))
            s.add_clause([-act] + [-(v + 1) if (b >> j) & 1 else (v + 1) for j, v in enumerate(B)])
        s.add_clause([-act])
    joint = sum(len(x) for x in Rb.values())
    E = {}
    Cb = [{m: closure(np.array(x, dtype=np.int64), m) for m in (2, 4)} for x in Rb.values()]
    for m in (2, 4):
        u = np.unique(np.concatenate([c[m] for c in Cb]))
        E[m] = log2(len(CR[m])) - log2(len(u))
    return {'words_of_B': len(Rb), 'i': log2(len(R)) + log2(len(Rb)) - log2(joint), 'E': E}, act


def main():
    hp, outp = sys.argv[1], sys.argv[2]
    t0 = time.time()
    h, knots, names = load_stage(hp)
    deg = {}
    for k in knots:
        for v in k:
            deg[v] = deg.get(v, 0) + 1
    nv = max(names) + 1
    s = new_solver(knots)
    R = enumerate_words(knots, S)
    H, CR = Hm(R)
    others = sorted(v for v in names if v not in set(S))
    i1, calls = all_i(s, R, others, nv)
    print('i for', len(others), 'names,', calls, 'calls,', round(time.time() - t0, 1), 's', flush=True)
    rec = {'history': hp, 'H': H, 'all_i_seconds': round(time.time() - t0, 1), 'words': int(len(R)), 'i_single': {str(x): i1[x] for x in others}, 'knots': {str(x): deg[x] for x in others}}
    od = {
        'fixed young': sorted((v for v in others if v > S[-1]), key=lambda v: (-i1[v], v)),
        'fixed quiet': sorted((v for v in others if deg[v] <= 20), key=lambda v: (-i1[v], v)),
        'fixed any': sorted(others, key=lambda v: (-i1[v], v)),
        'busy old': sorted((v for v in others if v < S[0]), key=lambda v: (-deg[v], v))[:7],
    }
    act = nv + 10
    rec['orders'] = {}
    for name, order in od.items():
        t1 = time.time()
        pts = []
        for k in range(1, 16):
            B = order[:k]
            if len(enumerate_words(knots, B)) > CAP:
                break
            ex, act = explain_fast(s, R, CR, B, act)
            pts.append({'k': k, 'added': B[-1], 'knots_of_added': deg[B[-1]], 'i_of_added': i1[B[-1]], **ex})
            p = pts[-1]
            print(' ', name, p['k'], p['added'], deg[p['added']], round(p['i_of_added'], 3), p['words_of_B'], round(p['i'], 3),
                  'E2', round(p['E'][2] / H[2], 3), 'E4', round(p['E'][4] / H[4], 3), round(time.time() - t0), flush=True)
            if time.time() - t0 > 1000:
                break
        rec['orders'][name] = pts
        print(name, [(p['k'], p['added'], deg[p['added']], round(p['i_of_added'], 3), p['words_of_B'], round(p['i'], 2),
                      round(p['E'][2] / H[2], 3), round(p['E'][4] / H[4], 3)) for p in pts], round(time.time() - t1, 1), flush=True)
        if time.time() - t0 > 1000:
            rec['cut'] = f'stopped after {name} at {round(time.time() - t0)} s'
            break
    rec['seconds'] = round(time.time() - t0, 1)
    open(outp, 'w').write(json.dumps(rec) + '\n')
    print('done', rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
