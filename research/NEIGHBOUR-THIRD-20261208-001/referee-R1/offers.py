"""Referee check of the per-offer figures, the two logging faults, the 1,100-name cap, the band fill,
and the three-original accepted writes (own code; reads tapes and census JSONs only)."""
import json, os, glob
from collections import Counter, defaultdict
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
H = os.path.dirname(os.path.abspath(__file__))
NT = f'{ROOT}/research/NEIGHBOUR-THIRD-20261208-001/tapes'
NC = f'{ROOT}/research/NEIGHBOUR-THIRD-20261208-001/census'
UC = f'{ROOT}/research/RUNNING-CLOSINGS-20261207-001/census'
def band(n):
    return 'to300' if n <= 300 else '300-600' if n <= 600 else '600-1200' if n <= 1200 else 'over'
def names_by_birth(tape):
    """names present after each accepted birth (1-based over the tape's accepted list, archived lead included)."""
    n = max(max(k) for k in tape['base']) + 1 if 'base' in tape else tape['lower']
    out = []
    for k, kind in tape['accepted']:
        n = max(n, max(k) + 1); out.append(n)
    return out
def credits(census, cap_birth=None, cap_names=None, key='all', lower=47):
    c = Counter()
    for r in census['closings']:
        if r['depth'] >= 2 and r['birth'] <= 10: continue
        if cap_birth is not None and r['birth'] > cap_birth: continue
        if cap_names is not None and r['n'] > cap_names: continue
        orig = sum(v < lower for v in r['operands'])
        if key == 'all' or (key == 'orig2' and orig == 2):
            c[band(r['n'])] += 1
    return c
res = {'per_tape': {}}
agg = defaultdict(Counter)
for s, kind in [(i, 'either_bare') for i in (1, 2, 3, 4)] + [(i, 'uniform_bare') for i in (1, 2, 3, 4)]:
    tape = json.load(open(f'{NT}/{kind}_s{s}.json'))
    cen = json.load(open(f'{NC}/{kind}_s{s}.json')) if kind.startswith('either') else json.load(open(f'{UC}/run_47_s{s}_b3000.json'))
    W = tape['windows']
    logged_births = W[-1]['births']
    # offers on original pairs, old kind; (a) banded by window end names (authors' rule), (b) split by name span
    offA = Counter(); offB = Counter(); acc3 = Counter()
    prev_names = max(max(k) for k in tape['base']) + 1
    for w in W:
        cnt = sum(c for kd, ok, op, route, acc, c in w['offers'] if kd == 'old' and op == 2)
        offA[band(w['names'])] += cnt
        lo, hi = prev_names, w['names']
        # split proportionally to the names spanned in each band (approximation)
        edges = [(0, 300, 'to300'), (300, 600, '300-600'), (600, 1200, '600-1200'), (1200, 10**9, 'over')]
        span = max(hi - lo, 1)
        for e0, e1, b in edges:
            ov = max(0, min(hi, e1) - max(lo, e0))
            if ov: offB[b] += cnt * ov / span
        acc3[band(w['names'])] += sum(c for kd, ok, op, route, acc, c in w['offers'] if kd == 'old' and ok == 3 and acc)
        prev_names = w['names']
    cr_all = credits(cen); cr_all_logged = credits(cen, cap_birth=logged_births + (10 if tape['start'] == 'after_ten' else 0))
    cr_o2 = credits(cen, key='orig2'); cr_o2_logged = credits(cen, key='orig2', cap_birth=logged_births)
    arm = 'neighbour' if kind.startswith('either') else 'uniform'
    for b in ('300-600', '600-1200'):
        agg[arm]['offers_' + b] += offA[b]; agg[arm]['offers_split_' + b] += offB[b]
        agg[arm]['credits_' + b] += cr_all[b]; agg[arm]['credits_logged_' + b] += cr_all_logged[b]
        agg[arm]['orig2_' + b] += cr_o2[b]; agg[arm]['orig2_logged_' + b] += cr_o2_logged[b]
    res['per_tape'][f'{kind}_s{s}'] = {'windows': len(W), 'last_logged_birth': logged_births, 'tape_births': tape['births'],
                                       'offers_orig_pair_by_end_band': dict(offA), 'acc3_by_end_band': dict(acc3)}
