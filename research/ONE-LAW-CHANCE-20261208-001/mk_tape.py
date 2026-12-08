"""Turn one law-A history into a census tape read against its first W names, up to name N.

The one-history frozen reading: the lower is every knot before name W is born (names are numbered by first
appearance, so it holds names 0..W-1); every later knot is an upper birth, fresh when it brings a new name, old
otherwise (late writes wholly on the first W names included). The tape stops before the birth that would bring name N.
Run from the repository root:
  .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/mk_tape.py HISTORY.json.gz OUT.json --W 100 --N 500
"""
from argparse import ArgumentParser
from pathlib import Path
import gzip
import json


def main():
    p = ArgumentParser()
    p.add_argument('history'); p.add_argument('out')
    p.add_argument('--W', type=int, default=100)
    p.add_argument('--N', type=int, default=500)
    a = p.parse_args()
    h = json.loads(gzip.decompress(Path(a.history).read_bytes()))
    assert h['stalled_after_births'] is None
    knots = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    first = next(i for i, k in enumerate(knots) if max(k) >= a.W)
    base, n, acc = knots[:first], a.W, []
    for k in knots[first:]:
        if max(k) >= a.N:
            break
        kind = 'fresh' if max(k) >= n else 'old'
        n = max(n, max(k) + 1)
        acc.append([list(k), kind])
    out = {'lower': a.W, 'base': [list(k) for k in base], 'history': str(a.history), 'chance': h.get('chance', 0.9),
           'seed': h['seed'], 'W': a.W, 'N': a.N, 'births_before_W': first - len(h['start']), 'births': len(acc),
           'accepted': acc}
    Path(a.out).write_text(json.dumps(out) + '\n')
    print(Path(a.out).name, 'base knots', len(base), 'upper births', len(acc), 'names', n)


if __name__ == '__main__':
    main()
