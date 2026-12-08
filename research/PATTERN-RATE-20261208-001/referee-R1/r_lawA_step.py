"""Referee R1, own code: the first step of the law-A remark (proof, "What the theorem does not say").

Claim: during a protected attempt at y (y born on (a, c)), a fresh name on (a, y) is always admitted, so it is a
competitor in every race of the attempt. Checked on every race of every attempt (launch to fourth race) of the stored
histories of every arm, at the last stage the race sees (the knot list before the knot that ends it, or the whole
history if open): the pairs (a, y) and (c, y) are held and neither has a fan (two written knots (u, v, a) and (u, v, y)
with u, v outside the pair), the exact criterion for a fresh name (SELF-LAYER-LAW section 1, refereed).
Run: prlimit --as=8589934592 -- .venv/bin/python -B research/PATTERN-RATE-20261208-001/referee-R1/r_lawA_step.py
"""
from collections import Counter
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_census as rc  # own code


def fan(knots_upto, written, p, q):
    for k in knots_upto:
        if p in k and q not in k:
            u, v = (w for w in k if w != p)
            if tuple(sorted((u, v, q))) in written:
                return True
    return False


out = {}
for arm, paths in rc.ARMS.items():
    c = Counter()
    for path in paths:
        ks = rc.load(path)
        if ks is None:
            continue
        born = rc.births(ks)
        inc = {}
        for j, k in enumerate(ks):
            for v in k:
                inc.setdefault(v, []).append(j)
        for y in range(4, max(born) + 1):
            rec, _ = rc.attempt(ks, born, y)
            a, cc = (v for v in ks[born[y]] if v != y)
            last = max([born[y] + 1] + list(rec['ends'].values()))
            if not rec['ends'] or any(rec.get(r) == 'open' for r in ('launch', 'race2', 'race3', 'race4')):
                last = len(ks)
            # the stage the last draw of the attempt's last race sees: knots before index `last`
            written = set(ks[:last])
            for p in (a, cc):
                knots_p = [ks[j] for j in inc[p] if j < last] + [ks[j] for j in inc[y] if j < last]
                held = any(p in k and y in k for k in knots_p)
                c['checked'] += 1
                c['held'] += held
                c['fan'] += fan([ks[j] for j in inc[p] if j < last], written, p, y)
    out[arm] = dict(c)
    print(arm, dict(c), flush=True)
(Path(__file__).resolve().parent / 'r_lawA_step.json').write_text(json.dumps(out, indent=1) + '\n')
