"""Read the study's growth records (bench/grow/) and summarise: menu completeness, distance mix, no-partner share."""
import json, glob, os, sys
from collections import Counter
from math import comb
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'bench', 'grow')
for tag in ['W013578', 'W01357', 'W13578', 'W02467', 'W024678', 'control']:
    dist = Counter(); complete = 0; states = 0; frac = []; nop = []; sumrows = []
    for s in range(1, 17):
        rows = [json.loads(l) for l in open(os.path.join(G, f'{tag}_s{s}.jsonl'))]
        recs = [r for r in rows if 'payment' in r and 'names' in r]
        summ = [r for r in rows if r.get('summary')][0]
        sumrows.append(summ)
        for r in recs:
            dist[min(r['distance'], 3)] += 1
            n = r['names'] - r['no_partner']
            states += 1
            complete += (r['legal_name_pairs'] == comb(n, 2))
            frac.append(r['legal_name_pairs'] / comb(r['names'], 2))
            nop.append(r['no_partner'] / r['names'])
    tot = sum(dist.values())
    print(tag, 'payments', tot, 'distance mix', {k: round(v / tot, 3) for k, v in sorted(dist.items())},
          '| states with complete menu among eligible', f'{complete}/{states}',
          '| mean legal share of all name pairs', round(sum(frac) / len(frac), 3),
          '| mean no-partner share', round(sum(nop) / len(nop), 4))
