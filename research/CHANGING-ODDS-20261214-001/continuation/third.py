"""Verify the fourth difference at h=3 without classifying the penultimate birth."""
from collections import Counter
from fractions import Fraction as Q
from math import comb
from time import monotonic
import json
import sys
from census import prepare, offers, after, issue, splits, formula


def three(ones, limit):
    bits = [1]*ones+[0]*(4-ones)
    rows, root, roles, spare, n, m = prepare(bits, True, False)
    assert n == m == 112
    source = {x: i for a,i,j,g in roles if a in ('0','1') and j for x in g}
    w1, w2, w3 = (issue(len(rows)+i) for i in range(3))
    values = Counter()
    weighted = Q()
    for pair, c1, mass1 in offers(root, roles, n):
        values['first'] += 1
        if limit and values['first'] > limit:
            break
        hit = {source[x] for x in pair if x in source}
        if not hit or set(spare).intersection(pair):
            continue
        one = root.copy()
        one.step(*pair, w1)
        next_roles = after(roles, pair, w1)
        for second, c2, mass2 in offers(one, next_roles, n+4):
            touched = hit | {source[x] for x in second if x in source}
            if len(touched) < 3 or set(spare).intersection(second):
                continue
            values['second'] += 1
            two = one.copy()
            if len(two.step(*second, w2).parts) != 1:
                continue
            size = len(two.part_of(w2[0]))
            # All w2 are interchangeable. Representatives z range over
            # every surviving physical group, including the first issue.
            wins = 0
            for _, _, _, g in after(next_roles, second, w2):
                z = g[0]
                if z in w2 or z in spare or not two.can_meet(w2[0], z):
                    continue
                if len(touched) == 3 and (z not in source or source[z] in touched):
                    continue
                values['joint_tests'] += 1
                if not splits(two.copy(), (w2[0],z), w3):
                    continue
                if not two.can_meet(spare[0], z) or splits(two.copy(), (spare[0],z), w3):
                    continue
                wins += 6*len(g)
            weighted += mass1*mass2*Q(2*wins, (n+8)*(size-1))
            values['successful_paths'] += wins*c1*c2
    return dict(ones=ones, counts=values, mass=weighted)


if __name__ == '__main__':
    pilot = 'pilot' in sys.argv
    runs = []
    for a in ([2] if pilot else range(5)):
        start = monotonic()
        runs.append(three(a, 18 if pilot else None))
        print(a, runs[-1]['counts'], round(monotonic()-start,3), file=sys.stderr)
    if not pilot:
        answer = sum((-1)**a*comb(4,a)*r['mass'] for a,r in enumerate(runs))
        assert answer == Q(9,34700857555) == formula('B',False,3,112,112), answer
        print(json.dumps(dict(surviving_terms=runs, difference=answer), indent=2, default=str))
