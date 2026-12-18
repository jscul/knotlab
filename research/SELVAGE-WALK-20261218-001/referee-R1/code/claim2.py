"""Referee R1: recompute claim 2 (short-selvage coefficient a of a/L, long-selvage drift b) with my own fits.
Bins are cumulative from the first write; mu_sum is the exact conditional drift summed over writes in a bin."""
import json, pickle
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent.parent
cache = pickle.loads((HERE / 'outputs/cache.pkl').read_bytes())
M4, N = 4000000, 16000000
rng = np.random.default_rng(7)
NB = 2000


def per_hist(x, part):
    a, b = x['drift'][M4], x['drift'][N]
    if part == 'all':
        return b['writes'], b['mu_sum'], b['rho_sum']
    if part == 'early':
        return a['writes'], a['mu_sum'], a['rho_sum']
    return b['writes'] - a['writes'], b['mu_sum'] - a['mu_sum'], b['rho_sum'] - a['rho_sum']


def pool(arr_w, arr_m, idx):
    w = arr_w[idx].sum(0)
    m = arr_m[idx].sum(0)
    with np.errstate(invalid='ignore', divide='ignore'):
        return w, np.where(w > 0, m / w, np.nan)


def fit(x, y, wt, intercept):
    X = np.column_stack([x, np.ones_like(x)]) if intercept else x[:, None]
    sw = np.sqrt(wt)
    beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    resid = y - X @ beta
    return beta, float(np.sum(wt * resid ** 2))


res = {}
for key, hs in cache.items():
    arm, wgt = key
    lam = wgt / 1000
    out = {}
    for part in ('all', 'early', 'late'):
        W = np.array([per_hist(x, part)[0][:33] if len(per_hist(x, part)[0]) >= 33 else np.pad(per_hist(x, part)[0], (0, 33 - len(per_hist(x, part)[0]))) for x in hs])
        Mu = np.array([np.pad(per_hist(x, part)[1], (0, 33 - len(per_hist(x, part)[1]))) for x in hs])
        n = len(hs)
        w, mu = pool(W, Mu, np.arange(n))
        nh = (W > 0).sum(0)
        boots = []
        for _ in range(NB):
            ii = rng.integers(0, n, n)
            boots.append(pool(W, Mu, ii)[1])
        boots = np.array(boots)
        sd = np.nanstd(boots, axis=0)
        k = np.arange(33)
        xk = np.log(2) / 2.0 ** k            # mean of 1/L for L spread evenly over [2^k, 2^(k+1))
        xg = 1 / (2.0 ** k * np.sqrt(2))     # 1/(geometric middle)
        good = np.array([j for j in range(4, 33) if w[j] >= 1e4 and nh[j] >= 8 and sd[j] > 0])
        cell = {'bins': {int(j): {'writes': float(w[j]), 'mu_e4': float(mu[j] * 1e4), 'sd_e4': float(sd[j] * 1e4),
                                  'Lmu': float(mu[j] / xk[j])} for j in range(2, 33) if w[j] > 0}}
        for name, bins, intercept, xx, weighted in (
                ('m1_wls', good, True, xk, True), ('m1_ols', good, True, xk, False), ('m1_wls_xgeo', good, True, xg, True),
                ('m1_wls_k4to9', good[good <= 9], True, xk, True), ('m2_wls_k4to7', good[good <= 7], False, xk, True),
                ('m1_wls_k5up', good[good >= 5], True, xk, True)):
            if len(bins) < 3:
                continue
            wt = 1 / sd[bins] ** 2 if weighted else np.ones(len(bins))
            beta, chi2 = fit(xx[bins], mu[bins], wt, intercept)
            bb = []
            for rep in boots:
                ok = ~np.isnan(rep[bins])
                bb.append(fit(xx[bins][ok], rep[bins][ok], wt[ok], intercept)[0])
            bb = np.array(bb)
            r = {'a': float(beta[0]), 'a95': [float(v) for v in np.percentile(bb[:, 0], [2.5, 97.5])], 'bins': [int(j) for j in bins]}
            if intercept:
                r['b_e4'] = float(beta[1] * 1e4)
                r['b95_e4'] = [float(v * 1e4) for v in np.percentile(bb[:, 1], [2.5, 97.5])]
                if weighted:
                    r['chi2'] = chi2
                    r['dof'] = len(bins) - 2
            out_key = f'{part}_{name}'
            out[out_key] = r
        hi = [j for j in range(8, 33) if w[j] > 0]
        b8 = float(np.sum(mu[hi] * w[hi]) / np.sum(w[hi]))
        bb8 = [np.nansum(np.nan_to_num(rep[hi]) * w[hi]) / np.sum(w[hi]) for rep in boots]
        out[f'{part}_b8_e4'] = [b8 * 1e4, *[float(v * 1e4) for v in np.percentile(bb8, [2.5, 97.5])]]
        # writes-weighted mean of L*mu over bins 4..7 (the advisor's arithmetic, read directly)
        s = [j for j in range(4, 8) if w[j] > 0]
        out[f'{part}_Lmu_k4to7'] = float(np.sum(w[s] * mu[s] / xk[s]) / np.sum(w[s]))
    res[f'{arm}_{wgt}'] = out

(HERE / 'outputs/claim2.json').write_text(json.dumps(res, indent=1) + '\n')
for k, out in res.items():
    print(k)
    for part in ('all', 'early', 'late'):
        for name in ('m1_wls', 'm1_ols', 'm1_wls_xgeo', 'm1_wls_k4to9', 'm1_wls_k5up', 'm2_wls_k4to7'):
            r = out.get(f'{part}_{name}')
            if r is None:
                continue
            s = '   %-5s %-13s a %+.4f [%+.4f, %+.4f]' % (part, name, r['a'], *r['a95'])
            if 'b_e4' in r:
                s += '  b %+.2f [%+.2f, %+.2f]e-4' % (r['b_e4'], *r['b95_e4'])
            if 'chi2' in r:
                s += '  chi2 %.1f/%d' % (r['chi2'], r['dof'])
            print(s)
        print('   %-5s b8 %+.2f [%+.2f, %+.2f]e-4   Lmu(k4-7) %+.4f' % (part, *out[f'{part}_b8_e4'], out[f'{part}_Lmu_k4to7']))
    bins = res[k]
