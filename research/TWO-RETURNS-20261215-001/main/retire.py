"""Lower cost of retiring the specified original fives without an internal double."""

import argparse
from collections import Counter
from functools import cache
from itertools import combinations
from math import comb

SCALE = 10**8
DEAD = ((), (0,))


def test(originals, helpers, cap, horizon):
    def state(old, aux):
        groups = sorted((r for r in aux if r >= 3), reverse=True)
        return tuple(sorted(r for r in old if r >= 3)), tuple(groups[:cap])

    @cache
    def outcomes(current):
        original, extra = current
        roles = [(r, True) for r in original] + [(r, False) for r in extra]
        internal = Counter()
        external = Counter()

        def after(selected, double=False):
            old, aux = [], []
            for i, (size, marked) in enumerate(roles):
                if i in selected:
                    if double:
                        if marked:
                            return DEAD
                        continue
                    size -= 1
                (old if marked else aux).append(size)
            if not double:
                aux.append(6)
            return state(old, aux)

        for i, (size, _) in enumerate(roles):
            internal[after((i,), double=True)] += comb(size, 2)
            external[after((i,))] += size
        for i, j in combinations(range(len(roles)), 2):
            internal[after((i, j))] += roles[i][0]*roles[j][0]
        mass = sum(r for r, _ in roles)
        assert sum(internal.values()) == comb(mass, 2)
        assert sum(external.values()) == mass
        return ((internal, comb(mass, 2)), (external, mass))

    @cache
    def lower(current, remaining):
        if current == DEAD:
            return 0
        if not current[0]:
            return SCALE
        if not remaining:
            return 0
        return min(sum(weight * lower(child, remaining-1)
                       for child, weight in distribution.items()) // denominator
                   for distribution, denominator in outcomes(current))

    return lower(state(originals, helpers), horizon)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cap", type=int)
    parser.add_argument("horizon", type=int)
    args = parser.parse_args()
    for old, aux in (((5,), (5, 6)), ((5, 5), (6,))):
        print(old, aux, test(old, aux, args.cap, args.horizon), "/", SCALE)
