"""Grow histories under another old-third rule, for the scaffold test of A477: a third uniform within r steps of the pair.

The grower of SELF-LAYER-LAW-20261208-001/grow_local.py (law A with the old third drawn uniformly from the names within r
steps of the paying pair), imported unchanged, writing into this study's histories/. Run from the repository root:
  .venv/bin/python -B research/PATTERN-RATE-20261208-001/grow_rules.py --r 2 --chance 0.5 --seed 0 --births 900
"""
from argparse import ArgumentParser
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'SELF-LAYER-LAW-20261208-001'))
import grow_local  # noqa: E402


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, default=900)
    p.add_argument('--chance', type=float, default=0.5)
    p.add_argument('--r', type=int, default=2)
    a = p.parse_args()
    out = grow_local.grow(a.seed, a.births, a.chance, a.r)
    folder = HERE / 'histories'
    folder.mkdir(exist_ok=True)
    path = folder / f'L{a.r}_c{a.chance}_s{a.seed}_b{a.births}.json.gz'
    path.write_bytes(gzip.compress(json.dumps(out).encode(), mtime=0))
    print(a.seed, a.r, 'stalled' if out['stalled_after_births'] is not None else 'grown', len(out['accepted']),
          out['seconds'], flush=True)


if __name__ == '__main__':
    main()
