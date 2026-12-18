"""Frozen readings, grades, contrasts and attribution of WEAVE-ROOTS-20261218-001.

usage: analysis.py discovery|heldout
The local reading, protection rule, per-tape median and interval are those of
research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/analysis.py (root_slopes, interval, grades),
applied to the added root groups.  Writes research/WEAVE-ROOTS-20261218-001/results/<cohort>.json.
The held-out analysis reads the sealed discovery fit (results/discovery.json) and nothing else from discovery.
"""
import gzip
import json
import sys
from datetime import datetime, timezone
from math import comb, log2
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
WEIGHTS = (3747, 3748, 3749)
FOCUS = 3748
SIZES = (250000, 1000000, 4000000, 16000000)
BIG = 16000000
COHORTS = {'discovery': tuple(range(0, 16)), 'heldout': tuple(range(16, 64))}
# The registered eight readings (grades() of the earlier analysis); on one cohort (4M, 32->64) repeats, leaving seven.
READINGS = ((1000000, 16), (1000000, 32), (4000000, 16), (4000000, 32), (4000000, 64), (16000000, 32), (16000000, 64))
WINDOWS = (16, 32, 64, 128, 256)            # r for r -> 2r at 16M; 128 and 256 are secondary
EXTRA_CELLS = ((1000000, 64), (4000000, 128), (16000000, 512), (16000000, 1024))
LOW, HIGH = 2 / 1.2, 2 * 1.2
EPOCHS = ('E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7')
EDGES = (3, 64, 512, 4096, 32768, 262144, 2097152, 16777216)
GROUPS = ('SEED_SET', 'SEED_SINGLE', 'GROWN_HASH', 'DEEPEST', *EPOCHS, 'LATE_NARROW', 'LATE_WIDE')
FLOOR = 0.25                                # effect floor for "separated"
MATCH = 0.30                                # "matched": interval inside [-MATCH, MATCH]


def interval(xs, order=None):
    """Verbatim rule of the registered analysis: most central order interval with >= 95% coverage."""
    data = sorted(x for x in xs if x is not None)
    n = len(data)
    if n == 0:
        return {'n': 0}
    out = {'n': n, 'median': median(data), 'range': [data[0], data[-1]]}
    if n < 8:
        return out
    if order is None:
        order = 1
        while 1 - 2 * sum(comb(n, j) for j in range(order + 1)) / 2 ** n >= .95:
            order += 1
    out.update(ci=[data[order - 1], data[-order]], order=order,
               coverage=1 - 2 * sum(comb(n, j) for j in range(order)) / 2 ** n)
    return out


def interval_at(xs, level):
    """The same order-statistic interval at a stated coverage (used for the three-window Bonferroni family)."""
    n = len([x for x in xs if x is not None])
    if n < 8:
        return interval(xs)
    order = 1
    while 1 - 2 * sum(comb(n, j) for j in range(order + 1)) / 2 ** n >= level:
        order += 1
    return interval(xs, order)


def load(cohort):
    data = {}
    for w in WEIGHTS:
        for t in COHORTS[cohort]:
            path = STUDY / 'raw' / cohort / f'w{w}_t{t:02d}.jsonl.gz'
            rows = [json.loads(line) for line in gzip.decompress(path.read_bytes()).splitlines()]
            assert tuple(r['names'] for r in rows) == SIZES
            data[w, t] = {r['names']: r for r in rows}
    return data


def dyadic(radius):
    """Index of a power-of-two radius in the per-ball dyadic lists [0, 1, 2, 4, ...]."""
    return radius.bit_length()


def full_curve(curve, ball=None):
    """A registered full curve: eccentricity known exactly."""
    return {'counts': curve['counts'], 'reach': curve['eccentricity'], 'clearance': curve['clearance'], 'ball': ball}


def truncated(root):
    """An added truncated ball; 'reached' bounds the eccentricity from below (exact when exhausted)."""
    return {'counts': root['ball']['counts'], 'reach': root['ball']['reached'], 'clearance': root['clearance'],
            'ball': root['ball'], 'root': root}


def curves(row, group):
    if group == 'SEED_SET':
        return [full_curve(row['seed_set'], row['seed_set_ball'])]
    if group == 'SEED_SINGLE':
        return [truncated(r) for r in row['seed_single']]
    if group == 'GROWN_HASH':
        return [full_curve(row['root_curves'][str(v)], g['ball']) | {'root': g}
                for v, g in zip(row['grown_names'], row['grown_balls'])]
    if group == 'DEEPEST':
        return [full_curve(row['root_curves'][str(row['deepest_name'])])]
    if group == 'LATE_NARROW':
        return [truncated(r) for r in row['late_narrow']]
    if group == 'LATE_WIDE':
        return [truncated(r) for r in row['late_wide']]
    return [truncated(r) for r in row['epochs'][EPOCHS.index(group)]['roots']]


