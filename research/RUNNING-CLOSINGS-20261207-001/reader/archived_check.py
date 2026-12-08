"""Check the closing reader on the two archived paid histories. Run from the repository root:
  .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/reader/archived_check.py
Expected: every old birth credited at its archived depth on the archived measured names.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import same_payer_replay as old   # noqa: E402
from closings import Census       # noqa: E402

DEPTH = {(47, 4): 1, (47, 8): 1, (47, 10): 2, (139, 4): 1, (139, 8): 1, (139, 10): 2,
         (139, 14): 1, (139, 18): 1, (139, 20): 2, (139, 22): 3}
AXES = {(47, 4): {3, 4, 7, 19, 49}, (47, 8): {3, 7, 13, 21, 52}, (47, 10): {3, 4, 7, 13, 19, 21, 53},
        (139, 4): {52, 4, 64, 57, 141}, (139, 8): {52, 78, 64, 81, 144}, (139, 10): {52, 4, 64, 78, 57, 81, 145},
        (139, 14): {99, 4, 111, 104, 148}, (139, 18): {99, 125, 111, 128, 151},
        (139, 20): {99, 4, 111, 125, 104, 128, 152},
        (139, 22): {52, 4, 64, 78, 57, 81, 99, 111, 125, 104, 128, 153}}


def main():
    ok = True
    for n, s in old.sources().items():
        C = Census(s.base, n)
        for i, (pair, third, fresh) in enumerate(s.tape, 1):
            r = C.write((*pair, third), fresh)
            if r is None:
                continue
            good = r['credited'] and r['depth'] == DEPTH[(n, i)] and set(r['axes']) == AXES[(n, i)]
            ok &= good
            print(n, i, r['credited'], r.get('depth'), r.get('axes'), 'ok' if good else 'MISMATCH')
    print('all archived closings reproduced' if ok else 'FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
