"""Whole-class arithmetic. No histories, named inputs, or outside pins are sampled."""
from argparse import ArgumentParser
from itertools import product
from math import prod, comb
from fractions import Fraction
import json


# Each component from the proved preference, by group sizes and total parity.
TYPES = [("start", (8,), 0), ("two", (6,6), 1), ("fives", (5,5,6), 0),
         ("fours", (4,4,6,6), 1), ("threes", (3,3,6,6,6), 0),
         ("pair", (2,), 1), ("four_sixes", (6,6,6,6), 1), ("return", (6,), 0),
         ("ten", (4,6), 1), ("fourteen", (2,6,6), 0), ("twelve", (1,5,6), 1)]


def leading_minors(matrix):
    # Exact elimination, no pivot normalization error.
    a = [list(map(Fraction, row)) for row in matrix]
    det = 1
    minors = []
    for i, line in enumerate(a):
        if not line[i]:
            return minors + [0]
        det *= line[i]
        assert det.denominator == 1
        minors.append(int(det))
        for other in a[i+1:]:
            f = other[i]/line[i]
            for j in range(i, len(line)):
                other[j] -= f*line[j]
    return minors


def count(sizes, test):
    total = 0
    for weights in product(*(range(g+1) for g in sizes)):
        if test(weights):
            total += prod(comb(g, w) for g,w in zip(sizes, weights))
    return total


def measure(kind, groups, parity):
    def included(weights):
        if sum(weights)%2 != parity:
            return False
        first_mixed = 1 if kind in ("twelve","fourteen") else 0
        if any(w in (0,g) for w,g in zip(weights[first_mixed:],groups[first_mixed:])):
            return False
        return kind != "fourteen" or not (weights[1]%2 and weights[2]%2)
    m = count(groups, included)
    d = [[0]*len(groups) for _ in groups]
    for i in range(len(groups)):
        for j in range(i):
            sizes = [g - int(l in (i,j)) for l,g in enumerate(groups)]
            def disagree(weights):
                def add(at):
                    return tuple(w + (at == l) for l,w in enumerate(weights))
                return included(add(i)) != included(add(j))
            d[i][j] = d[j][i] = count(sizes, disagree)
            assert d[i][j] > 0
    signs = {}
    for power in (1,2):
        raw = [[m**power - (2*x)**power for x in row] for row in d]
        signs[power] = leading_minors(raw)
    return {"groups": groups, "missing": m, "differences": d, "minors": signs}


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    found = {a: measure(a,b,c) for a,b,c in (TYPES[:3] if args.pilot else TYPES)}
    print(json.dumps(found, indent=2))
