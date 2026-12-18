"""Helpers shared by sep_hist.py, sep_hist_lean.py, parity_code.py and menu_sep.py."""
from collections import defaultdict


def classes(s):
    by = defaultdict(list)
    for v in sorted(s.live):
        by[tuple(s.holders[v])].append(v)
    return sorted(by.items())


def knot_names(s):
    kn = defaultdict(list)
    for nm, hs in s.holders.items():
        for v in hs:
            kn[v].append(nm)
    return kn


def full_knots(s):
    """Knots all of whose eight places hold available names."""
    kn = knot_names(s)
    return [v for v in range(s.births + 1) if all(nm in s.live for nm in kn[v])]


def lemma_a(s, strong=False):
    """Lemma A's condition for a complete menu.  One-knot form (frozen): for every pair of available names some full
    knot holds both or neither.  Strong form (added, proved in the finding): for every pair, some full knot holds both or
    neither, or two full knots each hold exactly one of them; in particular two full knots suffice."""
    s0 = set(full_knots(s))
    if not s0:
        return False
    if strong and len(s0) >= 2:
        return True
    cls = sorted({tuple(s.holders[v]) for v in s.live})
    for i in range(len(cls)):
        for j in range(i + 1, len(cls)):
            X = set(cls[i]) ^ set(cls[j])
            if s0 <= X and not (strong and len(s0 & X) >= 2):
                return False
    return True


def nullspace_rows(R, cols):
    """Basis of {lambda in GF(2)^R : lambda . col = 0 for every col}, cols as bit masks over knots."""
    # row-reduce the matrix whose rows are the columns (constraints on lambda)
    basis = []      # (pivot, mask)
    for c in cols:
        for p, m in basis:
            if c >> p & 1:
                c ^= m
        if c:
            p = c.bit_length() - 1
            basis = [(q, (m ^ c) if m >> p & 1 else m) for q, m in basis]
            basis.append((p, c))
    pivots = {p for p, _ in basis}
    free = [v for v in range(R) if v not in pivots]
    out = []
    for f in free:
        lam = 1 << f
        for p, m in basis:
            if m >> f & 1:
                lam |= 1 << p
        out.append(lam)
    return out


def rich_checks(s):
    """Lemma B's number: dimension of the checks supported on knots with at least five available names of their own."""
    priv = defaultdict(int)
    for v in s.live:
        if len(s.holders[v]) == 1:
            priv[s.holders[v][0]] += 1
    rich = [v for v in range(s.births + 1) if priv[v] >= 5]
    rmask = sum(1 << v for v in rich)
    cols = [sum(1 << v for v in hs) & rmask for nm, hs in s.holders.items() if nm not in s.live]
    basis = []
    for c in cols:
        for p, m in basis:
            if c >> p & 1:
                c ^= m
        if c:
            p = c.bit_length() - 1
            basis = [(q, (m ^ c) if m >> p & 1 else m) for q, m in basis]
            basis.append((p, c))
    return len(rich) - len(basis)
