"""Referee R1, item 6 diagnosis: why the frozen reader did not credit the birth-96 reading on closed seed 1.
Runs the frozen closing reader (research/RUNNING-CLOSINGS-20261207-001/reader/closings.py) as a black box through
birth 95 at its frozen cap (12) and at cap 48, then lists the kept supports of (101, 1) and (108, 1) and whether the
two parts' supports {3,4,5} and {4,51,72} are in the book, with their lower and upper knot sets; then probes birth 96.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/referee-R1/r1_reader96.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
sys.path.insert(0, str(ROOT / 'research/RUNNING-CLOSINGS-20261207-001/reader'))
from closings import Census   # noqa: E402  (frozen reader, black box)


def show(C, name, bit):
    return [{'S': sorted(s.S), 'low': sorted(s.low), 'up': sorted(s.up), 'depth': s.depth} for s in C.sup[(name, bit)].values()]


def main():
    tape = json.loads((STUDY / 'tapes/closed_s1.json').read_text())
    acc = [(tuple(t), k == 'fresh') for t, k in tape['accepted']]
    out = {}
    for cap in (12, 48):
        C = Census(tape['base'], 94, cap=cap)
        for knot, fresh in acc[:95]:
            C.write(knot, fresh)
        want = {101: {(3, 1), (4, 1), (5, 1)}, 108: {(4, 1), (51, 1), (72, 1)}}
        rec = {}
        for v in (101, 108):
            sups = show(C, v, 1)
            rec[str(v)] = {'kept': len(sups), 'has_part': any(set(map(tuple, s['S'])) == want[v] for s in sups),
                           'part': [s for s in sups if set(map(tuple, s['S'])) == want[v]],
                           'kept_depths': sorted(s['depth'] for s in sups), 'kept_sizes': sorted(len(s['S']) for s in sups)}
        r = C.probe(acc[95][0])
        rec['probe_96'] = {k: (sorted(v) if isinstance(v, (set, frozenset)) else v) for k, v in r.items() if k != 'knot'}
        out[str(cap)] = rec
        print(cap, json.dumps(rec, default=list), flush=True)
    (HERE / 'reader96.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
