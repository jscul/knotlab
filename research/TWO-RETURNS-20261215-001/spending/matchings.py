"""Counts of viable private perfect matchings, before full draw-order prices."""
from collections import Counter
from functools import cache
from itertools import product
from math import comb, factorial, prod
import argparse
import json


def pairings(n):
    return factorial(n) // (2 ** (n // 2) * factorial(n // 2))


@cache
def avoid_by_inclusion(colors):
    """Inclusion-exclusion over all disjoint monochromatic pairs."""
    ways = [1]
    for s in colors:
        terms = [(-1)**a * comb(s, 2*a) * pairings(2*a)
                 for a in range(s // 2 + 1)]
        new = [0] * (len(ways) + len(terms) - 1)
        for j, count in enumerate(ways):
            for a, coefficient in enumerate(terms):
                new[j+a] += count * coefficient
        ways = new
    return sum(w * pairings(sum(colors)-2*j) for j,w in enumerate(ways))


@cache
def avoid_by_first_slot(colors):
    if not colors:
        return 1
    largest = colors[-1]
    total = 0
    # The first slot of the largest class is distinguished and fixed.
    for i,s in enumerate(colors[:-1]):
        reduced = list(colors)
        reduced[-1] = largest - 1
        reduced[i] = s - 1
        total += s * avoid_by_first_slot(tuple(sorted(n for n in reduced if n)))
    return total


def census(groups, free=1):
    result = Counter()
    for internal in product(*(range(1,s//2+1) for s in groups)):
        residual = [s-2*a for s,a in zip(groups,internal)] + [1]*free
        parts = tuple(sorted(n for n in residual if n))
        cross = avoid_by_inclusion(parts)
        assert cross == avoid_by_first_slot(parts)
        choices = prod(comb(s,2*a)*pairings(2*a) for s,a in zip(groups,internal))
        d = (sum(groups)+free)//2 - internal.count(1)
        result[d] += choices * cross
    return dict(sorted(result.items()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    opts = parser.parse_args()
    if opts.pilot:
        print(json.dumps({"4,5,6+one free":census([4,5,6])}))
        return
    short = [4,4] + [5]*5 + [6]
    long = [4,4,4] + [5]*5 + [6]
    print(json.dumps({"one_fixed_private_raw": {
        "39":census(short), "43":census(long)
    }}, indent=2))
if __name__ == "__main__":
    main()
