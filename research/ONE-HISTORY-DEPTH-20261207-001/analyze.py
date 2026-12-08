"""Tabulate the census runs and check the frozen predictions (at n/W <= 2 for every W, per the deviation).

Run from the repository root: .venv/bin/python -B research/ONE-HISTORY-DEPTH-20261207-001/analyze.py
Writes analysis.json beside this file and prints the tables.
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from job import cases  # noqa: E402
from job_scaffold import cases as scaffold_cases  # noqa: E402

CONFIRM_A = (2, 6, 8, 9, 10, 15, 16)
BINS = (1.25, 1.5, 2, 2.5, 3, 4, 6, 10, 1e9)
WS_A = (24, 47, 100, 200, 400)


def load(name):
    path = HERE / 'runs' / f'{name}.json.gz'
    return json.loads(gzip.decompress(path.read_bytes())) if path.exists() else None


def bin_of(ratio):
    return next(b for b in BINS if ratio <= b)


def within(rows, W, top=3.0):
    """Old writes or closings at width at most top·W."""
    return [r for r in rows if (r[1] if isinstance(r, list) else r['names']) <= top * W]


def cell(out, top=2.0):
    W = out['W']
    writes = within(out['old_writes'], W, top)
    closings = within(out['closings'], W, top)
    depth = Counter(c['depth'] for c in closings)
    by_class = defaultdict(Counter)
    for w in writes:
        by_class[w[2]]['writes'] += 1
        by_class[w[2]]['credited'] += w[5]
    return {'law': out['law'], 'seed': out['seed'], 'W': W, 'reading': out['reading'], 'cap': out['cap'],
            'kmax_original': out['kmax_original'], 'lower_knots': out['lower_knots'], 'births_read': out['births_read'],
            'final_ratio': out['final_ratio'], 'old_writes': len(writes), 'credited': len(closings),
            'by_depth': dict(sorted(depth.items())), 'greatest_depth': max(depth, default=0),
            'new_joins': sum(not c['held_before'] for c in closings),
            'new_by_depth': dict(sorted(Counter(c['depth'] for c in closings if not c['held_before']).items())),
            'class2_writes': by_class[2]['writes'], 'by_class': {k: dict(v) for k, v in sorted(by_class.items())},
            'cause_bound_below_depth': sum(c['cause_bound'] < c['depth'] for c in closings),
            'late_cause_closings': sum(bool(c['late_causes']) for c in closings),
            'first_at_depth': {d: min(c['after_prefix'] for c in closings if c['depth'] == d) for d in depth},
            'seconds': out['seconds']}


def rate_by_bin(out):
    W = out['W']
    table = defaultdict(Counter)
    for w in out['old_writes']:
        b = bin_of(w[1] / W)
        table[b]['writes'] += 1
        table[b]['credited'] += w[5]
        table[b][f'class{w[2]}'] += 1
        table[b][f'credited_class{w[2]}'] += w[5]
        if w[6] >= 2:
            table[b]['depth2plus'] += 1
    return {str(b): dict(c) for b, c in sorted(table.items())}


def main():
    cells, rates, missing = [], {}, []
    for name, payload in [*cases(), *scaffold_cases()]:
        out = load(name)
        if out is None:
            missing.append(name)
            continue
        c = cell(out)
        c['case'] = name
        c3 = cell(out, 3.0)
        c['to_3W'] = {k: c3[k] for k in ('old_writes', 'class2_writes', 'credited', 'by_depth', 'greatest_depth')}
        c['whole_read'] = {k: v for k, v in cell(out, 1e9).items() if k in ('old_writes', 'class2_writes', 'credited',
                                                                             'by_depth', 'greatest_depth', 'new_joins')}
        c['nominal_depth2'] = sum(1 for e in out['closings'] if e.get('nominal_depth', e['depth']) >= 2)
        c['coverage_note'] = None
        cells.append(c)
        rates[name] = rate_by_bin(out)
    index = {c['case']: c for c in cells}
    checks = {}

    def main_cell(law, seed, W):
        return index.get(f'{law}_s{seed}_W{W}_frozen')

    # P1: greatest depth on law-A cells (confirmatory seeds, W = 47..400), and W=400 against W=47
    a_cells = [main_cell('A', s, W) for s in CONFIRM_A for W in WS_A]
    a_cells = [c for c in a_cells if c]
    g = Counter(c['greatest_depth'] for c in a_cells)
    up = sum(1 for s in CONFIRM_A if main_cell('A', s, 400) and main_cell('A', s, 47) and
             main_cell('A', s, 400)['greatest_depth'] > main_cell('A', s, 47)['greatest_depth'])
    checks['P1'] = {'greatest_depth_cells': dict(sorted(g.items())), 'cells': len(a_cells), 'W400_above_W47': up,
                    'holds': g.get(4, 0) + sum(v for k, v in g.items() if k > 4) == 0 and g.get(3, 0) <= 6 and up <= 2}
    # P2: depth-2 closings per original, pooled, by W
    per = {}
    for W in (47, 100, 200, 400):
        cs = [main_cell('A', s, W) for s in CONFIRM_A]
        cs = [c for c in cs if c]
        per[W] = sum(sum(v for d, v in c['by_depth'].items() if int(d) >= 2) for c in cs) / (W * len(cs)) if cs else None
    vals = [v for v in per.values() if v]
    checks['P2'] = {'depth2plus_per_original': per,
                    'holds': bool(vals) and min(vals) > 0 and max(vals) / min(vals) <= 3}
    # P3: credited vs class-2 writes at n/W <= 3, every main cell of both laws
    ratios = {c['case']: (c['credited'] / c['class2_writes'] if c['class2_writes'] else None)
              for c in cells if c['reading'] == 'frozen' and c['cap'] == 12 and c['kmax_original'] == 4}
    bad = {k: v for k, v in ratios.items() if v is None or not 0.5 <= v <= 1.5}
    checks['P3'] = {'credited_over_class2': ratios, 'outside': bad,
                    'holds_law_A_confirm': not [k for k in bad if k.startswith('A_') and int(k.split('_')[1][1:]) in CONFIRM_A]}
    # P4: thinning against W = 47
    thin = {}
    for s in CONFIRM_A:
        r = rates.get(f'A_s{s}_W47_frozen')
        if not r:
            continue
        early = [v for b, v in r.items() if float(b) <= 3]
        late = [v for b, v in r.items() if float(b) > 6]
        e = sum(v.get('credited', 0) for v in early) / max(1, sum(v.get('writes', 0) for v in early))
        l = sum(v.get('credited', 0) for v in late) / max(1, sum(v.get('writes', 0) for v in late))
        thin[s] = (round(e, 3), round(l, 3))
    checks['P4'] = {'early_late_rate': thin, 'holds': bool(thin) and all(l < e / 2 for e, l in thin.values())}
    # P5: totals rise with W
    order = {}
    for s in CONFIRM_A:
        tot = [main_cell('A', s, W)['credited'] if main_cell('A', s, W) else None for W in WS_A]
        order[s] = tot
    breaks = sum(1 for t in order.values() if None in t or any(t[i] > t[i + 1] for i in range(len(t) - 1)))
    checks['P5'] = {'totals_by_W': order, 'tapes_breaking_order': breaks, 'holds': breaks <= 1}
    # P6: growing reading
    grow = {}
    for c in cells:
        if c['reading'] != 'growing':
            continue
        f = main_cell(c['law'], c['seed'], c['W'])
        share = c['late_cause_closings'] / c['credited'] if c['credited'] else 0
        grow[c['case']] = {'late_share': round(share, 3), 'depth': c['greatest_depth'],
                           'frozen_depth': f['greatest_depth'] if f else None, 'credited': c['credited'],
                           'frozen_credited': f['credited'] if f else None,
                           'ok': (share <= (0.10 if c['W'] <= 100 else 0.30)) and f is not None and
                           abs(c['greatest_depth'] - f['greatest_depth']) <= 1}
    checks['P6'] = {'cells': grow, 'holds': bool(grow) and all(v['ok'] for v in grow.values())}
    # P7: caps
    capc = {}   # P7 keeps its registered window, width up to 3W (the deviation moved only P1, P2, P3 and P5)
    for c in cells:
        if c['cap'] == 12 and c['kmax_original'] == 4:
            continue
        f = main_cell(c['law'], c['seed'], c['W'])
        mine, theirs = c['to_3W'], f['to_3W'] if f else None
        capc[c['case']] = {'depth': mine['greatest_depth'], 'credited': mine['credited'],
                           'frozen_depth': theirs['greatest_depth'] if f else None,
                           'frozen_credited': theirs['credited'] if f else None,
                           'ok': f is not None and mine['greatest_depth'] == theirs['greatest_depth'] and
                           abs(mine['credited'] - theirs['credited']) < 0.1 * max(1, theirs['credited'])}
    checks['P7'] = {'cells': capc, 'holds': bool(capc) and all(v['ok'] for v in capc.values())}
    # P8: law B
    b_cells = [c for c in cells if c['law'].startswith('B') and c['reading'] == 'frozen' and c['cap'] == 12
               and c['kmax_original'] == 4]
    gb = Counter(c['greatest_depth'] for c in b_cells)
    badb = [c['case'] for c in b_cells if not (c['class2_writes'] and 0.5 <= c['credited'] / c['class2_writes'] <= 1.5)]
    checks['P8'] = {'greatest_depth_cells': dict(sorted(gb.items())), 'cells': len(b_cells), 'P3_outside': badb,
                    'holds': sum(v for k, v in gb.items() if k >= 4) == 0 and gb.get(3, 0) <= 6 and not badb}
    out = {'missing': missing, 'cells': cells, 'rates_by_ratio_bin': rates, 'checks': checks}
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
    print('missing', len(missing))
    for c in cells:
        print(c['case'], c['births_read'], c['final_ratio'], c['old_writes'], c['class2_writes'], c['credited'],
              c['by_depth'], c['new_by_depth'], c['cause_bound_below_depth'], c['late_cause_closings'])
    for k, v in checks.items():
        print(k, json.dumps(v, default=str)[:600])


if __name__ == '__main__':
    main()
