"""Referee R1, own code: on 8 to 10 names, look for a faithful, pair-joined stage with no self-implying set and no
single-write order with held pairs.

Small stages are grown by a law-A-like rule (uniform held pair, old third with chance B_OLD, else a new name, at most
NMAX names; offers kept when the stage stays faithful, read exactly over all 2^n states) until RUN_REFUSALS offers in a
row are refused. Every part of such a stage reached by peeling (removing a knot the rest does not imply and whose
removal keeps the rest pair-joined), over all peeling paths, is visited; a part with two or more knots from which no
knot can be peeled is the object sought (it is faithful by Lemma 2's argument, pair-joined, has no self-implying set
since the grown stage has none, and no order since any order's last knot would be peelable).
Usage: small_search.py SEED STAGES NMAX OUT.json
"""
from collections import defaultdict
from itertools import combinations
import json
import random
import sys
import time

seed, stages, NMAX, outp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
B_OLD = 0.85
RUN_REFUSALS = 300
PATHS = 150
NS = 1 << NMAX
ALL = (1 << NS) - 1


def mask(pred):
    m = 0
    for s in range(NS):
        if pred(s):
            m |= 1 << s
    return m


def bit(s, v):
    return (s >> v) & 1


TRI = list(combinations(range(NMAX), 3))
NAE, CLS = {}, {}
for a, b, c in TRI:
    NAE[(a, b, c)] = mask(lambda s: not (bit(s, a) == bit(s, b) == bit(s, c)))
    CLS[(a, b, c)] = (mask(lambda s: bit(s, a) == bit(s, b) == bit(s, c)),
                      mask(lambda s: bit(s, a) == bit(s, b) != bit(s, c)),
                      mask(lambda s: bit(s, a) == bit(s, c) != bit(s, b)),
                      mask(lambda s: bit(s, a) != bit(s, b) == bit(s, c)))


def sol(K):
    s = ALL
    for k in K:
        s &= NAE[k]
    return s


def faithful(K, n):
    s = sol(K)
    if not s:
        return False
    Ks = set(K)
    for t in combinations(range(n), 3):
        c = CLS[t]
        if not (s & c[1] and s & c[2] and s & c[3]):
            return False
        if t not in Ks and not s & c[0]:
            return False
    return True


def pairs_of(k):
    a, b, c = k
    return ((a, b), (a, c), (b, c))


def grow(rng):
    K = [(0, 1, 2)]
    n = 3
    refused = 0
    while refused < RUN_REFUSALS:
        held = sorted({p for k in K for p in pairs_of(k)})
        p = rng.choice(held)
        if rng.random() < B_OLD or n >= NMAX:
            z = rng.randrange(n)
            if z in p:
                refused += 1
                continue
            nn = n
        else:
            z = n
            nn = n + 1
        t = tuple(sorted((*p, z)))
        if t in K:
            refused += 1
            continue
        if faithful(K + [t], nn):
            K.append(t); n = nn; refused = 0
        else:
            refused += 1
    return K, n


def joined_without(U, j):
    rest = [k for k in U if k != j]
    if len(rest) <= 1:
        return True
    by = defaultdict(list)
    for k in rest:
        for p in pairs_of(k):
            by[p].append(k)
    seen = {rest[0]}; st = [rest[0]]
    while st:
        x = st.pop()
        for p in pairs_of(x):
            for y in by[p]:
                if y not in seen:
                    seen.add(y); st.append(y)
    return len(seen) == len(rest)


def implied_by(K, k):
    return not (sol(K) & CLS[k][0])


rng = random.Random(seed)
found = []
summary = []
t0 = time.time()
for i in range(stages):
    K, n = grow(rng)
    red = [k for k in K if implied_by([x for x in K if x != k], k)]
    if len(red) < 2:      # a graph of two or more knots has two knots whose removal keeps it joined: never stuck
        summary.append({'knots': len(K), 'names': n, 'redundant': len(red), 'skipped': True})
        continue
    visited = set()
    frontier = [frozenset(K)]
    visited.add(frozenset(K))
    stuck = []
    while frontier and len(visited) < 20000:
        new = []
        for U in frontier:
            Ul = sorted(U)
            moves = 0
            for k in Ul:
                rest = [x for x in Ul if x != k]
                if implied_by(rest, k) or not joined_without(Ul, k):
                    continue
                moves += 1
                V = frozenset(rest)
                if V not in visited:
                    visited.add(V); new.append(V)
            if moves == 0 and len(U) > 1:
                stuck.append(Ul)
        frontier = new
    summary.append({'knots': len(K), 'names': n, 'redundant': len(red), 'reachable_parts': len(visited),
                    'capped': len(visited) >= 20000, 'stuck': len(stuck)})
    # random peeling paths (uniform), beyond the capped exhaustive search
    for _ in range(PATHS):
        U = sorted(K)
        while len(U) > 1:
            moves = [k for k in U if not implied_by([x for x in U if x != k], k) and joined_without(U, k)]
            if not moves:
                stuck.append(U)
                break
            j = rng.choice(moves)
            U = [x for x in U if x != j]
    summary[-1]['stuck_after_paths'] = len(stuck)
    if stuck:
        for U in stuck[:3]:
            names = sorted({v for k in U for v in k})
            found.append({'stage': K, 'stuck_part': U, 'faithful_part': faithful(U, n)})
    print(i, summary[-1], round(time.time() - t0, 1), flush=True)
json.dump({'seed': seed, 'NMAX': NMAX, 'summary': summary, 'found': found}, open(outp, 'w'))
