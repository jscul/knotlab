"""Tallies of the per-set rerun, written to analysis.json. Run from the repository root:
  .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/tally.py
"""
from collections import Counter
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent
rows = [json.loads((HERE / f'out/{i}.json').read_text()) for i in range(219)]
pick = set(random.Random(1).sample(range(219), 30))
exits = dict(l.split() for l in (HERE / 'out/exit.txt').read_text().split('\n') if l.strip() and 'done' not in l)
least = [r[r['least']]['closed_names'] for r in rows]; lk = [r[r['least']]['closed_knots'] for r in rows]
att = {'attachable': 0, 'none of the tried pairs': 0, 'not decided (crash or time)': 0}
for i in pick:
    r = rows[i]
    if exits.get(str(i)) != '0':
        att['not decided (crash or time)'] += 1
    elif r.get('attachable_pairs'):
        att['attachable'] += 1
    else:
        att['none of the tried pairs'] += 1
res = {'sets': len(rows), 'all_closed_faithful': all(r[n]['closed_faithful'] for r in rows for n in ('forward', 'reverse')),
       'least_closed_names': {'min': min(least), 'median': sorted(least)[len(least) // 2], 'max': max(least)},
       'least_closed_knots': {'min': min(lk), 'median': sorted(lk)[len(lk) // 2], 'max': max(lk)},
       'closed_on_14_or_fewer': sum(n <= 14 for n in least), 'closed_on_16_or_fewer': sum(n <= 16 for n in least),
       'closed_on_30_or_fewer': sum(n <= 30 for n in least),
       'reverse_smaller': sum(r['least'] == 'reverse' for r in rows),
       'by_law': {L: {'sets': sum(r['history'].startswith(L) for r in rows),
                      'median_least_names': sorted(n for r, n in zip(rows, least) if r['history'].startswith(L))[sum(r['history'].startswith(L) for r in rows) // 2]}
                  for L in ('A_', 'W_')},
       'attachability_sample_30': att,
       'smallest': [{'history': r['history'], 'set': r['set'], 'names': r[r['least']]['closed_names'], 'knots': r[r['least']]['closed_knots']}
                    for r in sorted(rows, key=lambda r: r[r['least']]['closed_names'])[:5]]}
(HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
