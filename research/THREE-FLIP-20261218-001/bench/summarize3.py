"""THREE-FLIP-20261218-001: read the frozen runs and apply the preregistered rules.

usage: python -B summarize3.py OUTDIR SUMMARY.json
OUTDIR holds grow/<label>_s<seed>.json, grid/grid<D>_s<seed>.json and rule/rule_s<seed>.json.

Per tape (preregistration, "The stop and the readings"):
  beta  = least-squares slope of log2(increment) on the doubling index j over j = 1..5 (100 -> 200 dropped as transient);
          if some increment j = 1..5 is <= 0: flat iff mean(D4, D5) < 1.3 * mean(D1, D2) (fallback);
  flat  = beta < 0.095 (= log2(1.3) / 4, the brief's line at D = 10.6); rising otherwise;
  u(R)  = 1 - (largest group) / (knots left after removing the seed's R-ball);
  several = at 6,400: >= 2 large groups at R = 2 and at R = 3, and u(3) at 6,400 >= u(3) at 1,600 / 2, and (if the tape
            reached 25,600) >= 2 large groups at R = 2 and at R = 3 at 25,600;
  one   = exactly one large group at R = 2 and at R = 3 at 6,400;  mixed otherwise.
The brief's original rho = (D4 + D5) / (D0 + D1) < 1.3 is reported beside it.
"""
import sys, os, json, math, glob, random, gzip
from statistics import median, mean

SIZES = [100 * 2 ** j for j in range(7)]          # the stop's sizes, to 6,400
EXT = [12800, 25600]
BETA = math.log2(1.3) / 4
NEED = 13


def load(path):
    """Read a tape's JSON, or its gzipped copy (the tapes were gzipped after the runs to save space)."""
    for p, opener in ((path, open), (path + '.gz', gzip.open)):
        if os.path.exists(p):
            with opener(p, 'rt') as f:
                return json.load(f)
    return None


def incr(meas, sizes):
    m = [meas[str(n)]['mean_apart'] for n in sizes if str(n) in meas]
    return m, [m[i + 1] - m[i] for i in range(len(m) - 1)]


def slope(vals, j0):
    pts = [(j0 + i, math.log2(v)) for i, v in enumerate(vals)]
    xs, ys = zip(*pts)
    mx, my = mean(xs), mean(ys)
    return sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x in xs)


def beta_flat(inc):
    """(beta or None, flat, used_fallback) from the six increments to 6,400."""
    sub = inc[1:6]
    if all(v > 0 for v in sub):
        b = slope(sub, 1)
        return b, b < BETA, False
    return None, (inc[4] + inc[5]) / 2 < 1.3 * (inc[1] + inc[2]) / 2, True


def u_share(g, R, K):
    left = K - g[R]['removed']
    top = g[R]['top'][0] if g[R]['top'] else 0
    return 1 - top / left if left > 0 else None


