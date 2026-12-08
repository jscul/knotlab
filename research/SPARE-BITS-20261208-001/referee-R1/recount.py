"""Referee R1, item 3: recount cells.json and step 1's band tables and expectations, with the referee's own spare bits.

Nothing of the authors' code is imported. Spare bits before birth b are computed from the tape alone: names present
(V, raised to max name + 1 by each of the first b-1 accepted knots) minus log2(4/3) times the knots present
(len(base) + b - 1). Old writes are recounted from the tape (an accepted knot all of whose names are already present)
up to the census's last birth and compared with the census's own list. Rows and joins come from the ladder's rerun
files (rows_v2/ and rows/); full panel = the best pairing passed the full rung. Tapes with no stored base (the
running-closings dilution tapes on the 47-original lower) take the base stored in the missing-cells 47-original tapes,
checked equal to every other stored 47-original base.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SPARE-BITS-20261208-001/referee-R1/recount.py
"""
from collections import Counter, defaultdict
from math import comb, exp, log2
from pathlib import Path
import glob
import json

ROOT = Path(__file__).resolve().parents[3]
STUDY = ROOT / 'research/SPARE-BITS-20261208-001'
HERE = STUDY / 'referee-R1'
K = log2(4 / 3)
BANDS = ['under 8', '8-16', '16-25', '25 or more']
FULL = {'table', 'causes', 'parents', 'four_three', None}
DIRS = [ROOT / 'research/UNPAID-READINGS-20261208-001/rows_v2', ROOT / 'research/MISSING-CELLS-20261208-001/rows',
        STUDY / 'rows']


def band(x):
    return BANDS[0] if x < 8 else BANDS[1] if x < 16 else BANDS[2] if x < 25 else BANDS[3]


def arm(fname, tape):
    n = Path(fname).stem
    if n.startswith('TWO_'):
        return f"94 {n.split('_')[1]} 0.9"
    if n.startswith('RUNNING_'):
        return '47 open 0.9 (uniform third)'
    if n.startswith('NEIGHBOUR_'):
        return '47 open 0.9 (neighbour third)'
    lower, a = n.split('_')[0][1:], n.split('_')[1]
    if a.startswith('openc'):
        return f'{lower} {a} {tape["chance"]}'
    return f'{lower} {a} 0.9'


BASE47 = None


def base_of(tape):
    global BASE47
    if tape.get('base'):
        return [tuple(k) for k in tape['base']]
    assert tape['lower'] == 47
    if BASE47 is None:
        BASE47 = [tuple(k) for k in json.loads((ROOT / 'research/MISSING-CELLS-20261208-001/tapes/l47_closed_s1.json').read_text())['base']]
    return BASE47


def spare_and_old(tape, base):
    """Per birth b (1-based): spare bits before it, whether it is an old write, originals in its knot."""
    V = tape['lower']
    n, out = V, []
    for i, (k, _) in enumerate(tape['accepted']):
        old = max(k) < n
        out.append((n - K * (len(base) + i), old, sum(v < V for v in k)))
        n = max(n, max(k) + 1)
    return out


def fisher_one_sided(a, n1, b, n2):
    """P(at least a successes in group 1 | a+b successes among n1+n2), hypergeometric."""
    s, N = a + b, n1 + n2
    return sum(comb(n1, i) * comb(n2, s - i) for i in range(a, min(s, n1) + 1)) / comb(N, s)


