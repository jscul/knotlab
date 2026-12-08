"""Apply the frozen decision rule to implied_knots.json.

For each tape, among implied knots of 4 to 8 names, the share missing two or more pairs, each knot weighted by one over its
missed pairs (the sampler hits a set in proportion to its pairs), in the lower and upper classes of a layer scaffold (D1 by
names, D2 by what made it). The class difference at each size present in both classes is averaged, weighted by the lesser
count. An arm changes going up when at least 7 of its 8 tapes go up under both scaffolds.
Run from the repository root:
  .venv/bin/python -B research/KINDS-UP-20261208-001/analyze.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def share(ks):
    w = sum(1 / k['pairs'] for k in ks)
    return sum(1 / k['pairs'] for k in ks if k['pairs'] >= 2) / w if w else None


def tape_diff(ks, scaffold):
    diffs, weights = [], []
    for n in range(4, 9):
        lo = [k for k in ks if k['size'] == n and k[scaffold] == 'lower']
        up = [k for k in ks if k['size'] == n and k[scaffold] == 'upper']
        if lo and up:
            diffs.append(share(up) - share(lo)); weights.append(min(len(lo), len(up)))
    if not weights:
        return None
    return sum(d * w for d, w in zip(diffs, weights)) / sum(weights)


def main():
    rows = json.loads((HERE / 'implied_knots.json').read_text())
    by_stage = defaultdict(list)
    for r in rows:
        by_stage[(r['arm'], r['stage'])].append(r)
    arms = defaultdict(dict)
    for (arm, stage), ks in by_stage.items():
        ks = [k for k in ks if 4 <= k['size'] <= 8]
        arms[arm][stage] = {s: tape_diff(ks, s) for s in ('d1', 'd2')}
    out = {'arms': {}, 'kinds': {}, 'checks': [], 'others': 0}
    for arm, tapes in arms.items():
        res = {}
        for s in ('d1', 'd2'):
            vals = [v[s] for v in tapes.values()]
            res[s] = {'up': sum(1 for x in vals if x is not None and x > 0), 'down': sum(1 for x in vals if x is not None and x < 0),
                      'none': sum(1 for x in vals if x is None), 'per_tape': {t: (round(v[s], 3) if v[s] is not None else None) for t, v in tapes.items()}}
        if res['d1']['up'] >= 7 and res['d2']['up'] >= 7:
            verdict = 'the kind changes going up'
        elif res['d1']['down'] >= 7 and res['d2']['down'] >= 7:
            verdict = 'the kind changes going down'
        elif max(res['d1']['up'], res['d1']['down']) >= 7 or max(res['d2']['up'], res['d2']['down']) >= 7:
            verdict = 'about the layer definition'
        else:
            verdict = 'no change seen'
        res['verdict'] = verdict
        out['arms'][arm] = res
    for arm in arms:
        ks = [r for r in rows if r['arm'] == arm]
        out['kinds'][arm] = {
            'by_d1_size_pairs_kind': Counter(f"{r['d1']}|{r['size']}|{r['pairs']}|{r['kind']}" for r in ks).most_common(),
            'implied_knots': len(ks),
            'four_or_more_pairs_with_an_upper_born_name': sum(1 for r in ks if r['pairs'] >= 4 and r['upper_born'] > 0),
            'max_pairs': max((r['pairs'] for r in ks), default=0)}
    out['checks'] = [r for r in rows if r['kind'] == 'check']
    out['others'] = sum(1 for r in rows if r['kind'] == 'other')
    out['affine_four_plus_pairs'] = Counter(r['kind'] for r in rows if r['pairs'] >= 4 and r['kind'] in ('choice', 'check'))
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    for arm, res in out['arms'].items():
        print(arm, res['verdict'], 'D1 up/down/none', res['d1']['up'], res['d1']['down'], res['d1']['none'], 'D2', res['d2']['up'], res['d2']['down'], res['d2']['none'])
    print('checks:', len(out['checks']), 'others:', out['others'], 'affine 4+ pairs by kind:', dict(out['affine_four_plus_pairs']))


if __name__ == '__main__':
    main()
