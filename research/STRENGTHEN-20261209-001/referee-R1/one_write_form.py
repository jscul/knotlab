"""Referee R1: is the gate's refusal of the pin knot forced by the three-condition form? A direct test on the study's own
data: law-A history 7,000,049 made the kind {6, 8, 12, 28, 80} in one write, the knot (28, 47, 80). Just before that
write, read the six names {6, 8, 12, 28, 47, 80}: their allowed words, the parity conditions of the missed words, whether
every part is free, and whether the archived gate admits the knot on that prefix.

  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/one_write_form.py
"""
from itertools import combinations, product
from pathlib import Path
import json
import sys

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_traj import regrow, add_knot, describe, assume  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402


def main():
    start, acc = regrow('A', 7000049)
    K = (28, 47, 80)
    R = [i for i, k in enumerate(acc) if tuple(k) == K][0] + 1      # birth number of the write
    pre = start + acc[:R - 1]
    s = Solver(name='m22')
    for k in pre:
        add_knot(s, k)
    U = [6, 8, 12, 28, 47, 80]
    W = {w for w in product((0, 1), repeat=6) if s.solve(assumptions=assume(U, w))}
    miss = [w for w in product((0, 1), repeat=6) if w not in W]
    # the linear conditions satisfied by every missed word (relative to the first missed word)
    conds = []
    for mask in range(1, 64):
        sup = [U[i] for i in range(6) if mask >> (5 - i) & 1]
        vals = {sum(w[i] for i in range(6) if mask >> (5 - i) & 1) % 2 for w in miss}
        if len(vals) == 1:
            conds.append({'names': sup, 'value': vals.pop()})
    gate_before = bool(growth.faithful(sorted(pre + [K])))
    gate_stage = bool(growth.faithful(sorted(pre)))
    s2 = Solver(name='m22')
    for k in pre + [K]:
        add_knot(s2, k)
    after_parts = {}
    for sub in combinations(U, 5):
        ws = {w for w in product((0, 1), repeat=5) if s2.solve(assumptions=assume(list(sub), w))}
        after_parts[' '.join(map(str, sub))] = describe(ws, 5)
    out = {'birth_of_K': R, 'K_already_written_before': K in [tuple(k) for k in pre], 'state_before': describe(W, 6),
           'missed_words': [''.join(map(str, w)) for w in miss], 'conditions_holding_on_all_missed_words': conds,
           'gate_admits_prefix': gate_stage, 'gate_admits_prefix_plus_K': gate_before, 'five_parts_after_K': after_parts}
    (HERE / 'out' / 'one_write_form.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
