"""Referee R1: recompute claim 1 (height increments against the clock sum dn/L; shells against L) with my own code.
Three clocks: block-start sample (as the study), log-mean interpolation between samples, block minimum (upper bound),
and three cruder proxies to see whether the harmonic clock is what does the work."""
import json, pickle
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr, theilslopes

HERE = Path(__file__).resolve().parent.parent
cache = pickle.loads((HERE / 'outputs/cache.pkl').read_bytes())
B = 4096
N = 16000000


def clocks(traj, bmin, lo, hi):
    L = traj.astype(float)
    nb = len(L)
    starts = np.arange(nb) * B
    w = np.clip(np.minimum(starts + B, hi) - np.maximum(starts, lo), 0, B).astype(float)
    w[0] = 0.0
    nxt = np.append(L[1:], L[-1])
    with np.errstate(divide='ignore', invalid='ignore'):
        lm = np.where(nxt != L, (np.log(nxt) - np.log(L)) / (nxt - L), 1 / L)   # mean of 1/L if L moves linearly
    sel = w > 0
    return {'start': float(np.sum(w / L)), 'logmean': float(np.sum(w * lm)), 'blockmin': float(np.sum(w / bmin)),
            'arith': float(w.sum() / (np.sum(w * L) / w.sum())), 'endL': None,
            'geo': float(w.sum() / np.exp(np.sum(w[sel] * np.log(L[sel])) / w[sel].sum()))}


res = {}
for key, hs in cache.items():
    arm, wgt = key
    out = {}
    for lo, hi in ((250000, 1000000), (1000000, 4000000), (4000000, N)):
        rows = []
        for x in hs:
            ck = clocks(x['traj'], x['bmin'], lo, hi)
            ck['endL'] = (hi - lo) / x['L'][hi]
            dh = x['h'][hi] - x['h'][lo]
            rows.append((dh, ck))
        dh = np.array([r[0] for r in rows], float)
        ok = dh > 0
        cell = {'n': int(ok.sum())}
        for name in ('start', 'logmean', 'blockmin', 'arith', 'geo', 'endL'):
            T = np.array([r[1][name] for r in rows])
            c = dh[ok] / T[ok]
            q25, q75 = np.percentile(np.log(c), [25, 75])
            d25, d75 = np.percentile(np.log(dh[ok]), [25, 75])
            cell[name] = {'spearman': float(spearmanr(dh[ok], T[ok])[0]),
                          'ols_slope': float(np.polyfit(np.log(T[ok]), np.log(dh[ok]), 1)[0]),
                          'theil_slope': float(theilslopes(np.log(dh[ok]), np.log(T[ok]))[0]),
                          'c_median': float(np.median(c)), 'c_iqr': [float(x) for x in np.percentile(c, [25, 75])],
                          'iqr_ln_c': float(q75 - q25), 'iqr_ln_dh': float(d75 - d25)}
        out[f'{lo}_{hi}'] = cell
    # c early over late, block-start clock
    rat = []
    for x in hs:
        a = clocks(x['traj'], x['bmin'], 1000000, 4000000)['start']
        b = clocks(x['traj'], x['bmin'], 4000000, N)['start']
        d1, d2 = x['h'][4000000] - x['h'][1000000], x['h'][N] - x['h'][4000000]
        if d1 > 0 and d2 > 0:
            rat.append((d1 / a) / (d2 / b))
    out['c_ratio_1M4M_over_4M16M_median'] = float(np.median(rat))
    # per-shell check: c_hist * S(h) / L at the shell's midpoint birth index (L interpolated), frozen shells only
    per_band = {}
    for x in hs:
        c_h = (x['h'][N] - x['h'][4000000]) / clocks(x['traj'], x['bmin'], 4000000, N)['start']
        S = x['shells'].astype(float)
        frozen = x['sfs'][0]
        cum = np.cumsum(S)
        mid = (cum - S / 2)[1:frozen]
        Sx = S[1:frozen]
        pos = mid / B
        L = x['traj'].astype(float)
        Li = np.interp(pos, np.arange(len(L)), L)
        keep = pos >= 1
        band = np.floor(np.log2(Li[keep])).astype(int)
        ratio = c_h * Sx[keep] / Li[keep]
        for k, r in zip(band, ratio):
            per_band.setdefault(int(k), []).append(r)
    out['shell_ratio_by_band'] = {k: {'n': len(v), 'median': float(np.median(v)), 'mean': float(np.mean(v)),
                                      'iqr': [float(z) for z in np.percentile(v, [25, 75])]}
                                  for k, v in sorted(per_band.items()) if len(v) >= 50}
    res[f'{arm}_{wgt}'] = out

(HERE / 'outputs/claim1.json').write_text(json.dumps(res, indent=1) + '\n')
for k, out in res.items():
    c = out['4000000_16000000']
    print(k, 'n', c['n'])
    for name in ('start', 'logmean', 'blockmin', 'arith', 'geo', 'endL'):
        z = c[name]
        print('   %-8s sp %.3f ols %.3f theil %.3f c %.3f [%.3f,%.3f] iqrlnc %.3f iqrlndh %.2f' % (
            name, z['spearman'], z['ols_slope'], z['theil_slope'], z['c_median'], *z['c_iqr'], z['iqr_ln_c'], z['iqr_ln_dh']))
    for iv in ('250000_1000000', '1000000_4000000'):
        z = out[iv]['start']
        print('   %s start sp %.3f ols %.3f c %.3f' % (iv, z['spearman'], z['ols_slope'], z['c_median']))
    print('   c ratio early/late', round(out['c_ratio_1M4M_over_4M16M_median'], 3))
    print('   shells c*S/L by band:', {k: (v['n'], round(v['median'], 3), [round(t, 2) for t in v['iqr']]) for k, v in out['shell_ratio_by_band'].items() if k >= 6})
