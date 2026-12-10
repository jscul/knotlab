"""Tally the level-and-locality study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/LEVEL-LOCAL-20261210-001/analyze_ll.py

A1: every fixed set of 16 names (from 75 and 150, read here; from 100 and 300, read by the emergent-rate study) on one grid of
reads (150, 300, 600, 1,200 names). Per doubling, each set's gain against its starting bits:
- the set's own filling: within one doubling (one stage), the Spearman correlation of gain with starting bits, per history;
- the stage: names 100 to 115's gain at the last doubling over the previous doubling's gain interpolated at the same starting
  bits (linear between that doubling's sets), per history, with a bootstrap over histories (2,000 draws, seed 20261210);
- the matched-age gains (ratio 2 to 4 and 4 to 8) as drafted, for comparison.
The tree start's sets from 75 and 150 lie in its 203-name start tree and are left out.
A2: the old writes from 300 to 1,200 names (names 100 to 115) and from 600 to 1,200 (names 150 to 165): per half (each
doubling), how many old writes there are, the share at which some word of the set stops, the bits each such write takes
(log2 of the words before over after, in birth order), the share of the bits carried by the top 5, and the base rates of
holding a set name, a name below 10, and each bond distance, among all old writes against the writes at which words stop.
B1: each relation's summed bond distance against band-matched and degree-matched sets, only over relations with both;
weighted by history. B2: the least radius against the radius keeping every knot; the radius-1 and first-names deletions
against random deletions of as many knots.
"""
from collections import Counter, defaultdict
from math import log2
from pathlib import Path
import json
import random
import statistics

HERE = Path(__file__).resolve().parent
ER = HERE.parents[0] / 'EMERGENT-RATE-20261210-001' / 'out'
ARMS = {'A': 'law A', 'W': 'walk law', 'D': 'arm D', 'T': 'tree start'}
SIZES = ('150', '300', '600', '1200')
STARTS = {'from 75': 75, 'from 100': 100, 'from 150': 150, 'from 300': 300}


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 4) if xs else None


