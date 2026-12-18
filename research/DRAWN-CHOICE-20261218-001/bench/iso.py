"""Deviation after the freeze (recorded in finding.md): a faster search for one bijection of groups
that keeps sizes and carries one set of parity vectors onto the other.  It returns exactly what
run.group_isomorphism returns (one such bijection, or None), but prunes with invariants:
a group's size and its number of odd entries, and for every pair of groups the number of vectors
odd on both, which any such bijection must keep.  Every candidate is checked in full at the end."""


def group_isomorphism(pv1, sizes1, pv2, sizes2):
    n = len(sizes1)
    v1, v2 = [tuple(v) for v in pv1], {tuple(v) for v in pv2}
    if n != len(sizes2) or sorted(sizes1) != sorted(sizes2) or len(v1) != len(v2):
        return None
    V2 = list(v2)

    def pairs(vs):
        c = [[0] * n for _ in range(n)]
        for v in vs:
            on = [g for g in range(n) if v[g]]
            for g in on:
                for h in on:
                    c[g][h] += 1
        return c
    c1, c2 = pairs(v1), pairs(V2)
    sig1 = [(sizes1[g], c1[g][g], tuple(sorted(c1[g]))) for g in range(n)]
    sig2 = [(sizes2[t], c2[t][t], tuple(sorted(c2[t]))) for t in range(n)]
    if sorted(sig1) != sorted(sig2):
        return None
    order = sorted(range(n), key=lambda g: sum(1 for t in range(n) if sig2[t] == sig1[g]))
    found = []

    def rec(i, phi, used):
        if found:
            return
        if i == n:
            img = set()
            for v in v1:
                w = [0] * n
                for g in range(n):
                    w[phi[g]] = v[g]
                img.add(tuple(w))
            if img == v2:
                found.append([phi[g] for g in range(n)])
            return
        g = order[i]
        for t in range(n):
            if t in used or sig2[t] != sig1[g]:
                continue
            if all(c1[g][h] == c2[t][phi[h]] for h in phi):
                phi[g] = t
                used.add(t)
                rec(i + 1, phi, used)
                del phi[g]
                used.discard(t)
    rec(0, {}, set())
    return found[0] if found else None
