"""Referee R1, claim 4 mechanism: with the joined reading J (sign 0: outputs a = b = 0), does the stage before the last
close allow J with x2 = x3 = 0 (what the last close forces through m = 1 and the closes at x2, x3)?"""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census_check import load_sample, frozen, lit
from zero_check import Oracle
d = json.load(open(HERE / 'results/construct_many.json'))
for key, recs in d['records'].items():
    seed, W = int(key.split('_')[0][1:]), int(key.split('_W')[1])
    for r in recs:
        if 'last_close' not in r:
            continue
        x0, x1, x2, x3, x4, x5 = r['stretch']
        knots = load_sample(seed)
        _, lower, _ = frozen(knots, W, 11.5)
        births = [tuple(b) for b in r['births']]
        m, a, b = births[0][2], births[0][2] + 1, births[0][2] + 2
        O = Oracle(lower)
        for k in births[:7]:
            O.add(k)
        J = [lit(o, bb) for o, bb in r['info']['J']]
        print(key, r['stretch'], 'J & a=b=0 & m=1 before:', O.sat(J + [lit(a, 0), lit(b, 0), lit(m, 1)]),
              '| J & x2=x3=0 before:', O.sat(J + [lit(x2, 0), lit(x3, 0)]),
              '| J & x1=x4=1:', O.sat(J + [lit(x1, 1), lit(x4, 1)]), '| J forces x1=1:', not O.sat(J + [lit(x1, 0)]),
              '| J forces x4=1:', not O.sat(J + [lit(x4, 0)]))