def tape_graph(meas):
    out = {}
    m, inc = incr(meas, SIZES)
    out['mean_apart'] = m
    out['incr'] = [round(v, 4) for v in inc]
    out['rho'] = round((inc[4] + inc[5]) / (inc[0] + inc[1]), 4)
    out['rho_flat'] = out['rho'] < 1.3
    b, flat, fb = beta_flat(inc)
    out['beta'] = round(b, 4) if b is not None else None
    out['flat'] = flat
    out['beta_fallback'] = fb
    me, ince = incr(meas, SIZES + EXT)
    if len(ince) == 8:
        out['incr_ext'] = [round(v, 4) for v in ince]
        out['beta_ext'] = round(slope(ince[1:], 1), 4) if all(v > 0 for v in ince[1:]) else None
        out['rho_ext'] = round((ince[6] + ince[7]) / (ince[0] + ince[1]), 4)
    # groups
    u = {}
    for n in SIZES + EXT:
        if str(n) in meas:
            g, K = meas[str(n)]['groups'], meas[str(n)]['K']
            u[str(n)] = {R: (round(u_share(g, R, K), 4) if u_share(g, R, K) is not None else None) for R in ('2', '3')}
    out['u'] = u
    sec = {}
    for n in SIZES + EXT:
        if str(n) in meas:
            K = meas[str(n)]['K']
            sec[str(n)] = {R: round((meas[str(n)]['groups'][R]['top'][1] if len(meas[str(n)]['groups'][R]['top']) > 1 else 0) / K, 4)
                           for R in ('2', '3')}
    out['second_share'] = sec
    g6 = meas['6400']['groups']
    out['groups'] = {R: dict(large=g6[R]['large'], removed=g6[R]['removed'], top=g6[R]['top'][:4]) for R in g6}
    cnt6 = g6['2']['large'] >= 2 and g6['3']['large'] >= 2
    persist = (u['6400']['3'] is not None and u['1600']['3'] is not None and u['6400']['3'] >= 0.5 * u['1600']['3'])
    ext_ok = True
    if '25600' in meas:
        g25 = meas['25600']['groups']
        ext_ok = g25['2']['large'] >= 2 and g25['3']['large'] >= 2
        out['groups_25600'] = {R: dict(large=g25[R]['large'], removed=g25[R]['removed'], top=g25[R]['top'][:4]) for R in g25}
    out['several_parts'] = dict(count_6400=cnt6, u3_persists=persist, count_25600=ext_ok)
    if cnt6 and persist and ext_ok:
        out['gclass'] = 'several'
    elif g6['2']['large'] == 1 and g6['3']['large'] == 1:
        out['gclass'] = 'one'
    else:
        out['gclass'] = 'mixed'
    out['gclass_count_only'] = 'several' if cnt6 else ('one' if (g6['2']['large'] == 1 and g6['3']['large'] == 1) else 'mixed')
    # ball ratios (reported, not decision cells)
    rr = {n: meas[str(n)]['ratios'][:5] for n in (1600, 3200, 6400, 12800, 25600) if str(n) in meas}
    out['ratios'] = rr
    out['agree_tight'] = [abs(rr[6400][i] / rr[3200][i] - 1) <= 0.02 and abs(rr[3200][i] / rr[1600][i] - 1) <= 0.05
                          for i in range(5)]
    out['D_r_6400'] = [round(math.log(rr[6400][i]) / math.log(1 + 1 / (i + 1)), 3) for i in range(5)]
    tsw = {n: meas[str(n)].get('to_seed_by_birth_window') for n in SIZES + EXT if str(n) in meas}
    out['to_seed_half_minus_quarter'] = {n: (round(v['half'] - v['quarter'], 4) if v and 'quarter' in v else None)
                                         for n, v in tsw.items()}
    out['mean_to_seed'] = {n: meas[str(n)]['mean_to_seed'] for n in SIZES + EXT if str(n) in meas}
    out['columns'] = {n: meas[str(n)].get('columns') for n in (400, 1600, 6400) if str(n) in meas and meas[str(n)].get('columns')}
    return out


