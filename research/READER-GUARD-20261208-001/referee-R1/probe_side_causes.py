"""Referee R1 probe: which item causes unforce each operand of a direct-read parent (reader's per-side cause split).
Usage: prlimit --as=8589934592 -- .venv/bin/python -B research/READER-GUARD-20261208-001/referee-R1/probe_side_causes.py
"""
from pathlib import Path
import json
from pysat.solvers import Solver
ROOT = Path(__file__).resolve().parents[3]
CASES = [('research/MISSING-CELLS-20261208-001/tapes/l94_closed_s15.json', 162, [51, 55, 58, 61, 66, 68, 96], '0111000', [66, 68, 76, 99], {121: (69, 72), 132: (55, 135)}),
         ('research/TWO-CONSTITUENTS-20261208-001/tapes/closed_s1.json', 96, [2, 4, 7, 50, 72, 110], '110100', [2, 6, 58, 100], {101: (4, 6), 108: (50, 77)}),
         ('research/ONE-LAW-CHANCE-20261208-001/tapes/A_c0.5_s5.json', 545, [17, 21, 36, 39, 41, 49, 86, 255], '10011000', [55, 61, 114, 122], {130: (39, 45), 135: (28, 42)})]
for tape, b, axes, word, causes, parents in CASES:
    t = json.loads((ROOT / tape).read_text())
    V, base, upper = t['lower'], [tuple(k) for k in t['base']], [tuple(k) for k, _ in t['accepted']]
    stage = base + upper[:b - 1]
    fixed = {o: int(c) for o, c in zip(axes, word) if o < V}
    def forced(knots, v):
        with Solver(name='minisat22', bootstrap_with=[[x + 1 for x in k] for k in knots] + [[-(x + 1) for x in k] for k in knots]) as s:
            a = [(o + 1) if bit else -(o + 1) for o, bit in fixed.items() if o != v]
            z, o_ = s.solve(assumptions=a + [-(v + 1)]), s.solve(assumptions=a + [v + 1])
        return None if z == o_ else (1 if o_ else 0)
    print(tape.split('/')[-1], 'birth', b)
    for out, ops in parents.items():
        for op in ops:
            if op in fixed:
                print('  parent of', out, 'operand', op, 'measured on the panel (no lower cause)')
                continue
            cs = [k for k in causes if forced(stage[:k] + stage[k + 1:], op) is None]
            print('  parent of', out, 'operand', op, 'forced', forced(stage, op), 'item causes unforcing it', cs)
