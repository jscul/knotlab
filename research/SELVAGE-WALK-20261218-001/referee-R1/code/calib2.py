"""Referee R1, extra (post hoc, mine): (a) the null of max |median(48 from model) - large-pool median| over the five I-3
windows and where the observed value falls; (b) observed height and final selvage against the L-only pool; (c) per-window
rank tests observed vs pool.  Regenerates the same pools as calib.py (same seeds)."""
import json, pickle, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu

HERE = Path(__file__).resolve().parent.parent
BIN = str(HERE / 'outputs/rwalk')
cache = pickle.loads((HERE / 'outputs/cache.pkl').read_bytes())
cal = json.loads((HERE / 'outputs/calib.json').read_text())
WIN = [16 * 2 ** i for i in range(10)]
I3 = [64, 128, 256, 512, 1024]
rng = np.random.default_rng(99)
out = {}
for w in (3747, 3748, 3749):
    c = cal[str(w)]['c']; mu = cal[str(w)]['mu_table']
    tab = ','.join(f'{v:.12g}' for v in mu)
    jobs = [[BIN, tab, '4', f'{c:.12g}', '16000000', str(w * 10000 + j), '25'] for j in range(2400 // 25)]
    with ThreadPoolExecutor(12) as ex:
        texts = list(ex.map(lambda a: subprocess.run(a, capture_output=True, text=True, check=True).stdout, jobs))
    rows = np.array([[float(z) for z in line.split()] for t in texts for line in t.splitlines()])
    hs = cache[('heldout', w)]
    obs_alpha = {r: [] for r in WIN}
    for x in hs:
        S = x['shells'].astype(float); B = np.cumsum(S); lim = x['sfs'][0]
        for r in WIN:
            if 2 * r < lim and 2 * r < len(B) and B[r] > 3:
                obs_alpha[r].append(np.log2((B[2 * r] - 3) / (B[r] - 3)))
    def colmed(sub, r):
        v = sub[:, 3 + WIN.index(r)]; v = v[~np.isnan(v)]; return np.median(v)
    poolmed = {r: colmed(rows, r) for r in I3}
    maxd = []
    for _ in range(4000):
        sub = rows[rng.choice(len(rows), 48, replace=False)]
        maxd.append(max(abs(colmed(sub, r) - poolmed[r]) for r in I3))
    maxd = np.array(maxd)
    dobs = max(abs(np.median(obs_alpha[r]) - poolmed[r]) for r in I3)
    win_tests = {}
    for r in I3 + [2048]:
        v = rows[:, 3 + WIN.index(r)]; v = v[~np.isnan(v)]
        win_tests[r] = {'obs_median': float(np.median(obs_alpha[r])), 'pool_median': float(np.median(v)),
                        'obs_iqr': [float(z) for z in np.percentile(obs_alpha[r], [25, 75])],
                        'pool_iqr': [float(z) for z in np.percentile(v, [25, 75])],
                        'mw_p': float(mannwhitneyu(obs_alpha[r], v).pvalue)}
    hobs = np.array([x['h'][16000000] for x in hs], float)
    Lobs = np.array([x['L'][16000000] for x in hs], float)
    out[w] = {'maxdiff_obs_vs_pool': float(dobs), 'p_null': float(np.mean(maxd >= dobs)),
              'null_q95': float(np.percentile(maxd, 95)), 'windows': win_tests,
              'h16_obs_median': float(np.median(hobs)), 'h16_pool_median': float(np.median(rows[:, 0])),
              'h16_mw_p': float(mannwhitneyu(hobs, rows[:, 0]).pvalue),
              'h16_obs_pool_quantile': float(np.mean(rows[:, 0] <= np.median(hobs))),
              'L16_obs_median': float(np.median(Lobs)), 'L16_pool_median': float(np.median(rows[:, 2])),
              'L16_mw_p': float(mannwhitneyu(Lobs, rows[:, 2]).pvalue)}
    print(w, json.dumps(out[w]), flush=True)
(HERE / 'outputs/calib2.json').write_text(json.dumps(out, indent=1) + '\n')
