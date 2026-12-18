"""HEIGHT-BOUND-20261218-001: summarize out/tape/*.json into out/summary.json and out/report.md.

Per arm (16 tapes each): N_p / n at the checkpoints, the charge constants (named draw: C = (n+1) max_v n_v / N_p; pair
draws: the random-end and smaller-degree rules and the touching share), the weighted ratio R (theta = 2 and e), the
charge tree's largest depth h* and the largest holder steps from the seed, the realised bound of the lemma, the states
without a full knot, closed names, and the consistency checks.
"""
import json, glob, os, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
ARMS = ['FT', 'TF', 'F', 'blind', 'FTw', 'TFw', 'FTcap4', 'TFcap4', 'FTpair', 'TFpair', 'FTn', 'TnF']


def slope(xs, ys):
    lx = np.log(np.array(xs, dtype=float))
    ly = np.log(np.array(ys, dtype=float))
    A = np.vstack([lx, np.ones_like(lx)]).T
    return float(np.linalg.lstsq(A, ly, rcond=None)[0][0])


def realised_bound(cps, key, theta):
    """sum_{j<n} log_theta(1 + theta R_j/(j+1)), R piecewise constant from each checkpoint back to the previous one
    (R_j for j below the first checkpoint taken as the first checkpoint's value)."""
    ns = [c['n'] for c in cps]
    Rs = [c[key] for c in cps]
    out = {}
    tot = 0.0
    j = 0
    for n, R in zip(ns, Rs):
        while j < n:
            tot += math.log(1 + theta * R / (j + 1)) / math.log(theta)
            j += 1
        out[n] = tot
    return out


def mse(a):
    a = np.array(a, dtype=float)
    se = float(a.std(ddof=1) / math.sqrt(len(a))) if len(a) > 1 else 0.0
    return dict(mean=round(float(a.mean()), 4), lo=round(float(a.mean()) - 2 * se, 4), hi=round(float(a.mean()) + 2 * se, 4))


def q(a):
    a = np.array(a, dtype=float)
    return dict(min=round(float(a.min()), 4), median=round(float(np.median(a)), 4), max=round(float(a.max()), 4))


