"""The frozen decision of the age-versus-layer study, from the job outputs in out/.

Lower class: cohort 0 on one-law histories, originals on the 94 tapes. Upper class: later cohorts, upper-born names.
Strata: (stage, read point, size, band of mean knots per name: under 6, 6-9, 9-13, 13-18, 18 or more). In each stratum
holding both classes, D = upper share minus lower share of implied knots missing two or more pairs, each set weighted by
its hits over its pairs. The arm's statistic T is the average of D over strata weighted by the lesser class count. The
null permutes class labels among the sets of each stratum (2,000 permutations, seed 1). Verdict per arm: lower richer or
upper richer at two-sided p < 0.05; age, not layer when p >= 0.05 and the strata hold a lesser-count total of at least 50;
not separated otherwise. Also reported, not decided: the cross-read comparison on one-law histories (cohort 0 at reads 200
and 300 against later cohorts at reads 400 to 600, strata by size and band), the matched-age table, and every implied knot
of the check kind with its rate per four-pair fact.
Run from the repository root:
  .venv/bin/python -B research/AGE-LAYER-20261208-001/analyze_age.py
"""
from collections import defaultdict
from pathlib import Path
import glob
import json
import random

HERE = Path(__file__).resolve().parent
BANDS = [(0, 6), (6, 9), (9, 13), (13, 18), (18, 1e9)]


def band(x):
    return next(i for i, (lo, hi) in enumerate(BANDS) if lo <= x < hi)


def is_lower(r):
    return r['class'] in (0, 'originals')


def share(rs):
    w = sum(r['hits'] / r['pairs'] for r in rs)
    return sum(r['hits'] / r['pairs'] for r in rs if r['pairs'] >= 2) / w if w else 0.0


def statistic(strata, labels):
    num = den = 0.0
    for key, rs in strata.items():
        lo = [r for r, l in zip(rs, labels[key]) if l]
        up = [r for r, l in zip(rs, labels[key]) if not l]
        if lo and up:
            w = min(len(lo), len(up))
            num += w * (share(up) - share(lo)); den += w
    return (num / den if den else None), den


def test(rows, keyf, perms=2000):
    strata = defaultdict(list)
    for r in rows:
        strata[keyf(r)].append(r)
    labels = {k: [is_lower(r) for r in rs] for k, rs in strata.items()}
    T, weight = statistic(strata, labels)
    if T is None:
        return {'T': None, 'weight': 0, 'p': None}
    rng = random.Random(1)
    extreme = 0
    for _ in range(perms):
        perm = {}
        for k, ls in labels.items():
            ls2 = list(ls); rng.shuffle(ls2); perm[k] = ls2
        t, _ = statistic(strata, perm)
        if t is not None and abs(t) >= abs(T) - 1e-12:
            extreme += 1
    return {'T': round(T, 4), 'weight': weight, 'p': round((extreme + 1) / (perms + 1), 4)}


def main():
    rows = []
    for f in sorted(glob.glob(str(HERE / 'out/*.json'))):
        rows += json.loads(Path(f).read_text())['rows']
    rows = [r for r in rows if 4 <= r['size'] <= 7]
    out = {'arms': {}, 'cross_read': {}, 'matched_age': {}, 'checks': []}
    for arm in sorted({r['arm'] for r in rows}):
        rs = [r for r in rows if r['arm'] == arm]
        res = test(rs, lambda r: (r['stage'], r['read'], r['size'], band(r['mean_kpn'])))
        if res['T'] is None or res['weight'] < 50:
            verdict = 'not separated'
        elif res['p'] < 0.05:
            verdict = 'upper richer' if res['T'] > 0 else 'lower richer (layer or what the layer carries)'
        else:
            verdict = 'age, not layer'
        out['arms'][arm] = {**res, 'verdict': verdict, 'lower_sets': sum(1 for r in rs if is_lower(r)),
                            'upper_sets': sum(1 for r in rs if not is_lower(r))}
        if arm.startswith('one law'):
            cr = [r for r in rs if (is_lower(r) and r['read'] <= 300) or (not is_lower(r) and r['read'] >= 400)]
            out['cross_read'][arm] = test(cr, lambda r: (r['stage'], r['size'], band(r['mean_kpn'])))
            ma = {}
            for age in (200, 300, 400):
                lo = [r for r in rs if r['class'] == 0 and r['read'] == age]
                up = [r for r in rs if r['class'] == 1 and r['read'] == age + 100]
                ma[age] = {'cohort0': {'sets': len(lo), 'share': round(share(lo), 4) if lo else None},
                           'cohort1': {'sets': len(up), 'share': round(share(up), 4) if up else None}}
            out['matched_age'][arm] = ma
    for r in rows:
        if r['kind'] == 'check':
            out['checks'].append({k: r[k] for k in ('arm', 'stage', 'read', 'class', 'set', 'size', 'pairs', 'groups', 'check_weight', 'missing')})
    four = defaultdict(lambda: [0, 0])
    for r in rows:
        if r['pairs'] >= 4:
            four[(r['arm'], 'lower' if is_lower(r) else 'upper')][0] += 1
            four[(r['arm'], 'lower' if is_lower(r) else 'upper')][1] += r['kind'] == 'check'
    out['checks_per_four_pair_fact'] = {f'{a}|{c}': {'four_pair_facts': v[0], 'checks': v[1]} for (a, c), v in four.items()}
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1) + '\n')
    for arm, v in out['arms'].items():
        print(arm, v)
    print('cross-read', out['cross_read']); print('checks', len(out['checks']), out['checks_per_four_pair_fact'])


if __name__ == '__main__':
    main()