def main():
    res = {}
    # ---- consistency of the stored 47-original bases
    b47 = {json.dumps(json.loads(Path(f).read_text()).get('base')) for f in
           glob.glob(str(ROOT / 'research/MISSING-CELLS-20261208-001/tapes/l47_*.json'))
           + glob.glob(str(ROOT / 'research/NEIGHBOUR-THIRD-20261208-001/tapes/*.json'))
           + glob.glob(str(ROOT / 'research/RUNNING-CLOSINGS-20261207-001/tapes/*.json'))
           if json.loads(Path(f).read_text()).get('lower') == 47}
    res['stored_47_bases_distinct'] = len(b47)

    arms = defaultdict(lambda: {'tapes': 0, 'old': Counter(), 'old_upper': Counter(), 'rows': Counter(),
                                'full': Counter(), 'joins': Counter(), 'join_spare': [],
                                'old_write_count_mismatch': 0, 'rows_coverage_mismatch': 0})
    knob = {}
    for d in DIRS:
        for f in sorted(glob.glob(str(d / '*.json'))):
            rows = json.loads(Path(f).read_text())
            tape = json.loads((ROOT / rows['tape']).read_text())
            cen = json.loads((ROOT / rows['census']).read_text())
            base = base_of(tape)
            per = spare_and_old(tape, base)
            a = arms[arm(f, tape)]
            a['tapes'] += 1
            nb = cen['births']
            mine = [i for i in range(1, nb + 1) if per[i - 1][1]]
            theirs = [w[0] for w in cen['old_writes']]
            if mine != theirs:
                a['old_write_count_mismatch'] += 1
            for i in mine:
                a['old'][band(per[i - 1][0])] += 1
                if per[i - 1][2] <= 1:
                    a['old_upper'][band(per[i - 1][0])] += 1
            # every census row of nominal depth two or more is read by the ladder
            want = sorted(r['birth'] for r in cen['closings'] if r['nominal_depth'] >= 2)
            if want != sorted(r['birth'] for r in rows['rows']):
                a['rows_coverage_mismatch'] += 1
            built = 'after_ten' in rows['tape'] or 'after10' in rows['tape']
            for r in rows['rows']:
                if built and r['birth'] == 10:
                    continue
                bd = band(per[r['birth'] - 1][0])
                a['rows'][bd] += 1
                a['full'][bd] += r['first_failing'] in FULL
                if r['first_failing'] is None:
                    a['joins'][bd] += 1
                    a['join_spare'].append(round(per[r['birth'] - 1][0], 1))
            if d == STUDY / 'rows':
                knob[Path(f).stem] = {'tape': tape, 'cen': cen, 'rows': rows, 'per': per}
    out = {}
    for k, v in sorted(arms.items()):
        out[k] = {'tapes': v['tapes'], 'old_write_count_mismatch': v['old_write_count_mismatch'],
                  'rows_coverage_mismatch': v['rows_coverage_mismatch'],
                  'by_band': {b: {'old_writes': v['old'][b], 'rows': v['rows'][b], 'rows_with_full_panel': v['full'][b],
                                  'joins': v['joins'][b], 'old_writes_at_most_one_original': v['old_upper'][b]}
                              for b in BANDS},
                  'join_spare_bits': sorted(v['join_spare'])}
    res['arms'] = out
    # ---- comparison with bands.json and bands_upper.json
    bj = json.loads((STUDY / 'bands.json').read_text())
    bu = json.loads((STUDY / 'bands_upper.json').read_text())
    diffs = []
    for k, v in out.items():
        if k not in bj:
            diffs.append(f'{k} missing in bands.json')
            continue
        if bj[k]['tapes'] != v['tapes']:
            diffs.append(f'{k} tapes {bj[k]["tapes"]} vs {v["tapes"]}')
        for b in BANDS:
            for f in ('old_writes', 'rows', 'rows_with_full_panel', 'joins'):
                if bj[k]['by_band'][b][f] != v['by_band'][b][f]:
                    diffs.append(f'{k} {b} {f}: bands.json {bj[k]["by_band"][b][f]} vs referee {v["by_band"][b][f]}')
        if bj[k]['join_spare_bits'] != v['join_spare_bits']:
            diffs.append(f'{k} join spare bits differ')
        if k in bu['old_writes_on_at_least_two_upper_born_names']:
            for b in BANDS:
                if bu['old_writes_on_at_least_two_upper_born_names'][k].get(b, 0) != v['by_band'][b]['old_writes_at_most_one_original']:
                    diffs.append(f'{k} {b} upper exposure differs')
    for k in bj:
        if not k.startswith('_') and k not in out:
            diffs.append(f'{k} in bands.json only')
    res['diffs_vs_bands_json'] = diffs
    # ---- the frozen step-1 expectation and the post-hoc recount
    exp_ = {}
    for L in ('94', '139'):
        c, o = out[f'{L} closed 0.9'], out[f'{L} open 0.9']
        e = sum(o['by_band'][b]['old_writes'] * c['by_band'][b]['joins'] / c['by_band'][b]['old_writes']
                for b in BANDS if c['by_band'][b]['old_writes'])
        eu = sum(o['by_band'][b]['old_writes_at_most_one_original'] * c['by_band'][b]['joins']
                 / c['by_band'][b]['old_writes_at_most_one_original'] for b in BANDS if c['by_band'][b]['old_writes_at_most_one_original'])
        up = [o['by_band'][b]['old_writes_at_most_one_original'] for b in BANDS]
        exp_[L] = {'frozen_expected': round(e, 3), 'frozen_p_zero': exp(-e), 'observed': sum(o['by_band'][b]['joins'] for b in BANDS),
                   'posthoc_expected': round(eu, 3), 'posthoc_p_zero': round(exp(-eu), 4),
                   'open_upper_writes_share_under_8': round(up[0] / sum(up), 4)}
    res['expectations'] = exp_
    # ---- frozen prediction 1 on stored closed rows
    p1 = {}
    for k in ('47 closed 0.9', '94 closed 0.9', '139 closed 0.9'):
        bb = out[k]['by_band']
        p1[k] = {'25+': [bb['25 or more']['rows_with_full_panel'], bb['25 or more']['rows']],
                 'under 8': [bb['under 8']['rows_with_full_panel'], bb['under 8']['rows']]}
    res['prediction1_closed_rows_full_panel'] = p1

    # ---- cells.json recount for the knob arms
    cells = defaultdict(lambda: {'tapes': 0, 'complete': 0, 'credits_by_depth': Counter(), 'nominal_two': 0,
                                 'first_failing': Counter(), 'frozen_first_failing': Counter(), 'paid': [],
                                 'tapes_with_paid': 0, 'tapes_with_parents_rung': 0, 'births': [], 'names': [],
                                 'cut': []})
    for f in sorted(glob.glob(str(STUDY / 'census/*.json'))):
        name = Path(f).stem
        key = name.rsplit('_s', 1)[0]
        cen = json.loads(Path(f).read_text())
        c = cells[key]
        c['tapes'] += 1
        c['complete'] += bool(cen.get('complete'))
        if not cen.get('complete'):
            c['cut'].append([name, cen['births']])
        c['births'].append(cen['births'])
        c['names'].append(cen['windows'][-1]['names'])
        for r in cen['closings']:
            c['credits_by_depth'][str(r['depth'])] += 1
        rows = json.loads((STUDY / 'rows' / f'{name}.json').read_text())['rows']
        c['nominal_two'] += len(rows)
        paid = parents = False
        for r in rows:
            c['first_failing'][r['first_failing'] or 'all_six'] += 1
            if r['first_failing'] is None:
                c['paid'].append([name, r['birth']])
                paid = True
            parents |= r['first_failing'] in (None, 'four_three')
        c['tapes_with_paid'] += paid
        c['tapes_with_parents_rung'] += parents
        for r in json.loads((STUDY / 'rows_frozen' / f'{name}.json').read_text())['rows']:
            c['frozen_first_failing'][r['first_failing'] or 'all_six'] += 1
    stored = json.loads((STUDY / 'cells.json').read_text())
    cdiff = []
    cell_out = {}
    for k, v in sorted(cells.items()):
        s = stored[k]
        mine = {'tapes': v['tapes'], 'complete': v['complete'], 'credits_by_depth': dict(v['credits_by_depth']),
                'nominal_two': v['nominal_two'], 'first_failing': dict(v['first_failing']),
                'frozen_first_failing': dict(v['frozen_first_failing']), 'tapes_with_paid': v['tapes_with_paid'],
                'tapes_with_parents_rung': v['tapes_with_parents_rung'],
                'births_range': [min(v['births']), max(v['births'])], 'names_range': [min(v['names']), max(v['names'])]}
        for f, val in mine.items():
            if s[f] != val:
                cdiff.append(f'{k} {f}: cells.json {s[f]} vs referee {val}')
        sp = sorted([p['tape'], p['birth']] for p in s['paid'])
        if sp != sorted(v['paid']):
            cdiff.append(f'{k} paid list differs')
        if not all(p['recheck'] for p in s['paid']):
            cdiff.append(f'{k} a paid join failed the authors\' recheck')
        mine['paid'] = v['paid']
        mine['cut'] = v['cut']
        cell_out[k] = mine
    res['cells'] = cell_out
    res['diffs_vs_cells_json'] = cdiff

    # ---- the finding's numbers on the knob arms
    fnd = {}
    for k in sorted(cells):
        tapes = {n: d for n, d in knob.items() if n.rsplit('_s', 1)[0] == k}
        joins = [(n, r['birth'], round(d['per'][r['birth'] - 1][0], 1)) for n, d in tapes.items() for r in d['rows']['rows']
                 if r['first_failing'] is None]
        mins = [min(x[0] for x in d['per'][:d['cen']['births']]) for d in tapes.values()]
        below25_old = sum(1 for d in tapes.values() for i, (sb, old, _) in enumerate(d['per'][:d['cen']['births']]) if old and sb < 25)
        below25_births = sum(1 for d in tapes.values() for sb, _, _ in d['per'][:d['cen']['births']] if sb < 25)
        tapes_below25 = sum(1 for m in mins if m < 25)
        orig = lambda d, upto: sum(1 for kk, _ in d['tape']['accepted'][:upto] if max(kk) < d['tape']['lower'])
        fnd[k] = {'joins': len(joins), 'tapes_with_join': len({j[0] for j in joins}),
                  'join_births': [min(j[1] for j in joins), max(j[1] for j in joins)],
                  'join_spare_bits': [min(j[2] for j in joins), max(j[2] for j in joins)],
                  'tapes_with_join_by_300': len({j[0] for j in joins if j[1] <= 300}),
                  'tapes_with_join_by_300_seeds_1_16': len({j[0] for j in joins if j[1] <= 300 and int(j[0].rsplit('_s', 1)[1]) <= 16}),
                  'tapes_with_join_by_400_seeds_1_16': len({j[0] for j in joins if int(j[0].rsplit('_s', 1)[1]) <= 16}),
                  'min_spare_bits_any_birth': round(min(mins), 2), 'tapes_dipping_below_25': tapes_below25,
                  'births_below_25': below25_births, 'old_writes_below_25': below25_old,
                  'knots_on_originals_400': [min(orig(d, 400) for d in tapes.values()), max(orig(d, 400) for d in tapes.values())],
                  'knots_on_originals_300': [min(orig(d, 300) for d in tapes.values()), max(orig(d, 300) for d in tapes.values()),
                                             round(sum(orig(d, 300) for d in tapes.values()) / len(tapes), 1)],
                  'tapes_over_40_on_originals_by_300': sum(1 for d in tapes.values() if orig(d, 300) > 40)}
    res['knob_arms'] = fnd
    # the 9/10 open arm on the built lower: knots on originals by 300 births and joins
    o9 = []
    for f in sorted(glob.glob(str(ROOT / 'research/MISSING-CELLS-20261208-001/tapes/l94_open_s*.json'))) + \
            sorted(glob.glob(str(ROOT / 'research/TWO-CONSTITUENTS-20261208-001/tapes/open_s*.json'))):
        t = json.loads(Path(f).read_text())
        o9.append(sum(1 for kk, _ in t['accepted'][:300] if max(kk) < 94))
    res['open94_at_0.9_knots_on_originals_by_300'] = {'tapes': len(o9), 'min': min(o9), 'max': max(o9),
                                                      'min_max_missing_cells_35': None}
    o35 = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(ROOT / 'research/MISSING-CELLS-20261208-001/tapes/l94_open_s*.json')))]
    oc = [sum(1 for kk, _ in t['accepted'][:300] if max(kk) < 94) for t in o35]
    res['open94_at_0.9_knots_on_originals_by_300']['min_max_missing_cells_35'] = [min(oc), max(oc)]
    res['fisher_one_sided'] = {
        '94 c07 4/32 vs 0/35': round(fisher_one_sided(4, 32, 0, 35), 4),
        '94 c05 3/32 vs 0/35': round(fisher_one_sided(3, 32, 0, 35), 4),
        '94 c07 4/32 vs 0/43': round(fisher_one_sided(4, 32, 0, 43), 4),
        '94 c05 3/32 vs 0/43': round(fisher_one_sided(3, 32, 0, 43), 4),
        '139 c05 tapes by 300 vs 0/8': None, '139 c07 tapes by 300 vs 0/8': None}
    for k, lab in (('l139_openc05', '139 c05 tapes by 300 vs 0/8'), ('l139_openc07', '139 c07 tapes by 300 vs 0/8')):
        a = fnd[k]['tapes_with_join_by_300']
        res['fisher_one_sided'][lab] = [a, round(fisher_one_sided(a, 32, 0, 8), 4)]
    (HERE / 'recount.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k not in ('arms', 'cells')}, indent=1, default=str))


if __name__ == '__main__':
    main()
