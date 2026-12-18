"""Frozen readings of SELVAGE-WALK-20261218-001: is the rough weave's height set by the selvage walk?

usage: analysis.py observe     -> results/observed.json (readings on stored histories; inputs for the simulation)
       analysis.py simulate <lwalk binary>  -> results/synthetic.json (the walk with a drift that depends on L alone)
       analysis.py score       -> results/results.json (comparisons, predictions, verdict)
Definitions and decision rules: preregistration.md.  Raw simulator output stays in a scratch directory (regenerable).
"""
import gzip
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from math import log, log2, sqrt
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
REPO = STUDY.parents[1]
WR = REPO / 'research/WEAVE-ROOTS-20261218-001'
RES = STUDY / 'results'
SIZES = (250000, 1000000, 4000000, 16000000)
N, M4 = 16000000, 4000000
BLOCK = 4096
SHORT, LONG = 128, 1024
ROOT_MIN_BIRTH = 65536
MIN_WRITES, MIN_HIST = 10 ** 4, 8
GAMMA_BANDS = range(8, 33)        # bands of L used for gamma (2^8 and up; finer bands are not resolved by 4096-name samples)
GAMMA_MIN_SHELLS = 200            # pooled frozen shells a band needs to enter the gamma fit
WINDOWS = (16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192)
I3_WINDOWS = (64, 128, 256, 512, 1024)
SYN_SPREAD = 40                   # synthetic frozen region: 2r <= h_final - 40 (the stored selvage spans 31-40 step counts)
BOOT, BOOT_SEED = 2000, 20261218
SYN_PER_HISTORY, FROM_REPS = 4, 20
FLOOR, FLOOR_ALT = 4, 8

ARMS = {  # name: (directory, weights, tapes)
    'heldout': (WR / 'raw' / 'heldout', (3747, 3748, 3749), tuple(range(16, 64))),
    'discovery': (WR / 'raw' / 'discovery', (3747, 3748, 3749), tuple(range(0, 16))),
    'above': (STUDY / 'raw' / 'above', (3754,), tuple(range(0, 16))),
}
if os.environ.get('SELVAGE_SELFTEST'):  # pipeline test on timing rows only; never on study data
    _d = Path(os.environ['SELVAGE_SELFTEST'])
    ARMS = {a: (_d, ws, tuple(range(8))) for a, (_x, ws, _t) in ARMS.items()}
    RES = _d / 'results'
CELLS = [('heldout', 3747), ('heldout', 3748), ('heldout', 3749), ('above', 3754),
         ('discovery', 3747), ('discovery', 3748), ('discovery', 3749)]


