"""Can the frozen reader see a depth-two join that the tape itself did not build?

On each after-ten tape, cut just before a birth, introduce a fresh name g on (49,53) and probe the old
write (49,52,g): the second closing of the two archived parts (A463), which passes the full paid
standard on the bare ten-birth history. Run from the repository root:
  .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/reader/planted.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
from closings import Census   # noqa: E402


def main():
    rows = []
    for seed, cuts in [(7, (11, 104, 511)), (8, (11, 57)), (4, (11, 94))]:
        d = json.loads((HERE.parent / f'tapes/after10_s{seed}.json').read_text())
        acc = [(tuple(t), k == 'fresh') for t, k in d['accepted']]
        for cut in cuts:
            C = Census(d['base'], 47)
            for knot, fresh in acc[:cut - 1]:
                C.write(knot, fresh)
            g = C.n
            C.write((49, 53, g), True)
            r = C.probe((49, 52, g))
            rows.append({'seed': seed, 'cut_before_birth': cut, 'names': C.n, 'credited': r['credited'],
                         'depth': r.get('depth'), 'held_before': r.get('held_before'), 'fails': r.get('fails'),
                         'candidates': r.get('candidates')})
            print(rows[-1], flush=True)
    (HERE / 'planted.json').write_text(json.dumps(rows, indent=1) + '\n')


if __name__ == '__main__':
    main()
