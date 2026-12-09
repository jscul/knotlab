"""Checks after the run, from the stored outputs (no new reads). Run from the repository root:
  .venv/bin/python -B research/NEWBORN-FACTS-20261209-001/post_checks.py
"""
from collections import Counter
from pathlib import Path
import json

D = Path(__file__).resolve().parent / 'out'


def main():
    res = {}
    for law in ('A', 'walk'):
        rows = [r for f in sorted(D.glob(f'nb_{law}_*.json')) for r in json.loads(f.read_text())]
        # the base for the events share: first-change events of the kinds at 150 names, and of the new kinds
        ev150 = {(r['seed'], k['first_change']): k['first_is_newborn'] for r in rows for k in r['kinds_150_routes']}
        evnew = {(r['seed'], k['first_change']): k['first_is_newborn'] for r in rows for k in r['new_kinds']}
        # the largest groups of kinds made by one write, with the write and how many of the kinds hold its names
        groups = Counter((r['seed'], k['made_at']) for r in rows for k in r['new_kinds'])
        big = []
        for (sd, b), c in groups.most_common(5):
            r = next(x for x in rows if x['seed'] == sd)
            ks = [k for k in r['new_kinds'] if k['made_at'] == b]
            names = Counter(v for k in ks for v in k['set'])
            big.append({'seed': sd, 'birth': b, 'kinds': c, 'fresh': b in set(r['fresh_indices']),
                        'names_in_every_kind': [v for v, n in names.items() if n == c],
                        'first_changes': dict(Counter(k['first_change'] for k in ks).most_common(3))})
        tw = []
        for r in rows:
            for o in r['offers']:
                for t in o.get('newborns_150_to_end', []):
                    tw.append((r['seed'], o['pair'], t['newborn'], t['birth'], o['set'], t['set']))
        a1 = [dict(seed=r['seed'], **{k: e[k] for k in ('set', 'first_change', 'pair', 'twin_of', 'parent_copy')})
              for r in rows for e in r['new_kinds'] if e['first_is_newborn'] and e['made_at'] == e['first_change']]
        res[law] = {
            'events_150': len(ev150), 'events_150_at_a_newborn': sum(ev150.values()),
            'events_new': len(evnew), 'events_new_at_a_newborn': sum(evnew.values()),
            'largest_one_write_groups': big, 'twins_150_to_end': tw,
            'one_write_new_kinds': a1,
            'kinds_end_per_history': round(sum(r['kinds_end'] for r in rows) / len(rows), 2),
        }
    (D.parent / 'post_checks.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1)[:6000])


if __name__ == '__main__':
    main()
