"""The frozen pairing ladder with the full-panel rung checked over every word before the table rung.

The frozen pairings.py takes its full and table rungs from one pass of the independent check, which stops at the
first failing word, so a pairing whose first failing word fails the table may also lack a full panel (referee of the
two-constituents study). This runs pairings.py unchanged except that the check first asks every word of the panel for
a state before the write, and only then the table and the causes. Paid candidates are unaffected.
Run from the repository root:
  .venv/bin/python -B research/UNPAID-READINGS-20261208-001/ladder_v2.py CENSUS.json OUT.json
"""
from pathlib import Path
import sys

from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairings   # noqa: E402

_independent = pairings.independent


def independent(before, write, axes, word, causes):
    from regrade import nae, lit   # the same encoding the frozen check uses
    with Solver(name='m22', bootstrap_with=nae(before)) as pre:
        for m in range(1 << len(axes)):
            if not pre.solve(assumptions=[lit(v, bool(m >> i & 1)) for i, v in enumerate(axes)]):
                return {'passes': False, 'failed': 'not_full_before'}
    return _independent(before, write, axes, word, causes)


pairings.independent = independent

if __name__ == '__main__':
    pairings.main()