def tape_births(rec):
    n = len(rec['x'])
    out = {}
    d = rec['d']
    out['short'] = round(sum(1 for v in d if v in (1, 2)) / n, 4)
    out['short_6400'] = round(sum(1 for v in d[:6400] if v in (1, 2)) / min(n, 6400), 4)
    out['short_100'] = round(sum(1 for v in d[:100] if v in (1, 2)) / 100, 4)
    pos = [v for v in d[:6400] if v >= 1]
    out['short_of_pos_6400'] = round(sum(1 for v in pos if v in (1, 2)) / len(pos), 4) if pos else None
    out['d_hist_6400'] = {str(v): sum(1 for w in d[:6400] if w == v) for v in sorted(set(d[:6400]))}
    win = {}
    for hi in SIZES + EXT:
        lo = hi // 2
        if hi > n:
            break
        idx = range(lo, hi)        # index i is birth i + 1
        L = len(idx)
        old = sum((rec['ox'][i] < (i + 1) / 2) + (rec['oy'][i] < (i + 1) / 2) for i in idx) / (2 * L)
        oldest = sum(min(rec['ox'][i], rec['oy'][i]) < (i + 1) / 2 for i in idx) / L
        newest = sum((rec['nx'][i] < (i + 1) / 2) + (rec['ny'][i] < (i + 1) / 2) for i in idx) / (2 * L)
        win[str(hi)] = dict(older_half=round(old, 4), oldest_origin_older_half=round(oldest, 4),
                            newest_holder_older_half=round(newest, 4),
                            short=round(sum(1 for i in idx if d[i] in (1, 2)) / L, 4),
                            T_share=round(sum(1 for i in idx if rec['src'][i] == 'T') / L, 4))
    out['windows'] = win
    sp, same, cl = rec['spent'], rec['same'], rec['closed']
    m = min(n, 6400)
    out['c_effect_6400'] = {'+1': sum(1 for v in sp[:m] if v == 0),
                            '0': sum(1 for i in range(m) if sp[i] == 1 or (sp[i] == 2 and same[i])),
                            '-1': sum(1 for i in range(m) if sp[i] == 2 and not same[i])}
    out['births_with_old_merge_6400'] = sum(1 for v in rec['merges_old'][:m] if v)
    out['closed_by_route_6400'] = {'both spent, classes differ': sum(cl[i] for i in range(m) if sp[i] == 2 and not same[i]),
                                   'one spent, classes equal': sum(cl[i] for i in range(m) if sp[i] == 1 and same[i]),
                                   'other': sum(cl[i] for i in range(m) if not ((sp[i] == 2 and not same[i]) or (sp[i] == 1 and same[i])))}
    out['src_6400'] = {'F': sum(1 for s in rec['src'][:m] if s == 'F'), 'T': sum(1 for s in rec['src'][:m] if s == 'T'),
                       'B': sum(1 for s in rec['src'][:m] if s == 'B')}
    out['zero_taken_6400'] = sum(rec['zero_taken'][:m])
    out['fallback'] = sum(rec['fallback'])
    return out


def check_totals(ch):
    bad = ch['neither_bad'] + ch['one_bad'] + ch['both_diff_bad'] + ch['both_same_bad'] + ch['old_merge_outside_both_diff']
    bad += (ch['one_dc0'] - ch['one_fresh_join_a']) + (ch['one_dc0'] - ch['one_y_join_ab'])
    bad += ch['T_neither'] - ch['T_neither_triple']
    bad += ch.get('merge_pairs_bad', 0)
    return bad


def boot_beta(tapes, B=10000, seed=0):
    """beta of the arm-mean increments (j = 1..5) and a tape-bootstrap 95% interval."""
    rng = random.Random(seed)
    incs = [t['incr'] for t in tapes]

    def b_of(sample):
        mi = [mean(s[j] for s in sample) for j in range(6)]
        if any(v <= 0 for v in mi[1:6]):
            return None
        return slope(mi[1:6], 1)
    b0 = b_of(incs)
    bs = []
    for _ in range(B):
        smp = [incs[rng._randbelow(len(incs))] for _ in incs]
        v = b_of(smp)
        if v is not None:
            bs.append(v)
    bs.sort()
    return (round(b0, 4) if b0 is not None else None), [round(bs[int(0.025 * len(bs))], 4), round(bs[int(0.975 * len(bs)) - 1], 4)]


def cells(tapes):
    return dict(flat=sum(1 for t in tapes if t['flat']), rising=sum(1 for t in tapes if not t['flat']),
                several=sum(1 for t in tapes if t['gclass'] == 'several'), one=sum(1 for t in tapes if t['gclass'] == 'one'),
                mixed=sum(1 for t in tapes if t['gclass'] == 'mixed'),
                rho_flat=sum(1 for t in tapes if t['rho_flat']),
                several_count_only=sum(1 for t in tapes if t['gclass_count_only'] == 'several'))


