"""Referee R1, item 2 cross-check: the join's table and the side facts under z3 (a solver unrelated to pysat), with my
own encoding. Nothing of the authors' imported.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/referee-R1/r1_xcheck.py
"""
from itertools import product
from pathlib import Path
import json
import z3

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
tape = json.loads((STUDY / 'tapes/A_c0.5_s5.json').read_text())
base = [tuple(k) for k in tape['base']]
upper = [tuple(k) for k, _ in tape['accepted']]
L = len(base)


def solver(knots):
    s = z3.Solver()
    X = {}
    def x(v):
        if v not in X:
            X[v] = z3.Bool(f'x{v}')
        return X[v]
    for a, b, c in knots:
        s.add(z3.Not(z3.And(x(a), x(b), x(c))), z3.Or(x(a), x(b), x(c)))
    return s, x


def allowed(knots, assign):
    s, x = solver(knots)
    return s.check(*[x(v) if b else z3.Not(x(v)) for v, b in assign.items()]) == z3.sat


axes = [17, 21, 36, 39, 41, 49, 86, 255]
word = '10011000'
before, after = base + upper[:544], base + upper[:545]
sb, xb = solver(before)
sa, xa = solver(after)
words = [''.join(map(str, w)) for w in product((0, 1), repeat=8)]
lit = lambda x, v, b: x(v) if b else z3.Not(x(v))
full = all(sb.check(*[lit(xb, v, int(c)) for v, c in zip(axes, w)]) == z3.sat for w in words)
missing = [w for w in words if sa.check(*[lit(xa, v, int(c)) for v, c in zip(axes, w)]) != z3.sat]
wd = {v: int(c) for v, c in zip(axes, word)}
res = {'full_before': full, 'missing_after': missing,
       'causes_return': {k: allowed([kn for i, kn in enumerate(after) if i != k], wd) for k in (55, 61, 114, 122)},
       'parents_return': {p: allowed([kn for i, kn in enumerate(after) if i != L + p - 1], wd) for p in (172, 205)},
       # side facts at the parent stages
       '45_forced_by_17_36_41_before_205': not allowed(base + upper[:204], {17: 1, 36: 0, 41: 1, 45: 0}),
       '39_forced_by_17_36_41_before_545': not allowed(before, {17: 1, 36: 0, 41: 1, 39: 0}),
       '39_forced_by_other_panel_originals_before_545': not allowed(before, {17: 1, 21: 0, 36: 0, 41: 1, 49: 0, 86: 0, 39: 0}),
       '28_forced_by_21_49_before_172': not allowed(base + upper[:171], {21: 0, 49: 0, 28: 0}),
       '42_forced_by_49_86_before_172': not allowed(base + upper[:171], {49: 0, 86: 0, 42: 0}),
       'word_205_lost': [allowed(base + upper[:204], {17: 1, 36: 0, 39: 1, 41: 1, 130: 1}),
                         allowed(base + upper[:205], {17: 1, 36: 0, 39: 1, 41: 1, 130: 1})],
       'word_172_lost': [allowed(base + upper[:171], {21: 0, 49: 0, 86: 0, 135: 1}),
                         allowed(base + upper[:172], {21: 0, 49: 0, 86: 0, 135: 1})]}
(HERE / 'r1_xcheck.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res))
