"""Referee R1, own code: the bits a set W of names hides on a stage (m - log2 |words W takes on the allowed states|,
over W's names in some kept knot), computed exactly and fast:
  1. a name outside W in exactly one knot says nothing about the others (Lemma 4), so such knots are peeled, repeatedly;
  2. the kept knots split into parts joined through shared names; W's words are the product over parts;
  3. on each part, words are enumerated with a SAT solver and blocking clauses, with W's first name of the part fixed
     to 0 and the count doubled (every relation is unchanged by the global flip).
Also: redundant(knots), the knots implied by all the others (one solver, selector literals, Glucose 4).
"""
from collections import defaultdict
from math import log2

from pysat.solvers import Solver


def peel(knots, keep):
    keep = set(keep)
    knots = [tuple(k) for k in knots]
    alive = [True] * len(knots)
    deg = defaultdict(int)
    inc = defaultdict(list)
    for i, k in enumerate(knots):
        for v in k:
            deg[v] += 1
            inc[v].append(i)
    stack = [v for v in deg if deg[v] == 1 and v not in keep]
    while stack:
        v = stack.pop()
        if deg[v] != 1:
            continue
        i = next(j for j in inc[v] if alive[j])
        alive[i] = False
        for u in knots[i]:
            deg[u] -= 1
            if deg[u] == 1 and u not in keep:
                stack.append(u)
    return [k for k, a in zip(knots, alive) if a]


def parts(knots):
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b, c in knots:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    groups = defaultdict(list)
    for k in knots:
        groups[find(k[0])].append(k)
    return groups, find


def count_words(knots, W, split=5):
    """|words W takes|, W[0] fixed to 0 and doubled; the next `split` names of W are fixed cube by cube, each cube
    enumerated by a fresh solver with blocking clauses (so blocking clauses never pile up)."""
    if not W:
        return 1
    if len(W) == 1:
        return 2
    k = min(split, len(W) - 1)
    head, tail = W[1:1 + k], W[1 + k:]
    count = 0
    for cube in range(1 << k):
        s = Solver(name='cadical153')
        for a, b, c in knots:
            s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        s.add_clause([-(W[0] + 1)])
        for j, v in enumerate(head):
            s.add_clause([(v + 1) if cube >> j & 1 else -(v + 1)])
        while s.solve():
            count += 1
            if not tail:
                break
            m = s.get_model()
            s.add_clause([-(v + 1) if m[v] > 0 else (v + 1) for v in tail])
        s.delete()
    return 2 * count


def bits(knots, W):
    present = {v for k in knots for v in k}
    W = [v for v in W if v in present]
    m = len(W)
    if m < 3:
        return 0.0, {}
    K = peel(knots, W)
    groups, find = parts(K)
    byroot = defaultdict(list)
    pres = {v for k in K for v in k}
    for v in W:
        if v in pres:
            byroot[find(v)].append(v)
    logw = float(m - sum(len(ws) for ws in byroot.values()))   # W's names peeled away are free
    info = {'kept_after_peel': len(K), 'parts_with_W': len(byroot), 'W_per_part': sorted(len(ws) for ws in byroot.values())}
    for r, ws in byroot.items():
        logw += log2(count_words(groups[r], ws))
    return m - logw, info


def redundant(knots):
    names = sorted({v for k in knots for v in k})
    n = max(names) + 1
    s = Solver(name='glucose4')
    sel = []
    for i, (a, b, c) in enumerate(knots):
        x = n + 1 + i
        sel.append(x)
        s.add_clause([a + 1, b + 1, c + 1, x]); s.add_clause([-(a + 1), -(b + 1), -(c + 1), x])
    out = []
    for i, (a, b, c) in enumerate(knots):
        # knot i switched off (its selector true), every other knot on; can its names all be 0?
        ass = [-x for j, x in enumerate(sel) if j != i] + [sel[i], -(a + 1), -(b + 1), -(c + 1)]
        if not s.solve(assumptions=ass):
            out.append(tuple(knots[i]))
    s.delete()
    return out
