"""Check of the confined ladder at 6 names, parts of 2: enumerate every set of the 8 crossing triples, keep those that
are faithful, single-write and use every name, and count them by knots; compare with ladder_tri.py at 6 names.
Usage: python exact6.py OUT.json"""
from collections import Counter
from itertools import combinations, product
import json
import sys

n = 6
parts = [[0, 1], [2, 3], [4, 5]]
T = [tuple(sorted(t)) for t in product(*parts)]
states = list(product((0, 1), repeat=n))


def sols(K):
    return [s for s in states if all(not (s[a] == s[b] == s[c]) for a, b, c in K)]


def faithful(K):
    S = sols(K)
    if not S:
        return False
    Ks = set(K)
    for t in combinations(range(n), 3):
        w = {(s[t[0]] ^ s[t[1]], s[t[0]] ^ s[t[2]]) for s in S}
        need = {(0, 1), (1, 0), (1, 1)} | (set() if t in Ks else {(0, 0)})
        if not need <= w:
            return False
    return True


def single_write(K):
    cur = list(K)
    while cur:
        rem = [k for k in cur if any(s[k[0]] == s[k[1]] == s[k[2]] for s in sols([x for x in cur if x != k]))]
        if not rem:
            return False
        cur = [k for k in cur if k not in rem]
    return True


by_m = Counter()
for mask in range(1, 1 << len(T)):
    K = [T[i] for i in range(len(T)) if mask >> i & 1]
    if len({v for k in K for v in k}) < n:
        continue
    if faithful(K) and single_write(K):
        by_m[len(K)] += 1
json.dump({'n': n, 'by_m': dict(sorted(by_m.items())), 'total': sum(by_m.values())}, open(sys.argv[1], 'w'), indent=1)
print(dict(sorted(by_m.items())), sum(by_m.values()))
