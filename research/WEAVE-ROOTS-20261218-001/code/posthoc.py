"""Post-hoc, exploratory readings cited in finding.md (not part of the frozen decision rules).

usage: posthoc.py   (needs results/heldout.json; run `gunzip -k results/heldout.json.gz` first)
1. Residuals of held-out roots from the sealed discovery curve, by root group.
2. Growth of the seed shells with step count at 16M (exact: the seed-set ball is the union of its first shells).
"""
import json
import sys
from math import log2
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis as A  # noqa: E402

R = json.loads((A.STUDY / 'results' / 'heldout.json').read_text())
S = json.loads((A.STUDY / 'results' / 'discovery_sealed.json').read_text())
for r in ('32', '64'):
    fx, fxe = S['fit'][r]['fit_x'], S['fit'][r]['fit_x_epoch']
    by = {}
    for q in R['covariate'][r]['records']:
        by.setdefault(q['group'], []).append(q['alpha'] - A.predict(fx, fxe, q))
    print(f'window {r}->{2 * int(r)}:', {g: (len(v), round(median(v), 3)) for g, v in by.items()})
data = A.load('heldout')
for w in A.WEIGHTS:
    out = {}
    for lo in (16, 64, 256, 1024):
        vals = []
        for t in A.COHORTS['heldout']:
            sh = data[w, t][A.BIG]['seed_shells']
            if len(sh) >= 4 * lo:
                vals.append(log2((sum(sh[2 * lo:4 * lo]) / (2 * lo)) / (sum(sh[lo:2 * lo]) / lo)))
        out[f'{lo}..{4 * lo}'] = (round(median(vals), 3), len(vals))
    ratio = [round(median(data[w, t][A.BIG]['seed_shells'][h] / h for t in A.COHORTS['heldout']
                             if len(data[w, t][A.BIG]['seed_shells']) > h), 2) for h in (64, 256, 1024, 4096)]
    print(w, 'shell growth exponent by factor-two step ranges:', out, 'median S(h)/h at 64, 256, 1024, 4096:', ratio)
