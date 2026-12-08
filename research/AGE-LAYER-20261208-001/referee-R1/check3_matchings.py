"""Item 3: does the one-law 9/10 'lower richer' verdict survive other matchings, trimming and weightings?
Also run on closed 94 for item 4. Every variant keeps (stage, read, size) in the stratum and adds the named match;
2,000 within-stratum label permutations (numpy seed 12345). Referee's own code (rstat.py); not frozen.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/AGE-LAYER-20261208-001/referee-R1/check3_matchings.py
"""
from pathlib import Path
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R  # noqa: E402
import rstat as S  # noqa: E402

B = S.band


def mband(x):
    return 0 if x < 4 else 1 if x < 8 else 2 if x < 16 else 3


def rest_mean(r):   # mean knots per name of the set without its greatest name
    return (r['mean_kpn'] * r['size'] - r['max_kpn']) / (r['size'] - 1)


base = lambda r: (r['stage'], r['read'], r['size'])  # noqa: E731
MATCH = {
    'frozen: band of mean': lambda r: base(r) + (B(r['mean_kpn']),),
    'band of least': lambda r: base(r) + (B(r['min_kpn']),),
    'band of greatest': lambda r: base(r) + (B(r['max_kpn']),),
    'band of knots meeting 2+ (0-4,4-8,8-16,16+)': lambda r: base(r) + (mband(r['knots_meeting_2plus']),),
    'knots meeting 2+ exact (capped at 12)': lambda r: base(r) + (min(r['knots_meeting_2plus'], 12),),
    'band of mean of the rest (without the greatest name)': lambda r: base(r) + (B(rest_mean(r)),),
    'mean x least x greatest bands': lambda r: base(r) + (B(r['mean_kpn']), B(r['min_kpn']), B(r['max_kpn'])),
    'mean x knots meeting 2+ bands (posthoc)': lambda r: base(r) + (B(r['mean_kpn']), mband(r['knots_meeting_2plus'])),
    'mean x least x greatest x meeting bands': lambda r: base(r) + (B(r['mean_kpn']), B(r['min_kpn']), B(r['max_kpn']), mband(r['knots_meeting_2plus'])),
    'mean, unit-wide bands': lambda r: base(r) + (math.floor(r['mean_kpn']),),
    'mean unit-wide x greatest width 4': lambda r: base(r) + (math.floor(r['mean_kpn']), r['max_kpn'] // 4),
    'rest-mean unit-wide x greatest width 4': lambda r: base(r) + (math.floor(rest_mean(r)), r['max_kpn'] // 4),
    'least exact x greatest width 3 x meeting exact': lambda r: base(r) + (r['min_kpn'], r['max_kpn'] // 3, min(r['knots_meeting_2plus'], 12)),
}


def run_arm(rows, label):
    res = {}
    for name, f in MATCH.items():
        t = S.test(rows, f)
        t['verdict'] = S.verdict(t)
        res[name] = t
        print(label, '|', name, '|', t, flush=True)
    frozen = MATCH['frozen: band of mean']
    for mode in ('one', 'hits', '1/pairs', 'rate/pairs'):
        t = S.test(rows, frozen, mode=mode)
        t['verdict'] = S.verdict(t)
        res[f'frozen strata, weight {mode}'] = t
        print(label, '| weight', mode, '|', t, flush=True)
    for name, f in (('greatest', MATCH['band of greatest']), ('least', MATCH['band of least']), ('meeting', MATCH['band of knots meeting 2+ (0-4,4-8,8-16,16+)'])):
        t = S.test(rows, f, mode='one')
        t['verdict'] = S.verdict(t)
        res[f'band of {name}, weight one'] = t
    # trimming: drop sets holding any of the first ten names; drop sets whose greatest exceeds the upper class's greatest
    if label.startswith('one law'):
        t = S.test([r for r in rows if min(r['set']) >= 10], frozen)
        t['verdict'] = S.verdict(t)
        res['frozen strata, sets without names 0-9'] = t
        print(label, '| without names 0-9 |', t, flush=True)
    cap = {}
    for r in rows:
        if not S.lower(r):
            k = (r['stage'], r['read'])
            cap[k] = max(cap.get(k, 0), r['max_kpn'])
    trimmed = [r for r in rows if r['max_kpn'] <= cap.get((r['stage'], r['read']), -1)]
    t = S.test(trimmed, frozen)
    t['verdict'] = S.verdict(t)
    res['frozen strata, common support of greatest'] = t
    print(label, '| common support |', t, flush=True)
    for size in (4, 5, 6, 7):
        t = S.test([r for r in rows if r['size'] == size], frozen)
        t['verdict'] = S.verdict(t)
        res[f'frozen strata, size {size} only'] = t
        print(label, '| size', size, '|', t, flush=True)
    for read in sorted({r['read'] for r in rows}):
        t = S.test([r for r in rows if r['read'] == read], frozen)
        res[f'frozen strata, read {read} only'] = t
        print(label, '| read', read, '|', t, flush=True)
    return res


def main():
    rows = R.load_rows()
    out = {}
    for arm in ('one law 9/10', 'closed 94'):
        out[arm] = run_arm([r for r in rows if r['arm'] == arm], arm)
    (HERE / 'check3_matchings.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
