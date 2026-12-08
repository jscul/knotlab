"""Item 2: the frozen decision per arm recomputed from out/*.json with the referee's own code (rstat.py), the permutation
null (2,000 within-stratum label permutations, numpy seed 12345, so p differs from the authors' only by Monte Carlo),
per-history signs (same read and cross read) with a per-history null, the matched-age table and the check counts.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/AGE-LAYER-20261208-001/referee-R1/check2_decision.py
"""
from collections import defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R  # noqa: E402
import rstat as S  # noqa: E402

rows = R.load_rows()
theirs = json.loads((HERE.parent / 'analysis.json').read_text())
post = json.loads((HERE.parent / 'posthoc.json').read_text())
out = {'arms': {}, 'cross_read': {}, 'per_history_same_read': {}, 'per_history_cross_read': {}, 'matched_age': {}}
key = lambda r: (r['stage'], r['read'], r['size'], S.band(r['mean_kpn']))  # noqa: E731
for arm in sorted({r['arm'] for r in rows}):
    rs = [r for r in rows if r['arm'] == arm]
    res = S.test(rs, key)
    res['verdict'] = S.verdict(res)
    res['lower_sets'] = sum(S.lower(r) for r in rs)
    res['upper_sets'] = sum(not S.lower(r) for r in rs)
    th = theirs['arms'][arm]
    res['theirs'] = {k: th[k] for k in ('T', 'weight', 'p', 'verdict', 'lower_sets', 'upper_sets')}
    res['T_match'] = res['T'] == th['T'] and res['weight'] == th['weight']
    out['arms'][arm] = res
    if arm.startswith('one law'):
        cr = [r for r in rs if (S.lower(r) and r['read'] <= 300) or (not S.lower(r) and r['read'] >= 400)]
        c = S.test(cr, lambda r: (r['stage'], r['size'], S.band(r['mean_kpn'])))
        c['theirs'] = theirs['cross_read'][arm]
        out['cross_read'][arm] = c
        ma = {}
        for age in (200, 300, 400):
            lo = [r for r in rs if r['class'] == 0 and r['read'] == age]
            up = [r for r in rs if r['class'] == 1 and r['read'] == age + 100]
            sh = lambda xs: round(S.share(__import__('numpy').array([r['hits'] / r['pairs'] for r in xs]), __import__('numpy').array([1.0 * (r['pairs'] >= 2) for r in xs])), 4) if xs else None  # noqa: E731
            ma[age] = {'cohort0': [len(lo), sh(lo)], 'cohort1': [len(up), sh(up)]}
        out['matched_age'][arm] = ma
        for st in sorted({r['stage'] for r in rs}):
            a = [r for r in rs if r['stage'] == st]
            out['per_history_same_read'].setdefault(arm, {})[st] = S.test(a, lambda r: (r['read'], r['size'], S.band(r['mean_kpn'])))
            b = [r for r in cr if r['stage'] == st]
            out['per_history_cross_read'].setdefault(arm, {})[st] = S.test(b, lambda r: (r['size'], S.band(r['mean_kpn'])))
    else:
        for st in sorted({r['stage'] for r in rs}):
            a = [r for r in rs if r['stage'] == st]
            out['per_history_same_read'].setdefault(arm, {})[st] = S.test(a, lambda r: (r['read'], r['size'], S.band(r['mean_kpn'])))

# compare per-history T with posthoc.json (9/10 only there)
cmp = {}
for st, (T, w) in post['same_read_per_history'].items():
    mine = out['per_history_same_read']['one law 9/10'][st]
    cmp[st] = {'theirs': [T, w], 'mine': [mine['T'], mine['weight']], 'match': mine['T'] == T and mine['weight'] == w}
out['posthoc_same_read_match'] = cmp
cmp = {}
for st, (T, w) in post['cross_read_per_history'].items():
    mine = out['per_history_cross_read']['one law 9/10'][st]
    cmp[st] = {'theirs': [T, w], 'mine': [mine['T'], mine['weight']], 'match': mine['T'] == T and mine['weight'] == w}
out['posthoc_cross_read_match'] = cmp

# checks and four-pair facts
four = defaultdict(lambda: [0, 0])
for r in rows:
    if r['pairs'] >= 4:
        four[f"{r['arm']}|{'lower' if S.lower(r) else 'upper'}"][0] += 1
        four[f"{r['arm']}|{'lower' if S.lower(r) else 'upper'}"][1] += r['kind'] == 'check'
out['four_pair_facts_and_checks'] = dict(four)
out['kinds'] = dict(sorted(defaultdict(int, {k: sum(1 for r in rows if r['kind'] == k) for k in {r['kind'] for r in rows}}).items()))
out['pairs_by_arm_class'] = {}
for r in rows:
    k = f"{r['arm']}|{'lower' if S.lower(r) else 'upper'}"
    out['pairs_by_arm_class'].setdefault(k, defaultdict(int))[r['pairs']] += 1
(HERE / 'check2_decision.json').write_text(json.dumps(out, indent=1, default=lambda o: dict(o) if isinstance(o, defaultdict) else int(o)) + '\n')
for arm, v in out['arms'].items():
    print(arm, {k: v[k] for k in ('T', 'weight', 'p', 'verdict', 'T_match', 'null_sd')}, 'theirs', v['theirs'])
print('cross', {a: (v['T'], v['weight'], v['p'], v['theirs']) for a, v in out['cross_read'].items()})
for arm, d in out['per_history_same_read'].items():
    print('same-read per history', arm, [(st[:12], v['T'], v['weight'], v['p']) for st, v in d.items()])
for arm, d in out['per_history_cross_read'].items():
    print('cross-read per history', arm, [(st[:12], v['T'], v['weight'], v['p']) for st, v in d.items()])
print('posthoc matches', all(v['match'] for v in out['posthoc_same_read_match'].values()), all(v['match'] for v in out['posthoc_cross_read_match'].values()))
print('matched age', out['matched_age'])
print('four', out['four_pair_facts_and_checks'], out['kinds'])