def arm_summary(outdir, label, seeds=range(1, 17)):
    tapes = []
    for s in seeds:
        d = load(os.path.join(outdir, 'grow', f'{label}_s{s}.json'))
        if d is None or '6400' not in d['measures']:
            continue
        t = dict(seed=s, births=d['births'], fallback_F=d['fallback_F'], seconds=d['total_seconds'])
        t.update(tape_graph(d['measures']))
        t.update(tape_births(d['rec']))
        t['lemma_T1_violations'] = check_totals(d['checks'])
        t['checks'] = d['checks']
        m6 = d['measures']['6400']
        t['own_by_decile_6400'] = m6['own_by_decile']
        t['own_older_half_6400'] = m6['own_older_half_share']
        t['zero_names_6400'] = m6['zero_names']
        t['zero_older_half_6400'] = m6.get('zero_names_older_half')
        t['c_6400'] = m6['c']
        t['classes_6400'] = m6['classes']
        t['L_6400'] = m6['L']
        tapes.append(t)
    if not tapes:
        return None
    a = dict(label=label, n_tapes=len(tapes), tapes=tapes)
    a.update(cells(tapes))
    bl = [t['beta'] for t in tapes if t['beta'] is not None]
    a['beta_median'] = round(median(bl), 4) if bl else None
    a['beta_range'] = [min(bl), max(bl)] if bl else None
    a['beta_fallbacks'] = sum(1 for t in tapes if t['beta_fallback'])
    a['beta_pooled'], a['beta_pooled_ci95'] = boot_beta(tapes)
    a['rho_median'] = round(median(t['rho'] for t in tapes), 4)
    a['rho_range'] = [min(t['rho'] for t in tapes), max(t['rho'] for t in tapes)]
    a['mean_apart_mean'] = [round(mean(t['mean_apart'][i] for t in tapes), 4) for i in range(len(SIZES))]
    a['incr_mean'] = [round(mean(t['incr'][i] for t in tapes), 4) for i in range(6)]
    if all('incr_ext' in t for t in tapes):
        a['incr_ext_mean'] = [round(mean(t['incr_ext'][i] for t in tapes), 4) for i in range(8)]
        be = [t['beta_ext'] for t in tapes if t['beta_ext'] is not None]
        a['beta_ext_median'] = round(median(be), 4) if be else None
        a['beta_ext_flat'] = sum(1 for v in be if v < BETA)
        a['groups_25600_large'] = [(t['groups_25600']['2']['large'], t['groups_25600']['3']['large']) for t in tapes]
    a['several_parts'] = {k: sum(1 for t in tapes if t['several_parts'][k]) for k in ('count_6400', 'u3_persists', 'count_25600')}
    a['large_6400'] = [(t['groups']['2']['large'], t['groups']['3']['large']) for t in tapes]
    a['removed_6400'] = [(t['groups']['2']['removed'], t['groups']['3']['removed']) for t in tapes]
    a['u_mean'] = {n: {R: round(mean(t['u'][n][R] for t in tapes if t['u'][n][R] is not None), 4) for R in ('2', '3')}
                   for n in [str(s) for s in SIZES + EXT] if all(n in t['u'] for t in tapes)}
    a['second_share_mean'] = {n: {R: round(mean(t['second_share'][n][R] for t in tapes), 4) for R in ('2', '3')}
                              for n in [str(s) for s in SIZES + EXT] if all(n in t['second_share'] for t in tapes)}
    a['lemma_T1_violations'] = sum(t['lemma_T1_violations'] for t in tapes)
    a['merge_pairs_checked'] = sum(t['checks'].get('merge_pairs_checked', 0) for t in tapes)
    a['ratios_mean'] = {str(n): [round(mean(t['ratios'][n][i] for t in tapes), 4) for i in range(5)]
                        for n in (1600, 3200, 6400, 12800, 25600) if all(n in t['ratios'] for t in tapes)}
    a['agree_tight_count'] = [sum(1 for t in tapes if t['agree_tight'][i]) for i in range(5)]
    a['D_r_6400_mean'] = [round(mean(t['D_r_6400'][i] for t in tapes), 3) for i in range(5)]
    wins = list(tapes[0]['windows'].keys())
    for key in ('older_half', 'oldest_origin_older_half', 'newest_holder_older_half', 'T_share', 'short'):
        a[key + '_mean'] = {w: round(mean(t['windows'][w][key] for t in tapes if w in t['windows']), 4) for w in wins}
    w4 = [w for w in wins if 400 <= int(w) <= 6400]
    a['older_half_min_400_6400'] = min(t['windows'][w]['older_half'] for t in tapes for w in w4)
    a['older_half_tapes_all_ge_040'] = sum(1 for t in tapes if all(t['windows'][w]['older_half'] >= 0.40 for w in w4))
    a['to_seed_half_minus_quarter_mean'] = {n: round(mean(t['to_seed_half_minus_quarter'][n] for t in tapes), 4)
                                            for n in tapes[0]['to_seed_half_minus_quarter']
                                            if all(t['to_seed_half_minus_quarter'].get(n) is not None for t in tapes)}
    a['mean_to_seed_mean'] = {n: round(mean(t['mean_to_seed'][n] for t in tapes), 4) for n in tapes[0]['mean_to_seed']
                              if all(n in t['mean_to_seed'] for t in tapes)}
    a['own_older_half_mean'] = round(mean(t['own_older_half_6400'] for t in tapes), 4)
    a['own_by_decile_mean'] = [round(mean(t['own_by_decile_6400'][q] for t in tapes), 3) for q in range(10)]
    a['own_by_decile_hand'] = [round(6 * ((q + 0.5) / 10) ** 0.4, 3) for q in range(10)]
    a['zero_names_6400'] = [t['zero_names_6400'] for t in tapes]
    a['zero_older_half_6400'] = [t['zero_older_half_6400'] for t in tapes]
    if tapes[0]['columns']:
        a['columns_sum'] = {n: [[sum(t['columns'][n][q][c] for t in tapes) for c in range(3)] for q in range(10)]
                            for n in tapes[0]['columns']}
    a['short_mean_6400'] = round(mean(t['short_6400'] for t in tapes), 4)
    a['short_range_6400'] = [min(t['short_6400'] for t in tapes), max(t['short_6400'] for t in tapes)]
    sp = [t['short_of_pos_6400'] for t in tapes if t['short_of_pos_6400'] is not None]
    a['short_of_pos_range_6400'] = [min(sp), max(sp)] if sp else None
    a['c_effect_6400_total'] = {k: sum(t['c_effect_6400'][k] for t in tapes) for k in ('+1', '0', '-1')}
    a['births_with_old_merge_6400'] = sum(t['births_with_old_merge_6400'] for t in tapes)
    a['closed_by_route_6400'] = {k: sum(t['closed_by_route_6400'][k] for t in tapes) for k in tapes[0]['closed_by_route_6400']}
    a['src_6400'] = {k: sum(t['src_6400'][k] for t in tapes) for k in ('F', 'T', 'B')}
    a['fallback_total'] = sum(t['fallback_F'] for t in tapes)
    a['c_6400_mean'] = round(mean(t['c_6400'] for t in tapes), 1)
    a['classes_6400_mean'] = round(mean(t['classes_6400'] for t in tapes), 1)
    a['seconds_max'] = max(t['seconds'] for t in tapes)
    return a


