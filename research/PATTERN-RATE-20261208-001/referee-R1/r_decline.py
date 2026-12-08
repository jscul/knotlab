"""Referee R1, own code: is the launch decline by thirds a censoring effect or a change with the stage?

For each launch resolved within the history, record the birth fraction f = j0 / nk and the delay d = end / j0. Compare
shares at matched delay (d <= 1.5, the most a last-third birth can show) across birth fractions, and the share by delay
at fixed birth fraction. Also a per-history paired comparison (first two thirds against last third, delay <= 1.5).
Run: prlimit --as=8589934592 -- .venv/bin/python -B research/PATTERN-RATE-20261208-001/referee-R1/r_decline.py
"""
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_census as rc  # own code

out = {}
for arm, paths in rc.ARMS.items():
    by = defaultdict(Counter)
    paired = []
    for p in paths:
        ks = rc.load(p)
        if ks is None:
            continue
        born = rc.births(ks)
        nk = len(ks)
        h = defaultdict(Counter)
        for y in range(4, max(born) + 1):
            rec, _ = rc.attempt(ks, born, y)
            j0 = rec['born']
            if j0 < 30 or 'launch' not in rec['ends']:
                continue
            d = rec['ends']['launch'] / j0
            f = j0 / nk
            fb = min(5, int(6 * f))
            db = 'd<=1.5' if d <= 1.5 else 'd>1.5'
            by[(fb, db)][rec['launch']] += 1
            if d <= 1.5:
                h['late' if f >= 2 / 3 else 'early'][rec['launch']] += 1
        sh = lambda c: c['ok'] / max(1, c['ok'] + c['fail'])
        if h['late'] and h['early']:
            paired.append(sh(h['early']) - sh(h['late']))
    m = sum(paired) / len(paired)
    sd = sqrt(sum((x - m) ** 2 for x in paired) / (len(paired) - 1))
    res = {f'{fb}/6 {db}': [by[(fb, db)]['ok'], by[(fb, db)]['ok'] + by[(fb, db)]['fail'],
                            round(by[(fb, db)]['ok'] / max(1, by[(fb, db)]['ok'] + by[(fb, db)]['fail']), 3)]
           for fb in range(6) for db in ('d<=1.5', 'd>1.5')}
    res['paired early-minus-late (d<=1.5)'] = {'histories': len(paired), 'mean': round(m, 4),
                                                't': round(m / (sd / sqrt(len(paired))), 2),
                                                'positive': sum(1 for x in paired if x > 0)}
    out[arm] = res
    print(arm, json.dumps(res), flush=True)
(Path(__file__).resolve().parent / 'r_decline.json').write_text(json.dumps(out, indent=1) + '\n')
