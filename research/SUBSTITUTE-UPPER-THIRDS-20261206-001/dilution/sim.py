"""Run the A461 upper on a stopped ready lower and record where old knots are accepted.

The draw and gate are the archived ones: a uniform distinct held pair, then a uniform present
name with chance 9/10 or the next fresh name with 1/10; the whole-stage test keeps the six mixed
words of every written triple and all eight of every other triple. Refused or repeated offers
leave the stage unchanged, so the accepted chain is the A461 chain read at accepted births.

For each attempted offer the trace records how many of its three names are original. At
checkpoints it records the width n, held pairs P, held pairs touching an original, and the
degrees of the originals. Run from the repository root under a memory cap:
  prlimit --as=4294967296 -- .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/sim.py --lower 47 --seed 1 --births 600
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GROWTH = ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'
OLD = ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'


def lower(n):
    saved = sys.path[:]
    sys.path.insert(0, str(OLD))
    import same_payer_replay as old
    sys.path[:] = saved
    src = old.sources()[n]
    return tuple(tuple(sorted(k)) for k in src.base)


def main():
    p = ArgumentParser()
    p.add_argument('--lower', type=int, choices=(47, 139), required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, required=True)
    p.add_argument('--every', type=int, default=25)
    a = p.parse_args()
    sys.path.insert(0, str(GROWTH))
    import growth
    base = lower(a.lower)
    V = a.lower
    assert {v for k in base for v in k} == set(range(V))
    offers = Counter()
    checkpoints = []
    accepted = []
    stage_box = {}

    def trace(batch, ok, reason):
        (t,) = batch
        fresh = reason == 'fresh' or (t[-1] >= stage_box.get('n', V) and ok and reason == 'fresh')
        kind = 'fresh' if max(t) >= stage_box['n'] else 'old'
        offers[(kind, sum(v < V for v in t), bool(ok))] += 1
        if ok:
            accepted.append((t, kind))
            stage_box['n'] = max(stage_box['n'], max(t) + 1)
            if len(accepted) % a.every == 0:
                checkpoints.append(summary(len(accepted)))

    def summary(births):
        knots = list(base) + [t for t, _ in accepted]
        pairs = set()
        for x, y, z in knots:
            pairs |= {(x, y), (x, z), (y, z)}
        n = max(max(k) for k in knots) + 1
        deg = Counter()
        for x, y in pairs:
            deg[x] += 1
            deg[y] += 1
        touching = sum(1 for x, y in pairs if x < V or y < V)
        mixed = sum(1 for x, y in pairs if (x < V) != (y < V))
        return {'births': births, 'n': n, 'P': len(pairs), 'touching_original': touching, 'mixed': mixed,
                'original_degree_sum': sum(deg[v] for v in range(V)),
                'original_degree_max': max(deg[v] for v in range(V)),
                'grown_degree_max': max((deg[v] for v in range(V, n)), default=0),
                'old_accepted': sum(1 for _, k in accepted if k == 'old'),
                'seconds': round(perf_counter() - start, 2)}

    stage_box['n'] = V
    start = perf_counter()
    born, result = growth.generate(base, 'pair', 1, 0.9, a.seed, a.births, trace=trace)
    out = {'lower': V, 'seed': a.seed, 'births': a.births, 'result': result,
           'offers': [[k, c, int(o), v] for (k, c, o), v in sorted(offers.items())],
           'checkpoints': checkpoints, 'accepted': [[list(t), k] for t, k in accepted]}
    path = HERE / f'run_{V}_s{a.seed}_b{a.births}.json'
    path.write_text(json.dumps(out) + '\n')
    print(json.dumps(checkpoints[-1]), result['seconds'], path.name)


if __name__ == '__main__':
    main()
