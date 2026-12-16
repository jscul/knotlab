"""Referee engine 2: missing tables as boolean arrays over group weights.

All living untouched names of one origin (one issue, or a symmetric seed) are
exchangeable, so the missing table depends on each group's word only through its
weight. A table T has one axis per group, axis length size+1. Written from the law in
the brief; validated against brute.py.
"""
import numpy as np
from fractions import Fraction as Q
from math import comb


def u_rows(q):
    even = np.array([0 < w < q and w % 2 == 0 for w in range(q + 1)])
    odd = np.array([w % 2 == 1 for w in range(q + 1)])
    return even, odd


def _take(T, ax, start, length):
    return np.take(T, np.arange(start, start + length), axis=ax)


def cofactors(T, sizes, a, b):
    """Return (G_even_issue, G_odd_issue, newsizes, kept_axes).
    G_even_issue: rest-table where both payer fillings of parity 1 are missing.
    G_odd_issue:  rest-table where both payer fillings of parity 0 are missing.
    Axes keep their positions; the shortened groups have length size (new size+1)."""
    if a != b:
        na, nb = sizes[a], sizes[b]
        h = {}
        for pa in (0, 1):
            Ta = _take(T, a, pa, na)
            for pb in (0, 1):
                h[pa, pb] = _take(Ta, b, pb, nb)
        ge = h[0, 1] & h[1, 0]
        go = h[0, 0] & h[1, 1]
        ns = list(sizes)
        ns[a] -= 1
        ns[b] -= 1
    else:
        na = sizes[a]
        t0, t1, t2 = (_take(T, a, k, na - 1) for k in (0, 1, 2))
        ge = t1
        go = t0 & t2
        ns = list(sizes)
        ns[a] -= 2
    return ge, go, ns


def legal(T, sizes, a, b):
    if a == b and sizes[a] < 2:
        return False
    ge, go, _ = cofactors(T, sizes, a, b)
    return bool(ge.any() or go.any())


def pay(T, sizes, a, b, q):
    """Pay one name of group a with one of group b (a==b: two of group a).
    Returns (newT, newsizes, removed_axes) with the new issue as the last axis; groups
    reduced to size 0 are dropped (their axes squeezed)."""
    ge, go, ns = cofactors(T, sizes, a, b)
    ev, od = u_rows(q)
    newT = (ge[..., None] & ev) | (go[..., None] & od)
    drop = [k for k in range(len(ns)) if ns[k] == 0]
    if drop:
        newT = newT.reshape([s for k, s in enumerate(newT.shape) if k not in drop])
    ns2 = [s for k, s in enumerate(ns) if k not in drop] + [q]
    return newT, ns2, drop


def menu(T, sizes):
    g = len(sizes)
    L = np.zeros((g, g), bool)
    for a in range(g):
        for b in range(a, g):
            L[a, b] = L[b, a] = legal(T, sizes, a, b)
    deg = [sum(int(L[a, b]) * (sizes[b] - (a == b)) for b in range(g)) for a in range(g)]
    e = sum(sizes[a] for a in range(g) if deg[a] > 0)
    return L, deg, e


def class_prob(L, deg, e, sizes, a, b):
    """probability that the next unordered pair has origins (a,b) (all named pairs)"""
    if not L[a, b] or e == 0:
        return Q(0)
    if a == b:
        return comb(sizes[a], 2) * Q(1, e) * Q(2, deg[a])
    return sizes[a] * sizes[b] * Q(1, e) * (Q(1, deg[a]) + Q(1, deg[b]))


def pair_prob(L, deg, e, a, b):
    if not L[a, b] or e == 0:
        return Q(0)
    return Q(1, e) * (Q(1, deg[a]) + Q(1, deg[b]))


def from_words(m, missing):
    """table over m singleton groups from a set of words (bit k = name k+1)"""
    T = np.zeros((2,) * m, bool)
    for w in missing:
        T[tuple((w >> k) & 1 for k in range(m))] = True
    return T


def symmetric(m, weights):
    """table over one symmetric group of m names missing the given weights"""
    return np.array([w in weights for w in range(m + 1)])


# ---------------- factorization ----------------

def proj(T, axes):
    other = tuple(k for k in range(T.ndim) if k not in axes)
    return T.any(axis=other) if other else T


def components(L, sizes):
    """connected components of the legality graph on groups (a group with an internal
    legal pair is connected to itself; groups with no legal pair are singleton comps)"""
    g = len(sizes)
    parent = list(range(g))

    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a in range(g):
        for b in range(a + 1, g):
            if L[a, b]:
                parent[f(a)] = f(b)
    comps = {}
    for a in range(g):
        comps.setdefault(f(a), []).append(a)
    return sorted(comps.values())


def is_product(T, blocks):
    n = np.count_nonzero(T)
    m = 1
    for bl in blocks:
        m *= np.count_nonzero(proj(T, bl))
    return n == m


def join(p1, p2, g):
    parent = list(range(g))

    def f(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for p in (p1, p2):
        for bl in p:
            for x in bl[1:]:
                ra, rb = f(bl[0]), f(x)
                if ra != rb:
                    parent[ra] = rb
    comps = {}
    for a in range(g):
        comps.setdefault(f(a), []).append(a)
    return sorted(comps.values())