def protected_alpha(curve, r, n):
    """The registered 'strict' reading: 2r within eccentricity, B(2r) <= N/4, 2r < clearance."""
    if 2 * r > curve['reach']:
        return None
    c = curve['counts']
    if str(2 * r) not in c:
        return None
    s, a, b = c['0'], c[str(r)], c[str(2 * r)]
    if b * 4 > n or 2 * r >= curve['clearance']:
        return None
    return log2((b - s) / (a - s))


def cell(data, cohort, w, group, n, r):
    per_tape, protected_roots, selvage_at_birth, pool_a, pool_b = [], 0, [], 0, 0
    for t in COHORTS[cohort]:
        row = data[w, t][n]
        values = []
        for c in curves(row, group):
            x = protected_alpha(c, r, n)
            if x is None:
                continue
            values.append(x)
            protected_roots += 1
            s = c['counts']['0']
            pool_a += c['counts'][str(r)] - s
            pool_b += c['counts'][str(2 * r)] - s
            if 'root' in c:
                selvage_at_birth.append(c['root']['selvage_at_birth'])
        per_tape.append(median(values) if values else None)
    present = [x for x in per_tape if x is not None]
    return {'tapes': per_tape, 'summary': interval(per_tape),
            'mean': mean(present) if present else None,
            'pooled': log2(pool_b / pool_a) if pool_a else None,
            'tapes_in_band': sum(LOW <= x <= HIGH for x in present),
            'protected_roots': protected_roots,
            'mean_selvage_at_birth': mean(selvage_at_birth) if selvage_at_birth else None}


def table(data, cohort):
    cells = sorted(set(READINGS) | {(BIG, r) for r in WINDOWS} | {(4000000, r) for r in (16, 32, 64)} | set(EXTRA_CELLS))
    return {w: {g: {f'{n}:{r}': cell(data, cohort, w, g, n, r) for n, r in cells} for g in GROUPS} for w in WEIGHTS}


def in_band(summary):
    return summary['n'] >= 8 and LOW <= summary['median'] <= HIGH


def grade(tab, w, g):
    readings = [tab[w][g][f'{n}:{r}']['summary'] for n, r in READINGS]
    return {'available': all(s['n'] >= 8 for s in readings), 'pass': all(in_band(s) for s in readings),
            'cells_in_band': sum(in_band(s) for s in readings),
            'medians': [s.get('median') for s in readings], 'eligible': [s['n'] for s in readings]}


def plateau(tab, w, g):
    s = [tab[w][g][f'{BIG}:{r}']['summary'] for r in WINDOWS]
    return {'pass': all(in_band(x) for x in s), 'medians': [x.get('median') for x in s], 'eligible': [x['n'] for x in s]}


def epoch_band(tab, w, g):
    s = [tab[w][g][f'{BIG}:{r}']['summary'] for r in (16, 32, 64)]
    return {'pass': all(in_band(x) for x in s), 'medians': [x.get('median') for x in s], 'eligible': [x['n'] for x in s]}


def contrast(diffs, level=.95):
    s = interval_at(diffs, level) if level != .95 else interval(diffs)
    if 'ci' not in s:
        s['verdict'] = 'UNRESOLVED (fewer than 8 pairs)' if s['n'] else 'NOT RUN (no pairs)'
        return s
    lo, hi = s['ci']
    if (lo > 0 or hi < 0) and abs(s['median']) >= FLOOR:
        s['verdict'] = 'SEPARATED'
    elif -MATCH <= lo and hi <= MATCH:
        s['verdict'] = 'MATCHED'
    else:
        s['verdict'] = 'UNRESOLVED'
    return s


def paired(tab, w, a, b, key, level=.95):
    x, y = tab[w][a][key]['tapes'], tab[w][b][key]['tapes']
    return contrast([p - q for p, q in zip(x, y, strict=True) if p is not None and q is not None], level)


def pooled_paired(tab, a, b, key, weights=WEIGHTS):
    d = []
    for w in weights:
        x, y = tab[w][a][key]['tapes'], tab[w][b][key]['tapes']
        d.extend(p - q for p, q in zip(x, y, strict=True) if p is not None and q is not None)
    return contrast(d)


# ---------------------------------------------------------------- covariate records
def epoch_of(v):
    for k in range(len(EDGES) - 1):
        if EDGES[k] <= v < EDGES[k + 1]:
            return k
    return None


