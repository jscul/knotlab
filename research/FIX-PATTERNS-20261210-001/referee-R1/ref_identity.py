"""Referee R1: check that the union bound's sum over distinct patterns, sum |P_p|, equals the number of distinct
(pattern, S-word) pairs over the allowed states, by enumerating that projection directly (own encoding, blocking).

Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/FIX-PATTERNS-20261210-001/referee-R1/ref_identity.py N
"""
from math import log2
from pathlib import Path
import json
import sys
import time

from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_read as RR   # noqa: E402


def main():
    N = int(sys.argv[1])
    t0 = time.time()
    knots, _ = RR.stage(RR.load(), N)
    one, two, three = RR.split(knots)
    s = RR.base_solver(knots, 'm22')
    top = [max(v for k in knots for v in k) + 1]

    def new():
        top[0] += 1
        return top[0]
    keys = []
    for v in RR.S:
        F0, F1 = new(), new()
        a0s, a1s = [], []
        for u, w in one[v]:
            U, Wv = u + 1, w + 1
            a1 = new(); s.add_clause([-a1, -U]); s.add_clause([-a1, -Wv]); s.add_clause([a1, U, Wv])
            a0 = new(); s.add_clause([-a0, U]); s.add_clause([-a0, Wv]); s.add_clause([a0, -U, -Wv])
            a1s.append(a1); a0s.append(a0)
        for F, As in ((F0, a0s), (F1, a1s)):
            for a in As:
                s.add_clause([-a, F])
            s.add_clause([-F] + As)
        keys += [F0, F1]
    keys += [u + 1 for _, _, u in two]
    allk = keys + [v + 1 for v in RR.S]
    n = 0
    pats = set()
    while s.solve():
        m = s.get_model()
        bits = [m[x - 1] > 0 for x in allk]
        pats.add(tuple(bits[:len(keys)]))
        n += 1
        s.add_clause([-x if b else x for x, b in zip(allk, bits)])
    s.delete()
    print(json.dumps({'N': N, 'pattern_S_pairs': n, 'log2_pairs': log2(n), 'ub_bits_from_pairs': 16 - log2(n),
                      'distinct_patterns_seen': len(pats), 'seconds': round(time.time() - t0, 1)}))


if __name__ == '__main__':
    main()
