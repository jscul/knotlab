"""How often does the walk law stall? Seeds 0 to N-1 grown to six births at the given chance; a history stalls when every
offer is refused (exact check). The advisor's count: W stalls only by writing all four knots on names 0 to 3, with chance
[2b(2-s) / (2b(2-s) + 5(5-2s)(1-b))] * [b / (b + (4-s)(1-b))], 486/1175 at b = 9/10, s = 1/2.
Run from the repository root: .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/stalls.py --chance 0.9 --seeds 500
"""
from argparse import ArgumentParser
from fractions import Fraction
from pathlib import Path
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grow_walk  # noqa: E402


def predicted(b, s):
    b, s = Fraction(b).limit_denominator(1000), Fraction(s).limit_denominator(1000)
    return (2 * b * (2 - s) / (2 * b * (2 - s) + 5 * (5 - 2 * s) * (1 - b))) * (b / (b + (4 - s) * (1 - b)))


def main():
    p = ArgumentParser()
    p.add_argument('--chance', type=float, default=0.9)
    p.add_argument('--stop', type=float, default=0.5)
    p.add_argument('--seeds', type=int, default=500)
    p.add_argument('--offset', type=int, default=0)
    a = p.parse_args()
    rows = []
    for seed in range(a.offset, a.offset + a.seeds):
        h = grow_walk.grow(seed, 6, a.chance, a.stop)
        names = max(max(k) for k in (*grow_walk.START, *map(tuple, h['accepted']))) + 1
        rows.append({'seed': seed, 'stalled_after': h['stalled_after_births'], 'names': names})
    stalled = sum(r['stalled_after'] is not None for r in rows)
    where = sorted({(r['stalled_after'], r['names']) for r in rows if r['stalled_after'] is not None})
    pr = predicted(a.chance, a.stop)
    sd = math.sqrt(a.seeds * float(pr) * (1 - float(pr)))
    out = {'chance': a.chance, 'stop': a.stop, 'seeds': a.seeds, 'offset': a.offset, 'stalled': stalled, 'stalls_at': where,
           'predicted_share': str(pr), 'predicted': round(a.seeds * float(pr), 1), 'sd': round(sd, 1), 'rows': rows}
    (HERE / f'stalls_c{a.chance}_s{a.stop}_o{a.offset}.json').write_text(json.dumps(out, indent=1) + '\n')
    print({k: out[k] for k in ('chance', 'stop', 'seeds', 'stalled', 'stalls_at', 'predicted_share', 'predicted', 'sd')})


if __name__ == '__main__':
    main()
