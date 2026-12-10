"""After the referee (post hoc, not frozen): do names 100 to 115's hidden bits pass through the names they are knotted
with, read with no birth order?

At 1,200 names on a stored law-A history, W = names 100 to 115. Arms, each deleting every knot on ten names outside W:
- first:     names 0 to 9 (the law's first names; LEVEL-LOCAL's arm);
- partners:  the ten names outside W sharing the most knots with W (ties by the most knots, then the name), chosen with no
             birth order;
- partners_not_first: the same, outside names 0 to 9 too;
- matched:   for each arm, two draws of whole names from names 200 to 1,199 outside W, added in a seeded random order
             until as many knots are deleted as the arm deletes (as many names as it takes), the referee's control.
Bits by the fast exact reader (job_weigh.words_fast). Run from the repository root:
  .venv/bin/python -B research/ORDER-FREE-20261210-001/partners.py OUT.json A_0 A_2 ...
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import job as J          # noqa: E402
import job_weigh as JW   # noqa: E402


def matched(knots, target, rng, pool):
    """Whole names from the pool, in a seeded random order, added until as many knots are deleted as the arm deletes
    (the closer of the last two counts): as many late names as it takes, the referee's control."""
    names = rng.sample(pool, len(pool))
    pick, prev = [], None
    held = Counter()
    for v in names:
        pick.append(v)
        got = len(knots) - len(J.without(knots, pick))
        if got >= target:
            if prev is not None and abs(prev[1] - target) < abs(got - target):
                return prev
            return list(pick), got
        prev = (list(pick), got)
    return prev


def main():
    out = {}
    for name in sys.argv[2:]:
        knots = J.prefix(J.load(name), 1200)
        if len({v for k in knots for v in k}) < 1200:
            continue
        W = list(range(100, 116)); Ws = set(W)
        rng = random.Random(int(name.split('_')[1]))
        share = Counter()
        for k in knots:
            if set(k) & Ws:
                for v in k:
                    if v not in Ws:
                        share[v] += 1
        deg = Counter(v for k in knots for v in k)
        partners = sorted(share, key=lambda v: (-share[v], -deg[v], v))[:10]
        partners_nf = [v for v in sorted(share, key=lambda v: (-share[v], -deg[v], v)) if v >= 10][:10]
        arms = {'first': list(range(10)), 'partners': partners, 'partners_not_first': partners_nf}
        pool = [v for v in range(200, 1200) if v not in Ws]
        rec = {'full': JW.bits_fast(knots, W)['total'], 'partners': partners, 'partners_not_first': partners_nf,
               'partners_in_first10': len(set(partners) & set(range(10))),
               'first10_sharing_a_knot_with_W': sum(1 for v in range(10) if share[v])}
        for a, names in arms.items():
            kept = J.without(knots, names)
            target = len(knots) - len(kept)
            m = []
            for _ in range(2):
                pick, got = matched(knots, target, rng, pool)
                m.append({'deleted': got, 'names': len(pick), 'bits': JW.bits_fast(J.without(knots, pick), W)['total']})
            rec[a] = {'deleted': target, 'bits': JW.bits_fast(kept, W)['total'], 'matched_late': m,
                      'shared_knots_with_W': sum(share[v] for v in names)}
        out[name] = rec
        print(name, round(rec['full'], 3), {a: round(rec[a]['bits'], 3) for a in arms},
              {a: [round(x['bits'], 2) for x in rec[a]['matched_late']] for a in arms}, flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
