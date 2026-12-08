"""Referee R1: compare the recount (out/*.json) with the author's counts/*.json and analysis.json, and tabulate the claims.

Run from the repository root:
  .venv/bin/python -B research/PROTECTED-SETS-20261208-001/referee-R1/compare.py
"""
from pathlib import Path
from statistics import median, mean
import json

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ARMS = ['walk_c0.5_s0.5', 'walk_c0.5_s0.2', 'lawA_c0.5', 'lawA_c0.3', 'walk_c0.9_s0.5', 'lawA_c0.9']
BINS = {'1': (1, 1), '2-3': (2, 3), '4-7': (4, 7), '8+': (8, 10 ** 9)}


def summarise(st):
    rows = st['rows']
    out = {'knots': st['knots'], 'old_writes': st['old_writes'], 'sets': len(rows),
           'largest': max((r['size'] for r in rows), default=0)}
    for b, (lo, hi) in BINS.items():
        sel = [r for r in rows if lo <= r['size'] <= hi]
        out[f'size_{b}'] = len(sel)
        out[f'size_{b}_old2'] = sum(1 for r in sel if r['old_within'] >= 2)
    return out


def main():
    report = {}
    mism = []
    for arm in ARMS:
        mine = json.loads((HERE / 'out' / f'{arm}.json').read_text())
        theirs = {r['history']: r for r in json.loads((STUDY / 'counts' / f'{arm}.json').read_text())}
        assert sorted(theirs) == sorted(r['history'] for r in mine), arm
        arm_rep = {'histories': len(mine)}
        for W in (250, 500):
            sums, top_rows, top_ranges = [], [], []
            for r in mine:
                st = r[f'W{W}']
                s = summarise(st)
                sums.append(s)
                t = theirs[r['history']][f'W{W}']
                for k, v in s.items():
                    if t.get(k) != v:
                        mism.append((arm, r['history'], W, k, v, t.get(k)))
                # five largest: the size multiset must agree; the old-write count may depend on tie order
                rows = sorted(st['rows'], key=lambda x: -x['size'])
                cut = rows[4]['size'] if len(rows) >= 5 else 0
                sure = [x for x in rows if x['size'] > cut]
                tied = [x for x in rows if x['size'] == cut]
                need = 5 - len(sure)
                base = sum(1 for x in sure if x['old_within'] >= 1)
                tied_hits = sum(1 for x in tied if x['old_within'] >= 1)
                lo = base + max(0, need - (len(tied) - tied_hits))
                hi = base + min(need, tied_hits)
                top_ranges.append((lo, hi))
                theirs_top = theirs[r['history']][f'W{W}_largest_sets']
                if sorted(x['size'] for x in theirs_top) != sorted(x['size'] for x in rows[:5]):
                    mism.append((arm, r['history'], W, 'top5 sizes', [x['size'] for x in rows[:5]],
                                 [x['size'] for x in theirs_top]))
                top_rows.append(sum(1 for x in theirs_top if x['old_within'] >= 1))
            rep = {k: median(s[k] for s in sums) for k in sums[0]}
            rep['mean'] = {k: round(mean(s[k] for s in sums), 2) for k in ('size_1', 'size_2-3', 'size_4-7', 'size_8+')}
            rep['largest_each'] = [s['largest'] for s in sums]
            rep['histories_with_8+'] = sum(1 for s in sums if s['size_8+'] > 0)
            rep['histories_with_8+_old2'] = sum(1 for s in sums if s['size_8+_old2'] > 0)
            rep['top5_rows_with_old_write_stored'] = sum(top_rows)
            rep['top5_rows_with_old_write_range_over_ties'] = [sum(a for a, _ in top_ranges), sum(b for _, b in top_ranges)]
            rep['knots_per_name'] = round(median(s['knots'] for s in sums) / W, 3)
            rep['old_per_name'] = round(median(s['old_writes'] for s in sums) / W, 3)
            rep['ties'] = sum(r[f'W{W}']['ties'] for r in mine)
            rep['sets_with_founding_name'] = sum(1 for r in mine for x in r[f'W{W}']['rows'] if x['start'])
            rep['sets_cut_by_more_than_one_pair'] = sum(1 for r in mine for x in r[f'W{W}']['rows'] if x['n_pairs'] > 1)
            rep['union_largest_each'] = [r[f'W{W}']['union_largest'] for r in mine]
            rep['histories_union_8+'] = sum(1 for r in mine if r[f'W{W}']['union_largest'] >= 8)
            arm_rep[f'W{W}'] = rep
        report[arm] = arm_rep
    an = json.loads((STUDY / 'analysis.json').read_text())
    amism = []
    for arm in ARMS:
        for W in (250, 500):
            for k, v in an[arm][f'W{W}'].items():
                if isinstance(v, dict) and k in report[arm][f'W{W}']:
                    if v['median'] != report[arm][f'W{W}'][k]:
                        amism.append((arm, W, k, report[arm][f'W{W}'][k], v['median']))
            if an[arm][f'W{W}']['histories_with_8+_old2'] != report[arm][f'W{W}']['histories_with_8+_old2']:
                amism.append((arm, W, 'histories_with_8+_old2'))
            if sorted(an[arm][f'W{W}']['largest_each']) != sorted(report[arm][f'W{W}']['largest_each']):
                amism.append((arm, W, 'largest_each'))
    report['mismatches_counts'] = mism
    report['mismatches_analysis'] = amism
    (HERE / 'out' / 'compare.json').write_text(json.dumps(report, indent=1) + '\n')
    print('mismatches with counts/*.json:', len(mism), mism[:10])
    print('mismatches with analysis.json:', len(amism), amism[:10])
    for arm in ARMS:
        for W in (250, 500):
            r = report[arm][f'W{W}']
            print(arm, W, {k: r[k] for k in ('knots', 'old_writes', 'knots_per_name', 'old_per_name', 'sets', 'size_1',
                                             'size_2-3', 'size_4-7', 'size_8+', 'largest', 'histories_with_8+',
                                             'histories_with_8+_old2', 'top5_rows_with_old_write_stored',
                                             'top5_rows_with_old_write_range_over_ties', 'ties',
                                             'sets_with_founding_name', 'sets_cut_by_more_than_one_pair',
                                             'histories_union_8+')})
            print('    mean', r['mean'], 'largest', sorted(r['largest_each']), 'union', sorted(r['union_largest_each']))


if __name__ == '__main__':
    main()
