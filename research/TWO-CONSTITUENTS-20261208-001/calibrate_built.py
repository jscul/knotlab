"""Calibration: the archived three-level join over this lower, read with the frozen reader at cap 12, given the
complete-original sibling and four-to-three tests at every credit, and asked whether each credit's operand pair takes
all four values at one complete original before its write. Run from the repository root:
  .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/calibrate_built.py
"""
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/RUNNING-CLOSINGS-20261207-001/reader'))
import tape_census as T   # noqa: E402
from closings import Census   # noqa: E402

SRC = ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/depth3.json'


def main():
    d = json.loads(SRC.read_text())
    C = Census(d['lower'], 94, cap=12)
    rows = []
    for i, (pair, third, fresh) in enumerate(d['upper'], 1):
        knot = (*pair, third)
        r = C.write(knot, fresh)
        if r is None or not r.get('credited'):
            continue
        s = T.strict(C, knot, r)
        R = sys.modules['readout']
        before = C.base + C.upper[:-1]
        p, q = r['operands']
        four = R.same_original(94, ((before, (R.lit(p, a), R.lit(q, b))) for a, b in product((0, 1), repeat=2))) is not None
        rows.append({'write': i, 'depth': r['depth'], 'operands': list(r['operands']), 'free': r['free'], 'axes': r['axes'],
                     'word': r['word'], **s, 'pair_all_four_at_one_original': four})
        print(json.dumps(rows[-1]), flush=True)
    (HERE / 'calibration.json').write_text(json.dumps(rows, indent=1) + '\n')


if __name__ == '__main__':
    main()
