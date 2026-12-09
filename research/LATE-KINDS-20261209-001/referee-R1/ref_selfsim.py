"""Referee R1: (1) knots per name by N/(v+1) band on the 32 big law-A histories at 150..1200 (the finding quotes the
pre-freeze 8-history check); (2) rule-of-three upper bounds on late pinned parities under two-step pins at 300+.
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_selfsim.py
"""
import glob, gzip, json, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_reader import stage_at
D = 'research/LATE-KINDS-20261209-001'
acc = defaultdict(lambda: [0, 0])
for p in sorted(glob.glob(f'{D}/histories/A_*.json.gz')):
    sd = int(p.split('_')[-1].split('.')[0])
    if not Path(f'{D}/out/read_big_A_{sd}.json').exists():
        continue
    h = json.loads(gzip.decompress(open(p, 'rb').read()))
    for N in (150, 300, 600, 1200):
        kn = stage_at(h, N)
        deg = defaultdict(int)
        for k in kn:
            for v in k: deg[v] += 1
        for v in range(N):
            r = N / (v + 1)
            for lo, hi in ((2, 4), (4, 8), (8, 16)):
                if lo <= r < hi:
                    acc[(N, lo)][0] += deg[v]; acc[(N, lo)][1] += 1
print('knots per name by N/(v+1) band, 32 big law-A histories:')
for lo in (2, 4, 8):
    print(f'  [{lo},{2*lo})', [(N, round(acc[(N, lo)][0] / acc[(N, lo)][1], 2)) for N in (150, 300, 600, 1200)])
a = json.load(open(f'{D}/analysis.json'))['two_step']
for k in ('A 300 16', 'A 600 16', 'A 1200 16', 'A 1200 8'):
    v = a[k]
    print(k, 'read', v['pins_read'], 'found', v['pinned_parities'], 'pairs above', v['pairs_above'],
          '95% upper bound on late pinned parities under two-step pins (rule of three):', round(3 / v['pins_read'] * v['pairs_above']))
