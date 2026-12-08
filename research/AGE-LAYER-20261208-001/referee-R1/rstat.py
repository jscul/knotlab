"""Referee's own stratified statistic and within-stratum label permutation null (numpy; written apart from analyze_age.py).

D in a stratum = (upper share) - (lower share) of sets missing two or more pairs, each set weighted by w (default hits/pairs).
T = sum over strata holding both classes of n_s * D_s / sum n_s, with n_s = min(lower count, upper count).
Null: permute the class labels among the sets of each stratum (counts kept), two-sided p = (#|t| >= |T| + 1)/(perms + 1).
"""
from collections import defaultdict

import numpy as np

BANDS = [(0, 6), (6, 9), (9, 13), (13, 18), (18, float('inf'))]


def band(x, edges=BANDS):
    for i, (lo, hi) in enumerate(edges):
        if lo <= x < hi:
            return i
    raise ValueError(x)


def lower(r):
    return r['class'] in (0, 'originals')


def weight(r, mode):
    if mode == 'hits/pairs':
        return r['hits'] / r['pairs']
    if mode == 'hits':
        return float(r['hits'])
    if mode == 'one':
        return 1.0
    if mode == '1/pairs':
        return 1.0 / r['pairs']
    if mode == 'rate/pairs':   # hits per probe over pairs: same shares within a class, different null
        return r['hits'] / r['probes'] / r['pairs']
    raise ValueError(mode)


def build(rows, keyf, mode='hits/pairs', yf=None):
    yf = yf or (lambda r: r['pairs'] >= 2)
    st = defaultdict(list)
    for r in rows:
        st[keyf(r)].append(r)
    strata = []
    for k, rs in st.items():
        lab = np.array([lower(r) for r in rs])
        nlo, nup = int(lab.sum()), int((~lab).sum())
        if nlo == 0 or nup == 0:
            continue
        w = np.array([weight(r, mode) for r in rs])
        y = np.array([1.0 if yf(r) else 0.0 for r in rs])
        strata.append({'key': k, 'w': w, 'y': y, 'lab': lab, 'n': min(nlo, nup), 'nlo': nlo, 'nup': nup})
    return strata


def share(w, y):
    s = w.sum()
    return float((w * y).sum() / s) if s else 0.0


def T_of(strata):
    if not strata:
        return None, 0
    num = sum(s['n'] * (share(s['w'][~s['lab']], s['y'][~s['lab']]) - share(s['w'][s['lab']], s['y'][s['lab']])) for s in strata)
    den = sum(s['n'] for s in strata)
    return num / den, den


def perm_null(strata, perms=2000, seed=12345):
    """Array of T under within-stratum label permutation."""
    rng = np.random.default_rng(seed)
    den = sum(s['n'] for s in strata)
    tot = np.zeros(perms)
    for s in strata:
        n = len(s['w'])
        wy = s['w'] * s['y']
        W, WY = s['w'].sum(), wy.sum()
        # random permutations: the first nlo positions of each permutation are lower
        idx = np.argsort(rng.random((perms, n)), axis=1)[:, :s['nlo']]
        wl = s['w'][idx].sum(axis=1)
        wyl = wy[idx].sum(axis=1)
        wu, wyu = W - wl, WY - wyl
        sl = np.divide(wyl, wl, out=np.zeros_like(wl), where=wl > 0)
        su = np.divide(wyu, wu, out=np.zeros_like(wu), where=wu > 0)
        tot += s['n'] * (su - sl)
    return tot / den


def test(rows, keyf, mode='hits/pairs', perms=2000, seed=12345, yf=None):
    strata = build(rows, keyf, mode, yf)
    T, den = T_of(strata)
    if T is None:
        return {'T': None, 'weight': 0, 'p': None, 'strata': 0}
    null = perm_null(strata, perms, seed)
    p = (int((np.abs(null) >= abs(T) - 1e-12).sum()) + 1) / (perms + 1)
    return {'T': round(T, 4), 'weight': den, 'p': round(p, 4), 'strata': len(strata),
            'null_sd': round(float(null.std()), 4)}


def verdict(res):
    if res['T'] is None or res['weight'] < 50:
        return 'not separated'
    if res['p'] < 0.05:
        return 'upper richer' if res['T'] > 0 else 'lower richer'
    return 'age, not layer'
