"""Referee R1: follow the L3-hypothesis media whose count of streams over the cap rose from R = 24 to 48:
does it stay bounded at R = 96 and 192, and are those streams seeded or on a seeded stream's index line?"""
import json, math
from rmed import Closure
import r_bounds
r = json.load(open('out/bounds_2000_20261210.json'))
import random
rng = random.Random(20261210)
meds = [r_bounds.random_medium(rng, dense=(n % 2 == 1)) for n in range(2000)]
ids = [11, 69, 92, 317, 331, 419, 587, 619, 651, 698]
out = {}
for n in ids:
    med = meds[n]
    row = []
    for R in (24, 48, 96, 192):
        a = r_bounds.analyse(med, R)
        row.append((R, a['streams_over_cap'], a['two_made_firings'], len(a['violations'])))
    out[n] = {'dirs': med['dirs'], 'meets': med['meets'], 'seeds': med['seeds'], 'rows': row}
    print(n, row, med['dirs'], med['meets'], med['seeds'])
json.dump(out, open('out/bounds_follow.json', 'w'), indent=1)
