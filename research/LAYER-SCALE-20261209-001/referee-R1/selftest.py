"""Referee R1: spot-check rlib.Forced against direct SAT (parity of at most four names written as plain clauses).

For random pins (one or two) on a regrown history, random sets of 2 to 4 names: Forced.forced(T) must equal "exactly one
parity value of T is satisfiable with the knots and pins", and the value must agree.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/selftest.py SEED
"""
from itertools import product
from pathlib import Path
import random
import sys

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as L   # noqa: E402


def parity_clauses(T, val):
    out = []
    for w in product((0, 1), repeat=len(T)):
        if sum(w) % 2 != val:          # forbid this assignment
            out.append([-(v + 1) if b else (v + 1) for v, b in zip(T, w)])
    return out


def main():
    sd = int(sys.argv[1])
    v = L.rate_rows('A')[sd]['reads']['150']
    kn = L.regrow('A', sd, v['births'])
    names = sorted({u for k in kn for u in k})
    rng = random.Random(77)
    bad = 0; n = 0; nforced = 0
    for trial in range(30):
        npins = rng.choice((1, 2))
        pins = []
        for _ in range(npins):
            p, q = rng.sample(names[:60], 2)
            pins.append((min(p, q), max(p, q), rng.randint(0, 1)))
        F = L.Forced(kn, pins, rng)
        if F.empty:
            continue
        # also try sets made from tie classes, so that forced ones are common
        cls = {}
        for nm in names:
            cls.setdefault(F.sig[nm], []).append(nm)
        multi = [c for c in cls.values() if len(c) > 1]
        for _ in range(60):
            if multi and rng.random() < 0.5:
                c = rng.choice(multi); T = rng.sample(c, 2) + rng.sample(names, rng.choice((0, 2)))
                T = list(dict.fromkeys(T))
            else:
                T = rng.sample(names, rng.choice((2, 3, 4)))
            s = Minisat22(bootstrap_with=L.knot_clauses(kn))
            for p in pins:
                for c in L.pin_clauses(*p):
                    s.add_clause(c)
            sat = []
            for val in (0, 1):
                sat.append(s.solve(assumptions=[]) and Minisat22(bootstrap_with=L.knot_clauses(kn) + [c for p in pins for c in L.pin_clauses(*p)] + parity_clauses(T, val)).solve())
            s.delete()
            direct_forced = sat.count(True) == 1
            n += 1
            nforced += direct_forced
            if direct_forced != F.forced(T) or (direct_forced and sat.index(True) != F.value(T)):
                bad += 1
                print('MISMATCH', pins, T, sat, F.forced(T), F.value(T))
    print('seed', sd, 'checks', n, 'forced', nforced, 'mismatches', bad)


if __name__ == '__main__':
    main()
