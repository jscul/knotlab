"""Exact census on n names: every faithful stage (each knot shows its six words, every other three names all eight),
which are pair-joined, and which some order of single writes passing the gate at every step reaches from one knot.

A stage is a set of triples of 0..n-1 using every name. States are read up to the global flip (name n-1 fixed to 0).
"""
from itertools import combinations
import sys

import numpy as np

n = int(sys.argv[1])
T = list(combinations(range(n), 3))
NT = len(T)
S = 1 << (n - 1)                                  # states with name n-1 = 0
bits = np.array([[(s >> v) & 1 for v in range(n)] for s in range(S)], dtype=np.uint8)
# per triple: mask of states allowed by NAE, and per state its class 0..3
nae = np.zeros((NT, S), dtype=bool)
cls = np.zeros((NT, S), dtype=np.uint8)
for i, (a, b, c) in enumerate(T):
    x, y, z = bits[:, a], bits[:, b], bits[:, c]
    nae[i] = ~((x == y) & (y == z))
    cls[i] = ((x ^ y) * 2 + (x ^ z)).astype(np.uint8)
pairs_of = [((a, b), (a, c), (b, c)) for a, b, c in T]


CM = [[int(''.join('1' if cls[i][s] == w else '0' for s in reversed(range(S))), 2) for w in range(4)] for i in range(NT)]
NM = [int(''.join('1' if nae[i][s] else '0' for s in reversed(range(S))), 2) for i in range(NT)]
FULL = (1 << S) - 1


def faithful_int(sol, knotset):
    if not sol:
        return False
    for i in range(NT):
        c = CM[i]
        if not (sol & c[1] and sol & c[2] and sol & c[3]):
            return False
        if i not in knotset and not sol & c[0]:
            return False
    return True


def faithful_mask(sol, knotset):
    """sol: bool states; faithful iff every knot shows classes 1,2,3 and every other triple all four, pairs full."""
    if not sol.any():
        return False
    for i in range(NT):
        present = np.zeros(4, dtype=bool)
        present[np.unique(cls[i][sol])] = True
        if i in knotset:
            if not present[1:].all():
                return False
        elif not present.all():
            return False
    return True


def joined(K):
    K = list(K)
    seen = {K[0]}; stack = [K[0]]
    while stack:
        i = stack.pop()
        for j in K:
            if j not in seen and set(pairs_of[i]) & set(pairs_of[j]):
                seen.add(j); stack.append(j)
    return len(seen) == len(K)


def implied(K_sol, t):
    return not (K_sol & ~nae[t]).any()


def has_order(K):
    """Some order from one knot: each next knot holds a pair already held and is not implied by those before it."""
    K = list(K)
    full = (1 << len(K)) - 1
    sols = {}

    def sol_of(mask):
        if mask not in sols:
            s = np.ones(S, dtype=bool)
            for j in range(len(K)):
                if mask >> j & 1:
                    s &= nae[K[j]]
            sols[mask] = s
        return sols[mask]

    frontier = {1 << j for j in range(len(K))}
    seen = set(frontier)
    while frontier:
        if full in frontier:
            return True
        new = set()
        for mask in frontier:
            held = set()
            for j in range(len(K)):
                if mask >> j & 1:
                    held.update(pairs_of[K[j]])
            sm = sol_of(mask)
            for j in range(len(K)):
                if mask >> j & 1:
                    continue
                if not (set(pairs_of[K[j]]) & held):
                    continue
                if implied(sm, K[j]):
                    continue
                m2 = mask | (1 << j)
                if m2 not in seen:
                    seen.add(m2); new.add(m2)
        frontier = new
    return full in seen


def canon(K):
    from itertools import permutations
    best = None
    for p in permutations(range(n)):
        key = tuple(sorted(tuple(sorted(p[v] for v in T[i])) for i in K))
        if best is None or key < best:
            best = key
    return best


faith = joined_n = ordered = 0
unordered_examples = []
classes = {}
for mask in range(1, 1 << NT):
    K = [i for i in range(NT) if mask >> i & 1]
    used = set(v for i in K for v in T[i])
    if len(used) != n:
        continue
    sol = FULL
    for i in K:
        sol &= NM[i]
    if not faithful_int(sol, set(K)):
        continue
    faith += 1
    if not joined(K):
        continue
    joined_n += 1
    if has_order(K):
        ordered += 1
    else:
        c = canon(K) if n <= 7 else tuple(K)
        classes[c] = classes.get(c, 0) + 1
print({'n': n, 'faithful_using_every_name': faith, 'pair_joined': joined_n, 'with_an_order': ordered,
       'joined_without_order': joined_n - ordered, 'unordered_up_to_renaming': len(classes)})
for c in list(classes)[:5]:
    print('unordered:', c)
