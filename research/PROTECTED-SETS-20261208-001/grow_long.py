"""Grow walk-law histories with another stopping chance (the scaffold test of A477), into this study's histories/.

The same grower as SELF-LAYER-LAW-20261208-001/grow_walk.py, imported unchanged; only the stopping chance differs
(registered 1/2; here 1/5, walks five steps long on average). Run from the repository root:
  .venv/bin/python -B research/PROTECTED-SETS-20261208-001/grow_long.py --stop 0.2 --chance 0.5 --seed 0 --births 900
"""
from argparse import ArgumentParser
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'SELF-LAYER-LAW-20261208-001'))
import grow_walk  # noqa: E402


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, default=900)
    p.add_argument('--chance', type=float, default=0.5)
    p.add_argument('--stop', type=float, default=0.2)
    a = p.parse_args()
    out = grow_walk.grow(a.seed, a.births, a.chance, a.stop)
    folder = HERE / 'histories'
    folder.mkdir(exist_ok=True)
    path = folder / f'W{a.stop}_c{a.chance}_s{a.seed}_b{a.births}.json.gz'
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    print(a.seed, 'stalled' if out['stalled_after_births'] is not None else 'grown', len(out['accepted']), out['seconds'],
          path.name, flush=True)


if __name__ == '__main__':
    main()