def records(data, cohort, r):
    """Every distinct single-name root with a protected reading at 16M for window r -> 2r."""
    out = []
    for (w, t), rows in data.items():
        if t not in COHORTS[cohort]:
            continue
        row = rows[BIG]
        seen = set()
        for group in ('GROWN_HASH', 'SEED_SINGLE', *EPOCHS, 'LATE_NARROW', 'LATE_WIDE'):
            for c in curves(row, group):
                root = c['root']
                if root['name'] in seen:
                    continue
                seen.add(root['name'])
                a = protected_alpha(c, r, BIG)
                ball = root['ball']
                k = dyadic(2 * r)
                if a is None or k >= len(ball['mean_seed_shell']):
                    continue
                shell = ball['mean_seed_shell'][k]
                out.append({'w': w, 't': t, 'v': root['name'], 'group': group, 'alpha': a,
                            'x': log2(2 * r / shell), 'shell': shell,
                            'xL': log2(2 * r / ball['median_selvage_at_birth'][k]),
                            'fill': ball['own_shell'][k] / ball['mean_seed_shell'][0],
                            'epoch': epoch_of(root['name']), 'born_selvage': root['selvage_at_birth']})
    return out


def seed_records(data, cohort, r):
    out = []
    for (w, t), rows in data.items():
        if t not in COHORTS[cohort]:
            continue
        row = rows[BIG]
        c = full_curve(row['seed_set'], row['seed_set_ball'])
        a = protected_alpha(c, r, BIG)
        k = dyadic(2 * r)
        if a is None or k >= len(row['seed_set_ball']['mean_seed_shell']):
            continue
        out.append({'w': w, 't': t, 'alpha': a, 'x': log2(2 * r / row['seed_set_ball']['mean_seed_shell'][k])})
    return out


