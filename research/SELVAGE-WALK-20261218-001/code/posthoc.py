"""Post-hoc, exploratory checks of SELVAGE-WALK-20261218-001 (not part of the frozen rules).

usage: posthoc.py <lwalk binary>   -> results/posthoc.json
1. Noise in the I-3 comparison: bootstrap intervals of the observed seed medians, a rank test per window, and the rate at
   which the frozen I-3 rule fails when the "observed" 48 histories are themselves drawn from the L-only walk.
   The synthetic histories are regenerated with the frozen seeds (identical to analysis.py simulate).
2. Drift heterogeneity: per-history long-selvage drift (bins k >= 8) over 0->4M against 4M->16M.
3. Seed reading at each history's largest frozen window, against its final selvage (3.747).
"""
import gzip
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu, spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis as A  # noqa: E402

binary = sys.argv[1]
obs = json.loads((A.RES / 'observed.json').read_text())
per = json.loads(gzip.decompress((A.RES / 'observed_per_history.json.gz').read_bytes()))
rng = np.random.default_rng(A.BOOT_SEED)
out = {}

# 1. I-3 noise (floor 4, the scored variant)
for arm, w in A.CELLS[:3]:
    s = obs[arm][str(w)]
    mu = ','.join(f'{v:.10g}' for v in A.mu_table(s))
    c = s['R1_4000000_16000000']['c_median']
    n_hist = s['histories'] * A.SYN_PER_HISTORY
    jobs = [[binary, 'scratch', mu, str(A.FLOOR), f'{c:.10g}', str(A.N), str(w * 100 + A.FLOOR * 10 + chunk), '16']
            for chunk in range(n_hist // 16)]
    with ThreadPoolExecutor(6) as pool:
        texts = list(pool.map(A.run_lwalk, jobs))
    syn = []
    for t in texts:
        for line in t.splitlines():
            r = json.loads(line)
            syn.append(A.seed_alpha(r['shells'], r['h'][3] - A.SYN_SPREAD))
    o = [{int(k): v for k, v in x['alpha'].items()} for x in per[f'{arm}_{w}']]
    res = {}
    for r in A.I3_WINDOWS + (2048,):
        ov = np.array([x[r] for x in o if r in x])
        sv = np.array([x[r] for x in syn if r in x])
        boot = [np.median(rng.choice(ov, len(ov))) for _ in range(A.BOOT)]
        res[r] = {'obs_n': len(ov), 'obs_median': float(np.median(ov)),
                  'obs_median_ci95': [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  'syn_n': len(sv), 'syn_median': float(np.median(sv)),
                  'mannwhitney_p': float(mannwhitneyu(ov, sv).pvalue)}
    # false-failure rate of the frozen rule under the model: 48 pseudo-observed vs the remaining 144
    fails = 0
    trials = 1000
    for _ in range(trials):
        idx = rng.permutation(len(syn))
        a_, b_ = [syn[i] for i in idx[:48]], [syn[i] for i in idx[48:]]
        ok = True
        for r in A.I3_WINDOWS:
            va = [x[r] for x in a_ if r in x]
            vb = [x[r] for x in b_ if r in x]
            if abs(np.median(va) - np.median(vb)) > 0.25:
                ok = False
                break
        fails += not ok
    out[f'I3_noise_{w}'] = {'windows': res, 'rule_fails_under_model': fails / trials}

# 2. drift heterogeneity across histories (bins k >= 8)
for arm, w in A.CELLS[:4]:
    early, late = [], []
    for t in A.ARMS[arm][2]:
        rows = A.read_rows(A.ARMS[arm][0] / f'w{w}_t{t:02d}.jsonl.gz')
        a, b = rows[A.M4]['drift_bins'], rows[A.N]['drift_bins']
        wa = np.asarray(a['writes'], float)[8:]
        sa = np.asarray(a['mu_sum'])[8:]
        wl = np.asarray(b['writes'], float)[8:] - wa
        sl = np.asarray(b['mu_sum'])[8:] - sa
        if wa.sum() > 10 ** 6 and wl.sum() > 10 ** 6:
            early.append(sa.sum() / wa.sum())
            late.append(sl.sum() / wl.sum())
    out[f'drift_persistence_{w}'] = {'histories': len(early), 'spearman_early_late': float(spearmanr(early, late)[0]),
                                     'sd_late_e4': float(np.std(late) * 1e4), 'median_late_e4': float(np.median(late) * 1e4)}

# 3. at 3.747: each history's largest frozen seed window against its final selvage
x = per['heldout_3747']
pairs = []
for h in x:
    al = {int(k): v for k, v in h['alpha'].items()}
    if al:
        r = max(al)
        pairs.append((r, al[r], h['L'][str(A.N)], h['h'][str(A.N)]))
out['largest_window_3747'] = {
    'n': len(pairs), 'median_alpha': float(np.median([p[1] for p in pairs])),
    'spearman_alpha_L16': float(spearmanr([p[1] for p in pairs], [p[2] for p in pairs])[0]),
    'median_alpha_top_half_L16': float(np.median([p[1] for p in pairs if p[2] >= np.median([q[2] for q in pairs])])),
    'median_alpha_bottom_half_L16': float(np.median([p[1] for p in pairs if p[2] < np.median([q[2] for q in pairs])])),
    'windows': sorted({p[0] for p in pairs})}
(A.RES / 'posthoc.json').write_text(json.dumps(out, indent=1, default=A.conv) + '\n')
print(json.dumps(out, indent=1, default=A.conv))
