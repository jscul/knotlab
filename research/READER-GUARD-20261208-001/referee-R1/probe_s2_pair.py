"""Referee R1 probe: the one compatible join pair whose merged word is alive (139 closed seed 2, joins 144 and 232).
On join 232's own five originals (which force both outputs 179 and 158 at birth 232), test a write (179, 158, g)
with g a fresh name: exact lost word on O + g, and which lower knots (and upper knots) are needed for the forcing.
Usage: prlimit --as=8589934592 -- .venv/bin/python -B research/READER-GUARD-20261208-001/referee-R1/probe_s2_pair.py
"""
from itertools import product
from pathlib import Path
import json
from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
t = json.loads((ROOT / 'research/MISSING-CELLS-20261208-001/tapes/l139_closed_s2.json').read_text())
base = [tuple(k) for k in t['base']]
upper = [tuple(k) for k, _ in t['accepted']]
NB = len(base)
cp = 232
g = max(max(k) for k in base + upper[:cp]) + 1
O = {4: 1, 51: 1, 63: 1, 94: 1, 101: 1}


def solver(knots):
    s = Solver(name='minisat22')
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    return s


def forced(knots, fixed, v):
    with solver(knots) as s:
        a = [(x + 1) if b else -(x + 1) for x, b in fixed.items()]
        z, o = s.solve(assumptions=a + [-(v + 1)]), s.solve(assumptions=a + [v + 1])
    return None if z == o else (1 if o else 0)


stage = base + upper[:cp]
print('forced at 232 by O:', {v: forced(stage, O, v) for v in (179, 158)})
write = (158, 179, g)
names = sorted(O) + [g]
pre, post = solver(stage), solver(stage + [write])
full, lost = True, []
for bits in product((0, 1), repeat=len(names)):
    a = [(x + 1) if b else -(x + 1) for x, b in zip(names, bits)]
    p1, p2 = pre.solve(assumptions=a), post.solve(assumptions=a)
    full &= p1
    if p1 and not p2:
        lost.append(''.join(map(str, bits)))
print('O + g full before:', full, 'lost after:', lost)
# which knots are needed for 179 and for 158 (omission alone unforces)
need = {}
for v in (179, 158):
    need[v] = [i for i in range(len(stage)) if forced(stage[:i] + stage[i + 1:], O, v) is None]
for v in (179, 158):
    print(v, 'lower knots needed:', [i for i in need[v] if i < NB], 'upper births needed:', [i - NB + 1 for i in need[v] if i >= NB])