per = {}
for arm, c in agg.items():
    row = {}
    for b in ('300-600', '600-1200'):
        o, os_ = c['offers_' + b], c['offers_split_' + b]
        row[b] = {'offers': o, 'offers_split': round(os_, 1),
                  'all_credits_per_offer': round(c['credits_' + b] / o, 4),
                  'all_credits_births_logged_per_offer': round(c['credits_logged_' + b] / o, 4),
                  'all_credits_births_logged_per_split_offer': round(c['credits_logged_' + b] / os_, 4),
                  'orig2_credits_per_offer': round(c['orig2_' + b] / o, 4),
                  'orig2_credits_births_logged_per_offer': round(c['orig2_logged_' + b] / o, 4),
                  'orig2_births_logged_per_split_offer': round(c['orig2_logged_' + b] / os_, 4),
                  'credits': c['credits_' + b], 'credits_logged': c['credits_logged_' + b], 'orig2': c['orig2_' + b]}
    per[arm] = row
res['per_offer_bare'] = per
# 1,100 cap, both arms, all twelve tapes; and band fill extrapolations for the neighbour arm
def tapes(arm):
    if arm == 'neighbour':
        return [(json.load(open(p)), json.load(open(json.load(open(p))['tape'] if os.path.isabs(json.load(open(p))['tape']) else f"{ROOT}/{json.load(open(p))['tape']}")))
                for p in sorted(glob.glob(f'{NC}/either_*.json'))]
    return [(json.load(open(p)), json.load(open(f"{ROOT}/{json.load(open(p))['tape']}")))
            for p in sorted(glob.glob(f'{UC}/*.json')) if 'summary' not in p]
cap = {}
fill = {}
for arm in ('neighbour', 'uniform'):
    T = tapes(arm)
    a = sum(credits(c)['300-600'] for c, t in T)
    b1100 = sum(credits(c, cap_names=1100)['600-1200'] for c, t in T)
    cap[arm] = (a, b1100, round(b1100 / a, 3))
    # fill: (i) scale each tape's band count by 600/(final-600); (ii) fill (final,1200] at the tape's own rate over (final-250 names, final]
    s1 = s2 = 0.0; finals = []
    for c, t in T:
        final = t['result']['final_names']; finals.append(final)
        rows = [r for r in c['closings'] if not (r['depth'] >= 2 and r['birth'] <= 10)]
        inband = [r for r in rows if 600 < r['n'] <= 1200]
        s1 += len(inband) * 600 / (min(final, 1200) - 600)
        late = [r for r in inband if r['n'] > final - 250]
        s2 += len(inband) + max(0, 1200 - final) * len(late) / 250
    fill[arm] = {'a': a, 'b_observed': sum(credits(c)['600-1200'] for c, t in T), 'finals': (min(finals), max(finals)),
                 'fill_mean_rate': round(s1 / a, 3), 'fill_last_250_names_rate': round(s2 / a, 3)}
res['cap1100'] = cap
res['band_fill'] = fill
# three-original accepted old writes, from the census old_writes rows (all tapes, banded by names at the birth)
a3 = {}
for arm in ('neighbour', 'uniform'):
    for c, t in tapes(arm):
        nb = names_by_birth(t)
        cnt = Counter()
        skip = 10 if (t.get('start') in ('after_ten', 'after the ten archived births')) else 0
        for row in c['old_writes']:
            birth, knot, origs = row[0], row[1], row[2]
            if birth <= skip: continue
            if origs == 3:
                cnt[band(nb[birth - 1])] += 1
        a3[os.path.basename(c['tape'])] = dict(cnt)
res['three_original_old_writes_from_census'] = a3
json.dump(res, open(os.path.join(H, 'offers.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'per_tape'}, indent=1))
for k, v in res['per_tape'].items(): print(k, v)
