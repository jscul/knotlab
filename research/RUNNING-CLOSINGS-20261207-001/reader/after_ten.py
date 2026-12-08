"""Grow A461 upper tapes that start after the ten archived births on the 47-original lower.

The stage at the start is the 54-knot lower plus the ten archived upper births (one paid depth-two
join, whose outputs 49 and 52 then share a knot). The draw and gate are the archived ones
(research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/sim.py). The output lists the ten archived
births first, so the closing reader replays the whole history. Run from the repository root:
  prlimit --as=4294967296 -- .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/reader/after_ten.py --seed 1 --births 3000 OUT.json
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GROWTH = ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'
OLD = ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, required=True)
    p.add_argument('out')
    a = p.parse_args()
    sys.path.insert(0, str(OLD))
    import same_payer_replay as old
    src = old.sources()[47]
    lower = [tuple(sorted(k)) for k in src.base]
    archived = [(tuple(sorted((*pair, third))), 'fresh' if fresh else 'old') for pair, third, fresh in src.tape]
    sys.path.insert(0, str(GROWTH))
    import growth
    accepted = []
    state = {'n': 54}

    def trace(batch, ok, reason):
        (t,) = batch
        if ok:
            kind = 'fresh' if max(t) >= state['n'] else 'old'
            accepted.append((t, kind))
            state['n'] = max(state['n'], max(t) + 1)
    t0 = time.time()
    born, result = growth.generate(lower + [k for k, _ in archived], 'pair', 1, 0.9, a.seed, a.births, trace=trace)
    out = {'lower': 47, 'base': lower, 'seed': a.seed, 'births': len(archived) + len(accepted),
           'start': 'after the ten archived births', 'result': result,
           'accepted': [[list(k), kind] for k, kind in archived + accepted]}
    Path(a.out).write_text(json.dumps(out) + '\n')
    print(a.seed, round(time.time() - t0, 1), result['final_names'])


if __name__ == '__main__':
    main()
