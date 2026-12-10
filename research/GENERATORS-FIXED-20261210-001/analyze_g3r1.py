"""Summarise G3 (one added knot's implied knots on the count's draws) and R1 (three-part draws one layer up)."""
import json, glob, sys, collections
import numpy as np

def g3(files):
    out = {}
    for n in (21, 27):
        R = [json.loads(l) for f in files if f'_{n}_' in f for l in open(f) if l.strip()]
        res = {}
        for lab, sel in (('three_part', [r for r in R if r['three_part']]), ('other', [r for r in R if not r['three_part']])):
            agg = collections.Counter()
            for r in sel:
                for k, v in r['made_hist'].items(): agg[int(k)] += v
            tot = sum(agg.values())
            oo = sum(r['order_only'] for r in sel); st = sum(r['structural'] for r in sel)
            per_stage_max = [r['made_max'] or 0 for r in sel]
            res[lab] = {'draws': len(sel), 'order_only_share': round(oo / max(1, oo + st), 4),
                        'implied_mean': round(sum(k * v for k, v in agg.items()) / max(1, tot), 2),
                        'implied_zero_share': round(agg[0] / max(1, tot), 3),
                        'implied_ge10_share': round(sum(v for k, v in agg.items() if k >= 10) / max(1, tot), 3),
                        'implied_max': max(per_stage_max) if per_stage_max else None,
                        'median_stage_max': float(np.median(per_stage_max)) if per_stage_max else None}
            if lab == 'three_part':
                res[lab]['order_only_crossing'] = sum(r.get('order_only_crossing', 0) for r in sel)
                res[lab]['structural_crossing'] = sum(r.get('structural_crossing', 0) for r in sel)
        out[n] = res
    return out

def r1(files):
    out = {}
    for n in (21, 27):
        R = [json.loads(l) for f in files if f'_{n}_' in f for l in open(f) if l.strip()]
        out[n] = {'three_part_draws': len(R),
                  'majority_six_words': sum(r['majority_words'] == 6 for r in R),
                  'majority_one_colour_share_max': max(r['majority_one_colour_share'] for r in R),
                  'unanimity_six_words': sum(r['uniform_parts_hist'].get('3', 0) == 6 for r in R),
                  'parity_eight_words': sum(len(r['parity_words']) == 8 for r in R),
                  'busiest_six_words': sum(r['busiest_words'] == 6 for r in R),
                  'two_uniform_differ_median': float(np.median([r['two_uniform_differ'] for r in R]))}
    return out

if __name__ == '__main__':
    d = sys.argv[1]
    print(json.dumps({'G3': g3(sorted(glob.glob(d + '/mk_*.jsonl'))), 'R1': r1(sorted(glob.glob(d + '/top_*.jsonl')))}, indent=1))
