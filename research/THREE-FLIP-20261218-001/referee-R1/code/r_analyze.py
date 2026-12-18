"""Referee R1: analysis of my own tapes and controls, and comparison with the study's raw tapes and summary.json.

Reads out/tapes/<ARM>_s<seed>.json (mine), out/eden/*.json (mine), ../bench/out/grow/*.json.gz and grid/*.json.gz
(the study's raw outputs, read as data only) and ../bench/out/summary.json.
usage: python -B r_analyze.py OUT.json
"""
import sys, os, json, gzip, math, random, glob
from statistics import mean, median
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.join(HERE, '..')
BENCH = os.path.join(R1, '..', 'bench', 'out')
SIZES = [100 * 2 ** j for j in range(7)]
EXT = [12800, 25600]
LINE = math.log2(1.3) / 4


def load(p):
    if p.endswith('.gz'):
        with gzip.open(p, 'rt') as f:
            return json.load(f)
    with open(p) as f:
        return json.load(f)


def slope(vals, j0=1):
    xs = np.arange(j0, j0 + len(vals), dtype=float)
    ys = np.log2(np.array(vals, dtype=float))
    xm, ym = xs.mean(), ys.mean()
    return float(((xs - xm) * (ys - ym)).sum() / ((xs - xm) ** 2).sum())


def tape_cells(meas):
    m = [meas[str(n)]['mean_apart'] for n in SIZES]
    inc = [m[i + 1] - m[i] for i in range(6)]
    sub = inc[1:6]
    if all(v > 0 for v in sub):
        b = slope(sub)
        flat = b < LINE
        fb = False
    else:
        b = None
        flat = (inc[4] + inc[5]) / 2 < 1.3 * (inc[1] + inc[2]) / 2
        fb = True
    out = dict(mean_apart=m, incr=inc, beta=b, flat=flat, fallback=fb, rho=(inc[4] + inc[5]) / (inc[0] + inc[1]))
    if all(str(n) in meas for n in EXT):
        me = m + [meas[str(n)]['mean_apart'] for n in EXT]
        ie = [me[i + 1] - me[i] for i in range(8)]
        out['incr_ext'] = ie
        out['beta_ext'] = slope(ie[1:]) if all(v > 0 for v in ie[1:]) else None
    # groups

    def large(n, R):
        return meas[str(n)]['groups'][R]['large']

    def u(n, R):
        g = meas[str(n)]['groups'][R]
        K = meas[str(n)]['K']
        left = K - g['removed']
        return 1 - g['top'][0] / left if left and g['top'] else None
    cnt6 = large(6400, '2') >= 2 and large(6400, '3') >= 2
    u16, u64 = u(1600, '3'), u(6400, '3')
    persist = u16 is not None and u64 is not None and u64 >= 0.5 * u16
    ext = True
    if '25600' in meas:
        ext = large(25600, '2') >= 2 and large(25600, '3') >= 2
    if cnt6 and persist and ext:
        g = 'several'
    elif large(6400, '2') == 1 and large(6400, '3') == 1:
        g = 'one'
    else:
        g = 'mixed'
    out.update(gclass=g, parts=dict(count6400=cnt6, persist=persist, count25600=ext),
               u={str(n): {R: u(n, R) for R in ('2', '3')} for n in SIZES + EXT if str(n) in meas},
               max_apart=[meas[str(n)]['max_apart'] for n in SIZES + EXT if str(n) in meas],
               to_seed=[meas[str(n)]['mean_to_seed'] for n in SIZES + EXT if str(n) in meas],
               ratios={str(n): meas[str(n)]['ratios'][:5] for n in (1600, 6400, 25600) if str(n) in meas})
    return out


