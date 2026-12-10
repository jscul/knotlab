"""After the first reading of Part 6's 1,200-name re-reads (post hoc): the same comparison on a clock of knots, not names.
For a stored law-A history at 1,200 names, the bits of the law's names 100 to 115 at the prefixes holding 1/8, 1/4, 1/2
and all of the knots, in the law's order, one peeled order and one pair-rule order (seeded as in job_weigh), and the share
of names present at each prefix. Run from the repository root:
  .venv/bin/python -B research/ORDER-FREE-20261210-001/knot_clock.py OUT.json NAME ...
"""
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import job as J          # noqa: E402
import job_weigh as JW   # noqa: E402
import reorder as RO     # noqa: E402


def main():
    out = {}
    for name in sys.argv[2:]:
        knots = J.prefix(J.load(name), 1200)
        seed = int(name.split('_')[1])
        orders = JW.orders_of(knots, seed, 1, 1)
        W = list(range(100, 116))
        rec = {}
        for o, order in orders.items():
            if order is None:
                continue
            m = len(order)
            r = {}
            for f in (8, 4, 2, 1):
                pre = order[:m // f]
                r[f'1/{f}'] = {'bits': JW.bits_fast(pre, W)['total'], 'names': len({v for k in pre for v in k}),
                               'set_present': sum(1 for v in W if any(v in k for k in pre))}
            rec[o] = r
        out[name] = rec
        print(name, {o: [round(r[k]['bits'], 2) for k in r] for o, r in rec.items()},
              {o: [r[k]['names'] for k in r] for o, r in rec.items()}, flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
