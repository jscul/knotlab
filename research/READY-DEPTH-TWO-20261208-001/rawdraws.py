"""Replay a law-A or law-B history and record the raw draw index of every accepted birth (the tapes store only totals).

Every call of the draw is one raw draw, a repeat included; the replay asserts the same accepted triples as the stored tape.
Run from the repository root: .venv/bin/python -B research/READY-DEPTH-TWO-20261208-001/rawdraws.py --seed 2
"""
from argparse import ArgumentParser
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/histories'))
import grow  # noqa: E402  (installs the recording draw)

COUNT = [0]
inner = grow.growth.Held.draw


def counting_draw(self, weighting, b_old, rng):
    COUNT[0] += 1
    return inner(self, weighting, b_old, rng)


grow.growth.Held.draw = counting_draw


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--law', default='A', choices=('A', 'B47'))
    a = p.parse_args()
    name = f'A_s{a.seed}_b3000.json.gz' if a.law == 'A' else f'B47_s{a.seed}_b3000.json.gz'
    stored = json.loads(gzip.decompress((ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/histories' / name).read_bytes()))
    start = [tuple(k) for k in stored['start']]
    accepted, index = [], []

    def trace(batch, ok, reason):
        if ok:
            accepted.append(list(batch[0]))
            index.append(COUNT[0])

    grow.growth.generate(start, 'pair', 1, 0.9, a.seed, 3000, trace=trace)
    assert accepted == stored['accepted']
    path = HERE / 'rawdraws' / f'{a.law}_s{a.seed}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'seed': a.seed, 'raw_draw_at_birth': index}) + '\n')
    print(a.seed, len(index), index[-1])


if __name__ == '__main__':
    main()
