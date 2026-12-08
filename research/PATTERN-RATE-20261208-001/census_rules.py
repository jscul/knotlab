"""The race census of census.py on histories of two other old-third rules (the scaffold test of A477): a third uniform
within one step, or within two steps, of the paying pair (grow_rules.py, b = 1/2, seeds 0–17 that grow), beside the walk
law at b = 1/2 from census.json. Run from the repository root:
  .venv/bin/python -B research/PATTERN-RATE-20261208-001/census_rules.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import census  # noqa: E402


def main():
    res = {'walk_c0.5': json.loads((HERE / 'census.json').read_text())['walk_c0.5']}
    for r in (1, 2):
        paths = []
        for p in sorted((HERE / 'histories').glob(f'L{r}_c0.5_s*_b900.json.gz')):
            h = json.loads(gzip.decompress(p.read_bytes()))
            if h['stalled_after_births'] is None:
                paths.append(p)
        recs, by_third, names = [], defaultdict(Counter), []
        for p in paths:
            rr, nk, nn = census.attempts(p)
            names.append(nn)
            for x in rr:
                third = min(2, 3 * x['born'] // nk)
                for race in ('launch', 'race2', 'race3', 'race4'):
                    if race in x:
                        by_third[(race, third)][x[race]] += 1
            recs += rr
        tot = {race: Counter(x[race] for x in recs if race in x) for race in ('launch', 'race2', 'race3', 'race4')}
        share = lambda c, key: round(c[key] / max(1, sum(v for kk, v in c.items() if kk != 'open')), 4)
        res[f'L{r}_c0.5'] = {'histories': len(paths), 'names_range': [min(names), max(names)], 'attempts': len(recs),
                             'races': {k: dict(v) for k, v in tot.items()},
                             'shares': {'launch ok': share(tot['launch'], 'ok'), 'race2 u': share(tot['race2'], 'u'),
                                        'race3 v_on_yz': share(tot['race3'], 'v_on_yz'),
                                        'race4 old_inside': share(tot['race4'], 'old_inside')},
                             'shares_by_third': {f'{rc} {t}': share(by_third[(rc, t)], key) for rc, key in
                                                 (('launch', 'ok'), ('race2', 'u')) for t in range(3)}}
        print(f'L{r}', res[f'L{r}_c0.5']['histories'], res[f'L{r}_c0.5']['names_range'], res[f'L{r}_c0.5']['shares'],
              res[f'L{r}_c0.5']['shares_by_third'], res[f'L{r}_c0.5']['races'], flush=True)
    (HERE / 'census_rules.json').write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
