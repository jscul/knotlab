"""Controls for the census (the advisor's).

- positive: two least stages of the kind laid in a row (the two-pin study's build eq_same 6 + eq_same 6 on (0, 4)); its
  kinds are read by the rate study's reader, and the census must find the seven-name set with a middle (two kinds of the
  stage covering it).
- explicit pins: law-A seed 9 at read 300 with the kinds study's check-set pins (21, 51, =) and (23, 44, =).
- matched: shared pin pairs not on a kind, (a, b, s1) and (a, c, s2) with a, b, c drawn (seed) from names below 40 (where
  the kinds sit), excluding any kind's pinned pair, 40 per history: on 40 law-A and 20 walk-law histories holding the kind
  at 150 names, and on 30 law-A and 30 walk-law growing histories holding none (frozen seeds, the first in order).
Run from the repository root:
  .venv/bin/python -B research/LAYER-SCALE-20261209-001/controls.py PART OUT.json [LAW]
PART is positive, explicit, matched_holding or matched_none.
"""
from itertools import combinations
from pathlib import Path
import gzip
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/KIND-RATE-20261209-001'))
sys.path.insert(0, str(ROOT / 'research/TWO-PINS-20261209-001'))
import layer_census as L   # noqa: E402
import rate_by_size as RB   # noqa: E402


def matched_pins(knots, kinds, rng, k=40):
    names = sorted(v for v in {v for kk in knots for v in kk} if v < 40)
    kp = {tuple(sorted(x['pair'])) for x in kinds}
    out = set(); tries = 0
    while len(out) < k and tries < 10000:
        tries += 1
        a, b, c = rng.sample(names, 3)
        if tuple(sorted((a, b))) in kp or tuple(sorted((a, c))) in kp:
            continue
        out.add(((min(a, b), max(a, b), rng.randint(0, 1)), (min(a, c), max(a, c), rng.randint(0, 1))))
    return sorted(out)


def main():
    part, outp = sys.argv[1], sys.argv[2]
    res = []
    if part == 'positive':
        import build as B
        F, G = B.stages()
        stage, why, m = B.lay(F['eq_same_10#6'][1], G['eq_same_10#6'][1], (0, 4))
        kinds = RB.read_kind(stage, random.Random(1))[0]
        rd = L.Reader(stage)
        sets, events, tally = L.census(stage, kinds, random.Random(1), rd)
        for x in sets:
            x['middle'] = L.middle(x['set'], kinds)
        res.append({'case': 'built two kinds in a row', 'kinds': len(kinds), 'tally': dict(tally), 'sets': sets, 'events': events})
    elif part == 'explicit':
        sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
        import native as N
        st, acc = N.history('A_s9'); kn = st + acc
        kn = kn[:next(i for i, k in enumerate(kn) if max(k) >= 300)]
        kinds = RB.read_kind(kn, random.Random(1))[0]
        rd = L.Reader(kn)
        sets, events, tally = L.census(kn, kinds, random.Random(1), rd, pin_pairs=[((21, 51, 0), (23, 44, 0))])
        for x in sets:
            x['middle'] = L.middle(x['set'], kinds)
        res.append({'case': 'A_s9 read 300, explicit pins', 'kinds': len(kinds), 'tally': dict(tally), 'sets': sets, 'events': events})
    else:
        law = sys.argv[3]
        rows = []
        for f in sorted((ROOT / 'research/KIND-RATE-20261209-001/out').glob(f'rate_{law}_*.json'), key=lambda p: int(p.stem.split('_')[-1])):
            rows.extend(json.loads(f.read_text())['rows'])
        grow_rows = [r for r in rows if not r['stalled']]
        if part == 'matched_holding':
            pick = [r for r in grow_rows if r['reads']['150'].get('sets')][:40 if law == 'A' else 20]
        else:
            pick = [r for r in grow_rows if not r['reads']['150'].get('sets')][:30]
        for r in pick:
            t0 = time.time()
            v = r['reads']['150']
            kn = L.regrow(law, r['seed'], v['births'])
            rng = random.Random(r['seed'])
            pp = matched_pins(kn, v['sets'], rng)
            rd = L.Reader(kn)
            sets, events, tally = L.census(kn, v['sets'], rng, rd, pin_pairs=pp, all_kinds=v['sets'])
            for x in sets:
                x['middle'] = L.middle(x['set'], v['sets'])
            res.append({'case': part, 'law': law, 'seed': r['seed'], 'kinds': len(v['sets']), 'tally': dict(tally),
                        'sets': sets, 'events': events, 'seconds': round(time.time() - t0, 1)})
            print(r['seed'], len(v['sets']), len(events), len(sets), res[-1]['seconds'], flush=True)
            Path(outp).write_text(json.dumps(res) + '\n')
    Path(outp).write_text(json.dumps(res) + '\n')
    for x in res[:3]:
        print(x['case'], x.get('kinds'), x['tally'], [(s['set'], s['middle']['found']) for s in x['sets']][:5], flush=True)


if __name__ == '__main__':
    main()