def pooled(incs, B=10000, study_protocol=True):
    def b_of(sample):
        mi = [mean(s[j] for s in sample) for j in range(6)]
        return slope(mi[1:6]) if all(v > 0 for v in mi[1:6]) else None
    b0 = b_of(incs)
    bs = []
    if study_protocol:
        rng = random.Random(0)
        for _ in range(B):
            v = b_of([incs[rng._randbelow(len(incs))] for _ in incs])
            if v is not None:
                bs.append(v)
        bs.sort()
        ci = [bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]]
    else:
        g = np.random.default_rng(12345)
        arr = np.array([i[:6] for i in incs])
        for _ in range(B):
            idx = g.integers(len(incs), size=len(incs))
            mi = arr[idx].mean(axis=0)
            if (mi[1:6] > 0).all():
                bs.append(slope(list(mi[1:6])))
        ci = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    return b0, ci


def pooled_ext(incs_ext, B=4000):
    """Pooled beta over j = 1..7 with a tape bootstrap (numpy)."""
    arr = np.array(incs_ext)
    b0 = slope(list(arr.mean(axis=0)[1:8]))
    g = np.random.default_rng(54321)
    bs = []
    for _ in range(B):
        mi = arr[g.integers(len(arr), size=len(arr))].mean(axis=0)
        if (mi[1:8] > 0).all():
            bs.append(slope(list(mi[1:8])))
    return b0, [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def older_half(rec, lo, hi):
    """Shares over births k in (lo, hi] (index i = k - 1), by several readings of 'the older half hosts'."""
    o = nw = sp = own_n = own_o = two_n = two_o = two_new = 0
    oldest = 0
    L = 0
    for i in range(lo, hi):
        k = i + 1
        half = k / 2
        L += 1
        oldest += min(rec['ox'][i], rec['oy'][i]) < half
        for ok, nk, hk in ((rec['ox'][i], rec['nx'][i], rec['hx'][i]), (rec['oy'][i], rec['ny'][i], rec['hy'][i])):
            o += ok < half
            nw += nk < half
            sp += ((ok < half) + (nk < half)) / 2 if hk == 2 else (ok < half)
            if hk == 1:
                own_n += 1
                own_o += ok < half
            else:
                two_n += 1
                two_o += ok < half
                two_new += nk < half
    return dict(origin=o / (2 * L), newest_holder=nw / (2 * L), split_over_holders=sp / (2 * L),
                own_taken_share=own_n / (2 * L), origin_among_own_taken=own_o / max(1, own_n),
                origin_among_two_holder_taken=two_o / max(1, two_n), newest_among_two_holder_taken=two_new / max(1, two_n),
                oldest_origin=oldest / L)


def main():
    out = {}
    summ = load(os.path.join(BENCH, 'summary.json'))
    # ------------------------------------------------------------------ replayed tapes
    for arm in ('FT', 'TF', 'F', 'blind'):
        rows = []
        for p in sorted(glob.glob(os.path.join(R1, 'out', 'tapes', f'{arm}_s*.json*'))):
            mine = load(p)
            seed = mine['seed']
            st = load(os.path.join(BENCH, 'grow', f'{arm}_s{seed}.json.gz'))
            nb = mine['births']
            same_rec = all(mine['rec'][k] == st['rec'][k][:nb] for k in ('x', 'y', 'd', 'src', 'ox', 'oy', 'nx', 'ny', 'hx', 'hy', 'spent'))
            mism = []
            for n, mm in mine['measures'].items():
                sm = st['measures'].get(n)
                if sm is None:
                    continue
                for key in ('mean_apart', 'mean_to_seed'):
                    if abs(mm[key] - sm[key]) > 6e-5:
                        mism.append((n, key, mm[key], sm[key]))
                if mm['max_apart'] != sm['max_apart']:
                    mism.append((n, 'max_apart'))
                for R in ('2', '3'):
                    if mm['groups'][R]['large'] != sm['groups'][R]['large'] or mm['groups'][R]['top'] != sm['groups'][R]['top'] \
                            or mm['groups'][R]['removed'] != sm['groups'][R]['removed']:
                        mism.append((n, 'groups', R))
                if any(abs(a - b) > 6e-5 for a, b in zip(mm['ratios'][:5], sm['ratios'][:5])):
                    mism.append((n, 'ratios'))
                if abs(mm['own_older_half'] - sm['own_older_half_share']) > 6e-5 or mm['c'] != sm['c']:
                    mism.append((n, 'own/c'))
            cells = tape_cells(mine['measures'])
            stt = next(t for t in summ[arm]['tapes'] if t['seed'] == seed)
            agree = dict(beta=(cells['beta'] is None and stt['beta'] is None) or
                         (cells['beta'] is not None and stt['beta'] is not None and abs(cells['beta'] - stt['beta']) < 1e-3),
                         flat=cells['flat'] == stt['flat'], gclass=cells['gclass'] == stt['gclass'])
            oh = {str(n): older_half(mine['rec'], n // 2, n) for n in SIZES + EXT if n <= nb}
            rows.append(dict(seed=seed, births=nb, same_rec=same_rec, measure_mismatches=mism, T1=mine['T1'],
                             scratch_ok=all(s['same_partition'] and s['rank_same'] for s in mine['scratch']),
                             scratch_n=len(mine['scratch']), cells=cells, agree_summary=agree, older=oh,
                             fallback=mine['fallback']))
        if not rows:
            continue
        A = dict(n=len(rows), all_rec_same=all(r['same_rec'] for r in rows),
                 measure_mismatch_tapes=sum(1 for r in rows if r['measure_mismatches']),
                 summary_agree=all(all(r['agree_summary'].values()) for r in rows),
                 T1_bad=sum(sum(v for k, v in r['T1'].items() if k.startswith('bad')) for r in rows),
                 T1_case3=sum(r['T1']['case3_diff'] for r in rows), T1_merges=sum(r['T1']['merges_total'] for r in rows),
                 scratch_ok=all(r['scratch_ok'] for r in rows), scratch_states=sum(r['scratch_n'] for r in rows),
                 flat=sum(1 for r in rows if r['cells']['flat']),
                 several=sum(1 for r in rows if r['cells']['gclass'] == 'several'),
                 one=sum(1 for r in rows if r['cells']['gclass'] == 'one'),
                 mixed=sum(1 for r in rows if r['cells']['gclass'] == 'mixed'),
                 beta_fallbacks=sum(1 for r in rows if r['cells']['fallback']))
        incs = [r['cells']['incr'] for r in rows]
        if len(rows) == 16:
            A['pooled_beta_study_bootstrap'] = pooled(incs)
            A['pooled_beta_numpy_bootstrap'] = pooled(incs, study_protocol=False)
        if all('incr_ext' in r['cells'] for r in rows):
            A['pooled_beta_ext'] = pooled_ext([r['cells']['incr_ext'] for r in rows])
            A['beta_ext_flat'] = sum(1 for r in rows if r['cells']['beta_ext'] is not None and r['cells']['beta_ext'] < LINE)
            A['incr_ext_mean'] = list(np.mean([r['cells']['incr_ext'] for r in rows], axis=0))
            me = np.array([r['cells']['max_apart'] for r in rows], dtype=float).mean(axis=0)
            A['max_apart_mean'] = list(me)
            A['max_apart_incr'] = list(np.diff(me))
            A['to_seed_incr'] = list(np.diff(np.array([r['cells']['to_seed'] for r in rows]).mean(axis=0)))
        A['incr_mean'] = list(np.mean(incs, axis=0))
        A['older_mean'] = {n: {k: mean(r['older'][n][k] for r in rows) for k in rows[0]['older']['6400']}
                           for n in rows[0]['older']}
        A['tapes'] = rows
        out[arm] = A
        print(arm, {k: v for k, v in A.items() if k not in ('tapes', 'older_mean')}, flush=True)
    # ------------------------------------------------------------------ Eden controls
    eden = {}
    for p in sorted(glob.glob(os.path.join(R1, 'out', 'eden', '*.json*'))):
        d = load(p)
        tag = os.path.basename(p).split('.json')[0]
        eden[tag] = d
    comp = {}
    for tag, d in eden.items():
        if tag.startswith('study_'):
            D, seed = d['D'], d['seed']
            st = load(os.path.join(BENCH, 'grid', f'grid{D}_s{seed}.json.gz'))
            ok = True
            for n in d['measures']:
                mm, sm = d['measures'][n], st['measures'][n]
                ok &= abs(mm['mean_apart'] - sm['mean_apart']) < 6e-5 and mm['max_apart'] == sm['max_apart']
                for R in ('2', '3'):
                    ok &= all(mm['groups'][R][k] == sm['groups'][R][k] for k in ('removed', 'large', 'top'))
            comp[tag] = ok
    out['eden_study_protocol_match'] = comp
    cal = {}
    for D in range(2, 9):
        tapes = [d for t, d in eden.items() if t.startswith(f'mine_Z{D}_')]
        if not tapes:
            continue
        rows = []
        for d in tapes:
            meas = d['measures']
            m = [meas[str(n)]['mean_apart'] for n in SIZES]
            inc = [m[i + 1] - m[i] for i in range(6)]
            r = dict(seed=d['seed'], incr=inc, beta=slope(inc[1:6]), flat=slope(inc[1:6]) < LINE)
            if all(str(n) in meas for n in EXT):
                me = m + [meas[str(n)]['mean_apart'] for n in EXT]
                ie = [me[i + 1] - me[i] for i in range(8)]
                r['incr_ext'] = ie
                r['beta_ext'] = slope(ie[1:])
                r['beta_last5'] = slope(ie[3:8])     # j = 3..7: 800->1,600 to 12,800->25,600
                r['max_apart'] = [meas[str(n)]['max_apart'] for n in SIZES + EXT]
                r['mean_apart'] = me
                r['ratios_25600'] = meas['25600']['ratios'][:5]
            rows.append(r)
        C = dict(n=len(rows), flat_6400=sum(r['flat'] for r in rows), beta_median=median(r['beta'] for r in rows),
                 pooled_6400=pooled([r['incr'] for r in rows], B=4000, study_protocol=False),
                 incr_mean=list(np.mean([r['incr'] for r in rows], axis=0)))
        if all('incr_ext' in r for r in rows):
            C['pooled_ext'] = pooled_ext([r['incr_ext'] for r in rows])
            C['beta_ext_flat'] = sum(1 for r in rows if r['beta_ext'] < LINE)
            C['beta_ext_median'] = median(r['beta_ext'] for r in rows)
            C['beta_last5_median'] = median(r['beta_last5'] for r in rows)
            C['incr_ext_mean'] = list(np.mean([r['incr_ext'] for r in rows], axis=0))
            C['mean_apart_mean'] = list(np.mean([r['mean_apart'] for r in rows], axis=0))
            C['max_apart_mean'] = list(np.mean([r['max_apart'] for r in rows], axis=0))
            C['ratios_25600_mean'] = list(np.mean([r['ratios_25600'] for r in rows], axis=0))
        C['tapes'] = rows
        cal[f'Z{D}'] = C
        print(f'Z{D}', {k: v for k, v in C.items() if k != 'tapes'}, flush=True)
    out['eden_mine'] = cal
    # the same last-five-doublings beta for the flip arms
    for arm in ('FT', 'TF', 'F'):
        if arm in out and all('incr_ext' in r['cells'] for r in out[arm]['tapes']):
            bl = [slope(r['cells']['incr_ext'][3:8]) for r in out[arm]['tapes']]
            out[arm]['beta_last5_median'] = median(bl)
            out[arm]['beta_last5_flat'] = sum(1 for b in bl if b < LINE)
    json.dump(out, open(sys.argv[1], 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
