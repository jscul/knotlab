"""Enumerate every proper binary linear subspace L of the even words on m
names containing the all-ones word (m = 4, 6, 8), with their orbits under
permutations of the names. Independent check for ticket F."""
import itertools


def even_words(m):
    return [x for x in range(1 << m) if bin(x).count('1') % 2 == 0]


def span(vectors):
    S = {0}
    for v in vectors:
        if v not in S:
            S |= {s ^ v for s in S}
    return S


def to_mask(S):
    r = 0
    for s in S:
        r |= 1 << s
    return r


def from_mask(M):
    out = []
    x = 0
    while M:
        if M & 1:
            out.append(x)
        M >>= 1
        x += 1
    return out


def all_subspaces(m):
    """All subspaces of E_m containing the all-ones word, as masks."""
    ALL = (1 << m) - 1
    E = even_words(m)
    start = to_mask({0, ALL})
    seen = {start}
    frontier = [start]
    while frontier:
        nxt = []
        for Mk in frontier:
            S = from_mask(Mk)
            Sset = set(S)
            for v in E:
                if v in Sset:
                    continue
                T = to_mask(Sset | {s ^ v for s in S})
                if T not in seen:
                    seen.add(T)
                    nxt.append(T)
        frontier = nxt
    full = to_mask(set(E))
    return sorted(seen - {full})


def permute_word(x, perm):
    y = 0
    for i, p in enumerate(perm):
        if (x >> i) & 1:
            y |= 1 << p
    return y


def permute_mask(Mk, perm):
    return to_mask({permute_word(x, perm) for x in from_mask(Mk)})


def orbits(m, subs):
    idx = {s: k for k, s in enumerate(subs)}
    parent = list(range(len(subs)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(m - 1):
        perm = list(range(m))
        perm[i], perm[i + 1] = perm[i + 1], perm[i]
        for k, s in enumerate(subs):
            t = permute_mask(s, perm)
            a, b = find(k), find(idx[t])
            if a != b:
                parent[b] = a
    groups = {}
    for k in range(len(subs)):
        groups.setdefault(find(k), []).append(subs[k])
    return list(groups.values())


def generated(Mk, m):
    """Is L the span of its weight-two words and the all-ones word?"""
    S = from_mask(Mk)
    ALL = (1 << m) - 1
    gens = [x for x in S if bin(x).count('1') == 2] + [ALL]
    return to_mask(span(gens)) == Mk


def l2_plus_one(Mk, m):
    S = from_mask(Mk)
    ALL = (1 << m) - 1
    gens = [x for x in S if bin(x).count('1') == 2] + [ALL]
    return to_mask(span(gens))