def grid_summary(outdir, D):
    tapes = []
    for s in range(1, 17):
        d = load(os.path.join(outdir, 'grid', f'grid{D}_s{s}.json'))
        if d is None:
            continue
        t = dict(seed=s)
        t.update(tape_graph(d['measures']))
        tapes.append(t)
    if not tapes:
        return None
    a = dict(label=f'grid{D}', n_tapes=len(tapes), tapes=tapes)
    a.update(cells(tapes))
    bl = [t['beta'] for t in tapes if t['beta'] is not None]
    a['beta_median'] = round(median(bl), 4)
    a['beta_range'] = [min(bl), max(bl)]
    a['beta_pooled'], a['beta_pooled_ci95'] = boot_beta(tapes)
    a['rho_median'] = round(median(t['rho'] for t in tapes), 4)
    a['mean_apart_mean'] = [round(mean(t['mean_apart'][i] for t in tapes), 4) for i in range(len(SIZES))]
    a['incr_mean'] = [round(mean(t['incr'][i] for t in tapes), 4) for i in range(6)]
    if all('incr_ext' in t for t in tapes):
        a['incr_ext_mean'] = [round(mean(t['incr_ext'][i] for t in tapes), 4) for i in range(8)]
    a['u_mean'] = {n: {R: round(mean(t['u'][n][R] for t in tapes if t['u'][n][R] is not None), 4) for R in ('2', '3')}
                   for n in [str(s) for s in SIZES + EXT] if all(n in t['u'] for t in tapes)}
    a['ratios_mean'] = {str(n): [round(mean(t['ratios'][n][i] for t in tapes), 4) for i in range(5)]
                        for n in (1600, 3200, 6400, 12800, 25600) if all(n in t['ratios'] for t in tapes)}
    a['D_r_6400_mean'] = [round(mean(t['D_r_6400'][i] for t in tapes), 3) for i in range(5)]
    if all('beta_ext' in t for t in tapes):
        be = [t['beta_ext'] for t in tapes if t['beta_ext'] is not None]
        a['beta_ext_median'] = round(median(be), 4) if be else None
    return a


