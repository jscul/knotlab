"""Referee R1: calibration of the frozen I-3 rule under the walk with a drift that depends on L alone, by my own
simulator (rwalk.c).  For each weight: a pool of independent synthetic histories; trials draw 48 pseudo-observed and 192
pseudo-synthetic histories without replacement; the frozen rule (|median difference| <= 0.25 at the five windows
64..1024) is applied.  Also: the null distribution of the largest |difference| and where the observed value falls.
usage: calib.py <pool per weight> <trials>"""
import json, pickle, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent.parent
BIN = str(HERE / 'outputs/rwalk')
cache = pickle.loads((HERE / 'outputs/cache.pkl').read_bytes())
c1 = json.loads((HERE / 'outputs/claim1.json').read_text())
STUDY = HERE.parent
syn_study = json.loads((STUDY / 'results/synthetic.json').read_text())
obs_study = json.loads((STUDY / 'results/observed.json').read_text())
POOL, TRIALS = int(sys.argv[1]), int(sys.argv[2])
WIN = [16 * 2 ** i for i in range(10)]
I3 = [64, 128, 256, 512, 1024]
rng = np.random.default_rng(20261219)


def table(hs):
    W = np.zeros(33); M = np.zeros(33)
    for x in hs:
        d = x['drift'][16000000]
        W[:len(d['writes'])] += d['writes']; M[:len(d['mu_sum'])] += d['mu_sum']
    mu, last = [0.0] * 33, 0.0
    for k in range(33):
        if k >= 2 and W[k] >= 1e4:
            last = M[k] / W[k]
        mu[k] = last
    return mu


def run(args):
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout


def med(rows, r):
    j = WIN.index(r)
    v = rows[:, 3 + j]
    v = v[~np.isnan(v)]
    return np.median(v) if len(v) else np.nan


out = {}
for w in (3747, 3748, 3749):
    hs = cache[('heldout', w)]
    mu = table(hs)
    c = c1[f'heldout_{w}']['4000000_16000000']['start']['c_median']
    tab = ','.join(f'{v:.12g}' for v in mu)
    per = 25
    jobs = [[BIN, tab, '4', f'{c:.12g}', '16000000', str(w * 10000 + j), str(per)] for j in range(POOL // per)]
    with ThreadPoolExecutor(12) as ex:
        texts = list(ex.map(run, jobs))
    rows = np.array([[float(z) for z in line.split()] for t in texts for line in t.splitlines()])
    # observed medians (my own, from the stored shells, frozen region = least selvage step count)
    obs = {}
    for r in WIN:
        vals = []
        for x in hs:
            S = x['shells'].astype(float); B = np.cumsum(S); lim = x['sfs'][0]
            if 2 * r < lim and 2 * r < len(B) and B[r] > 3:
                vals.append(np.log2((B[2 * r] - 3) / (B[r] - 3)))
        obs[r] = (len(vals), float(np.median(vals)) if vals else None)
    pool_med = {r: float(med(rows, r)) for r in WIN}
    # null trials
    fails, maxd = 0, []
    for _ in range(TRIALS):
        idx = rng.permutation(len(rows))
        a, b = rows[idx[:48]], rows[idx[48:240]]
        d = [abs(med(a, r) - med(b, r)) for r in I3]
        maxd.append(max(d))
        fails += max(d) > 0.25
    maxd = np.array(maxd)
    # observed largest |difference| against the study's synthetic and against my pool
    d_study = max(abs(syn_study[str(w)]['floor4']['seed_alpha'][str(r)]['median'] - obs_study['heldout'][str(w)]['seed_alpha'][str(r)]['median']) for r in I3)
    d_mine = max(abs(pool_med[r] - obs[r][1]) for r in I3)
    out[w] = {'mu_table': mu, 'c': c, 'pool': len(rows), 'trials': TRIALS,
              'observed_medians_mine': {r: obs[r] for r in WIN},
              'pool_medians': pool_med,
              'study_synthetic_medians': {r: syn_study[str(w)]['floor4']['seed_alpha'].get(str(r), {}).get('median') for r in WIN},
              'rule_fail_fraction': fails / TRIALS,
              'null_maxdiff_quantiles': {p: float(np.percentile(maxd, p)) for p in (50, 90, 95, 99)},
              'observed_maxdiff_vs_study_syn': d_study, 'observed_maxdiff_vs_my_pool': d_mine,
              'p_null_ge_obs_study': float(np.mean(maxd >= d_study)),
              'tolerance_for_5pct_false_fail': float(np.percentile(maxd, 95)),
              'pool_h_median': float(np.median(rows[:, 0])), 'obs_h_median': float(np.median([x['h'][16000000] for x in hs]))}
    print(w, json.dumps({k: v for k, v in out[w].items() if k != 'mu_table'}, default=float), flush=True)
(HERE / 'outputs/calib.json').write_text(json.dumps(out, indent=1, default=float) + '\n')
