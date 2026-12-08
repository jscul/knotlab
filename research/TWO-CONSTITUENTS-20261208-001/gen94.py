"""Grow A461 upper tapes on the 94-original two-constituent lower, open or closed to upper knots wholly on the originals.

open   : the registered A461 draw (uniform held pair; uniform present third with chance 9/10, fresh 1/10).
closed : the same draw, but an offer whose three names are all originals is refused (it spends the draw).
The archived whole-stage gate decides every other offer. Run from the repository root:
  prlimit --as=4294967296 -- .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/gen94.py --arm closed --seed 1 --births 1500 OUT.json
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GROWTH = ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'
SRC = ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/depth3.json'
V = 94


def main():
    p = ArgumentParser()
    p.add_argument('--arm', choices=('open', 'closed'), required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, required=True)
    p.add_argument('out')
    a = p.parse_args()
    d = json.loads(SRC.read_text())
    lower = [tuple(sorted(k)) for k in d['lower']]
    sys.path.insert(0, str(GROWTH))
    import growth
    original = growth.Held.draw
    refused = Counter()
    if a.arm == 'closed':
        def draw(self, weighting, b_old, rng):
            t = original(self, weighting, b_old, rng)
            if t is not None and max(t) < V:
                refused['all_original'] += 1
                return None
            return t
        growth.Held.draw = draw
    accepted = []
    state = {'n': V}

    def trace(batch, ok, reason):
        (t,) = batch
        if ok:
            kind = 'fresh' if max(t) >= state['n'] else 'old'
            accepted.append((t, kind))
            state['n'] = max(state['n'], max(t) + 1)
    t0 = time.time()
    born, result = growth.generate(lower, 'pair', 1, 0.9, a.seed, a.births, trace=trace)
    out = {'lower': V, 'base': lower, 'arm': a.arm, 'seed': a.seed, 'births': len(accepted), 'result': result,
           'refused_all_original_offers': refused['all_original'], 'accepted': [[list(k), kind] for k, kind in accepted],
           'seconds': round(time.time() - t0, 1)}
    Path(a.out).write_text(json.dumps(out) + '\n')
    print(a.arm, a.seed, out['seconds'], result['final_names'], result['raw_offers'], refused['all_original'])


if __name__ == '__main__':
    main()
