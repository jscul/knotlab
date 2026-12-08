"""Referee R1: recount the headline, the power and the null classes from the data files only.

Reads runs/*.json.gz (the author's census output) and histories/*.json.gz (the tapes). Imports nothing of the author's.
Writes results/r1_tables.json.
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json

STUDY = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / 'results'
CONFIRM_A = (2, 6, 8, 9, 10, 15, 16)


def load(p):
    return json.loads(gzip.decompress(p.read_bytes()))


def tape(law, seed):
    (p,) = list((STUDY / 'histories').glob(f'{law}_s{seed}_b*.json.gz'))
    d = load(p)
    return [tuple(sorted(k)) for k in d['start']], [tuple(sorted(k)) for k in d['accepted']], d


def main():
    res = {}
    runs = sorted((STUDY / 'runs').glob('*.json.gz'))
    per_case = {}
    shas = Counter()
    for p in runs:
        d = load(p)
        shas[d['reader_sha256']] += 1
        W = d['W']
        ow = d['old_writes']
        cl = d['closings']
        # consistency between the two tables
        cred_rows = [w for w in ow if w[5]]
        assert len(cred_rows) == len(cl), p.name
        dmax_rows = max((w[6] for w in ow), default=0)
        dmax_cl = max((c['depth'] for c in cl), default=0)
        nom = Counter(c.get('nominal_depth', c['depth']) for c in cl)
        row = {'W': W, 'law': d['law'], 'seed': d['seed'], 'reading': d['reading'], 'cap': d['cap'],
               'kmax_original': d['kmax_original'], 'births_read': d['births_read'], 'final_ratio': d['final_ratio'],
               'old_writes': len(ow), 'credited': len(cl), 'greatest_depth_rows': dmax_rows,
               'greatest_depth_closings': dmax_cl, 'nominal_depth_counts': dict(nom)}
        for top in (2.0, 3.0, None):
            key = 'all' if top is None else f'le{top:g}W'
            sel = [w for w in ow if top is None or w[1] <= top * W]
            selc = [c for c in cl if top is None or c['names'] <= top * W]
            three_up = [w for w in sel if w[2] == 0]
            row[key] = {'old_writes': len(sel), 'credited': len(selc),
                        'class_counts': dict(Counter(w[2] for w in sel)),
                        'credited_by_class': dict(Counter(w[2] for w in sel if w[5])),
                        'three_upper': len(three_up), 'three_upper_credited': sum(w[5] for w in three_up),
                        'three_upper_with_candidates': sum(1 for w in three_up if w[3] > 0)}
        per_case[p.stem.replace('.json', '')] = row
    res['reader_sha256_counts'] = dict(shas)
    res['cases'] = per_case
    res['n_cases'] = len(per_case)
    res['greatest_depth_over_all_cases'] = max(r['greatest_depth_rows'] for r in per_case.values())
    res['cases_with_depth_ge2'] = [k for k, r in per_case.items() if max(r['greatest_depth_rows'], r['greatest_depth_closings']) >= 2]
    # law A pooled table at width <= 2W, seven confirmatory tapes
    table = {}
    for W in (24, 47, 100, 200, 400):
        rows = [per_case[f'A_s{s}_W{W}_frozen'] for s in CONFIRM_A]
        cr = [r['le2W']['credited'] for r in rows]
        three = [r['le2W']['three_upper'] for r in rows]
        three3 = [r['le3W']['three_upper'] for r in rows]
        ow = [r['le2W']['old_writes'] for r in rows]
        table[W] = {'credited_per_tape': sum(cr) / len(cr), 'per_prefix_name': sum(cr) / len(cr) / W,
                    'per_old_write': sum(cr) / sum(ow), 'three_upper_range_le2W': [min(three), max(three)],
                    'three_upper_range_le3W': [min(three3), max(three3)],
                    'three_upper_credited_le2W': sum(r['le2W']['three_upper_credited'] for r in rows),
                    'greatest': max(r['greatest_depth_rows'] for r in rows)}
    res['law_A_table_le2W'] = table
    # law B cells at <= 2W
    lb = {}
    for k, r in per_case.items():
        if r['law'].startswith('B') and r['reading'] == 'frozen':
            lb[k] = {'per_prefix_name_le2W': r['le2W']['credited'] / r['W'], 'greatest': r['greatest_depth_rows'],
                     'three_upper_le2W': r['le2W']['three_upper']}
    res['law_B_le2W'] = lb
    # long read on W = 47 (to the end)
    lr = {}
    for s in (0,) + CONFIRM_A:
        r = per_case[f'A_s{s}_W47_frozen']
        lr[s] = r['all']
    res['A_W47_whole_read'] = lr
    # beyond 10W pooled over the seven confirmatory tapes
    beyond = Counter()
    bins = (1.25, 1.5, 2, 2.5, 3, 4, 6, 10, 1e9)
    bin_rows = defaultdict(Counter)
    for s in CONFIRM_A:
        d = load(STUDY / 'runs' / f'A_s{s}_W47_frozen.json.gz')
        for w in d['old_writes']:
            b = next(x for x in bins if w[1] / 47 <= x)
            br = bin_rows[b]
            br['writes'] += 1
            br['credited'] += w[5]
            br[f'class{w[2]}'] += 1
            br[f'credited_class{w[2]}'] += w[5]
    res['A_W47_pooled_by_bin'] = {str(b): dict(v) for b, v in sorted(bin_rows.items())}
    # per-tape early/late rates for P4 (n/W <= 3 vs > 6)
    p4 = {}
    for s in CONFIRM_A:
        d = load(STUDY / 'runs' / f'A_s{s}_W47_frozen.json.gz')
        e = [w for w in d['old_writes'] if w[1] / 47 <= 3]
        l = [w for w in d['old_writes'] if w[1] / 47 > 6]
        p4[s] = [sum(w[5] for w in e) / len(e), sum(w[5] for w in l) / len(l), len(e), len(l)]
    res['P4_rates'] = p4
    (OUT / 'r1_tables.json').write_text(json.dumps(res, indent=1) + '\n')
    print('cases', res['n_cases'], 'greatest depth', res['greatest_depth_over_all_cases'], res['cases_with_depth_ge2'])
    print('reader shas', res['reader_sha256_counts'])
    for W, v in table.items():
        print(W, json.dumps(v))
    for k, v in lr.items():
        print('W47 whole', k, v['old_writes'], v['three_upper'], v['three_upper_credited'], v['credited'])
    print('P4', p4)
    for b, v in res['A_W47_pooled_by_bin'].items():
        c2 = v.get('credited_class2', 0) / max(1, v.get('class2', 0))
        print('bin', b, v['writes'], v['credited'], round(v['credited'] / v['writes'], 3), 'class2 credited share',
              round(c2, 3), 'class2 share of writes', round(v.get('class2', 0) / v['writes'], 3), 'class0', v.get('class0', 0))
    for k, v in sorted(lb.items()):
        print(k, v)


if __name__ == '__main__':
    main()
