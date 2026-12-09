"""Referee R1: the independence shares on five names (and six for the three-condition form), by exhaustive enumeration.

A set's missed words are a union of complementary pairs (the global flip). It is an implied knot when it misses something
and no two missed words differ in exactly one name (every part with one name fewer free). Under "equal independent
chances per pair", a loss of r further pairs is a uniformly drawn r-set of the remaining pairs. For each start state we
report, over every start set of that state, the share of r-pair losses after which the set is still an implied knot, and
the share that make the kind (8 missed words, affine).

  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/ladder.py
"""
from itertools import combinations
from fractions import Fraction
from collections import Counter, defaultdict
import json
import sys


def pairs(n):
    full = (1 << n) - 1
    return sorted({min(w, w ^ full) for w in range(1 << n)})


def missed_words(P, n):
    full = (1 << n) - 1
    out = set()
    for p in P:
        out |= {p, p ^ full}
    return out


def implied(M):
    return bool(M) and not any((x ^ y) & ((x ^ y) - 1) == 0 for x in M for y in M if x != y)


def affine(M):
    m = len(M)
    if m & (m - 1):
        return False
    b = next(iter(M))
    D = {x ^ b for x in M}
    return all((x ^ y) in D for x in D for y in D)


def main(n=5, rmax=4):
    PP = pairs(n)
    res = {}
    for j in range(0, 5):
        starts = [P for P in combinations(PP, j) if j == 0 or implied(missed_words(P, n))]
        per = defaultdict(Counter)   # share value -> count of start sets, per r
        kinds = defaultdict(Counter)
        for P in starts:
            rest = [p for p in PP if p not in P]
            for r in range(1, rmax + 1):
                tot = keep = kind = 0
                for Q in combinations(rest, r):
                    M = missed_words(P + Q, n)
                    tot += 1
                    if implied(M):
                        keep += 1
                        if len(M) == 8 and affine(M):
                            kind += 1
                per[r][f'{keep}/{tot}'] += 1
                kinds[r][f'{kind}/{tot}'] += 1
        words = 2 ** n - 2 * j
        aff = Counter(affine(missed_words(P, n)) if j else None for P in starts)
        res[words] = {'start_sets': len(starts), 'affine_starts': {str(k): v for k, v in aff.items()},
                      'keep_implied_by_r': {r: dict(c) for r, c in per.items()},
                      'make_kind_by_r': {r: dict(c) for r, c in kinds.items()}}
        print(words, json.dumps(res[words]), flush=True)
    return res


if __name__ == '__main__':
    out = main()
    open(sys.argv[1], 'w').write(json.dumps(out, indent=1) + '\n') if len(sys.argv) > 1 else None