def spearman(xs, ys):
    def ranks(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for t in range(i, j + 1):
                r[o[t]] = (i + j) / 2
            i = j + 1
        return r
    if len(xs) < 3:
        return None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else None


def interp(cells, x):
    """Gain at starting bits x, linear between the cells (starting bits, gain) of one doubling; None outside their range."""
    cells = sorted(cells)
    for (x0, y0), (x1, y1) in zip(cells, cells[1:]):
        if x0 <= x <= x1 and x1 > x0:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return None


def main():
    rng = random.Random(20261210)
    res = {}
    for arm, label in ARMS.items():
        r = {}
        a1 = {json.loads(f.read_text())['seed']: json.loads(f.read_text())['result'] for f in sorted((HERE / 'out').glob(f'a1_{arm}_*.json'))}
        er = {json.loads(f.read_text())['seed']: json.loads(f.read_text())['reads'] for f in sorted(ER.glob(f'win_{arm}_*.json'))}

        def tot(seed, name, N):
            if arm == 'T' and name in ('from 75', 'from 150'):
                return None
            src = a1 if name in ('from 75', 'from 150') else er
            x = src.get(seed, {}).get(N)
            w = x and x['windows'].get(name)
            return w['total'] if w else None
        # the grid: per history, per doubling, (starting bits, gain) per set
        rho = {d: [] for d in ('150->300', '300->600', '600->1200')}
        stage_ratio = []
        for s in a1:
            cells = {}
            for d, (N1, N2) in zip(rho, zip(SIZES, SIZES[1:])):
                cs = {}
                for name in STARTS:
                    t1, t2 = tot(s, name, N1), tot(s, name, N2)
                    if t1 is not None and t2 is not None:
                        cs[name] = (t1, t2 - t1)
                cells[d] = cs
                if len(cs) >= 3:
                    rr = spearman([c[0] for c in cs.values()], [c[1] for c in cs.values()])
                    if rr is not None:
                        rho[d].append(rr)
            own = cells['600->1200'].get('from 100')
            prev = cells['300->600']
            if own and len(prev) >= 2:
                g = interp(list(prev.values()), own[0])
                if g:
                    stage_ratio.append(own[1] / g)
        r['a1_within_doubling_spearman'] = {d: {'histories': len(v), 'median': med(v), 'negative': sum(x < 0 for x in v)} for d, v in rho.items()}
        boots = sorted(statistics.median([stage_ratio[rng.randrange(len(stage_ratio))] for _ in stage_ratio]) for _ in range(2000)) if stage_ratio else []
        r['a1_stage_ratio_last_doubling'] = {'histories': len(stage_ratio), 'median': med(stage_ratio),
                                             'interval_95': [round(boots[50], 3), round(boots[1949], 3)] if boots else None}
        gains = {}
        for lab, name, N1, N2 in (('born 75, ratio 2 to 4', 'from 75', '150', '300'), ('born 150, ratio 2 to 4', 'from 150', '300', '600'),
                                  ('born 300, ratio 2 to 4', 'from 300', '600', '1200'), ('born 75, ratio 4 to 8', 'from 75', '300', '600'),
                                  ('born 150, ratio 4 to 8', 'from 150', '600', '1200'), ('born 75, ratio 8 to 16', 'from 75', '600', '1200')):
            gains[lab] = {s: tot(s, name, N2) - tot(s, name, N1) for s in a1 if tot(s, name, N1) is not None and tot(s, name, N2) is not None}
        r['a1_matched_age_median_gain'] = {k: med(list(v.values())) for k, v in gains.items()}
        r['a1_grid_median_totals'] = {f'{name} @ {N}': med([tot(s, name, N) for s in a1]) for name in STARTS for N in SIZES}
        # A2
        for part, setname in (('a2', 'names 100 to 115'), ('a2b', 'names 150 to 165')):
            xs = [json.loads(f.read_text())['result'] for f in sorted((HERE / 'out').glob(f'{part}_{arm}_*.json'))]
            xs = [x for x in xs if x]
            halves = {}
            defects = Counter()
            for half in (1, 2):
                n_old = n_stop = 0; bits_all = []; top5 = []; base = Counter(); stop = Counter(); stop_bits = Counter(); dist_all = Counter(); dist_stop = Counter()
                for x in xs:
                    Rn = x['words_start'] if half == 1 else x['words_mid']
                    gained = 0.0; bs = []
                    for w in x['old_writes']:
                        if 'fresh_removed' in w:
                            defects['a fresh birth stopped a word'] += 1
                            continue
                        if w['half'] != half:
                            continue
                        n_old += 1
                        base['holds a set name'] += w['holds_set_name']; base['oldest name below 10'] += w['oldest_name'] < 10
                        dist_all[w['distance']] += 1
                        if w['words_removed']:
                            defects['odd number of words stopped'] += w['words_removed'] % 2
                            b = log2(Rn / (Rn - w['words_removed'])); Rn -= w['words_removed']
                            bs.append(b); gained += b; n_stop += 1
                            stop['holds a set name'] += w['holds_set_name']; stop['oldest name below 10'] += w['oldest_name'] < 10
                            stop['both'] += w['holds_set_name'] and w['oldest_name'] < 10
                            stop_bits['holds a set name'] += b * w['holds_set_name']; stop_bits['oldest name below 10'] += b * (w['oldest_name'] < 10)
                            dist_stop[w['distance']] += 1
                    bits_all += bs
                    if bs:
                        top5.append(sum(sorted(bs, reverse=True)[:5]) / sum(bs))
                    end = x['words_mid'] if half == 1 else x['words_end']
                    start = x['words_start'] if half == 1 else x['words_mid']
                    if abs(gained - log2(start / end)) > 1e-6:
                        defects['bits of the writes do not add to the gain'] += 1
                tot_bits = sum(bits_all)
                halves[f'half {half}'] = {
                    'old_writes_per_history': round(n_old / len(xs), 1) if xs else None,
                    'share_of_old_writes_stopping_a_word': round(n_stop / n_old, 4) if n_old else None,
                    'stopping_writes_per_history': round(n_stop / len(xs), 2) if xs else None,
                    'bits_per_stopping_write_mean': round(tot_bits / n_stop, 5) if n_stop else None,
                    'bits_per_stopping_write_median': med(bits_all),
                    'gain_per_history_mean': round(tot_bits / len(xs), 4) if xs else None,
                    'top_5_share_median': med(top5),
                    'base_rate_among_old_writes': {k: round(v / n_old, 4) for k, v in base.items()} if n_old else None,
                    'among_stopping_writes_by_count': {k: round(v / n_stop, 4) for k, v in stop.items()} if n_stop else None,
                    'among_stopping_writes_by_bits': {k: round(v / tot_bits, 4) for k, v in stop_bits.items()} if tot_bits else None,
                    'distance_all_old_writes': dict(sorted(dist_all.items())), 'distance_stopping_writes': dict(sorted(dist_stop.items()))}
            r[part] = {'set': setname, 'histories': len(xs), 'halves': halves, 'defects': dict(defects)}
        # B
        lc = [json.loads(f.read_text()) for f in sorted((HERE / 'out').glob(f'b_{arm}_*.json'))]
        for N in ('600', '1200'):
            per_hist_band, per_hist_deg = [], []
            kmax, mmax = [], []
            for x in lc:
                rd = x['reads'].get(N)
                if not rd:
                    continue
                sb, sd = [], []
                for y in rd['relations']:
                    if y['matched_sum'] and y['degree_matched_sum']:
                        sb.append((sum(m > y['sum_distance'] for m in y['matched_sum']) + 0.5 * sum(m == y['sum_distance'] for m in y['matched_sum'])) / len(y['matched_sum']))
                        sd.append((sum(m > y['sum_distance'] for m in y['degree_matched_sum']) + 0.5 * sum(m == y['sum_distance'] for m in y['degree_matched_sum'])) / len(y['degree_matched_sum']))
                        kmax.append(y['max_distance']); mmax += y['matched_max']
                if sb:
                    per_hist_band.append(statistics.mean(sb)); per_hist_deg.append(statistics.mean(sd))
            fs = {}
            for name in ('first 16', 'from 100'):
                vs = [x['reads'][N]['fixed_sets'][name] for x in lc if x['reads'].get(N)]
                fs[name] = {
                    'eccentricity': dict(Counter(v['eccentricity'] for v in vs)),
                    'least_r_vs_radius_keeping_every_knot': dict(Counter(f"{v['least_r']} of {v['radius_keeping_every_knot']}" for v in vs)),
                    'least_r_below_radius_keeping_every_knot': sum(v['least_r'] < v['radius_keeping_every_knot'] for v in vs),
                    'share_of_knots_at_r1_median': med([v['curve'][0]['share_kept'] for v in vs]),
                    'share_of_bits_at_r1_median': med([v['curve'][0]['bits'] / v['bits_full'] for v in vs if v['bits_full'] > 0]),
                    'share_of_bits_random_matching_r1_median': med([statistics.mean(v['random_deletion_matching_radius_1']) / v['bits_full'] for v in vs if v['bits_full'] > 0]),
                    'share_of_bits_without_names_below_10_median': med([v['without_knots_on_names_below_10'] / v['bits_full'] for v in vs if v['bits_full'] > 0]),
                    'share_of_bits_random_matching_names_below_10_median': med([statistics.mean(v['random_deletion_matching_names_below_10']) / v['bits_full'] for v in vs if v['bits_full'] > 0]),
                    'share_of_knots_without_names_below_10_median': med([v['share_kept_without_names_below_10'] for v in vs])}
            r[f'b_{N}'] = {'histories': len(per_hist_band),
                           'share_of_band_matched_sets_farther_median_over_histories': med(per_hist_band),
                           'share_of_degree_matched_sets_farther_median_over_histories': med(per_hist_deg),
                           'relation_max_distance_mean': round(statistics.mean(kmax), 3) if kmax else None,
                           'band_matched_max_distance_mean': round(statistics.mean(mmax), 3) if mmax else None,
                           'fixed_sets': fs}
        res[label] = r
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
