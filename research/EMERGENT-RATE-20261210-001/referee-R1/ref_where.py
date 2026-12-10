"""Referee R1: where the counted relations sit. For each relation (held-pin kind event), the oldest and youngest name
among its pin and class representatives; counts by the oldest name's band (< 10, < N/16, < N/4, the rest), per size."""
from pathlib import Path
import json, math
ROOT = Path(__file__).resolve().parents[3]
LK = ROOT / 'research/LATE-KINDS-20261209-001'
for arm in 'AWDT':
    tab = {}
    for p in sorted(LK.glob(f'out/read_big_{arm}_*.json')):
        d = json.loads(p.read_text())
        for N, r in d['reads'].items():
            n = int(N)
            ev = {tuple(k['event']) for k in r['kinds'] if k['family'] == 'held'}
            t = tab.setdefault(N, [0, 0, 0, 0, 0, 0])
            for e in ev:
                names = [e[0], e[1]] + list(e[3:])
                lo = min(names)
                if lo < 10: t[0] += 1
                elif lo < math.ceil(n / 16): t[1] += 1
                elif lo < math.ceil(n / 4): t[2] += 1
                else: t[3] += 1
                t[4] += 1
            t[5] += 1
    print(arm, {N: dict(zip(('oldest<10', '<N/16', '<N/4', '>=N/4', 'all'), [round(x / t[5], 2) for x in t[:5]])) for N, t in tab.items()})

print('youngest name of each relation, by band of N (share of relations); and all five names below N/16')
for arm in 'AWDT':
    tab = {}
    for p in sorted(LK.glob(f'out/read_big_{arm}_*.json')):
        d = json.loads(p.read_text())
        for N, r in d['reads'].items():
            n = int(N)
            ev = {tuple(k['event']) for k in r['kinds'] if k['family'] == 'held'}
            t = tab.setdefault(N, [0] * 6)
            for e in ev:
                names = [e[0], e[1]] + list(e[3:])
                hi = max(names)
                t[0] += hi < n / 16; t[1] += n / 16 <= hi < n / 4; t[2] += n / 4 <= hi < n / 2; t[3] += hi >= n / 2
                t[4] += hi < 10 * 1 or False
                t[5] += 1
    print(arm, {N: (dict(zip(('young<N/16', '<N/4', '<N/2', '>=N/2'), [round(x / max(1, t[5]), 3) for x in t[:4]])), t[5]) for N, t in tab.items()})
