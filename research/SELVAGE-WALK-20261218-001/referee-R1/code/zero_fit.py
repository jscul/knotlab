"""Referee R1: is the advisor's "0.005" at 3.748 the constant b read through a fit forced through zero?
Per-bin pooled drift with bootstrap SDs, whole run; what model 2 (bins 4-7, through zero) would return if model 1's fit
were exact; and the per-bin residuals of model 1."""
import pickle
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
cache = pickle.loads((HERE / 'outputs/cache.pkl').read_bytes())
rng = np.random.default_rng(11)
for w in (3747, 3748, 3749, 3754):
    hs = cache[('heldout' if w != 3754 else 'above', w)]
    W = np.array([np.pad(x['drift'][16000000]['writes'], (0, 33 - len(x['drift'][16000000]['writes']))) for x in hs])
    M = np.array([np.pad(x['drift'][16000000]['mu_sum'], (0, 33 - len(x['drift'][16000000]['mu_sum']))) for x in hs])
    def pool(ii):
        a, b = W[ii].sum(0), M[ii].sum(0)
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(a > 0, b / a, np.nan)
    mu = pool(np.arange(len(hs)))
    boots = np.array([pool(rng.integers(0, len(hs), len(hs))) for _ in range(2000)])
    sd = np.nanstd(boots, 0)
    k = np.arange(33); x = np.log(2) / 2.0 ** k
    good = [j for j in range(4, 33) if W[:, j].sum() >= 1e4 and (W[:, j] > 0).sum() >= 8 and sd[j] > 0]
    g = np.array(good); wt = 1 / sd[g] ** 2
    X = np.column_stack([x[g], np.ones(len(g))])
    beta = np.linalg.lstsq(X * np.sqrt(wt)[:, None], mu[g] * np.sqrt(wt), rcond=None)[0]
    s = g[g <= 7]; ws = 1 / sd[s] ** 2
    a2 = np.sum(ws * x[s] * mu[s]) / np.sum(ws * x[s] ** 2)
    a2_from_m1 = beta[0] + beta[1] * np.sum(ws * x[s]) / np.sum(ws * x[s] ** 2)
    print(f'{w}: model1 a={beta[0]:+.4f} b={beta[1]*1e4:+.2f}e-4 | model2 a={a2:+.4f}; model2 implied by model1 = {a2_from_m1:+.4f}'
          f' (b part {beta[1]*np.sum(ws*x[s])/np.sum(ws*x[s]**2):+.4f})')
    for j in range(4, 10):
        r = (mu[j] - (beta[0] * x[j] + beta[1])) / sd[j]
        print(f'   bin {j}: mu {mu[j]*1e4:+.2f} sd {sd[j]*1e4:.2f} (e-4)  L*mu {mu[j]/x[j]:+.4f} +- {sd[j]/x[j]:.4f}  model1 resid {r:+.1f} sd')
