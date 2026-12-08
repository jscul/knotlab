"""Not frozen, after the decision: per-history signs and the predictions' quantities, and the one-law 9/10 comparison
re-stratified by the knots meeting a set in two or more names (how densely a set's names are knotted to each other)
instead of mean knots per name. Run from the repository root:
  .venv/bin/python -B research/AGE-LAYER-20261208-001/posthoc.py
"""
from collections import defaultdict
from pathlib import Path
import glob
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze_age as A   # noqa: E402


def per_stage(rows, keyf):
    out = {}
    for st in sorted({r['stage'] for r in rows}):
        rs = [r for r in rows if r['stage'] == st]
        strata = defaultdict(list)
        for r in rs:
            strata[keyf(r)].append(r)
        T, w = A.statistic(strata, {k: [A.is_lower(r) for r in v] for k, v in strata.items()})
        out[st] = (round(T, 4) if T is not None else None, w)
    return out


def main():
    jobs = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(HERE / 'out/*.json')))]
    rows = [r for j in jobs for r in j['rows'] if 4 <= r['size'] <= 7]
    res = {}
    nine = [r for r in rows if r['arm'] == 'one law 9/10']
    res['same_read_per_history'] = per_stage(nine, lambda r: (r['read'], r['size'], A.band(r['mean_kpn'])))
    cr = [r for r in nine if (A.is_lower(r) and r['read'] <= 300) or (not A.is_lower(r) and r['read'] >= 400)]
    res['cross_read_per_history'] = per_stage(cr, lambda r: (r['size'], A.band(r['mean_kpn'])))
    def mband(x):
        return 0 if x < 4 else 1 if x < 8 else 2 if x < 16 else 3
    res['by_knots_meeting_2plus'] = A.test(nine, lambda r: (r['stage'], r['read'], r['size'], A.band(r['mean_kpn']), mband(r['knots_meeting_2plus'])))
    res['by_knots_meeting_2plus_closed94'] = A.test([r for r in rows if r['arm'] == 'closed 94'],
                                                     lambda r: (r['stage'], r['read'], r['size'], A.band(r['mean_kpn']), mband(r['knots_meeting_2plus'])))
    # facts per probe and knots per name by cohort, one-law 9/10
    fpp = defaultdict(lambda: [0, 0])
    for j in jobs:
        if j['arm'] != 'one law 9/10':
            continue
        for s in j['summary']:
            fpp[(s['read'], s['class'])][0] += s['implied_knots']; fpp[(s['read'], s['class'])][1] += s['probes']
    res['facts_per_1000_probes_9_10'] = {f'read {k[0]} cohort {k[1]}': round(1000 * v[0] / v[1], 2) for k, v in sorted(fpp.items())}
    # matched age per history (cohort 0 at read a vs cohort 1 at read a+100), share of multi-pair
    ma = defaultdict(dict)
    for st in sorted({r['stage'] for r in nine}):
        for age in (200, 300, 400):
            lo = [r for r in nine if r['stage'] == st and r['class'] == 0 and r['read'] == age]
            up = [r for r in nine if r['stage'] == st and r['class'] == 1 and r['read'] == age + 100]
            ma[st][age] = (round(A.share(lo), 3) if lo else None, len(lo), round(A.share(up), 3) if up else None, len(up))
    res['matched_age_per_history_9_10'] = ma
    # The advisor's close checks (2026-12-08). (a) Leave out each history's two commonest upper-born names.
    drop = {}
    for st in sorted({r['stage'] for r in nine}):
        cnt = defaultdict(int)
        for r in nine:
            if r['stage'] == st and not A.is_lower(r):
                for v in r['set']:
                    cnt[v] += 1
        drop[st] = sorted(cnt, key=lambda v: -cnt[v])[:2]
    kept = [r for r in nine if A.is_lower(r) or not set(r['set']) & set(drop[r['stage']])]
    res['without_two_commonest_upper_names'] = {'dropped': drop, **A.test(kept, lambda r: (r['stage'], r['read'], r['size'], A.band(r['mean_kpn'])))}
    # (b) A gradient inside cohort 0: sets whose greatest name is under 50 ("lower") against sets wholly on 50 to 99.
    c0 = [dict(r, **{'class': 0 if max(r['set']) < 50 else 1}) for r in nine if r['class'] == 0 and (max(r['set']) < 50 or min(r['set']) >= 50)]
    res['inside_cohort_0_under_50_vs_50_99'] = {**A.test(c0, lambda r: (r['stage'], r['read'], r['size'], A.band(r['mean_kpn']))),
                                               'per_history': per_stage(c0, lambda r: (r['read'], r['size'], A.band(r['mean_kpn'])))}
    (HERE / 'posthoc.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'matched_age_per_history_9_10'}, indent=0)[:3000])
    for st, d in ma.items():
        print(st, d)


if __name__ == '__main__':
    main()