def short_vs_blind(arm, blind):
    bmap = {t['seed']: t for t in blind['tapes']}
    return dict(above_6400=sum(1 for t in arm['tapes'] if t['seed'] in bmap and t['short_6400'] > bmap[t['seed']]['short_6400']),
                above_first100=sum(1 for t in arm['tapes'] if t['seed'] in bmap and t['short_100'] > bmap[t['seed']]['short_100']),
                n=len(arm['tapes']))


def arm_cell(a):
    if a is None:
        return None
    if a['flat'] >= NEED and a['several'] >= NEED:
        return 'flat, several groups'
    if a['flat'] >= NEED and a['one'] >= NEED:
        return 'flat, one group'
    if a['rising'] >= NEED and a['one'] >= NEED:
        return 'rising, one group'
    if a['flat'] >= NEED:
        return 'flat, groups undecided'
    if a['rising'] >= NEED:
        return 'rising, groups not one'
    return 'undecided'


def main():
    outdir, dst = sys.argv[1], sys.argv[2]
    S = {}
    for lab in ('FT', 'TF', 'F', 'blind', 'FTw', 'TFw', 'FTpair', 'TFpair', 'FTcap4', 'TFcap4', 'FTn', 'TnF'):
        a = arm_summary(outdir, lab)
        if a is not None:
            S[lab] = a
    for D in (2, 3, 4, 5):
        g = grid_summary(outdir, D)
        if g is not None:
            S[f'grid{D}'] = g
    if 'blind' in S:
        S['short_vs_blind'] = {lab: short_vs_blind(S[lab], S['blind']) for lab in list(S)
                               if lab != 'blind' and isinstance(S[lab], dict) and 'tapes' in S[lab] and not lab.startswith('grid')}
    rules = {}
    for p in sorted(glob.glob(os.path.join(outdir, 'rule', 'rule_s*.json'))):
        rules[os.path.basename(p)] = json.load(open(p))
    S['rule_check'] = rules
    V = {lab: arm_cell(S.get(lab)) for lab in S if isinstance(S[lab], dict) and 'n_tapes' in S[lab]}
    if all(k in S for k in ('FT', 'TF', 'F', 'blind', 'grid2', 'grid3', 'grid4')):
        V['calibrated'] = (S['F']['flat'] >= NEED and S['F']['several'] >= NEED and
                           all(S[g]['rising'] == 16 and S[g]['one'] == 16 for g in ('grid2', 'grid3', 'grid4')))
        ft, tf = S['FT'], S['TF']
        both_flat = ft['flat'] >= NEED and tf['flat'] >= NEED
        V['STOP'] = both_flat and ft['several'] >= NEED and tf['several'] >= NEED
        V['hyperbolic_reading'] = both_flat and (ft['one'] >= NEED or tf['one'] >= NEED)
        V['positive'] = ((ft['rising'] >= NEED and ft['one'] >= NEED) or (tf['rising'] >= NEED and tf['one'] >= NEED))
        V['no_fixed_D_ends_undecided'] = both_flat and not V['STOP'] and not V['hyperbolic_reading']
        V['brief_rho_rule'] = dict(FT_flat=ft['rho_flat'], TF_flat=tf['rho_flat'])
    S['verdicts'] = V
    json.dump(S, open(dst, 'w'), indent=1)
    for lab, a in S.items():
        if isinstance(a, dict) and 'n_tapes' in a:
            print(lab, {k: a.get(k) for k in ('n_tapes', 'flat', 'rising', 'several', 'one', 'mixed', 'beta_median',
                                              'beta_pooled', 'beta_pooled_ci95', 'rho_median', 'rho_flat',
                                              'beta_ext_median', 'lemma_T1_violations')})
    print('verdicts', json.dumps(V))


if __name__ == '__main__':
    main()