def conv(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def read_rows(path):
    rows = [json.loads(line) for line in gzip.decompress(Path(path).read_bytes()).splitlines()]
    assert tuple(r['names'] for r in rows) == SIZES
    return {r['names']: r for r in rows}


def q(xs, p):
    xs = [x for x in xs if x is not None]
    return float(np.percentile(xs, p)) if xs else None


def iqr(xs):
    return q(xs, 75) - q(xs, 25)


# ---------------------------------------------------------------- one history
def clock(L, lo, hi):
    """Sum over blocks i >= 1 of (names of block i inside [lo, hi)) / L_i.  Block 0 (the seed knot's 3) is dropped."""
    L = np.asarray(L, dtype=float)
    starts = np.arange(len(L)) * BLOCK
    w = np.clip(np.minimum(starts + BLOCK, hi) - np.maximum(starts, lo), 0, BLOCK)
    w[0] = 0
    return float(np.sum(w / L))


def seed_alpha(shells, limit):
    """alpha(r) = log2[(B(2r) - 3)/(B(r) - 3)] from the shell vector (B(r) = names within r steps of the seed set),
    for windows whose 2r lies below `limit` (frozen region)."""
    B = np.cumsum(shells)
    out = {}
    for r in WINDOWS:
        if 2 * r < limit and 2 * r < len(B) and B[r] > 3:
            out[r] = log2((B[2 * r] - 3) / (B[r] - 3))
    return out


def shell_bands(shells, frozen, L):
    """Height counted from frozen shells, by the band of L sampled in the block where each shell's names were born
    (midpoint of its cumulative name range); and the clock T per band over the same blocks."""
    S = np.asarray(shells[:frozen], dtype=float)
    cum = np.cumsum(S)
    mid = cum - S / 2
    blocks = (mid[1:] // BLOCK).astype(int)        # shells 1 .. frozen-1
    L = np.asarray(L, dtype=float)
    ok = (blocks >= 1) & (blocks < len(L))
    band_of_shell = np.floor(np.log2(L[blocks[ok]])).astype(int)
    H = np.bincount(band_of_shell, minlength=33)[:33]
    last_block = int(cum[-1] // BLOCK)
    Lb = L[1:last_block]
    kb = np.floor(np.log2(Lb)).astype(int)
    T = np.bincount(kb, weights=BLOCK / Lb, minlength=33)[:33]
    return H.astype(float), T


def history(rows, tape):
    r = rows[N]
    L = r['selvage_trajectory_every_4096']
    m = np.asarray(r['selvage_block_minimum_4096'], dtype=float)
    La = np.asarray(L, dtype=float)
    assert len(L) == len(m) == -(-N // BLOCK)
    starts = np.arange(len(L)) * BLOCK
    h = {n: rows[n]['seed_set']['eccentricity'] for n in SIZES}
    Lr = {n: rows[n]['selvage'] for n in SIZES}
    out = {'tape': tape, 'h': h, 'L': Lr, 'writes': r['knots'] - 1}
    # R1: increments of height against increments of the clock
    for a, b in ((250000, 1000000), (1000000, 4000000), (4000000, N)):
        dT = clock(L, a, b)
        out[f'dT_{a}_{b}'] = dT
        out[f'dh_{a}_{b}'] = h[b] - h[a]
    # R2: clock share per band (block 0 dropped)
    w = np.full(len(L), float(BLOCK))
    w[-1] = N - starts[-1]
    w[0] = 0
    part = w / La
    band = np.floor(np.log2(La)).astype(int)
    out['share'] = [float(part[band == k].sum() / part.sum()) for k in range(20)]
    # returns
    armed, ret, late = False, 0, 0
    for i in range(len(L)):
        if armed and m[i] < SHORT:
            ret += 1
            late += starts[i] >= M4
            armed = False
        if La[i] >= LONG:
            armed = True
    out['returns'], out['late_returns_armed'] = ret, late
    out['late_return_given_long4M'] = (bool(np.any(m[starts >= M4] < SHORT)) if Lr[M4] >= LONG else None)
    # late small shells: frozen shells laid after 4M names with fewer than 100 names
    shells = r['seed_shells']
    frozen = r['selvage_from_seed'][0]
    cum = np.cumsum(shells)
    out['late_small_shells'] = int(sum(1 for hh in range(1, frozen) if cum[hh - 1] >= M4 and shells[hh] < 100))
    out['frozen'] = frozen
    out['alpha'] = seed_alpha(shells, frozen)
    H, T = shell_bands(shells, frozen, L)
    out['H_band'], out['T_band'] = H.tolist(), T.tolist()
    # mapping check on roots: cumulative names up to the root's step count against its birth index
    roots = {}
    for g in [r['grown_balls'], r['seed_single']] + [e['roots'] for e in r['epochs']]:
        for root in g:
            if root['name'] >= ROOT_MIN_BIRTH and root['from_seed'] < frozen:
                roots[root['name']] = (root['from_seed'], root['selvage_at_birth'], shells[root['from_seed']],
                                       int(cum[root['from_seed']]))
    out['roots'] = [(v, *x) for v, x in sorted(roots.items())]
    out['drift16'] = r['drift_bins']
    out['drift4'] = rows[M4]['drift_bins']
    return out


# ---------------------------------------------------------------- drift fits
def pooled(hists, idx, part):
    writes, mu, rho, count = np.zeros(33), np.zeros(33), np.zeros(33), np.zeros(33)
    for j in idx:
        a, b = hists[j]['drift4'], hists[j]['drift16']
        if part == 'all':
            w, s, rr = np.asarray(b['writes'], float), np.asarray(b['mu_sum']), np.asarray(b['rho_sum'])
        elif part == 'early':
            w, s, rr = np.asarray(a['writes'], float), np.asarray(a['mu_sum']), np.asarray(a['rho_sum'])
        else:  # late: 4M -> 16M
            w = np.asarray(b['writes'], float) - np.asarray(a['writes'], float)
            s = np.asarray(b['mu_sum']) - np.asarray(a['mu_sum'])
            rr = np.asarray(b['rho_sum']) - np.asarray(a['rho_sum'])
        writes += w
        mu += s
        rho += rr
        count += w > 0
    with np.errstate(invalid='ignore', divide='ignore'):
        return writes, np.where(writes > 0, mu / writes, np.nan), np.where(writes > 0, rho / writes, np.nan), count


def wls(x, y, w, intercept):
    X = np.column_stack([x, np.ones_like(x)]) if intercept else x[:, None]
    W = np.sqrt(w)
    beta, *_ = np.linalg.lstsq(X * W[:, None], y * W, rcond=None)
    return beta


def drift_fit(hists, part, lam):
    n = len(hists)
    writes, mu, rho, count = pooled(hists, range(n), part)
    k = np.arange(33)
    x = np.log(2) / 2.0 ** k
    rng = np.random.default_rng(BOOT_SEED)
    idx = [rng.integers(0, n, n) for _ in range(BOOT)]
    reps = np.array([pooled(hists, ii, part)[1] for ii in idx])
    repw = np.array([pooled(hists, ii, part)[0] for ii in idx])
    with np.errstate(invalid='ignore'):
        var = np.nanvar(reps, axis=0)
    f = (1 - lam * rho) / (1 + lam * rho)
    out = {'bins': {int(j): {'writes': int(writes[j]), 'histories': int(count[j]), 'mean_mu': float(mu[j]),
                             'L_times_mu': float(mu[j] / x[j]), 'boot_sd': float(var[j] ** .5),
                             'mean_rho': float(rho[j]), 'mu_minus_f_of_mean_rho': float(mu[j] - f[j])}
                    for j in range(33) if writes[j] > 0}}
    good = [j for j in range(4, 33) if writes[j] >= MIN_WRITES and count[j] >= MIN_HIST and var[j] > 0]
    for name, bands, intercept in (('model1', good, True), ('model2', [j for j in good if j <= 7], False)):
        use = np.array(bands, dtype=int)
        if len(use) < (2 if intercept else 1):
            out[name] = None
            continue
        w = 1 / var[use]
        beta = wls(x[use], mu[use], w, intercept)
        boot = []
        for rep in reps:
            ok = ~np.isnan(rep[use])
            if ok.sum() >= (2 if intercept else 1):
                boot.append(wls(x[use][ok], rep[use][ok], w[ok], intercept))
        boot = np.array(boot)
        res = {'bins_used': [int(j) for j in use], 'a': float(beta[0]),
               'a_ci95': [float(np.percentile(boot[:, 0], 2.5)), float(np.percentile(boot[:, 0], 97.5))]}
        if intercept:
            b = float(beta[1])
            res.update(b=b, b_ci95=[float(np.percentile(boot[:, 1], 2.5)), float(np.percentile(boot[:, 1], 97.5))],
                       lamperti_crossover_L=(0.5 - beta[0]) / b if b > 0 else None)
        out[name] = res
    # plain long-selvage drift: writes-weighted mean over bins k >= 8
    hi = [j for j in range(8, 33) if writes[j] > 0]
    if hi:
        b8 = float(np.sum(mu[hi] * writes[hi]) / np.sum(writes[hi]))
        bb = []
        for rep, rw in zip(reps, repw):
            ok = [j for j in hi if rw[j] > 0]
            if ok:
                bb.append(np.sum(rep[ok] * rw[ok]) / np.sum(rw[ok]))
        out['b8'] = b8
        out['b8_ci95'] = [float(np.percentile(bb, 2.5)), float(np.percentile(bb, 97.5))]
    else:
        out['b8'] = out['b8_ci95'] = None
    return out


# ---------------------------------------------------------------- observe
def gamma_fit(H, T):
    """gamma = 1 - slope of ln(H_k / T_k) on ln(2^k * sqrt 2) over bands >= 2^8 with >= GAMMA_MIN_SHELLS shells."""
    ks = [k for k in GAMMA_BANDS if k < len(H) and H[k] >= GAMMA_MIN_SHELLS and T[k] > 0]
    if len(ks) < 3:
        return None, ks
    y = np.log(np.asarray(H)[ks] / np.asarray(T)[ks])
    xx = np.log(2.0 ** np.asarray(ks) * sqrt(2))
    slope = np.polyfit(xx, y, 1)[0]
    return float(1 - slope), ks


def alpha_summary(hists_alpha):
    out = {}
    for r in WINDOWS:
        vals = [a[r] for a in hists_alpha if r in a]
        if len(vals) >= MIN_HIST:
            out[r] = {'n': len(vals), 'median': float(np.median(vals)), 'mean': float(np.mean(vals))}
    return out


def summarise(hists, lam):
    out = {'histories': len(hists)}
    # R1 increments
    for a, b in ((250000, 1000000), (1000000, 4000000), (4000000, N)):
        dh = np.array([x[f'dh_{a}_{b}'] for x in hists], float)
        dT = np.array([x[f'dT_{a}_{b}'] for x in hists], float)
        ok = (dh > 0) & (dT > 0)
        c = dh[ok] / dT[ok]
        slope = float(np.polyfit(np.log(dT[ok]), np.log(dh[ok]), 1)[0])
        out[f'R1_{a}_{b}'] = {'n': int(ok.sum()), 'spearman': float(spearmanr(dh[ok], dT[ok])[0]),
                              'loglog_slope': slope, 'c_median': float(np.median(c)),
                              'c_iqr': [q(list(c), 25), q(list(c), 75)],
                              'iqr_ln_c': iqr(list(np.log(c))), 'iqr_ln_dh': iqr(list(np.log(dh[ok])))}
        out[f'R1_{a}_{b}']['spearman_c_L16'] = float(spearmanr(c, np.array([x['L'][N] for x in hists])[ok])[0])
    ratio = [(x['dh_1000000_4000000'] / x['dT_1000000_4000000']) / (x['dh_4000000_16000000'] / x['dT_4000000_16000000'])
             for x in hists if x['dT_1000000_4000000'] > 0 and x['dh_4000000_16000000'] > 0]
    out['R1_c_ratio_1M4M_over_4M16M_median'] = q(ratio, 50)
    # R1b on roots, within epochs (no late groups), and the mapping check
    c16 = {x['tape']: (x['dh_4000000_16000000'] / x['dT_4000000_16000000']) for x in hists}
    byep = {}
    mapping = []
    for x in hists:
        for (v, hv, lv, sv, cumv) in x['roots']:
            ep = int(np.floor(np.log2(v) / 3))  # coarse factor-eight epochs of birth index
            byep.setdefault(ep, []).append((sv, lv, log2(c16[x['tape']] * sv / lv)))
            mapping.append(cumv / v)
    out['R1b_by_epoch'] = {e: {'roots': len(v), 'spearman_S_Lbirth': float(spearmanr([a for a, _, _ in v], [b for _, b, _ in v])[0])
                               if len(v) > 5 else None, 'median_log2_rho': float(np.median([z for _, _, z in v]))}
                           for e, v in sorted(byep.items())}
    out['mapping_cum_over_birth_median'] = q(mapping, 50)
    out['mapping_cum_over_birth_iqr'] = [q(mapping, 25), q(mapping, 75)]
    # I-2: gamma from frozen shells, pooled; bootstrap over histories
    H = np.sum([x['H_band'] for x in hists], axis=0)
    T = np.sum([x['T_band'] for x in hists], axis=0)
    g, ks = gamma_fit(H, T)
    rng = np.random.default_rng(BOOT_SEED)
    gb = []
    for _ in range(BOOT):
        ii = rng.integers(0, len(hists), len(hists))
        gg, _ = gamma_fit(np.sum([hists[j]['H_band'] for j in ii], axis=0), np.sum([hists[j]['T_band'] for j in ii], axis=0))
        if gg is not None:
            gb.append(gg)
    out['gamma'] = g
    out['gamma_ci95'] = [q(gb, 2.5), q(gb, 97.5)] if gb else None
    out['gamma_bands'] = ks
    out['c_by_band'] = {k: float(H[k] / T[k]) for k in range(33) if T[k] > 0 and H[k] > 0}
    out['shells_by_band'] = {k: int(H[k]) for k in range(33) if H[k] > 0}
    hshare = H / H.sum()
    out['height_share_by_band'] = {k: float(hshare[k]) for k in range(33) if H[k] > 0}
    # R2
    out['T_share_mean'] = [float(np.mean([x['share'][k] for x in hists])) for k in range(20)]
    # returns, whole roster
    long4 = [x for x in hists if x['late_return_given_long4M'] is not None]
    out['long4M_histories'] = len(long4)
    out['late_return_given_long4M'] = int(sum(x['late_return_given_long4M'] for x in long4))
    out['late_return_fraction'] = out['late_return_given_long4M'] / len(long4) if long4 else None
    out['returns_median'] = q([x['returns'] for x in hists], 50)
    out['late_small_shells_median'] = q([x['late_small_shells'] for x in hists], 50)
    out['late_small_shells_histories'] = int(sum(x['late_small_shells'] > 0 for x in hists))
    out['L_ratio_4M_16M_median'] = q([x['L'][N] / x['L'][M4] for x in hists], 50)
    out['L4M_median'] = q([x['L'][M4] for x in hists], 50)
    out['L16M_median'] = q([x['L'][N] for x in hists], 50)
    out['h16M_median'] = q([x['h'][N] for x in hists], 50)
    out['dh_ratio_median_known'] = q([(x['h'][N] - x['h'][M4]) / (x['h'][M4] - x['h'][1000000]) for x in hists
                                      if x['h'][M4] > x['h'][1000000]], 50)
    out['height_slope_4M_16M_median_known'] = q([log(x['h'][N] / x['h'][M4]) / log(4) for x in hists], 50)
    out['writes_median'] = q([x['writes'] for x in hists], 50)
    out['seed_alpha'] = alpha_summary([x['alpha'] for x in hists])
    # drift
    out['drift'] = {part: drift_fit(hists, part, lam) for part in ('all', 'early', 'late')}
    b8 = out['drift']['late']['b8']
    out['tau'] = b8 ** 2 * out['writes_median'] if b8 is not None else None
    return out


def observe():
    res = {}
    per = {}
    for arm, (_d, weights, tapes) in ARMS.items():
        res[arm] = {}
        for w in weights:
            hists = [history(read_rows(ARMS[arm][0] / f'w{w}_t{t:02d}.jsonl.gz'), t) for t in tapes]
            res[arm][str(w)] = summarise(hists, w / 1000)
            per[f'{arm}_{w}'] = [{k: v for k, v in x.items() if k not in ('drift4', 'drift16')} for x in hists]
    RES.mkdir(exist_ok=True)
    (RES / 'observed.json').write_text(json.dumps(res, indent=1, default=conv) + '\n')
    with gzip.open(RES / 'observed_per_history.json.gz', 'wt') as fh:
        json.dump(per, fh, default=conv)
    print('observed written')


# ---------------------------------------------------------------- simulate
def mu_table(s):
    """Per-bin drift for the L-only walk: the pooled whole-run held-out bins; a bin with < 10^4 writes takes the value of
    the nearest lower bin that has them (bins above the largest such bin take the largest)."""
    bins = s['drift']['all']['bins']
    mu = [0.0] * 33
    last = 0.0
    for k in range(33):
        b = bins.get(str(k)) or bins.get(k)
        if b is not None and b['writes'] >= MIN_WRITES and k >= 2:
            last = b['mean_mu']
        mu[k] = last
    return mu


def run_lwalk(args):
    p = subprocess.run(args, capture_output=True, text=True, check=True)
    return p.stdout


def synthetic_summary(lines, c):
    hists = []
    for line in lines:
        r = json.loads(line)
        h = dict(zip(SIZES, r['h']))
        L = dict(zip(SIZES, r['L']))
        m = np.asarray(r['low'], float)
        starts = np.arange(len(m)) * BLOCK
        traj = np.asarray(r['traj'], float)
        x = {'h': h, 'L': L}
        x['late_return_given_long4M'] = bool(np.any(m[starts >= M4] < SHORT)) if L[M4] >= LONG else None
        x['alpha'] = seed_alpha(r['shells'], r['h'][3] - SYN_SPREAD)
        x['dh_ratio'] = (h[N] - h[M4]) / (h[M4] - h[1000000]) if h[M4] > h[1000000] else None
        cum = np.cumsum(r['shells'])
        top = max(1, r['h'][3] - SYN_SPREAD)
        x['late_small_shells'] = int(np.sum((cum[:top - 1] >= M4) & (np.asarray(r['shells'][1:top]) < 100)))
        del traj
        hists.append(x)
    long4 = [x for x in hists if x['late_return_given_long4M'] is not None]
    return {'histories': len(hists), 'c': c,
            'h16M_median': q([x['h'][N] for x in hists], 50), 'L4M_median': q([x['L'][M4] for x in hists], 50),
            'L16M_median': q([x['L'][N] for x in hists], 50),
            'L_ratio_4M_16M_median': q([x['L'][N] / x['L'][M4] for x in hists], 50),
            'late_return_fraction': (sum(x['late_return_given_long4M'] for x in long4) / len(long4)) if long4 else None,
            'long4M_histories': len(long4),
            'late_small_shells_median': q([x['late_small_shells'] for x in hists], 50),
            'dh_ratio_median': q([x['dh_ratio'] for x in hists], 50),
            'seed_alpha': alpha_summary([x['alpha'] for x in hists]),
            'seed_alpha_per_history': [x['alpha'] for x in hists]}


def simulate(binary):
    obs = json.loads((RES / 'observed.json').read_text())
    per = json.loads(gzip.decompress((RES / 'observed_per_history.json.gz').read_bytes()))
    out = {}
    jobs = []
    for arm, w in CELLS[:4]:
        s = obs[arm][str(w)]
        mu = ','.join(f'{v:.10g}' for v in mu_table(s))
        c = s['R1_4000000_16000000']['c_median']
        n_hist = s['histories'] * SYN_PER_HISTORY
        for floor in (FLOOR, FLOOR_ALT):
            for chunk in range(n_hist // 16):
                jobs.append(('scratch', w, floor, [binary, 'scratch', mu, str(floor), f'{c:.10g}', str(N),
                                                    str(w * 100 + floor * 10 + chunk), '16']))
        for x in per[f'{arm}_{w}']:
            jobs.append(('from', w, x['tape'], [binary, 'from', mu, str(FLOOR), str(x['L'][str(M4)]), str(N - M4),
                                                 str(w * 1000 + x['tape']), str(FROM_REPS)]))
    with ThreadPoolExecutor(int(os.environ.get('SELVAGE_WORKERS', '6'))) as pool:
        outputs = list(pool.map(lambda j: run_lwalk(j[3]), jobs))
    scratch_lines = {}
    from_rows = {}
    for (kind, w, key, _a), text in zip(jobs, outputs):
        if kind == 'scratch':
            scratch_lines.setdefault((w, key), []).extend(text.splitlines())
        else:
            from_rows[(w, key)] = [tuple(map(int, line.split())) for line in text.splitlines()]
    for arm, w in CELLS[:4]:
        s = obs[arm][str(w)]
        c = s['R1_4000000_16000000']['c_median']
        out[str(w)] = {'floor4': synthetic_summary(scratch_lines[(w, FLOOR)], c),
                       'floor8': synthetic_summary(scratch_lines[(w, FLOOR_ALT)], c)}
        # calibration from each observed history's L(4M)
        p_ret, ratios = [], []
        obs_ret, obs_ratio = [], []
        for x in per[f'{arm}_{w}']:
            reps = from_rows[(w, x['tape'])]
            L4 = x['L'][str(M4)]
            ratios.append([end / L4 for _least, end in reps])
            obs_ratio.append(x['L'][str(N)] / L4)
            if L4 >= LONG:
                p_ret.append(np.mean([least < SHORT for least, _end in reps]))
                obs_ret.append(x['late_return_given_long4M'])
        rng = np.random.default_rng(BOOT_SEED)
        # Poisson-binomial range of the number of late returns
        draws = (rng.random((BOOT, len(p_ret))) < np.asarray(p_ret)).sum(axis=1)
        med = [float(np.median([rr[rng.integers(0, len(rr))] for rr in ratios])) for _ in range(BOOT)]
        out[str(w)]['calibration'] = {
            'long4M_histories': len(p_ret), 'observed_late_returns': int(sum(obs_ret)),
            'expected_late_returns': float(np.sum(p_ret)),
            'late_returns_95': [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))],
            'observed_L_ratio_median': float(np.median(obs_ratio)),
            'simulated_L_ratio_median': float(np.median([np.median(rr) for rr in ratios])),
            'L_ratio_median_95': [float(np.percentile(med, 2.5)), float(np.percentile(med, 97.5))]}
    for v in out.values():
        for f in ('floor4', 'floor8'):
            v[f].pop('seed_alpha_per_history', None)
    (RES / 'synthetic.json').write_text(json.dumps(out, indent=1, default=conv) + '\n')
    print('synthetic written')


# ---------------------------------------------------------------- score
def score():
    obs = json.loads((RES / 'observed.json').read_text())
    syn = json.loads((RES / 'synthetic.json').read_text())
    H = obs['heldout']
    A = obs['above']['3754']
    W3 = ('3747', '3748', '3749')
    p = {}
    for w in W3:
        s = H[w]
        r = s['R1_4000000_16000000']
        p[f'I1_{w}'] = bool(r['spearman'] >= 0.8 and 0.8 <= r['loglog_slope'] <= 1.25 and r['iqr_ln_c'] <= 0.5 * r['iqr_ln_dh']
                            and 0.8 <= s['R1_c_ratio_1M4M_over_4M16M_median'] <= 1.25)
        p[f'I2_{w}'] = bool(s['gamma'] is not None and 0.8 <= s['gamma'] <= 1.25)
        so, ss = s['seed_alpha'], syn[w]['floor4']['seed_alpha']
        diffs = {r_: (ss[str(r_)]['median'] - so[str(r_)]['median']) for r_ in I3_WINDOWS
                 if str(r_) in so and str(r_) in ss}
        p[f'I3_{w}_differences'] = diffs
        p[f'I3_{w}'] = bool(len(diffs) == len(I3_WINDOWS) and all(abs(d) <= 0.25 for d in diffs.values()))
    p['I_shells_set_by_L'] = all(p[f'I{j}_{w}'] for j in (1, 2, 3) for w in W3)
    # which weight is "at" the zero of the long-selvage drift
    b8 = {w: H[w]['drift']['late']['b8'] for w in W3}
    at = min(W3, key=lambda w: abs(b8[w]))
    p['at_weight'] = at
    s = H[at]
    m1 = s['drift']['all']['model1']
    p['PA_far_below_half'] = bool(m1['a_ci95'][1] < 0.05)
    p['PA_window_literal_3748_reported'] = (lambda m2: bool(m2 is not None and 0.0025 <= m2['a'] <= 0.01))(
        H['3748']['drift']['all']['model2'])
    p['PB_keeps_returning'] = bool(s['late_return_fraction'] is not None and s['late_return_fraction'] >= 0.5)
    below = [w for w in W3 if H[w]['drift']['late']['b8_ci95'][0] > 0 and H[w]['tau'] >= 1]
    p['below_weights'] = below
    pc = []
    for w in below:
        t = H[w]
        a_ = t['seed_alpha']
        rise = (a_.get('2048', {}).get('median') is not None and a_.get('512', {}).get('median') is not None
                and a_['2048']['median'] >= 2.4 and a_['2048']['median'] >= a_['512']['median'] + 0.5)
        ok = (t['late_return_fraction'] is not None and t['late_return_fraction'] < s['late_return_fraction']
              and t['L_ratio_4M_16M_median'] >= 2.5 and rise)
        p[f'PC_{w}'] = bool(ok)
        pc.append(ok)
    p['PC_below'] = bool(below) and all(pc)
    a8 = A['seed_alpha'].get('4096', {}).get('median')
    m1a = A['drift']['late']['model1']
    p['PD_above'] = bool(m1a is not None and m1a['b_ci95'][1] < 0 and a8 is not None and 0.8 <= a8 <= 1.25)
    p['II_regimes'] = bool(p['PA_far_below_half'] and p['PB_keeps_returning'] and p['PC_below'] and p['PD_above'])
    for w in W3 + ('3754',):
        cal = syn[w]['calibration']
        p[f'W_{w}'] = bool(cal['late_returns_95'][0] <= cal['observed_late_returns'] <= cal['late_returns_95'][1]
                           and cal['L_ratio_median_95'][0] <= cal['observed_L_ratio_median'] <= cal['L_ratio_median_95'][1])
    if p['I_shells_set_by_L'] and p['II_regimes']:
        p['verdict'] = 'STOP-PARK: record the mechanism and park rough weaves for G1'
    elif not p['I_shells_set_by_L']:
        p['verdict'] = 'NOT L ALONE: the shells are not set by L alone'
    else:
        p['verdict'] = 'L-SET, CLAUSE FAILED: the shells are set by L; a regime clause failed'
    (RES / 'results.json').write_text(json.dumps({'scores': p}, indent=1, default=conv) + '\n')
    print(json.dumps(p, indent=1, default=conv))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'observe':
        observe()
    elif cmd == 'simulate':
        simulate(sys.argv[2])
    elif cmd == 'score':
        score()
