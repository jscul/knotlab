"""Referee R1, claim 4: recount from the tapes the old writes by names on the prefix, per n/W bin, and check the
credited-to-class ratios and P3-P5 (data files only; nothing of the author's is imported).

Bins as registered: n/W in (1, 1.25], (1.25, 1.5], (1.5, 2], (2, 2.5], (2.5, 3], (3, 4], (4, 6], (6, 10], beyond.
"""
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

STUDY = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / 'results'
BINS = (1.25, 1.5, 2, 2.5, 3, 4, 6, 10, 1e9)
CONFIRM_A = (2, 6, 8, 9, 10, 15, 16)


def load(p):
    return json.loads(gzip.decompress(Path(p).read_bytes()))


def tape(law, seed):
    (p,) = list((STUDY / 'histories').glob(f'{law}_s{seed}_b*.json.gz'))
    d = load(p)
    return [tuple(sorted(k)) for k in d['start']] + [tuple(sorted(k)) for k in d['accepted']]


def recount(law, seed, W):
    knots = tape(law, seed)
    first = next((i for i, k in enumerate(knots) if max(k) >= W), None)
    if first is None:
        return None
    n = W
    bins = defaultdict(Counter)
    rows = []
    for i in range(first, len(knots)):
        k = knots[i]
        if max(k) >= n:
            n = max(k) + 1
            b = next(x for x in BINS if n / W <= x)
            bins[b]['births'] += 1
            continue
        b = next(x for x in BINS if n / W <= x)
        bins[b]['births'] += 1
        cls = sum(v < W for v in k)
        bins[b][f'old_{cls}_on_prefix'] += 1
        rows.append((i - first + 1, n, cls))
    return bins, rows


def main():
    res = {'null_compare': {}, 'run_rows_compare': {}}
    nc = load_json = json.loads((STUDY / 'null_classes.json').read_text())
    ncidx = {(r['law'], r['seed'], r['W']): r for r in nc}
    for law, seed in (('A', 2), ('B47', 1), ('A', 9)):
        for W in ((24, 47, 100, 200, 400) if law == 'A' else (47, 100, 200, 400)):
            got = recount(law, seed, W)
            if got is None:
                continue
            bins, rows = got
            mine = {str(b): dict(v) for b, v in sorted(bins.items())}
            theirs = ncidx[(law, seed, W)]['bins']
            res['null_compare'][f'{law}_s{seed}_W{W}'] = mine == theirs
            run = load(STUDY / 'runs' / f'{law}_s{seed}_W{W}_frozen.json.gz')
            rr = [(w[0], w[1], w[2]) for w in run['old_writes']]
            res['run_rows_compare'][f'{law}_s{seed}_W{W}'] = rr == rows[:len(rr)]
    # P3 at n/W <= 2 (deviation) and at <= 3 (as registered), every frozen main cell
    p3 = {}
    for p in sorted((STUDY / 'runs').glob('*_frozen.json.gz')):
        d = load(p)
        W = d['W']
        name = p.name.replace('.json.gz', '')
        out = {}
        for top in (2, 3):
            ow = [w for w in d['old_writes'] if w[1] <= top * W]
            c2 = sum(1 for w in ow if w[2] == 2)
            cr = sum(1 for c in d['closings'] if c['names'] <= top * W)
            out[f'le{top}W'] = [cr, c2, round(cr / c2, 3) if c2 else None]
            cls1 = [w for w in ow if w[2] == 1]
            out[f'class1_le{top}W'] = [len(cls1), sum(w[5] for w in cls1)]
        p3[name] = out
    res['P3'] = p3
    outside2 = {k: v['le2W'][2] for k, v in p3.items() if v['le2W'][2] is None or not 0.5 <= v['le2W'][2] <= 1.5}
    outside3 = {k: v['le3W'][2] for k, v in p3.items() if v['le3W'][2] is None or not 0.5 <= v['le3W'][2] <= 1.5}
    res['P3_outside_le2W'] = outside2
    res['P3_outside_le3W_where_read'] = outside3
    vals = [v['le2W'][2] for k, v in p3.items() if v['le2W'][2] is not None and k not in outside2]
    res['P3_range_inside_le2W'] = [min(vals), max(vals)]
    # P5 totals by W at <= 2W
    p5 = {}
    for s in CONFIRM_A:
        p5[s] = [p3[f'A_s{s}_W{W}_frozen']['le2W'][0] for W in (24, 47, 100, 200, 400)]
    res['P5'] = {'totals': p5, 'tapes_breaking': [s for s, t in p5.items() if any(t[i] > t[i + 1] for i in range(4))]}
    (OUT / 'r4_null.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'P3'}, indent=0))
    print('A_s2_W400 class1 at <=2W', p3['A_s2_W400_frozen']['class1_le2W'])


if __name__ == '__main__':
    main()
