"""After the referee (post hoc, not frozen), second step of partners.py: is it the knots joining the set to its partners,
or the partners' own other knots, that carry names 100 to 115's hidden bits at 1,200 names?
Arms (partners = the ten names outside W sharing the most knots with W, as in partners.py):
- joining:   delete only the knots holding a name of W and a partner;
- off_set:   delete only the partners' knots that hold no name of W;
- set_knots_matched: delete as many of W's own knots as `joining` does, drawn uniformly among W's knots with no partner
             (two seeded draws).
Run from the repository root:  .venv/bin/python -B research/ORDER-FREE-20261210-001/partners2.py OUT.json NAME ...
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


def main():
    out = {}
    for name in sys.argv[2:]:
        knots = J.prefix(J.load(name), 1200)
        W = list(range(100, 116)); Ws = set(W)
        rng = random.Random('p2-' + name)
        share = Counter()
        for k in knots:
            if set(k) & Ws:
                for v in k:
                    if v not in Ws:
                        share[v] += 1
        deg = Counter(v for k in knots for v in k)
        P = set(sorted(share, key=lambda v: (-share[v], -deg[v], v))[:10])
        joining = [k for k in knots if set(k) & Ws and set(k) & P]
        off = [k for k in knots if set(k) & P and not set(k) & Ws]
        own_other = [k for k in knots if set(k) & Ws and not set(k) & P]
        full = JW.bits_fast(knots, W)['total']
        rec = {'full': full, 'set_knots': len(joining) + len(own_other), 'joining_knots': len(joining),
               'off_set_knots': len(off)}
        js, os_ = set(joining), set(off)
        rec['joining'] = JW.bits_fast([k for k in knots if k not in js], W)['total']
        rec['off_set'] = JW.bits_fast([k for k in knots if k not in os_], W)['total']
        m = []
        for _ in range(2):
            drop = set(rng.sample(own_other, min(len(joining), len(own_other))))
            m.append(JW.bits_fast([k for k in knots if k not in drop], W)['total'])
        rec['set_knots_matched'] = m
        out[name] = rec
        print(name, round(full, 3), round(rec['joining'], 3), round(rec['off_set'], 3), [round(x, 3) for x in m],
              len(joining), len(off), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
