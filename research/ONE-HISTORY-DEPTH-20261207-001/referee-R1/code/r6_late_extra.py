"""Referee R1, claim 6 extras: prefix pairs held only through knots with an upper-born name (the gap in the
'at most 3K' pairs' step), late writes in the first 430/465 births after the 400-name prefix, pooled fresh share."""
import gzip, json
from pathlib import Path
STUDY = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / 'results'
res = {}
fo = [0, 0]
for p in sorted((STUDY / 'histories').glob('*_b*.json.gz')):
    d = json.loads(gzip.decompress(p.read_bytes()))
    if d.get('stalled_after_births') is not None:
        continue
    tag = p.name.split('_b')[0]
    if 'offers' in d and tag != 'A_s0':
        o = {(k, ok): v for k, ok, v in d['offers']}
        fo[0] += o.get(('fresh', 1), 0); fo[1] += o.get(('fresh', 1), 0) + o.get(('fresh', 0), 0)
    knots = [tuple(sorted(k)) for k in d['start']] + [tuple(sorted(k)) for k in d['accepted']]
    row = {}
    for W in (47, 100, 400):
        first = next((i for i, k in enumerate(knots) if max(k) >= W), None)
        if first is None:
            continue
        by_prefix_knots, by_any = set(), set()
        min_gap = None
        K = 0
        for i, k in enumerate(knots):
            a, b, c = k
            prs = [q for q in ((a, b), (a, c), (b, c)) if max(q) < W]
            by_any |= set(prs)
            if c < W:
                by_prefix_knots |= set(prs)
                K += 1
            if i >= first:
                gap = 3 * K - len(by_any)
                min_gap = gap if min_gap is None else min(min_gap, gap)
        late = [i - first + 1 for i in range(first, len(knots)) if knots[i][2] < W]
        row[W] = {'prefix_pairs': len(by_any), 'held_only_through_upper_knots': len(by_any - by_prefix_knots),
                  'min_3K_minus_prefix_pairs_after_prefix': min_gap,
                  'late_first_430': sum(x <= 430 for x in late), 'late_first_465': sum(x <= 465 for x in late)}
    res[tag] = row
    print(tag, json.dumps(row))
res['law_A_confirm_pooled_fresh_accept_share'] = fo[0] / fo[1]
print('pooled fresh share (law A, seeds 2..16)', fo[0] / fo[1], fo)
(OUT / 'r6_late_extra.json').write_text(json.dumps(res, indent=1) + '\n')
