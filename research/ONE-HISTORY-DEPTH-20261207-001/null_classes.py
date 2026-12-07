"""Count every later old write by how many of its names lie on the prefix, binned by width over prefix (n/W).

No closing reader is used. The advisor's null (2026-12-07): a depth-one credit is close to an old write with two prefix
names and an upper-born third, so credited closings should follow the count of such writes, which thins as n/W grows.
Run from the repository root: .venv/bin/python -B research/ONE-HISTORY-DEPTH-20261207-001/null_classes.py
"""
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'histories'))
from prefix import reading, tape  # noqa: E402

BINS = (1.25, 1.5, 2, 2.5, 3, 4, 6, 10, 1e9)


def bin_of(ratio):
    return next(b for b in BINS if ratio <= b)


def tapes():
    survivors = json.loads((HERE / 'histories/survivors.json').read_text())['first_eight']
    out = [('A', s, (24, 47, 100, 200, 400)) for s in survivors]
    out += [('B47', s, (47, 100, 200, 400)) for s in (1, 2, 3, 4)]
    out += [('B139', 1, (139, 200, 400))]
    return out


def classes(law, seed, W):
    start, births = tape(law, seed)
    r = reading(start, births, W)
    if r is None:
        return None
    n = W
    table = {}
    for i, k in r['upper']:
        fresh = max(k) == n
        if fresh:
            n += 1
        row = table.setdefault(bin_of(n / W), Counter())
        row['births'] += 1
        if fresh:
            continue
        on_prefix = sum(v < W for v in k)
        row[f'old_{on_prefix}_on_prefix'] += 1
    return {'law': law, 'seed': seed, 'W': W, 'lower_knots': len(r['lower']), 'final_ratio': round(n / W, 3),
            'bins': {str(b): dict(c) for b, c in sorted(table.items())}}


def main():
    rows = [c for law, seed, ws in tapes() for W in ws if (c := classes(law, seed, W)) is not None]
    (HERE / 'null_classes.json').write_text(json.dumps(rows, indent=1) + '\n')
    for r in rows:
        two = {b: v.get('old_2_on_prefix', 0) for b, v in r['bins'].items()}
        print(r['law'], r['seed'], r['W'], r['lower_knots'], r['final_ratio'], two)


if __name__ == '__main__':
    main()
