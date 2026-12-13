"""Finite checks of two-name row overlaps, the limits and the exact rank table."""
import argparse
from collections import Counter
from itertools import combinations, product
from math import comb
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def gram(h, i, j):
    rows = [set() for _ in range(4)]
    for x in h:
        rows[2 * (x >> i & 1) + (x >> j & 1)].add(x & ~((1 << i) | (1 << j)))
    return tuple(tuple(len(a & b) for b in rows) for a in rows)


def inspect(n, h):
    details = {}
    dist = [[0] * n for _ in range(n)]
    for i, j in combinations(range(n), 2):
        g = gram(h, i, j)
        d = g[1][1] + g[2][2] - 2*g[1][2]
        mask = (1 << i) | (1 << j)
        assert d == sum((x & mask) in (1 << i, 1 << j) and (x ^ mask) not in h for x in h)
        assert bool(g[0][3] + g[1][2]) == any((x ^ mask) in h for x in h)
        dist[i][j] = dist[j][i] = d
        details[i,j] = g
    for i, j, k in product(range(n), repeat=3):
        assert dist[i][j] <= dist[i][k] + dist[k][j]
    return details, dist


def comparison():
    # The five consecutive two-letter words in six bits, plus their complements.
    first = {3 << i for i in range(5)}
    _, dist = inspect(6, first | {63-x for x in first})
    c = (2,-1,-1,1,1,-2)
    score = sum(dist[i][j] * c[i]*c[j] for i,j in product(range(6),repeat=2))
    assert sum(c) == 0 and score == 8
    # Index the eight bits by the triples 000..111.
    affine = {sum(1 << i for i in range(8) if ((a & i).bit_count() + b) % 2)
              for a in range(8) for b in range(2)}
    h = {x for x in range(256) if x.bit_count() % 2 == 0} - affine
    assert len(h) == 112
    gs, _ = inspect(8, h)
    assert len(set(gs.values())) == 1
    tally, examples = Counter(), {}
    for triple in combinations(gs, 3):
        if len(set().union(*triple)) != 6:
            continue
        orbit = {0}
        for i,j in triple:
            orbit |= {x ^ (1 << i) ^ (1 << j) for x in orbit}
        witnesses = sum(all(x ^ f in h for f in orbit) for x in h)
        tally[witnesses] += 1
        examples.setdefault(witnesses,triple)
    assert tally[0] > 0 and len(tally) > 1
    return {"six": {"d": dist, "coefficients": c, "score": score},
            "eight": {"gram": gs[0,1], "triples_by_witness_count": dict(tally),
                      "examples_zero_based": examples}}


def actual_fourteen():
    h = set()
    for x in range(1 << 14):
        a, b = (x >> 2 & 63).bit_count(), (x >> 8).bit_count()
        if x.bit_count()%2 == 0 and 0<a<6 and 0<b<6 and (not a%2 or not b%2):
            h.add(x)
    assert len(h) == 5640
    g, d = inspect(14, h)
    assert all(v[0][3] + v[1][2] for v in g.values())
    groups = {tuple(j for j in range(14) if row[j] == 0) for row in d}
    assert sorted(map(len, groups)) == [2,6,6]
    return {"distances": {str(d0): n for d0,n in sorted(Counter(d[i][j] for i,j in g).items())},
            "classes": sorted(groups), "distinct_matrices": len(set(g.values()))}


def matrix_rank(words, left, right):
    # Sparse exact elimination over the rationals by integer cross-multiplication.
    entries = {}
    for w in words:
        entries.setdefault(w & left, {})[w & right] = 1
    basis = {}
    for row in entries.values():
        while row:
            lead = min(row)
            if lead not in basis:
                basis[lead] = row
                break
            other = basis[lead]
            row = {j: val for j in row.keys() | other.keys() if
                   (val := row.get(j,0)*other[lead]-other.get(j,0)*row[lead])}
    return len(basis)


def ranks(k):
    pairs = [3 << (2*i) for i in range(k)]
    data = {0:set(), 1:set()}
    for choices in product(range(3), repeat=k):
        data[choices.count(0)%2].add(sum(x << (2*i) for i,x in enumerate(choices)))
    tally = Counter()
    for left in range(1, 1 << (2*k-1)):
        right = ((1 << (2*k))-1) ^ left
        split = sum(bool(left & p and right & p) for p in pairs)
        both = any(left & p == p for p in pairs) and any(right & p == p for p in pairs)
        r = tuple(matrix_rank(data[q],left,right) for q in (1,0))
        if split == k:
            assert r == (2**k-comb(k,k//2),2**k)
        else:
            assert r == (2**(split+both),)*2
        tally[str(r)] += 1
    return dict(tally)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    out = {"comparisons": comparison(), "ranks": {k:ranks(k) for k in range(2, 4 if args.pilot else 6)}}
    if not args.pilot:
        out["actual"] = actual_fourteen()
    print(json.dumps(out, indent=2, sort_keys=True))
