"""Post-hoc (exploratory): the calibration of analysis.py simulate, with the drift table taken from the 4M->16M bins
(bins with < 10^4 late writes keep the whole-run value).  usage: posthoc_late_table.py <lwalk>  -> results/posthoc_late_table.json"""
import gzip
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis as A  # noqa: E402

binary = sys.argv[1]
obs = json.loads((A.RES / 'observed.json').read_text())
per = json.loads(gzip.decompress((A.RES / 'observed_per_history.json.gz').read_bytes()))
out = {}
for arm, w in A.CELLS[:4]:
    s = obs[arm][str(w)]
    mu = A.mu_table(s)
    late = s['drift']['late']['bins']
    for k in range(4, 33):
        b = late.get(str(k))
        if b is not None and b['writes'] >= A.MIN_WRITES and b['histories'] >= A.MIN_HIST:
            mu[k] = b['mean_mu']
    for k in range(33):  # above the largest qualifying late bin keep its value
        if str(k) not in late or late[str(k)]['writes'] < A.MIN_WRITES:
            if k > 4 and k - 1 >= 0 and str(k - 1) in late and late[str(k - 1)]['writes'] >= A.MIN_WRITES:
                mu[k] = mu[k - 1]
    table = ','.join(f'{v:.10g}' for v in mu)
    hs = per[f'{arm}_{w}']
    jobs = [[binary, 'from', table, str(A.FLOOR), str(x['L'][str(A.M4)]), str(A.N - A.M4), str(w * 1000 + x['tape']), str(A.FROM_REPS)]
            for x in hs]
    with ThreadPoolExecutor(6) as pool:
        texts = list(pool.map(A.run_lwalk, jobs))
    p_ret, obs_ret, ratios, obs_ratio = [], [], [], []
    for x, t in zip(hs, texts):
        reps = [tuple(map(int, line.split())) for line in t.splitlines()]
        L4 = x['L'][str(A.M4)]
        ratios.append(np.median([e / L4 for _l, e in reps]))
        obs_ratio.append(x['L'][str(A.N)] / L4)
        if L4 >= A.LONG:
            p_ret.append(np.mean([l < A.SHORT for l, _e in reps]))
            obs_ret.append(x['late_return_given_long4M'])
    rng = np.random.default_rng(A.BOOT_SEED)
    draws = (rng.random((A.BOOT, len(p_ret))) < np.asarray(p_ret)).sum(axis=1)
    out[str(w)] = {'observed_late_returns': int(sum(obs_ret)), 'expected_late_returns': float(np.sum(p_ret)),
                   'late_returns_95': [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))],
                   'observed_L_ratio_median': float(np.median(obs_ratio)), 'simulated_L_ratio_median': float(np.median(ratios))}
(A.RES / 'posthoc_late_table.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps(out, indent=1))