def xbin(x):
    return int(x * 2 // 1) / 2      # bins of width 0.5 in log2 x


def fit(recs, with_epoch=False):
    cells = {}
    for rec in recs:
        key = (xbin(rec['x']), rec['epoch']) if with_epoch else xbin(rec['x'])
        cells.setdefault(str(key), []).append(rec['alpha'])
    return {k: median(v) for k, v in cells.items() if len(v) >= 5}


def predict(curve_x, curve_xe, rec, with_epoch=False):
    if with_epoch:
        key = str((xbin(rec['x']), rec['epoch']))
        if key in curve_xe:
            return curve_xe[key]
    bins = sorted(float(k) for k in curve_x)
    if not bins:
        return None
    b = min(bins, key=lambda z: abs(z - xbin(rec['x'])))
    return curve_x[str(b)]


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        out = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for m in range(i, j + 1):
                out[order[m]] = (i + j) / 2
            i = j + 1
        return out
    if len(xs) < 3:
        return None
    a, b = ranks(xs), ranks(ys)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    den = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** .5
    return num / den if den else None


# ---------------------------------------------------------------- selvage walk
def compensator_drift(data, cohort, w):
    """Mean conditional selvage change per write over 4M -> 16M names, one value per tape."""
    out = []
    for t in COHORTS[cohort]:
        a, z = data[w, t][4000000], data[w, t][BIG]
        out.append(1 - 2 * (z['expected_old_sum'] - a['expected_old_sum']) / (z['knots'] - a['knots']))
    return out


def drift_bins(data, cohort, w):
    writes, rho, mu = [0] * 33, [0.0] * 33, [0.0] * 33
    for t in COHORTS[cohort]:
        b = data[w, t][BIG]['drift_bins']
        for k in range(33):
            writes[k] += b['writes'][k]
            rho[k] += b['rho_sum'][k]
            mu[k] += b['mu_sum'][k]
    per_bin = {f'2^{k}': {'writes': writes[k], 'mean_rho': rho[k] / writes[k], 'mean_mu': mu[k] / writes[k]}
               for k in range(33) if writes[k]}
    big = sum(writes[10:])
    rho_big = sum(rho[10:]) / big if big else None
    small = sum(writes[:7])
    return {'bins': per_bin, 'mean_rho_L_ge_1024': rho_big, 'inverse_mean_rho_L_ge_1024': 1 / rho_big if rho_big else None,
            'mean_mu_L_lt_128': sum(mu[:7]) / small if small else None, 'writes_L_lt_128': small}


# ---------------------------------------------------------------- the whole analysis
def analyse(cohort):
    data = load(cohort)
    tab = table(data, cohort)
    out = {'cohort': cohort, 'tapes': COHORTS[cohort], 'utc': datetime.now(timezone.utc).isoformat(),
           'cells': {w: {g: {k: {key: v for key, v in c.items() if key != 'tapes'} | {'tapes': c['tapes']}
                             for k, c in tab[w][g].items()} for g in GROUPS} for w in WEIGHTS}}
    out['grades'] = {w: {g: grade(tab, w, g) for g in GROUPS} for w in WEIGHTS}
    out['plateau'] = {w: {g: plateau(tab, w, g) for g in GROUPS} for w in WEIGHTS}
    out['epoch_band'] = {w: {g: epoch_band(tab, w, g) for g in (*EPOCHS, 'LATE_NARROW', 'LATE_WIDE')} for w in WEIGHTS}
    # primary stop rule, per weight (decisive at 3.748)
    stop = {}
    for w in WEIGHTS:
        sep = {r: paired(tab, w, 'GROWN_HASH', 'SEED_SET', f'{BIG}:{r}', level=1 - .05 / 3) for r in (16, 32, 64)}
        one = out['grades'][w]['SEED_SET']['pass'] and out['grades'][w]['GROWN_HASH']['pass']
        flat = out['plateau'][w]['SEED_SET']['pass'] and out['plateau'][w]['GROWN_HASH']['pass']
        if sep[64]['verdict'] == 'SEPARATED':
            verdict = 'SEPARATION'
        elif one and flat:
            verdict = 'ONE BAND WITH PLATEAU (G1 candidate)'
        elif one:
            verdict = 'ONE BAND WITHOUT PLATEAU (a band crossed in passing; not a G1 candidate)'
        else:
            verdict = 'INCONCLUSIVE'
        stop[w] = {'verdict': verdict, 'one_band': one, 'plateau': flat, 'grown_minus_seed': sep}
    out['stop_rule'] = stop
    # attribution: late narrow, late wide and the seed, paired within a history, pooled over the three weights
    attribution = {}
    for r in (32, 64):
        key = f'{BIG}:{r}'
        start = pooled_paired(tab, 'LATE_NARROW', 'SEED_SET', key)
        selv = pooled_paired(tab, 'LATE_WIDE', 'LATE_NARROW', key)
        wide_seed = pooled_paired(tab, 'LATE_WIDE', 'SEED_SET', key)
        per_weight = {w: {'start': paired(tab, w, 'LATE_NARROW', 'SEED_SET', key),
                          'selvage': paired(tab, w, 'LATE_WIDE', 'LATE_NARROW', key),
                          'wide_minus_seed': paired(tab, w, 'LATE_WIDE', 'SEED_SET', key)} for w in WEIGHTS}
        a, b = start['verdict'], selv['verdict']
        sel_up = b == 'SEPARATED' and selv['median'] > 0
        if a == 'MATCHED' and sel_up:
            verdict = 'SELVAGE (age acts through the selvage length when the region was built)'
        elif a == 'SEPARATED' and b == 'MATCHED':
            verdict = 'START (the seed region differs at matched selvage length)'
        elif a == 'SEPARATED' and b == 'SEPARATED':
            verdict = 'BOTH'
        elif a == 'MATCHED' and b == 'MATCHED':
            verdict = 'NEITHER'
        else:
            verdict = 'UNRESOLVED'
        attribution[r] = {'verdict': verdict, 'late_narrow_minus_seed': start, 'late_wide_minus_late_narrow': selv,
                          'late_wide_minus_seed': wide_seed, 'per_weight': per_weight}
    out['attribution'] = attribution
    out['epoch_vs_seed_descriptive'] = {w: {g: paired(tab, w, g, 'SEED_SET', f'{BIG}:64') for g in EPOCHS} for w in WEIGHTS}
    # covariate records and curve
    cov = {}
    for r in (16, 32, 64):
        recs = records(data, cohort, r)
        seeds = seed_records(data, cohort, r)
        cov[r] = {'n_roots': len(recs),
                  'spearman_alpha_x': spearman([q['x'] for q in recs], [q['alpha'] for q in recs]),
                  'spearman_alpha_log_selvage_at_construction': spearman([-q['xL'] for q in recs], [q['alpha'] for q in recs]),
                  'spearman_alpha_log_born_selvage': spearman([log2(q['born_selvage']) for q in recs], [q['alpha'] for q in recs]),
                  'small_x_lt_0.05': interval([q['alpha'] for q in recs if 2 ** q['x'] < .05]),
                  'by_xbin': {str(b): interval([q['alpha'] for q in recs if xbin(q['x']) == b])
                              | {'median_fill': median([q['fill'] for q in recs if xbin(q['x']) == b])}
                              for b in sorted({xbin(q['x']) for q in recs})},
                  'seed_x': interval([q['x'] for q in seeds]),
                  'seed_alpha': interval([q['alpha'] for q in seeds]),
                  'fit_x': fit(recs), 'fit_x_epoch': fit(recs, True),
                  'records': recs, 'seed_records': seeds}
    out['covariate'] = cov
    # drop between windows within a root against 1 / mean seed shell (F11)
    drops = []
    for (w, t), rows in data.items():
        if t not in COHORTS[cohort]:
            continue
        row = rows[BIG]
        for group in ('GROWN_HASH', *EPOCHS, 'LATE_NARROW', 'LATE_WIDE'):
            for c in curves(row, group):
                a32, a64 = protected_alpha(c, 32, BIG), protected_alpha(c, 64, BIG)
                k = dyadic(128)
                if a32 is None or a64 is None or k >= len(c['root']['ball']['mean_seed_shell']):
                    continue
                drops.append((a32 - a64, 1 / c['root']['ball']['mean_seed_shell'][k]))
    out['drop_vs_inverse_shell'] = {'n': len(drops), 'spearman': spearman([d[1] for d in drops], [d[0] for d in drops])}
    out['drift'] = {w: {'compensator_4M_16M': interval(compensator_drift(data, cohort, w)), 'bins': drift_bins(data, cohort, w)}
                    for w in WEIGHTS}
    out['selvage'] = {w: {n: interval([data[w, t][n]['selvage'] for t in COHORTS[cohort]]) for n in SIZES} for w in WEIGHTS}
    out['height'] = {w: {n: interval([data[w, t][n]['seed_set']['eccentricity'] for t in COHORTS[cohort]]) for n in SIZES}
                     for w in WEIGHTS}
    out['selvage_from_seed_spread_16M'] = {w: interval([data[w, t][BIG]['selvage_from_seed'][4] - data[w, t][BIG]['selvage_from_seed'][0]
                                                        for t in COHORTS[cohort]]) for w in WEIGHTS}
    return out


def nominate(disc):
    """Discovery-only: the oldest epoch from which every younger epoch passes the 16M epoch band at 3.748."""
    passes = [disc['epoch_band'][FOCUS][g]['pass'] for g in EPOCHS]
    k = None
    for i in range(len(EPOCHS) - 1, -1, -1):
        if all(passes[i:]):
            k = i
        else:
            break
    return {'epoch_band_pass_at_3748': dict(zip(EPOCHS, passes)), 'threshold_epoch': EPOCHS[k] if k is not None else None}


def main():
    cohort = sys.argv[1]
    res = analyse(cohort)
    target = STUDY / 'results'
    target.mkdir(exist_ok=True)
    if cohort == 'discovery':
        res['nomination'] = nominate(res)
        sealed = {'utc': datetime.now(timezone.utc).isoformat(), 'nomination': res['nomination'],
                  'fit': {r: {'fit_x': res['covariate'][r]['fit_x'], 'fit_x_epoch': res['covariate'][r]['fit_x_epoch']}
                          for r in (16, 32, 64)}}
        (target / 'discovery_sealed.json').write_text(json.dumps(sealed, indent=1) + '\n')
    else:
        sealed = json.loads((target / 'discovery_sealed.json').read_text())
        res['sealed_discovery'] = sealed
        tests = {}
        for r in (16, 32, 64):
            fx, fxe = sealed['fit'][str(r)]['fit_x'], sealed['fit'][str(r)]['fit_x_epoch']
            recs = res['covariate'][r]['records']
            ea = [abs(q['alpha'] - predict(fx, fxe, q)) for q in recs]
            eb = [abs(q['alpha'] - predict(fx, fxe, q, True)) for q in recs]
            seeds = res['covariate'][r]['seed_records']
            resid = [q['alpha'] - predict(fx, fxe, q) for q in seeds]
            tests[r] = {'mae_x': median(ea), 'mae_x_epoch': median(eb), 'improvement': median(ea) - median(eb),
                        'seed_residual': contrast(resid)}
        res['heldout_fit_tests'] = tests
        k = sealed['nomination']['threshold_epoch']
        if k is not None:
            i = EPOCHS.index(k)
            res['nomination_test'] = {'threshold_epoch': k,
                                      'younger_pass': all(res['epoch_band'][FOCUS][g]['pass'] for g in EPOCHS[i:]),
                                      'older_fail': all(not res['epoch_band'][FOCUS][g]['pass'] for g in EPOCHS[:i])}
    (target / f'{cohort}.json').write_text(json.dumps(res, separators=(',', ':')) + '\n')
    print('wrote', target / f'{cohort}.json')


if __name__ == '__main__':
    main()