def main():
    files = sorted(glob.glob(os.path.join(OUT, 'tape', '*.json')))
    by = {}
    for f in files:
        d = json.load(open(f))
        by.setdefault(d['arm'], []).append(d)
    S = {}
    for arm in ARMS:
        tapes = sorted(by.get(arm, []), key=lambda d: d['seed'])
        if not tapes:
            continue
        pair = tapes[0]['draw'] == 'pair'
        ns = [c['n'] for c in tapes[0]['checkpoints']]
        A = dict(tapes=len(tapes), births=tapes[0]['births'], cap=tapes[0]['cap'], draw=tapes[0]['draw'],
                 menu=tapes[0]['menu'], checkpoints=ns)
        per_n = {}
        for i, n in enumerate(ns):
            cs = [t['checkpoints'][i] for t in tapes if len(t['checkpoints']) > i and t['checkpoints'][i]['n'] == n]
            row = dict(Np_over_n=q([c['Np'] / n for c in cs]), Np_over_L=q([c['Np'] / c['L'] for c in cs]),
                       L_over_n=q([c['L'] / n for c in cs]), closed_over_n=q([c['closed'] / n for c in cs]),
                       C_named=q([c['C_named'] for c in cs]), R2=q([c['R2'] for c in cs]), Re=q([c['Re'] for c in cs]),
                       maxdep=q([c['maxdep'] for c in cs]), maxdep_y=q([c['maxdep_y'] for c in cs]),
                       ecc_seed=q([c['ecc_seed'] for c in cs]), mean_to_seed=q([c['mean_to_seed'] for c in cs]),
                       meandep=q([c['meandep'] for c in cs]), full=q([c['full'] for c in cs]),
                       two=q([c['two'] for c in cs]), max_knot_degree=max(c['max_knot_degree'] for c in cs),
                       FT_lower=q([(3 * n + 7 - c['closed']) / n for c in cs]))
            if pair:
                row.update(C_pair_randomend=q([c['C_pair_randomend'] for c in cs]),
                           C_pair_mindeg=q([c['C_pair_mindeg'] for c in cs]),
                           C_pair_touch=q([c['C_pair_touch'] for c in cs]), M_over_n=q([c['M'] / n for c in cs]),
                           C_pair_leastload=q([c['C_pair_leastload'] for c in cs]), deg_max=q([c['deg_max'] for c in cs]),
                           heavy_knot_age=q([c['C_pair_knot'] / n for c in cs]))
            per_n[str(n)] = row
        A['per_n'] = per_n
        # per tape: the least N_p/(n+1) from 400 on, the exponent of N_p, the largest charge constants from 400 on
        big = [n for n in ns if n >= 400]
        A['min_Np_over_n_from400'] = q([min(c['Np'] / (c['n'] + 1) for c in t['checkpoints'] if c['n'] >= 400) for t in tapes])
        A['Np_exponent_400_on'] = q([slope([c['n'] for c in t['checkpoints'] if c['n'] >= 400],
                                           [c['Np'] for c in t['checkpoints'] if c['n'] >= 400]) for t in tapes])
        A['max_C_named_from400'] = q([max(c['C_named'] for c in t['checkpoints'] if c['n'] >= 400) for t in tapes])
        A['max_R2_from400'] = q([max(c['R2'] for c in t['checkpoints'] if c['n'] >= 400) for t in tapes])
        A['max_Re_from400'] = q([max(c['Re'] for c in t['checkpoints'] if c['n'] >= 400) for t in tapes])
        A['exponent_C_named'] = mse([slope([c['n'] for c in t['checkpoints'] if c['n'] >= 400],
                                           [c['C_named'] for c in t['checkpoints'] if c['n'] >= 400]) for t in tapes])
        A['exponent_R2'] = mse([slope([c['n'] for c in t['checkpoints'] if c['n'] >= 400],
                                      [c['R2'] for c in t['checkpoints'] if c['n'] >= 400]) for t in tapes])
        A['exponent_Np_mse'] = mse([slope([c['n'] for c in t['checkpoints'] if c['n'] >= 400],
                                          [c['Np'] for c in t['checkpoints'] if c['n'] >= 400]) for t in tapes])
        if pair:
            for key in ('C_pair_randomend', 'C_pair_mindeg', 'C_pair_leastload', 'C_pair_touch'):
                A['exponent_' + key] = q([slope([c['n'] for c in t['checkpoints'] if c['n'] >= 400],
                                                [c[key] for c in t['checkpoints'] if c['n'] >= 400]) for t in tapes])
                A['exponent_' + key + '_mse'] = mse([slope([c['n'] for c in t['checkpoints'] if c['n'] >= 400],
                                                [c[key] for c in t['checkpoints'] if c['n'] >= 400]) for t in tapes])
                A['max_' + key + '_from400'] = q([max(c[key] for c in t['checkpoints'] if c['n'] >= 400) for t in tapes])
            A['heavy_knot_depth_over_hstar'] = {str(n): q([next(c['C_pair_knot_depth'] / c['maxdep'] for c in t['checkpoints'] if c['n'] == n)
                                                           for t in tapes]) for n in (1600, 6400, 25600) if n in ns}
            A['heavy_knot_age_over_n'] = {str(n): q([next(c['C_pair_knot'] / n for c in t['checkpoints'] if c['n'] == n)
                                                     for t in tapes]) for n in (1600, 6400, 25600) if n in ns}
        # depth against log n: increments per doubling of the arm means at 100 * 2^j
        dbl = [n for n in ns if n in [100 * 2 ** j for j in range(12)]]
        for key in ('maxdep', 'ecc_seed', 'mean_to_seed', 'meandep'):
            means = [float(np.mean([next(c[key] for c in t['checkpoints'] if c['n'] == n) for t in tapes])) for n in dbl]
            A[key + '_means'] = dict(zip([str(n) for n in dbl], [round(m, 3) for m in means]))
            A[key + '_increments'] = [round(means[i + 1] - means[i], 3) for i in range(len(means) - 1)]
        last = ns[-1]
        A['maxdep_over_ln_n_last'] = q([next(c['maxdep'] for c in t['checkpoints'] if c['n'] == last) / math.log(last)
                                        for t in tapes])
        A['ecc_over_ln_n_last'] = q([next(c['ecc_seed'] for c in t['checkpoints'] if c['n'] == last) / math.log(last)
                                     for t in tapes])
        # the lemma's realised bound (without log_theta Z*), theta = 2, against h*
        rb = []
        for t in tapes:
            b = realised_bound(t['checkpoints'], 'R2', 2.0)
            rb.append(b[last] - next(c['maxdep'] for c in t['checkpoints'] if c['n'] == last))
        A['realised_bound_minus_hstar_last'] = q(rb)
        A['realised_bound_last'] = q([realised_bound(t['checkpoints'], 'R2', 2.0)[last] for t in tapes])
        A['law_states'] = {k: q([t['law_states'][k] for t in tapes]) for k in tapes[0]['law_states']}
        cc = [(v['stored'], v['replay']) for t in tapes for v in t['colcheck'].values() if v['replay'] is not None]
        A['colcheck'] = dict(compared=len(cc), equal=sum(1 for a, b in cc if a == b))
        A['false_hits'] = int(sum(c['false_hits'] for t in tapes for c in t['checkpoints']))
        A['fallback_checkpoints'] = int(sum(1 for t in tapes for c in t['checkpoints'] if c.get('fallback')))
        A['seconds'] = q([t['seconds'] for t in tapes])
        S[arm] = A
    X = {}
    law = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'law', 'law_s*.json')))]
    if law:
        X['law_W0'] = dict(tapes=len(law), births=q([d['births'] for d in law]), stops=[d['stop'] for d in law if d['stop']],
                           last_state_lt2_full=q([max(d['states_with_fewer_than_two_full']) if d['states_with_fewer_than_two_full'] else 0 for d in law]),
                           n_states_lt2=q([d['n_states_lt2'] for d in law]),
                           lemmaB_beyond_stored=int(sum(d['lemmaB_states_beyond_stored'] for d in law)),
                           C=q([max(r['C'] for r in d['sizes'] if r['n'] >= 400) for d in law]),
                           full_over_n_last=q([d['sizes'][-1]['full'] / d['sizes'][-1]['n'] for d in law]),
                           maxdep_last=q([d['sizes'][-1]['maxdep'] for d in law]), ecc_last=q([d['sizes'][-1]['ecc_seed'] for d in law]))
    l57 = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'lemma57', 'blind_s*.json')))]
    if l57:
        X['lemma57_blind'] = {str(r['n']): q([next(s_['log2_bound'] for s_ in d['sizes'] if s_['n'] == r['n']) for d in l57])
                              for r in l57[0]['sizes']}
    zc = {}
    for kind in ('blind', 'F'):
        ds = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'zcheck', kind + '_s*.json')))]
        if ds:
            zc[kind] = {str(r['n']): dict(Z2_mean=round(float(np.mean([d['rows'][i]['Z2'] for d in ds])), 3),
                                          Z2_median=round(float(np.median([d['rows'][i]['Z2'] for d in ds])), 3),
                                          Z2_max=round(float(np.max([d['rows'][i]['Z2'] for d in ds])), 3),
                                          Ze_mean=round(float(np.mean([d['rows'][i]['Ze'] for d in ds])), 3))
                        for i, r in enumerate(ds[0]['rows'])}
    X['zcheck'] = zc
    ed = {}
    for D in (2, 3, 4, 5, 6, 8):
        ds = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'eden', f'grid{D}_s*.json')))]
        if not ds:
            continue
        nsz = [r['n'] for r in ds[0]['sizes']]
        k = [i for i, n in enumerate(nsz) if n >= 400]
        def m(key):
            return [float(np.mean([d['sizes'][i][key] for d in ds])) for i in range(len(nsz))]
        C, R, H = m('C'), m('R2'), m('hmax')
        ed[str(D)] = dict(tapes=len(ds), C_400=round(C[nsz.index(400)], 3), C_6400=round(C[nsz.index(6400)], 3),
                          C_25600=round(C[nsz.index(25600)], 3), R2_25600=round(R[nsz.index(25600)], 3),
                          h_25600=round(H[nsz.index(25600)], 2),
                          C_exponent=round(slope([nsz[i] for i in k], [C[i] for i in k]), 4),
                          R2_exponent=round(slope([nsz[i] for i in k], [R[i] for i in k]), 4),
                          h_exponent=round(slope([nsz[i] for i in k], [H[i] for i in k]), 4))
    X['eden'] = ed
    S['_extra'] = X
    json.dump(S, open(os.path.join(OUT, 'summary.json'), 'w'), indent=1)
    # report
    L = ['# HEIGHT-BOUND-20261218-001: measured tables (from summary.json)', '']
    L.append('## N_p / n (median over 16 tapes [min, max]) and the named-draw charge constant')
    L.append('')
    L.append('| Arm | births | 400 | 1,600 | 6,400 | 25,600 | least N_p/(n+1) from 400 (min over tapes) | exponent of N_p | largest C from 400 (max) | largest R2 from 400 (max) |')
    L.append('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
    for arm, A in S.items():
        if arm.startswith('_'):
            continue
        cells = []
        for n in ('400', '1600', '6400', '25600'):
            r = A['per_n'].get(n)
            cells.append(f"{r['Np_over_n']['median']:.3f} [{r['Np_over_n']['min']:.3f}, {r['Np_over_n']['max']:.3f}]" if r else '—')
        L.append(f"| {arm} | {A['births']} | " + ' | '.join(cells) +
                 f" | {A['min_Np_over_n_from400']['min']:.3f} | {A['Np_exponent_400_on']['median']:.4f} [{A['Np_exponent_400_on']['min']:.4f}, {A['Np_exponent_400_on']['max']:.4f}]"
                 f" | {A['max_C_named_from400']['max']:.3f} | {A['max_R2_from400']['max']:.3f} |")
    L.append('')
    L.append('## Pair draws: charge constants (median [min, max] over 16 tapes)')
    L.append('')
    L.append('| Arm | rule | 400 | 1,600 | 6,400 | 25,600 | exponent from 400 (16-tape mean [± 2 s.e.]) |')
    L.append('| --- | --- | --- | --- | --- | --- | --- |')
    for arm in ('FTpair', 'TFpair'):
        A = S.get(arm)
        if not A:
            continue
        for key, lab in (('C_pair_randomend', 'random end (the frozen rule)'), ('C_pair_mindeg', 'smaller degree (post hoc)'),
                         ('C_pair_leastload', 'least-touched holder (post hoc)'), ('C_pair_touch', 'touching share'),
                         ('R2', 'R, theta 2, random end (a check of the conclusion)')):
            cells = []
            for n in ('400', '1600', '6400', '25600'):
                r = A['per_n'].get(n)
                cells.append(f"{r[key]['median']:.2f} [{r[key]['min']:.2f}, {r[key]['max']:.2f}]" if r else '—')
            ex = A.get('exponent_' + key + '_mse') or A.get('exponent_' + key)
            L.append(f"| {arm} | {lab} | " + ' | '.join(cells) + (f" | {ex['mean']:.3f} [{ex['lo']:.3f}, {ex['hi']:.3f}] |" if ex and 'mean' in ex else ' | — |'))
    L.append('')
    L.append('## Charge-tree depth h* and holder steps from the seed (arm means at 100 * 2^j)')
    L.append('')
    L.append('| Arm | h* means | h* increments per doubling | largest steps from seed, means | increments | h*/ln n at the end | steps/ln n at the end | realised bound − h* at the end |')
    L.append('| --- | --- | --- | --- | --- | --- | --- | --- |')
    for arm, A in S.items():
        if arm.startswith('_'):
            continue
        L.append(f"| {arm} | {', '.join(str(v) for v in A['maxdep_means'].values())} | {', '.join(str(v) for v in A['maxdep_increments'])} | "
                 f"{', '.join(str(v) for v in A['ecc_seed_means'].values())} | {', '.join(str(v) for v in A['ecc_seed_increments'])} | "
                 f"{A['maxdep_over_ln_n_last']['median']:.3f} [{A['maxdep_over_ln_n_last']['min']:.3f}, {A['maxdep_over_ln_n_last']['max']:.3f}] | "
                 f"{A['ecc_over_ln_n_last']['median']:.3f} | {A['realised_bound_minus_hstar_last']['min']:.2f} |")
    L.append('')
    L.append('## States of the law\'s menu (blind tapes and others): births from states with no full knot, one full knot; least counts from 100 on')
    L.append('')
    L.append('| Arm | births from no full knot (max over tapes) | from one full knot (max) | least full knots from 100 (min) | least names held twice from 100 (min) |')
    L.append('| --- | --- | --- | --- | --- |')
    for arm, A in S.items():
        if arm.startswith('_'):
            continue
        ls = A['law_states']
        L.append(f"| {arm} | {ls['births_no_full']['max']:.0f} | {ls['births_one_full']['max']:.0f} | {ls['min_full_from_100']['min']:.0f} | {ls['min_two_from_100']['min']:.0f} |")
    L.append('')
    L.append('## Checks')
    L.append('')
    for arm, A in S.items():
        if arm.startswith('_'):
            continue
        L.append(f"- {arm}: N_p equal to THREE-FLIP's stored column at {A['colcheck']['equal']} of {A['colcheck']['compared']} comparisons; "
                 f"fingerprint false hits {A['false_hits']}; fallback checkpoints {A['fallback_checkpoints']}; seconds per tape {A['seconds']['median']}")
    L.append('')
    L.append('## Extra (law samples, Lemma 5.7 on blind tapes, the martingale check, Eden controls)')
    L.append('')
    L.append('```')
    L.append(json.dumps(X, indent=1))
    L.append('```')
    open(os.path.join(OUT, 'report.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
