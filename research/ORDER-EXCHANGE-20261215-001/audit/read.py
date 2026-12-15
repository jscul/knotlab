"""Independent checks of order, calibration and common exterior counts on named histories."""

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter


OLD = Path(__file__).resolve().parents[2] / 'PAIR-FORECAST-20261215-001'
sys.path.insert(0, str(OLD / 'audit'))
from maps_replay import replay, role_groups


def measured(tape):
    diagram, root, living, _ = replay(tape)
    z = diagram.count(root, living)
    values = {}
    groups = role_groups(tape)
    for i, a in enumerate(groups):
        for j, b in enumerate(groups[i:], i):
            pairs = list(combinations(a, 2) if i == j else product(a, b))
            if not pairs:
                continue
            x, y = pairs[0]
            other = living - {x, y}
            zz, zo, oz, oo = (diagram.fixes(root, {x:s, y:t})
                               for s, t in product(range(2), repeat=2))
            k = diagram.count(zo, other) + diagram.count(oz, other)
            e = diagram.count(diagram.apply(True, zz, oo), other)
            o = diagram.count(diagram.apply(True, zo, oz), other)
            d = Fraction(k - 2*o, z)
            r = 1 - 2*Fraction(k, z)
            c = 2 ** (len(living) - 1) - k
            for p, q in pairs:
                values[p,q] = values[q,p] = c, d, r, e, o
    return z, living, values


@cache
def check(tape):
    z, living, data = measured(list(map(list, tape)))
    pairs = list(combinations(sorted(living), 2))
    levels = sorted({data[p][1] for p in pairs})
    ranks = {d:i for i,d in enumerate(levels)}
    r = {(i,j): v[2] for (i,j),v in data.items()}
    levels_observed = {p:ranks[data[p][1]] for p in pairs}
    all_corr = [p for p in pairs if r[p]]
    third = {p for p in all_corr if any(r[x,k] for x in p for k in living if k not in p)}
    reps = [p for p in third if levels_observed[p] == 0]
    sites = []
    for p in reps:
        if not any(set(p) & set(q) or r[p[0],q[0]] ** 2 == abs(r[p]*r[q]) for q in sites):
            sites.append(p)
    for p in pairs:
        _, d, corr, e, o = data[p]
        assert (e + o > 0) == (d < Fraction(1, 2))
        if not corr:
            assert e == o
            continue
        i,j = p
        h, count = Fraction(1), 0
        if p in third:
            for x,y in sites:
                if i == x or j == y:
                    x,y = y,x
                strength = abs(r[x,y])
                if abs(r[i,x]*r[y,j]) == abs(corr) * strength:
                    count += 1
                    h *= 1 - strength
            assert 1 - 2*d == h - (2**count - 1)*corr
        else:
            assert d == 0
        if p in third or corr != Fraction(-1, 3):
            assert e - o == 2**count*z*corr/2
    by_level = Counter(levels_observed.values())
    return ({p:data[p][0] for p in pairs}, [by_level[k] for k in range(len(levels))],
            len(all_corr), len(third), len(reps), len(sites))


def frozen_tape(tape):
    return tuple(map(tuple, tape))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    t = perf_counter()
    current = Path(__file__).resolve().parents[1]
    small = json.loads((current / 'literal.json').read_text())
    source = (OLD / 'census' / 'collisions-nine.jsonl').read_text().splitlines()
    cases = small['cases'][:1] if args.pilot else small['cases']
    unique_tapes = set()
    for ref in cases:
        case = json.loads(source[ref['line'] - 1])
        a,b = map(frozen_tape, case['tapes'])
        unique_tapes.update((a,b))
        ac, ar, *_ = check(a)
        bc, br, *_ = check(b)
        f = {int(x):y for x,y in case['correspondence'].items()}
        assert {tuple(sorted((f[x],f[y]))): v for (x,y),v in ac.items()} == bc
        assert ar != br and [ar, br] == ref['levels']
    numbers = [sum(check(tape)[i] for tape in unique_tapes) for i in range(2,6)]
    print(dict(cases=len(cases), histories=len(unique_tapes), nonzero_pairs=numbers[0],
               third_correlations=numbers[1], representative_pairs=numbers[2],
               representative_sites=numbers[3]))
    if not args.pilot:
        stress = json.loads(source[25])
        a,b = stress['tapes']
        f = {int(x):y for x,y in stress['correspondence'].items()}
        marks = next(iter(check(frozen_tape(a))[0]))
        for tape, pair in ((a,marks), (b,tuple(f[v] for v in marks))):
            values = check(frozen_tape(tape + [list(pair)]))
            print(dict(rank=10, names=48, observed_pairs=len(values[0]), levels=len(values[1]),
                       calibrated_nonzero_pairs=values[2], representative_sites=values[-1]))
    print('elapsed seconds', round(perf_counter() - t, 3))
