"""Grade the planted second closing at later cuts with the archived strict pipeline (repeat.py).
Run from the repository root: .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/reader/planted_strict.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/repeat'))
import repeat as rep   # noqa: E402


def moves(acc, upto):
    held = set()
    for k in rep.old.sources()[47].base:
        a, b, c = sorted(k)
        held |= {(a, b), (a, c), (b, c)}
    out = []
    for knot, fresh in acc[:upto]:
        a, b, c = knot
        if fresh:
            z = c
            pair = (a, b)
        else:
            pair = next(p for p in ((a, b), (a, c), (b, c)) if p in held)
            z = ({a, b, c} - set(pair)).pop()
        out.append((pair, z, fresh))
        held |= {(a, b), (a, c), (b, c)}
    return tuple(out)


def main():
    src = rep.old.sources()[47]
    rows = []
    for seed, cut in [(8, 57), (4, 94), (7, 104)]:
        d = json.loads((HERE.parent / f'tapes/after10_s{seed}.json').read_text())
        acc = [(tuple(t), k == 'fresh') for t, k in d['accepted']]
        prefix = moves(acc, cut - 1)
        assert prefix[:10] == src.leaves[0].moves, 'the tape starts with the ten archived births'
        g = 47 + sum(1 for _, _, f in prefix if f)
        extra = prefix[10:] + (((49, 53), g, True), ((49, 52), g, False))
        r = rep.grade(src, extra, g)
        rows.append({'seed': seed, 'cut_before_birth': cut, 'g': g, 'status': r['status'], 'elapsed': r['elapsed']})
        print(rows[-1], flush=True)
    (HERE / 'planted_strict.json').write_text(json.dumps(rows, indent=1) + '\n')


if __name__ == '__main__':
    main()
