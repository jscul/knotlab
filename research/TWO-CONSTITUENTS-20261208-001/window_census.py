"""The frozen tape census, saving its output at every window instead of only at the end.

Run from the repository root:
  .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/window_census.py TAPE.json OUT.json --every 100
The reading is the frozen one: the same Census, the same strict tests and the same seeded sample,
imported from research/RUNNING-CLOSINGS-20261207-001/reader/tape_census.py. Only the writing differs,
so a run cut by its time limit leaves the rows of every finished window.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/RUNNING-CLOSINGS-20261207-001/reader'))
import tape_census as T   # noqa: E402  (frozen; puts the reader and sim on the path)
from closings import Census   # noqa: E402

FIELDS = ['birth', 'knot', 'originals_in_knot', 'credited', 'depth', 'held_before', 'candidates', 'candidate_failures']


def main():
    p = ArgumentParser()
    p.add_argument('tape'); p.add_argument('out')
    p.add_argument('--births', type=int, default=0)
    p.add_argument('--every', type=int, default=250)
    p.add_argument('--strict-share', type=float, default=0.15)
    p.add_argument('--seed', type=int, default=20261207)
    a = p.parse_args()
    d = json.loads(Path(a.tape).read_text())
    from sim import lower
    V = d['lower']
    base = d.get('base') or lower(V)
    acc = [(tuple(t), k == 'fresh') for t, k in d['accepted']]
    if a.births:
        acc = acc[:a.births]
    rng = random.Random(a.seed)
    t0 = time.time()
    C = Census(base, V)
    rows, windows, writes = [], [], []
    win = Counter()

    def save(final):
        tmp = Path(a.out + '.tmp')
        tmp.write_text(json.dumps({'tape': a.tape, 'lower': V, 'births': windows[-1]['births'] if windows else 0,
                                   'complete': final, 'windows': windows, 'closings': rows, 'old_writes': writes,
                                   'old_write_fields': FIELDS}, indent=1) + '\n')
        tmp.replace(a.out)

    for i, (knot, fresh) in enumerate(acc, 1):
        r = C.write(knot, fresh)
        if r is not None:
            win['old'] += 1
            writes.append([i, list(knot), sum(v < V for v in knot), int(r['credited']), r.get('depth', 0),
                           int(bool(r.get('held_before'))), r['candidates'], r.get('fails', {})])
            if r['credited']:
                r.update(T.strict(C, knot, r) if rng.random() < a.strict_share else {'sibling': None, 'four_to_three': None})
                kind = 're' if r['held_before'] else 'new'
                win[(r['depth'], kind)] += 1
                rows.append({'birth': i, 'n': C.n, **{k: r[k] for k in ('depth', 'nominal_depth', 'free', 'operands', 'held_before', 'axes', 'word', 'causes', 'width', 'sibling', 'four_to_three')}})
        if i % a.every == 0 or i == len(acc):
            have, grown = C.coverage()
            windows.append({'births': i, 'names': C.n, 'old_writes': win['old'],
                            'upper_born_with_support': have, 'upper_born': grown,
                            'credited': {f'{d_}:{k}': v for (d_, k), v in sorted((k, v) for k, v in win.items() if k != 'old')},
                            'seconds': round(time.time() - t0, 1)})
            print(json.dumps(windows[-1]), flush=True)
            win = Counter()
            save(i == len(acc))


if __name__ == '__main__':
    main()
