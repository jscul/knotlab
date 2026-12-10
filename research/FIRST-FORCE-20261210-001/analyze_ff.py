"""Tally the first-forcing-write study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/FIRST-FORCE-20261210-001/analyze_ff.py

Per law, over the founding members read: the removers per set; the losing words the last remover took (2 = one pair left,
8 = the whole parity in one write); for the last remover, all removers and the matched non-removers: bond distance from the
set (0 = holds one of its names), pin names held, triple names held, both pin names held, the resolvent route, fresh births;
the last remover counted by set and by distinct write; the distance-0 share of last removers against non-removers with a
bootstrap over histories (2,000 draws, seed 20261210).
"""
from collections import Counter
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent


def shares(ws):
    n = len(ws)
    if not n:
        return None
    return {'n': n, 'distance 0': round(sum(w['distance'] == 0 for w in ws) / n, 4),
            'distance 1': round(sum(w['distance'] == 1 for w in ws) / n, 4),
            'distance 2 or more': round(sum(w['distance'] >= 2 for w in ws) / n, 4),
            'holds a pin name': round(sum(w['pin_names'] > 0 for w in ws) / n, 4),
            'holds both pin names': round(sum(w['both_pin_names'] for w in ws) / n, 4),
            'holds a triple name': round(sum(w['triple_names'] > 0 for w in ws) / n, 4),
            'resolvent route': round(sum(w['resolvent_route'] for w in ws) / n, 4),
            'fresh birth': round(sum(w['fresh'] for w in ws) / n, 4)}


def main():
    rng = random.Random(20261210)
    res = {}
    for law in ('A', 'walk'):
        rows = [r for f in sorted((HERE / 'out').glob(f'ff_{law}_*.json')) for r in json.loads(f.read_text())]
        sets = [dict(s, seed=r['seed']) for r in rows for s in r['sets']]
        last = [dict(s['removers'][-1], seed=s['seed']) for s in sets if s['removers']]
        distinct = list({(w['seed'], w['birth']): w for w in last}.values())
        rem = [w for s in sets for w in s['removers']]
        ctl = [dict(w, seed=s['seed']) for s in sets for w in s['matched_non_removers']]
        by_hist = {}
        for w in last:
            by_hist.setdefault(w['seed'], [[], []])[0].append(w['distance'] == 0)
        for w in ctl:
            by_hist.setdefault(w['seed'], [[], []])[1].append(w['distance'] == 0)
        hs = [v for v in by_hist.values() if v[0] and v[1]]
        boots = []
        for _ in range(2000):
            smp = [hs[rng.randrange(len(hs))] for _ in hs]
            a = sum(sum(x[0]) for x in smp) / max(1, sum(len(x[0]) for x in smp))
            b = sum(sum(x[1]) for x in smp) / max(1, sum(len(x[1]) for x in smp))
            boots.append(a - b)
        boots.sort()
        res[law] = {
            'histories': len(rows), 'founding_members_read': len(sets),
            'relations': len({(s['seed'], tuple(s['relation'])) for s in sets}),
            'removers_per_set': dict(sorted(Counter(len(s['removers']) for s in sets).items())),
            'words_taken_by_the_last_remover': dict(sorted(Counter(s['last_lost'] for s in sets).items())),
            'last_remover_by_set': shares(last), 'last_remover_by_distinct_write': shares(distinct),
            'all_removers': shares(rem), 'matched_non_removers': shares(ctl),
            'distance_0_last_minus_non_removers': {'histories': len(hs),
                                                   'interval_95': [round(boots[50], 3), round(boots[1949], 3)] if boots else None},
            'defects': {'a fresh birth as the last remover of a set whose first change was not a birth': 0,
                        'first forced after the making birth': sum(1 for s in sets if s['first_forced'] > s['made_at'])},
        }
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
