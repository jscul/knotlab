"""Item 4: could the closed 94 arm have seen a difference of the kinds study's size?

(a) Planted controls on the real closed 94 rows: each upper-born multi-pair set is turned into a one-pair set (weight 1,
    not multi-pair) with chance 1 - rho, so the upper class's multi-pair share falls by the factor rho in every stratum;
    the frozen statistic and its null (500 within-stratum permutations) are then recomputed; power is the share of 300
    plants with p < 0.05 (and the share that would read 'lower richer'). rho: 0.65 and 0.57 (the kinds referee's
    closed 94 pooled shares at six and seven names, 11/17 and 17/30), 0.48 (this study's own unmatched closed 94
    count shares at six names, 0.088/0.183), 0.30 and 0.
(b) Interval for T: stratified bootstrap of sets within class within stratum (2,000), and the tape-level mean of
    per-tape T with a t interval on 7 degrees of freedom (the tape as the unit).
(c) The unmatched T (strata: stage, read, size only) for comparison.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/AGE-LAYER-20261208-001/referee-R1/check4_power.py
"""
from pathlib import Path
import json
import sys

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R  # noqa: E402
import rstat as S  # noqa: E402

rows = [r for r in R.load_rows() if r['arm'] == 'closed 94']
key = lambda r: (r['stage'], r['read'], r['size'], S.band(r['mean_kpn']))  # noqa: E731
strata = S.build(rows, key)
T0, den = S.T_of(strata)
out = {'T_observed': T0, 'weight': den}

# (a) planted controls, working on the stratum arrays directly
rng = np.random.default_rng(2024)
power = {}
for rho in (0.65, 0.57, 0.48, 0.30, 0.0):
    Ts, ps = [], []
    for rep in range(300):
        planted = []
        for s in strata:
            w, y, lab = s['w'].copy(), s['y'].copy(), s['lab']
            flip = (~lab) & (y > 0) & (rng.random(len(y)) >= rho)
            w[flip] = 1.0
            y[flip] = 0.0
            planted.append({**s, 'w': w, 'y': y})
        T, _ = S.T_of(planted)
        null = S.perm_null(planted, perms=500, seed=int(rng.integers(1 << 30)))
        p = (int((np.abs(null) >= abs(T) - 1e-12).sum()) + 1) / 501
        Ts.append(T); ps.append(p)
    Ts, ps = np.array(Ts), np.array(ps)
    power[str(rho)] = {'mean_T': round(float(Ts.mean()), 4), 'power_p<0.05': round(float((ps < 0.05).mean()), 3),
                       'reads_lower_richer': round(float(((ps < 0.05) & (Ts < 0)).mean()), 3),
                       'reads_age_not_layer': round(float((ps >= 0.05).mean()), 3)}
    print('rho', rho, power[str(rho)], flush=True)
out['planted'] = power

# (b) intervals
boot = []
for b in range(2000):
    res = []
    for s in strata:
        lo_i = np.flatnonzero(s['lab']); up_i = np.flatnonzero(~s['lab'])
        li = rng.choice(lo_i, len(lo_i)); ui = rng.choice(up_i, len(up_i))
        idx = np.concatenate([li, ui])
        res.append({**s, 'w': s['w'][idx], 'y': s['y'][idx], 'lab': s['lab'][idx]})
    boot.append(S.T_of(res)[0])
boot = np.array(boot)
out['bootstrap_95'] = [round(float(np.quantile(boot, 0.025)), 4), round(float(np.quantile(boot, 0.975)), 4)]
per = []
for st in sorted({r['stage'] for r in rows}):
    t, w = S.T_of(S.build([r for r in rows if r['stage'] == st], lambda r: (r['read'], r['size'], S.band(r['mean_kpn']))))
    per.append((st, t, w))
vals = np.array([t for _, t, _ in per])
m, se = vals.mean(), vals.std(ddof=1) / np.sqrt(len(vals))
out['per_tape_T'] = [(st, round(t, 4), w) for st, t, w in per]
out['tape_level_mean_and_t95'] = [round(float(m), 4), round(float(m - stats.t.ppf(0.975, len(vals) - 1) * se), 4),
                                  round(float(m + stats.t.ppf(0.975, len(vals) - 1) * se), 4)]
out['tape_signs_negative_of_8'] = int((vals < 0).sum())
out['sign_test_two_sided_p'] = float(stats.binomtest(int((vals < 0).sum()), len(vals), 0.5).pvalue)
# (c) unmatched
out['unmatched_stage_read_size'] = S.test(rows, lambda r: (r['stage'], r['read'], r['size']))
print(json.dumps({k: v for k, v in out.items() if k != 'planted'}, indent=1))
(HERE / 'check4_power.json').write_text(json.dumps(out, indent=1, default=float) + '\n')
