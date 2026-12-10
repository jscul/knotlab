"""After the close advisor (post hoc), the partner controls it asked for. At 1,200 names, W = names 100 to 115:
- partners_11_20: the names ranked 11 to 20 by knots shared with W;
- busy_not_partner: the ten busiest names sharing no knot with W;
each against whole late names (200 to 1,199, outside W) matched on knots deleted (two seeded draws, partners.matched).
Run from the repository root:  .venv/bin/python -B research/ORDER-FREE-20261210-001/partners3.py OUT.json NAME ...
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
import partners as PT    # noqa: E402


def main():
    out = {}
    for name in sys.argv[2:]:
        knots = J.prefix(J.load(name), 1200)
        W = list(range(100, 116)); Ws = set(W)
        rng = random.Random('p3-' + name)
        share = Counter()
        for k in knots:
            if set(k) & Ws:
                for v in k:
                    if v not in Ws:
                        share[v] += 1
        deg = Counter(v for k in knots for v in k)
        ranked = sorted(share, key=lambda v: (-share[v], -deg[v], v))
        arms = {'partners_11_20': ranked[10:20],
                'busy_not_partner': sorted((v for v in deg if v not in Ws and not share[v]), key=lambda v: (-deg[v], v))[:10]}
        pool = [v for v in range(200, 1200) if v not in Ws]
        rec = {'full': JW.bits_fast(knots, W)['total']}
        for a, names in arms.items():
            kept = J.without(knots, names)
            target = len(knots) - len(kept)
            m = []
            for _ in range(2):
                pick, got = PT.matched(knots, target, rng, pool)
                m.append({'deleted': got, 'names': len(pick), 'bits': JW.bits_fast(J.without(knots, pick), W)['total']})
            rec[a] = {'names': names, 'deleted': target, 'bits': JW.bits_fast(kept, W)['total'], 'matched_late': m,
                      'mean_birth': sum(names) / len(names)}
        out[name] = rec
        print(name, round(rec['full'], 3), {a: round(rec[a]['bits'], 3) for a in arms},
              {a: [round(x['bits'], 2) for x in rec[a]['matched_late']] for a in arms}, flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
