"""Part 3: how often the laws grow a fixed parity by themselves. Grow COUNT histories from the single knot under one law at
9/10 (seeds START .. START + COUNT - 1), each to BIRTHS births, and read each final stage's forced exclusive-ors exactly (the
span of state differences with SAT checks, the pinned-parity census's code with no pin). A prefix of a history allows every
state the whole allows, so a parity fixed anywhere in the history is fixed at its end. Histories that stall are kept.
Run from the repository root (one law per process, since the walk law patches the shared growth module):
  .venv/bin/python -B research/PARITY-ATTACH-20261209-001/sample.py LAW START COUNT BIRTHS OUT
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/PINNED-PARITY-20261209-001'))
import pinned as PP   # noqa: E402


def main():
    law, start, count, births, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        grow = lambda s: grow_walk.grow(s, births, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        grow = lambda s: grow_chance.grow(s, births, 0.9)
    t0 = time.time(); stats = Counter(); hits = []
    for s in range(start, start + count):
        h = grow(s)
        kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
        stats['histories'] += 1
        stats['stalled'] += h.get('stalled_after_births') is not None
        names = len({v for k in kn for v in k}); stats['names'] += names
        Q = PP.Pinned(kn, random.Random(s))
        V = Q.forced_space([], Counter())
        basis = {}
        for v in V:
            PP.insert(v, basis)
        if basis:
            hits.append({'seed': s, 'knots': [list(k) for k in kn], 'forced': [sorted(Q.names[i] for i in range(Q.n) if v >> i & 1) for v in basis.values()]})
        Q.close()
    res = {'law': law, 'start': start, 'count': count, 'births': births, 'stats': dict(stats), 'mean_names': stats['names'] / max(1, stats['histories']),
           'histories_with_a_fixed_parity': len(hits), 'hits': hits, 'seconds': round(time.time() - t0, 1)}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(res) + '\n')
    print(law, start, count, births, res['stats'], 'hits', len(hits), res['seconds'], 's')


if __name__ == '__main__':
    main()
