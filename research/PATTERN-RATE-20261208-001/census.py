"""Race by race: how the first protected writes at every fresh name end, on stored histories of the walk law and law A.

For each fresh name y (born on a pair (a, c)), the races of the attempt are read off the history in order, each ending at
the first later knot touching the enrolled names D:
  launch    D = {y}: success when the knot is a fresh name z on a pair of y;
  race 2    D = {y, z}: the knot's type among fresh on (y, z) [u], or anything else;
  race 3    after u on (y, z), D = {y, z, u}: fresh on (y, z) [v], fresh on (y, u), fresh on (z, u), an old write inside D, or
            anything else;
  race 4    after v on (y, z), D = {y, z, u, v}: an old write inside D (the pattern (y,z,u), (y,z,v), (y,u,v) and its
            relatives), a fresh write on a pair inside D, or anything else.
A race with no later touching knot is open. Shares are of resolved races, overall and by thirds of y's birth index, and
compared with Lemma 2's lower bounds and the referee's upper bounds (the advisor's table). Exact control: launches still
open when name W is born equal the names in exactly one knot then (`size_1` of PROTECTED-SETS' counts); this control is
named but not run here. An old write inside {y, z, u} cannot occur in race 3 (the only triple on those names is written).
Run from the repository root: .venv/bin/python -B research/PATTERN-RATE-20261208-001/census.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARMS = {
    'walk_c0.5': [ROOT / f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.5_s{s}_b900.json.gz' for s in range(16)],
    'walk_c0.9': [ROOT / f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz'
                  for s in (1, 3, 4, 6, 7, 8, 9, 10, 11, 14, 16, 17, 21, 24, 31, 33)],
    'lawA_c0.5': [ROOT / f'research/ONE-LAW-CHANCE-20261208-001/histories/A_c0.5_s{s}_b1200.json.gz' for s in range(16)],
}


def read(path):
    h = json.loads(gzip.decompress(path.read_bytes()))
    knots = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    born, inc = {}, defaultdict(list)
    for j, k in enumerate(knots):
        for v in k:
            if v not in born:
                born[v] = j
            inc[v].append(j)
    return knots, born, inc


def first_touch(D, after, inc):
    js = [j for v in D for j in inc[v] if j > after]
    return min(js) if js else None


def classify(knots, born, j, D):
    k = knots[j]
    new = [v for v in k if born[v] == j]
    if new:
        pair = tuple(sorted(v for v in k if v != new[0]))
        return ('fresh', pair, new[0])
    return ('old', k, None)


def attempts(path):
    knots, born, inc = read(path)
    out = []
    names = sorted(born, key=born.get)
    for y in names:
        if y < 4:            # the theorem's attempts start at name 4
            continue
        rec = {'y': y, 'born': born[y]}
        j = first_touch({y}, born[y], inc)
        if j is None:
            rec['launch'] = 'open'
            out.append(rec)
            continue
        kind, pair, z = classify(knots, born, j, {y})
        if not (kind == 'fresh' and y in pair):
            rec['launch'] = 'fail'
            out.append(rec)
            continue
        rec['launch'] = 'ok'
        j2 = first_touch({y, z}, j, inc)
        if j2 is None:
            rec['race2'] = 'open'
            out.append(rec)
            continue
        kind, pair, u = classify(knots, born, j2, {y, z})
        rec['race2'] = 'u' if (kind == 'fresh' and set(pair) == {y, z}) else 'other'
        if rec['race2'] != 'u':
            out.append(rec)
            continue
        D = {y, z, u}
        j3 = first_touch(D, j2, inc)
        if j3 is None:
            rec['race3'] = 'open'
            out.append(rec)
            continue
        kind, pair, v = classify(knots, born, j3, D)
        if kind == 'fresh' and set(pair) == {y, z}:
            rec['race3'] = 'v_on_yz'
        elif kind == 'fresh' and set(pair) <= D:
            rec['race3'] = 'fresh_inside'
        elif kind == 'old' and set(pair) <= D:
            rec['race3'] = 'old_inside'
        else:
            rec['race3'] = 'other'
        if rec['race3'] != 'v_on_yz':
            out.append(rec)
            continue
        D = {y, z, u, v}
        j4 = first_touch(D, j3, inc)
        if j4 is None:
            rec['race4'] = 'open'
        else:
            kind, pair, w = classify(knots, born, j4, D)
            rec['race4'] = ('old_inside' if kind == 'old' and set(pair) <= D
                            else 'fresh_inside' if kind == 'fresh' and set(pair) <= D else 'other')
        out.append(rec)
    return out, len(knots), max(born) + 1


def main():
    res = {}
    for arm, paths in ARMS.items():
        recs, by_third = [], defaultdict(Counter)
        for p in paths:
            r, nk, nn = attempts(p)
            for x in r:
                third = min(2, 3 * x['born'] // nk)
                for race in ('launch', 'race2', 'race3', 'race4'):
                    if race in x:
                        by_third[(race, third)][x[race]] += 1
            recs += r
        tot = {race: Counter(x[race] for x in recs if race in x) for race in ('launch', 'race2', 'race3', 'race4')}
        res[arm] = {'attempts': len(recs), 'races': {k: dict(v) for k, v in tot.items()},
                    'by_third': {f'{r} {t}': dict(c) for (r, t), c in sorted(by_third.items())}}
        share = lambda c, key: round(c[key] / max(1, sum(v for kk, v in c.items() if kk != 'open')), 4)
        res[arm]['shares'] = {'launch ok': share(tot['launch'], 'ok'), 'race2 u': share(tot['race2'], 'u'),
                              'race3 v_on_yz': share(tot['race3'], 'v_on_yz'),
                              'race3 old_inside': share(tot['race3'], 'old_inside'),
                              'race4 old_inside': share(tot['race4'], 'old_inside')}
        res[arm]['shares_by_third'] = {f'{r} {t}': share(by_third[(r, t)], key) for r, key in
                                       (('launch', 'ok'), ('race2', 'u'), ('race3', 'v_on_yz'), ('race4', 'old_inside'))
                                       for t in range(3)}
        print(arm, res[arm]['attempts'], res[arm]['shares'], flush=True)
        print('  by third', res[arm]['shares_by_third'], flush=True)
        print('  counts', res[arm]['races'], flush=True)
    res['bounds'] = {'b=1/2': {'launch': [0.4, 1], 'race2 u': [0.08, 0.25], 'race3 v_on_yz': [0.044, 1 / 6]},
                     'b=9/10': {'launch': [0.069, 1], 'race2 u': [0.0138, 0.25], 'race3 v_on_yz': [0.0077, 1 / 6]}}
    (HERE / 'census.json').write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
