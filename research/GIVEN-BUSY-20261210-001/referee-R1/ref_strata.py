"""Referee R1: does knots or age order E4 among names at about the same i? (stratified reads, my own code)"""
import json, glob, statistics as st
import numpy as np
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_scan import sp, psp, ranks  # my own rank code
D = Path(__file__).resolve().parents[1]
rows = []
for f in sorted((D / 'out').glob('x_*.json')):
    r = json.loads(f.read_text()); key = f.stem[2:]
    sc = r['scan']; H4 = r['H']['4']
    hi = [x for x in sc if x['i'] > 0.9]
    e = [x['E']['4'] for x in hi]; ii = [x['i'] for x in hi]; kk = [x['knots'] for x in hi]; ag = [-x['name'] for x in hi]
    # strata: i in bins of width 0.1; within-bin rank correlation pooled as a weighted mean of within-bin Spearman
    def strat(var):
        num = den = 0
        for lo in np.arange(0, 1.0, 0.1):
            g = [x for x in sc if lo <= x['i'] < lo + 0.1 + (1e-9 if lo >= 0.9 else 0)]
            if len(g) >= 6:
                v = sp([x['E']['4'] for x in g], [var(x) for x in g])
                if not np.isnan(v):
                    num += v * len(g); den += len(g)
        return num / den if den else float('nan')
    rows.append((key, len(hi), psp(e, kk, ii), psp(e, ag, ii), strat(lambda x: x['knots']), strat(lambda x: -x['name'])))
print('history  n(i>0.9)  partial E4~knots|i within i>0.9   partial E4~age|i within i>0.9   stratified(knots)  stratified(age)')
for r in rows:
    print(r[0], r[1], *[round(float(v), 3) for v in r[2:]])
for j, lab in enumerate(['within knots|i', 'within age|i', 'strat knots', 'strat age']):
    v = [float(r[2 + j]) for r in rows if not np.isnan(r[2 + j])]
    print(lab, 'median', round(st.median(v), 3), 'min', round(min(v), 3), 'max', round(max(v), 3), '>=0.3:', sum(x >= 0.3 for x in v), '<0.15:', sum(x < 0.15 for x in v), 'n', len(v))
