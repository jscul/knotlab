"""Grow one history for the late-kinds study, recording what the gate decides by the age of the names offered.

Arms (one law per process, since each law patches the shared growth module):
- A: law A at 9/10 from the single knot (0, 1, 2) (the one-law chance study's grower);
- T: law A at 9/10 from a sampled tree start: 200 fresh births from the single knot, each on a uniform held pair (a
     start law A itself can grow, with chance 1/10 per birth). Law A's first old thirds then fall among 203 names, so
     the small-stage regime in which the single knot's first names were knotted is removed while the order of birth
     is kept (the start scaffold's other choice);
- W: the walk law (A477) at 9/10, stop chance 1/2, from the single knot (the self-layer study's grower);
- D: law A with the old third drawn as a uniform name of a second, independent uniform held pair: its law is
     deg(x)/2P, the walk law's resting law, with no tie to the paying pair (the reach scaffold's other choice: A
     against D isolates the weighting by knots, D against W the walk's locality).
Each history grows with the archived draw and whole-stage gate (`growth.generate`) and the exact stall check of law A's
grower (any present third, which every arm offers with positive chance), until it has TARGET names or BIRTHS births.
Every decided offer is tallied by its kind (fresh or old), decision, the gate's reason, the epoch floor(log2 n) of
the names present, and the ratio bands of its youngest and oldest present names (band k: floor(log2(n / (v + 1))),
capped at 6), so a refusal rate can be read by age at each size.
Run from the repository root under a memory cap:
  prlimit --as=4294967296 -- .venv/bin/python -B research/LATE-KINDS-20261209-001/grow.py ARM SEED BIRTHS OUT.json.gz [TARGET]
"""
from collections import Counter
from pathlib import Path
from time import perf_counter
import gzip
import json
import math
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TREE = 200
STREAK = 2000


def tree_start(seed):
    """TREE fresh births from (0, 1, 2), each on a uniform held pair (pairs listed in sorted order)."""
    rng = random.Random(f'tree-{seed}')
    knots = [(0, 1, 2)]
    pairs = {(0, 1), (0, 2), (1, 2)}
    for i in range(TREE):
        a, b = rng.choice(sorted(pairs))
        z = 3 + i
        knots.append((a, b, z))
        pairs |= {(a, z), (b, z)}
    return tuple(knots)


def band(n, v):
    """Ratio band of name v among n present names: floor(log2(n / (v + 1))), capped at 6."""
    return min(6, int(math.floor(math.log2(n / (v + 1)))))


class Done(Exception):
    pass


def grow(arm, seed, births, target):
    if arm == 'W':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk as law
        law.STOP[0] = 0.5
        stall_law = law
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance as law
        stall_law = law
        if arm == 'D':
            def degree_draw(self, weighting, b_old, rng):
                """`growth.Held.draw` with the old third a uniform name of an independent uniform held pair."""
                assert weighting == 'pair'
                members = list(rng.choice(self.pairs))
                law.DRAWN['pair'] = tuple(members)
                members.append(rng.choice(rng.choice(self.pairs)) if rng.random() < b_old else self.n)
                t = tuple(sorted(members))
                return None if len(set(t)) < 3 or t in self.have else t
            law.growth.Held.draw = degree_draw
    growth = law.growth
    start = tree_start(seed) if arm == 'T' else ((0, 1, 2),)
    accepted, payers, tally, streak = [], [], Counter(), [0]
    width = [max(map(max, start)) + 1]
    t0 = perf_counter()

    def trace(batch, ok, reason):
        (t,) = batch
        n = width[0]
        fresh = t[-1] >= n
        old = [v for v in t if v < n]
        tally[('fresh' if fresh else 'old', bool(ok), reason, int(math.log2(n)), band(n, max(old)),
               band(n, min(old)))] += 1
        if ok:
            accepted.append(list(t))
            payers.append(list(law.DRAWN['pair']))
            width[0] = max(width[0], t[-1] + 1)
            streak[0] = 0
            if width[0] >= target:
                raise Done
            return
        streak[0] += 1
        if streak[0] >= STREAK:
            streak[0] = 0
            if stall_law.every_offer_refused(list(start) + [tuple(k) for k in accepted]):
                raise law.Stalled

    result = stalled = None
    try:
        _, result = growth.generate(start, 'pair', 1, 0.9, seed, births, trace=trace)
    except Done:
        pass
    except law.Stalled:
        stalled = len(accepted)
    return {'arm': arm, 'seed': seed, 'births': births, 'target': target, 'start': [list(k) for k in start],
            'stalled_after_births': stalled, 'result': result, 'accepted': accepted, 'payers': payers,
            'offer_fields': ['kind', 'accepted', 'reason', 'epoch', 'youngest band', 'oldest band', 'count'],
            'offers': [[k[0], int(k[1]), k[2], k[3], k[4], k[5], v] for k, v in sorted(tally.items())],
            'seconds': round(perf_counter() - t0, 2)}


def main():
    arm, seed, births, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
    target = int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 9
    h = grow(arm, seed, births, target)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(gzip.compress(json.dumps(h).encode(), mtime=0))
    names = max(max(k) for k in h['start'] + h['accepted']) + 1
    print(arm, seed, 'stalled' if h['stalled_after_births'] is not None else 'grown', len(h['accepted']), names,
          h['seconds'], flush=True)


if __name__ == '__main__':
    main()
