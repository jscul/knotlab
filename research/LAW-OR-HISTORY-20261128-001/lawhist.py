"""lawhist.py: law or history (LAW-OR-HISTORY-20261128-001; README.md, frozen predictions G, P1-P3).

On the widening rosters' histories (every distinction held by one or two knots, every knot of at least three places,
loose distinctions wired to one outside knot that carries no law), the not-all-equal law's bond distance between two
members, B_NAE, is compared with parity's (B_par, read by RULER-GROWN-20261128-001), with the cheapest path count W and
with the least cut of a joined set, B_cut. By hand (README, items 2-4): B_cut <= B_NAE <= W + 1. Where the bounds part,
B_NAE is found exactly by listing every joined set C whose cut is small enough and every way F = cut(C) + X of fixing
meetings inside it, each checked as a not-all-equal bond.
    lawhist.py [--out DIR] [--probe]
"""
import argparse
import collections
import gzip
import itertools
import json
import random
import resource
import sys
import time
from pathlib import Path

import numpy as np
from pysat.solvers import Minisat22
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research" / "RULER-GROWN-20261128-001"))
sys.path.insert(0, str(ROOT / "research" / "FORBID-EDITS-20261126-001"))
sys.path.insert(0, str(ROOT / "tools"))
import ruler_grown as rg  # noqa: E402  (the histories, members, steps, paths and parity's readings)
import forbid  # noqa: E402
from knotlab.knots import check_knot  # noqa: E402  (the canonical K1-K3 test)
from knotlab.relations import Relation  # noqa: E402

PLAN = {3: 6, 4: 4}            # m: last round read
EXACT_PLAN = {3: 4, 4: 3}      # m: last round at which every pair's B_NAE is found exactly where the bounds part
KNOT_TEST_MAX = 10             # path bonds of at most this many distinctions get the canonical test (projection by SAT)
RULER = ROOT / "research" / "RULER-GROWN-20261128-001" / "rounds.json.gz"


# ---------------------------------------------------------------- the least cut of a joined set (no condition on the rest)

def least_cut(n, edges, need, ub=None, roots=None, nogoods=()):
    """the least cut around a joined set T of knots (OUT, numbered n, outside T) holding an edge of each need group;
    the rest need not be joined. nogoods: sets T to exclude. Returns (size, T) or (None, None)."""
    E = list(edges)
    nE = len(E)
    OUT = n
    arcs = [(a, b) for a, b in E if b != OUT and a != b]
    arcs = arcs + [(b, a) for a, b in arcs]
    nA = len(arcs)
    iz, ic, ir, ip = 0, n, n + nE, n + nE + n
    i_f = ip + n
    nv = i_f + nA
    big = n + 1
    A, lo, hi = [], [], []

    def add(coef, l, h):
        row = np.zeros(nv)
        for jj, c in coef:
            row[jj] += c
        A.append(row)
        lo.append(l)
        hi.append(h)
    for e, (a, b) in enumerate(E):
        if b == OUT:
            add([(ic + e, 1), (iz + a, -1)], 0, 0)
        else:
            add([(ic + e, 1), (iz + a, -1), (iz + b, 1)], 0, np.inf)
            add([(ic + e, 1), (iz + a, 1), (iz + b, -1)], 0, np.inf)
            add([(ic + e, 1), (iz + a, -1), (iz + b, -1)], -np.inf, 0)
            add([(ic + e, 1), (iz + a, 1), (iz + b, 1)], -np.inf, 2)
    for group in need:
        add([(ic + e, 1) for e in group], 1, np.inf)
    if ub is not None:
        add([(ic + e, 1) for e in range(nE)], -np.inf, ub)
    for T in nogoods:
        Ts = set(T)
        add([(iz + k, -1 if k in Ts else 1) for k in range(n)], 1 - len(Ts), np.inf)
    add([(ir + k, 1) for k in range(n)], 1, 1)
    if roots is not None:
        add([(ir + k, 1) for k in range(n) if k not in set(roots)], 0, 0)
    for k in range(n):
        add([(ir + k, 1), (iz + k, -1)], -np.inf, 0)
        add([(ip + k, 1), (ir + k, -big)], -np.inf, 0)
    for jj, (a, b) in enumerate(arcs):
        add([(i_f + jj, 1), (iz + a, -big)], -np.inf, 0)
        add([(i_f + jj, 1), (iz + b, -big)], -np.inf, 0)
    for k in range(n):
        coef = [(i_f + jj, 1) for jj, (a, b) in enumerate(arcs) if b == k]
        coef += [(i_f + jj, -1) for jj, (a, b) in enumerate(arcs) if a == k]
        coef += [(ip + k, 1), (iz + k, -1)]
        add(coef, 0, 0)
    cost = np.zeros(nv)
    cost[ic:ic + nE] = 1
    integ = np.zeros(nv)
    integ[:ip] = 1
    ubv = np.full(nv, np.inf)
    ubv[:ip] = 1
    res = milp(cost, constraints=LinearConstraint(np.array(A), lo, hi), integrality=integ,
               bounds=Bounds(np.zeros(nv), ubv), options={"time_limit": 1800})
    if res.status == 2:                       # infeasible: no such set
        return None, None
    if res.status != 0 or res.x is None:      # a time-out or other failure is never read as "no set" (review, B2)
        raise RuntimeError(f"least_cut: solver status {res.status}")
    z = res.x[:n] > 0.5
    return int(round(res.fun)), [k for k in range(n) if z[k]]


def least_odd_tree(n, edges, need, ub=None, roots=None, nogoods=()):  # returns (size, C, F, (tree, colouring))
    """the tree rule's reader (review S2): the least cut(C) + c(C) over joined sets C whose cut holds an edge of each
    need group and whose meetings inside admit a two-colouring with the two-coloured meetings a spanning tree of C (the
    others, one-coloured, close odd cycles); c(C) = meetings inside C - |C| + 1. Returns (size, C) or (None, None)."""
    E = list(edges)
    nE = len(E)
    OUT = n
    kk = [i for i, (a, b) in enumerate(E) if b != OUT]
    nK = len(kk)
    arcs = [(i, a, b) for i in kk for (a, b) in (E[i], E[i][::-1])]
    nA = len(arcs)
    iz, ic, iy = 0, n, n + nE
    it = iy + nK
    il = it + nK
    ir = il + n
    ip = ir + n
    i_f = ip + n
    nv = i_f + nA
    big = n + 1
    A, lo, hi = [], [], []

    def add(coef, l, h):
        row = np.zeros(nv)
        for jj, c in coef:
            row[jj] += c
        A.append(row)
        lo.append(l)
        hi.append(h)
    for e, (a, b) in enumerate(E):
        if b == OUT:
            add([(ic + e, 1), (iz + a, -1)], 0, 0)
        else:
            add([(ic + e, 1), (iz + a, -1), (iz + b, 1)], 0, np.inf)
            add([(ic + e, 1), (iz + a, 1), (iz + b, -1)], 0, np.inf)
            add([(ic + e, 1), (iz + a, -1), (iz + b, -1)], -np.inf, 0)
            add([(ic + e, 1), (iz + a, 1), (iz + b, 1)], -np.inf, 2)
    for j, e in enumerate(kk):
        a, b = E[e]
        add([(iy + j, 1), (iz + a, -1)], -np.inf, 0)                       # y = z_a and z_b
        add([(iy + j, 1), (iz + b, -1)], -np.inf, 0)
        add([(iy + j, 1), (iz + a, -1), (iz + b, -1)], -1, np.inf)
        add([(it + j, 1), (iy + j, -1)], -np.inf, 0)                       # a tree meeting is inside
        add([(il + a, 1), (il + b, 1), (it + j, -1)], 0, np.inf)           # tree meetings two-coloured
        add([(il + a, 1), (il + b, 1), (it + j, 1)], -np.inf, 2)
        add([(il + a, 1), (il + b, -1), (iy + j, 1), (it + j, -1)], -np.inf, 1)   # other inside meetings one-coloured
        add([(il + b, 1), (il + a, -1), (iy + j, 1), (it + j, -1)], -np.inf, 1)
    add([(it + j, 1) for j in range(nK)] + [(iz + k, -1) for k in range(n)], -1, -1)
    for group in need:
        add([(ic + e, 1) for e in group], 1, np.inf)
    obj = [(ic + e, 1) for e in range(nE)] + [(iy + j, 1) for j in range(nK)] + [(it + j, -1) for j in range(nK)]
    if ub is not None:
        add(obj, -np.inf, ub)
    for T in nogoods:
        Ts = set(T)
        add([(iz + k, -1 if k in Ts else 1) for k in range(n)], 1 - len(Ts), np.inf)
    add([(ir + k, 1) for k in range(n)], 1, 1)
    if roots is not None:
        add([(ir + k, 1) for k in range(n) if k not in set(roots)], 0, 0)
    for k in range(n):
        add([(ir + k, 1), (iz + k, -1)], -np.inf, 0)
        add([(ip + k, 1), (ir + k, -big)], -np.inf, 0)
    jpos = {e: j for j, e in enumerate(kk)}
    for q, (e, a, b) in enumerate(arcs):                                    # flow only along tree meetings
        add([(i_f + q, 1), (it + jpos[e], -big)], -np.inf, 0)
    for k in range(n):
        coef = [(i_f + q, 1) for q, (e, a, b) in enumerate(arcs) if b == k]
        coef += [(i_f + q, -1) for q, (e, a, b) in enumerate(arcs) if a == k]
        coef += [(ip + k, 1), (iz + k, -1)]
        add(coef, 0, 0)
    cost = np.zeros(nv)
    for jj, c in obj:
        cost[jj] += c
    integ = np.zeros(nv)
    integ[:ip] = 1
    ubv = np.full(nv, np.inf)
    ubv[:ip] = 1
    res = milp(cost, constraints=LinearConstraint(np.array(A), lo, hi), integrality=integ,
               bounds=Bounds(np.zeros(nv), ubv), options={"time_limit": 1800})
    if res.status == 2:
        return None, None, None, None
    if res.status != 0 or res.x is None:
        raise RuntimeError(f"least_odd_tree: solver status {res.status}")
    z = res.x[:n] > 0.5
    C = [k for k in range(n) if z[k]]
    tree = [kk[j] for j in range(nK) if res.x[it + j] > 0.5]
    lam = {k: int(res.x[il + k] > 0.5) for k in C}
    inner = [i for i, (a, b) in enumerate(E) if a in set(C) and b in set(C)]
    cut = [i for i, (a, b) in enumerate(E) if (a in set(C)) != (b in set(C))]
    F = sorted(set(cut) | (set(inner) - set(tree)))
    return int(round(res.fun)), C, F, (tree, lam)


def check_odd_tree(n, edges, C, F, tree, lam):
    """independent check of the tree rule's structure: the tree meetings lie inside C, span it as a tree and are
    two-coloured; every other meeting inside C is one-coloured and in F; F is C's cut plus those meetings"""
    Cs = set(C)
    inner = [i for i, (a, b) in enumerate(edges) if a in Cs and b in Cs]
    cut = [i for i, (a, b) in enumerate(edges) if (a in Cs) != (b in Cs)]
    ok = set(tree) <= set(inner) and len(tree) == len(Cs) - 1 and rg.joined(Cs, [edges[i] for i in tree])
    ok = ok and all(lam[edges[i][0]] != lam[edges[i][1]] for i in tree)
    ok = ok and all(lam[edges[i][0]] == lam[edges[i][1]] for i in inner if i not in set(tree))
    return ok and sorted(F) == sorted(set(cut) | (set(inner) - set(tree)))


def odd_tree_bond(n, edges, need, ub, roots, lemma=True, limit=200):
    """the least not-all-equal bond by the tree rule: the least valid C is read, its F = cut(C) + the meetings inside C
    outside a two-coloured spanning tree is checked as a bond (K2 can fail where the rest is not joined), and a C that
    fails is excluded and the next read. Returns (size, F, C) with size counted in distinctions, or (None, None, None)."""
    nogoods = []
    while len(nogoods) < limit:
        size, C, F, struct = least_odd_tree(n, edges, need, ub=ub, roots=roots, nogoods=nogoods)
        if size is None:
            return None, None, None
        tree, lam = struct
        if not check_odd_tree(n, edges, C, F, tree, lam) or len(F) != size:
            raise RuntimeError("odd_tree_bond: the program's structure fails its independent check")
        if is_nae_bond(n, edges, F, lemma):
            return size, F, C
        nogoods.append(C)
    raise RuntimeError("odd_tree_bond: listing limit reached")


def tree_rule_F(n, edges, C):
    """F = cut(C) + the meetings inside C outside a two-coloured spanning tree, found by trying the two-colourings of C
    (C small) whose two-coloured meetings form a spanning tree; None if C admits none"""
    Cs = sorted(C)
    inner = [i for i, (a, b) in enumerate(edges) if a in set(Cs) and b in set(Cs)]
    cut = [i for i, (a, b) in enumerate(edges) if (a in set(Cs)) != (b in set(Cs))]
    # a two-colouring is fixed by a spanning tree; search spanning trees through the colourings of C by BFS
    for colouring in itertools.product((0, 1), repeat=len(Cs) - 1):
        lam = dict(zip(Cs, (0,) + colouring))
        bi = [i for i in inner if lam[edges[i][0]] != lam[edges[i][1]]]
        if len(bi) == len(Cs) - 1 and rg.joined(Cs, [edges[i] for i in bi]):
            return sorted(set(cut) | (set(inner) - set(bi)))
    return None


# ---------------------------------------------------------------- the not-all-equal law on a two-holder system

def demand_feasible(knots, free_edges, needs):
    """can the free edges (pairs (a, b); b may be the outside knot, which needs nothing) be given values so that every
    knot in `knots` gets each value in needs[k]? exact, by a satisfiability solver"""
    inc = collections.defaultdict(list)
    for i, (a, b) in enumerate(free_edges):
        inc[a].append(i + 1)
        inc[b].append(i + 1)
    with Minisat22() as s:
        for k in knots:
            for c in needs.get(k, ()):
                lits = [v if c == 1 else -v for v in inc[k]]
                if not lits:
                    return False
                s.add_clause(lits)
        return s.solve()


def nae_allows(n, edges, values):
    """whether a not-all-equal state exists with the given distinctions fixed (values: edge index -> 0/1), exact"""
    with Minisat22() as s:
        star = collections.defaultdict(list)
        for i, (a, b) in enumerate(edges):
            star[a].append(i + 1)
            if b != n:
                star[b].append(i + 1)
        for k in range(n):
            s.add_clause(star[k])
            s.add_clause([-v for v in star[k]])
        for i, val in values.items():
            s.add_clause([i + 1 if val else -(i + 1)])
        return s.solve()


def components(n, edges, free):
    """parts of the knots and the outside knot joined by the free edges"""
    adj = collections.defaultdict(set)
    for i in free:
        a, b = edges[i]
        adj[a].add(b)
        adj[b].add(a)
    seen, parts = set(), []
    for k in range(n + 1):
        if k in seen:
            continue
        part, st = {k}, [k]
        seen.add(k)
        while st:
            x = st.pop()
            for y in adj[x] - seen:
                seen.add(y)
                part.add(y)
                st.append(y)
        parts.append(part)
    return parts


def part_can_fail(n, edges, F, part, lemma=False):
    """whether some values on F leave a part of the free graph unable to meet its knots' needs (a knot whose fixed
    distinctions all have one value needs the other; a knot with none fixed needs both); exact: every assignment of a
    common value to each knot with fixed distinctions, consistent where two such knots share one, is tried. Only these
    matter: a knot with mixed fixed values needs nothing, and a part holding such a knot never fails (item 4). With
    lemma, a part holding the outside knot is taken never to fail (item 1, proved by hand and gated)."""
    if lemma and n in part:
        return False
    Fs = set(F)
    knots = [k for k in part if k != n]
    free = [edges[i] for i in range(len(edges)) if i not in Fs and (edges[i][0] in part)]
    fixed_at = {k: [i for i in Fs if k in edges[i]] for k in knots}
    single = [k for k in knots if fixed_at[k]]
    double = [k for k in knots if not fixed_at[k]]
    shared = [(i, [k for k in edges[i] if k in part and k != n]) for i in Fs]
    shared = [(i, ks) for i, ks in shared if len(ks) == 2]
    for vals in itertools.product((0, 1), repeat=len(single)):
        c = dict(zip(single, vals))
        if any(c[a] != c[b] for i, (a, b) in shared if a in c and b in c):
            continue
        needs = {k: {1 - c[k]} for k in single}
        needs.update({k: {0, 1} for k in double})
        if not demand_feasible(knots, free, needs):
            return True
    return False


def is_nae_bond(n, edges, F, lemma=False):
    """K1-K3 for the not-all-equal law on a two-holder system, by parts: K1, some part of the free graph can fail; K2,
    after freeing any one distinction of F no part can fail; K3, the system has a state. Without lemma, parts holding
    the outside knot are checked like any other; with it they are taken to meet their needs (item 1)."""
    if not nae_allows(n, edges, {}):
        return False
    Fs = set(F)
    free = [i for i in range(len(edges)) if i not in Fs]
    if not any(part_can_fail(n, edges, F, p, lemma) for p in components(n, edges, free)):
        return False
    for z in F:
        G = [i for i in F if i != z]
        fr = [i for i in range(len(edges)) if i not in set(G)]
        if any(part_can_fail(n, edges, G, p, lemma) for p in components(n, edges, fr)):
            return False
    return True


def tree_rule_fails(n, edges, F, part):
    """the tree rule (review S2): a part can fail for some values exactly when it misses the outside knot, its free
    meetings form a spanning tree of its knots, and every fixed meeting inside it joins two knots of one colour of that
    tree's two-colouring"""
    if n in part:
        return False
    Fs = set(F)
    knots = sorted(part)
    inner = [i for i, (a, b) in enumerate(edges) if a in part and b in part]
    free = [i for i in inner if i not in Fs]
    if len(free) != len(knots) - 1:
        return False
    col, st = {knots[0]: 0}, [knots[0]]
    adj = collections.defaultdict(list)
    for i in free:
        a, b = edges[i]
        adj[a].append(b)
        adj[b].append(a)
    while st:
        x = st.pop()
        for y in adj[x]:
            if y not in col:
                col[y] = 1 - col[x]
                st.append(y)
    return len(col) == len(knots) and all(col[edges[i][0]] == col[edges[i][1]] for i in inner if i in Fs)


def nae_cut_is_knot(n, edges, F):
    """the canonical test: the projection of the not-all-equal states onto F, enumerated by satisfiability"""
    rows = []
    for vals in itertools.product((0, 1), repeat=len(F)):
        if nae_allows(n, edges, dict(zip(F, vals))):
            rows.append(tuple(bool(v) for v in vals))
    names = [f"d{i}" for i in F]
    rel = Relation(tuple(names), frozenset(rows))
    if len(F) <= 8:
        return check_knot(rel, names[:-1], names[-1]).is_knot
    return (not rel.is_full() and not rel.is_empty()
            and all(rel.project([x for x in names if x != d]).is_full() for d in names))


def least_nae_below(n, edges, need, W, roots, lo_cut, limit=4000, lemma=False):
    """the least not-all-equal bond of fewer than W + 2 distinctions holding an edge of each need group, or None: every
    joined set C with a cut of at most W + 1 holding both is listed (ILP with exclusions), and for each every set X of
    meetings inside C with |cut| + |X| <= W + 1 whose remaining meetings join C is checked as a bond. Returns (size, F,
    sets listed) or (None, None, sets listed); size counts distinctions."""
    best, bestF, nogoods = None, None, []
    while True:
        if len(nogoods) >= limit:
            raise RuntimeError("least_nae_below: listing limit reached")
        size, C = least_cut(n, edges, need, ub=W + 1, roots=roots, nogoods=nogoods)
        if size is None:
            break
        nogoods.append(C)
        if best is not None and size >= best:
            break                              # the listing's sizes do not decrease (review, B2)
        Cs = set(C)
        cut = [i for i, (a, b) in enumerate(edges) if (a in Cs) != (b in Cs)]
        inner = [i for i, (a, b) in enumerate(edges) if a in Cs and b in Cs]
        room = W + 1 - len(cut)
        for r in range(0, min(room, len(inner)) + 1):
            if best is not None and len(cut) + r >= best:
                break
            for X in itertools.combinations(inner, r):
                H = [edges[i] for i in inner if i not in X]
                if not rg.joined(C, H):
                    continue
                F = sorted(set(cut) | set(X))
                if is_nae_bond(n, edges, F, lemma):
                    if best is None or len(F) < best:
                        best, bestF = len(F), F
                    break
    return best, bestF, len(nogoods)


def check_cut(n, edges, T, need):
    """independent check of a least-cut set: T joined, its cut holding an edge of each group; returns (ok, size)"""
    Ts = set(T)
    cut = [i for i, (a, b) in enumerate(edges) if (a in Ts) != (b in Ts)]
    return rg.joined(Ts, edges) and all(any(i in cut for i in g) for g in need), len(cut)


def rest_joined(n, edges, T):
    """whether the knots outside T, with the outside knot, are joined"""
    return rg.joined(set(range(n + 1)) - set(T), edges)


# ---------------------------------------------------------------- the gates on random two-holder patterns

def random_pattern(rng):
    while True:
        n = rng.randint(3, 6)
        nd = rng.randint(n + 2, 13)
        holders = []
        for d in range(nd):
            holders.append((rng.randrange(n),) if rng.random() < 0.3 else tuple(sorted(rng.sample(range(n), 2))))
        places = collections.Counter(k for h in holders for k in h)
        pairs = [h for h in holders if len(h) == 2]
        if any(places[k] < 3 for k in range(n)) or len(pairs) != len(set(pairs)):
            continue
        edges = [(h[0], n) if len(h) == 1 else h for h in holders]
        if rg.joined(range(n + 1), edges) and any(len(h) == 1 for h in holders):
            return n, holders, edges


def brute_states(n, holders):
    nd = len(holders)
    xs = np.arange(1 << nd, dtype=np.int64)
    ok = np.ones(len(xs), dtype=bool)
    for k in range(n):
        m = sum(1 << d for d, h in enumerate(holders) if k in h)
        v = xs & m
        ok &= (v != 0) & (v != m)
    return xs[ok]


def brute_bonds(nd, states):
    out = set()
    for mask in range(1, 1 << nd):
        k = bin(mask).count("1")
        proj = np.unique(states & mask)
        if len(proj) == 0 or len(proj) == (1 << k):
            continue
        if all(len(np.unique(states & (mask ^ (1 << z)))) == (1 << (k - 1)) for z in range(nd) if mask >> z & 1):
            out.add(mask)
    return out


def gate_patterns(rng, trials):
    """on random two-holder patterns (knots of at least three places, meeting at most once, joined to the outside):
    is_nae_bond equals brute force on every set; every bond contains a joined set's cut; for pairs of knots holding
    loose distinctions, least_cut <= the least NAE bond <= the cheapest path count + 1, and the exact search returns
    the brute-force least bond"""
    t = collections.Counter()
    t["draws"] = trials
    for _ in range(trials):
        n, holders, edges = random_pattern(rng)
        states = brute_states(n, holders)
        if len(states) == 0:
            t["no state"] += 1
            continue
        nd = len(holders)
        bb = brute_bonds(nd, states)
        t["patterns"] += 1
        for mask in range(0, 1 << nd):
            F = [i for i in range(nd) if mask >> i & 1]
            free = [i for i in range(nd) if not mask >> i & 1]
            for part in components(n, edges, free):
                t["parts"] += 1
                if tree_rule_fails(n, edges, F, part) != part_can_fail(n, edges, F, part):
                    t["parts where the tree rule and the part test disagree"] += 1
            if mask == 0:
                continue
            plain = is_nae_bond(n, edges, F)
            if (mask in bb) != plain:
                t["sets where the part test and brute force disagree"] += 1
            if plain != is_nae_bond(n, edges, F, lemma=True):
                t["sets where the part test with the lemma differs"] += 1
        for mask in bb:
            F = [i for i in range(nd) if mask >> i & 1]
            free = [i for i in range(nd) if not mask >> i & 1]
            parts = components(n, edges, free)
            failing = [p for p in parts if part_can_fail(n, edges, F, p)]
            if any(n in p for p in failing):
                t["bonds failing in the outside knot's part"] += 1
            if not failing or not any(all(i in set(F) for i, (a, b) in enumerate(edges) if (a in p) != (b in p))
                                      for p in failing):
                t["bonds holding no failing part's whole cut"] += 1
            if len(failing) != 1:
                t["bonds with other than one failing part"] += 1
            else:
                Cp = failing[0]
                cutp = sum(1 for a, b in edges if (a in Cp) != (b in Cp))
                inner = sum(1 for a, b in edges if a in Cp and b in Cp)
                if len(F) != cutp + inner - len(Cp) + 1:
                    t["bonds whose size is not cut(C) + c(C)"] += 1
            t["bonds"] += 1
        nbr, places = collections.defaultdict(collections.Counter), collections.Counter()
        for a, b in edges:
            places[a] += 1
            if b != n:
                places[b] += 1
                nbr[a][b] += 1
                nbr[b][a] += 1
        plist = [places[k] for k in range(n)]
        at = collections.defaultdict(list)
        for i, (a, b) in enumerate(edges):
            at[a].append(i)
            if b != n:
                at[b].append(i)
        loose = {a for a, b in edges if b == n}
        for u, v in itertools.combinations(sorted(loose), 2):
            starsu = sum(1 << i for i in at[u])
            starsv = sum(1 << i for i in at[v])
            sizes = [bin(b).count("1") for b in bb if b & starsu and b & starsv]
            if not sizes:
                t["knot pairs with no bond (skipped)"] += 1        # reported after the referee (R1)
                continue
            bn = min(sizes)
            W, path = rg.least_path(nbr, plist, u, v)
            c, _ = least_cut(n, edges, [at[u], at[v]])
            pb, _ = rg.least_bond(n, edges, [at[u], at[v]])
            if c is not None and c < 3:
                t["pairs whose least cut has fewer than three distinctions (no canonical parity bond)"] += 1
            elif c != pb:
                t["pairs where the least cut and the least parity bond differ"] += 1
            if W is None:
                t["knot pairs with no cheapest path"] += 1
            for lem in (False, True):
                og, oF, oC = odd_tree_bond(n, edges, [at[u], at[v]], None, [u] + list(nbr[u]), lemma=lem)
                t["tree rule's program pairs"] += 1
                if og != bn:
                    t["tree rule's program disagreeing"] += 1
            t["knot pairs"] += 1
            if c is None or c > bn:
                t["pairs with the cut above the bond"] += 1
            if W is not None and rest_joined(n, edges, path) and bn > W + 2:
                t["pairs with the bond above the path"] += 1
            if W is not None and rest_joined(n, edges, path):
                for lem in (False, True):
                    got, F, _ = least_nae_below(n, edges, [at[u], at[v]], W, [u] + list(nbr[u]), c, lemma=lem)
                    exact = got if got is not None else W + 2
                    t["exact search pairs"] += 1
                    if exact != bn:
                        t["exact search disagreeing"] += 1
    return dict(t)


def gate_lemma(rng, trials):
    """the outside knot's part can always be completed: random patterns, random fixed sets and random values"""
    t = collections.Counter()
    t["draws"] = trials
    for _ in range(trials):
        n, holders, edges = random_pattern(rng)
        F = [i for i in range(len(edges)) if rng.random() < 0.5]
        vals = {i: rng.randrange(2) for i in F}
        free = [i for i in range(len(edges)) if i not in set(F)]
        for p in components(n, edges, free):
            if n not in p:
                continue
            knots = [k for k in p if k != n]
            needs = {}
            for k in knots:
                fx = [vals[i] for i in F if k in edges[i]]
                needs[k] = {0, 1} if not fx else ({1 - fx[0]} if len(set(fx)) == 1 else set())
            t["outside parts"] += 1
            if not demand_feasible(knots, [edges[i] for i in free if edges[i][0] in p], needs):
                t["outside parts that cannot be completed"] += 1
    return dict(t)


# ---------------------------------------------------------------- one round

def read_round(stages, t, m, ruler_rows, exact, probe):
    sup = stages[t]
    n = len(sup)
    E = rg.edges_of(sup)
    dlist = sorted(E)
    edges = [E[d] for d in dlist]
    at = collections.defaultdict(list)
    for i, (a, b) in enumerate(edges):
        at[a].append(i)
        if b != n:
            at[b].append(i)
    members, step, dist = rg.roster_and_steps(stages, t)
    nbr, places = rg.meet_graph(sup)
    name, rnd, bad = rg.history(stages[:t + 1], m)
    orbit = rg.pair_orbits(name, members, m)
    ruler = {(p["u"], p["v"]): p for p in ruler_rows["pairs"]}
    seen, pairs = set(), []
    t0 = time.time()
    for j, (u, v) in enumerate(itertools.combinations(members, 2)):
        rp = ruler[(u, v)]
        W, path = rg.least_path(nbr, places, u, v)
        F = [i for i, (a, b) in enumerate(edges) if (a in set(path)) != (b in set(path))]
        ok, size = rg.check_bond(n, edges, path, [at[u], at[v]])
        row = {"u": u, "v": v, "orbit": str(orbit[(u, v)]), "names": [name[u], name[v]], "s": dist[u][v],
               "W": W, "B_par": rp["B"], "departure": rp["B"] < W + 1, "path": path,
               "path cut joined": ok and size == W + 2, "path is a NAE bond": is_nae_bond(n, edges, F, lemma=True),
               "offshoot pair": rp["offshoot pair"], "W agrees with the ruler study": W == rp["W"]}
        roots = [u] + list(nbr[u])
        if exact:
            c, C = least_cut(n, edges, [at[u], at[v]], ub=W + 2, roots=roots)
            okc, sizec = check_cut(n, edges, C, [at[u], at[v]])
            row["B_cut"], row["cut set checked"] = c - 1, okc and sizec == c
            if len(F) <= KNOT_TEST_MAX:
                row["path bond passes the canonical test"] = nae_cut_is_knot(n, edges, F)
        if not row["departure"]:
            row["B_NAE"], row["how"] = W + 1, "corollary: B_par = W + 1"
        else:
            rep_pair = orbit[(u, v)] not in seen
            seen.add(orbit[(u, v)])
            if rep_pair or exact:
                row["read"] = True
                got, NF, NC = odd_tree_bond(n, edges, [at[u], at[v]], W + 2, roots, lemma=True)
                row["B_NAE"] = W + 1 if got is None or got >= W + 2 else got - 1
                row["how"] = "tree rule's program"
                if got is not None and got < W + 2:
                    row["NAE set"], row["NAE knots"] = NF, NC
                    if len(NF) <= 14:
                        row["NAE set passes the canonical test"] = nae_cut_is_knot(n, edges, NF)
                if exact:
                    eg, eF, listed = least_nae_below(n, edges, [at[u], at[v]], W, roots, None, lemma=True)
                    row["enumeration's B_NAE"], row["sets listed"] = (W + 1 if eg is None else eg - 1), listed
        pairs.append(row)
        if probe and j >= 15:
            break
    by_orbit = {}
    for row in pairs:
        if row.get("read"):
            by_orbit.setdefault(row["orbit"], row)
    for row in pairs:
        if row["departure"] and not row.get("read") and row["orbit"] in by_orbit:
            row["B_NAE"], row["how"] = by_orbit[row["orbit"]]["B_NAE"], "tree rule's program (orbit)"
            row["from orbit"] = True
    nae_stage = [forbid.supports_of(rg.start(m))]
    for _ in range(t):
        st, status, _ = forbid.grown(nae_stage[-1], "nae", "ordinary")
        nae_stage.append(st)
    return {"m": m, "round": t, "knots": n, "members": len(members), "exact": exact,
            "same history under not-all-equal growth": nae_stage[-1] == sup,
            "seconds": round(time.time() - t0, 1), "pairs": pairs}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    rng = random.Random(20261129)
    g1 = gate_patterns(rng, 30 if a.probe else 150)
    print("pattern gate:", g1, flush=True)
    g2 = gate_lemma(rng, 100 if a.probe else 2000)
    print("lemma gate:", g2, flush=True)
    ruler = json.load(gzip.open(RULER, "rt"))
    rows = []
    for m, last in PLAN.items():
        stages = rg.grow(m, last if not a.probe else min(last, 3))
        for t in range(2, len(stages)):
            rr = next(r for r in ruler if r["m"] == m and r["round"] == t)
            r = read_round(stages, t, m, rr, t <= EXACT_PLAN[m], a.probe)
            rows.append(r)
            print(f"m={m} t={t}: {r['members']} members, {len(r['pairs'])} pairs, "
                  f"{sum(1 for p in r['pairs'] if p.get('read'))} read, {r['seconds']}s", flush=True)
    secs = round(time.time() - t0, 1)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    if a.probe:
        print(f"probe done in {secs}s, peak {peak} MiB; nothing written", flush=True)
        return
    g, s = summarise(rows, g1, g2)
    s["seconds"], s["peak MiB"] = secs, peak
    out = Path(a.out)
    (out / "gates.json").write_text(json.dumps(g, indent=1) + "\n")
    (out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    with gzip.open(out / "rounds.json.gz", "wt") as fh:
        json.dump(rows, fh)
    print(f"done in {secs}s, peak {peak} MiB", flush=True)


def summarise(rows, g1, g2):
    g, s = {}, {}
    pairs = [(r, p) for r in rows for p in r["pairs"]]
    bad_keys = ("sets where the part test and brute force disagree", "sets where the part test with the lemma differs",
                "parts where the tree rule and the part test disagree", "bonds failing in the outside knot's part",
                "bonds holding no failing part's whole cut", "bonds with other than one failing part",
                "bonds whose size is not cut(C) + c(C)", "pairs where the least cut and the least parity bond differ",
                "pairs with the cut above the bond", "pairs with the bond above the path", "exact search disagreeing",
                "tree rule's program disagreeing")
    g["(i) random two-holder patterns (150 draws): the part test equals brute force on every set, with and without the "
      "lemma; the tree rule equals the part test on every part; no bond fails in the outside knot's part; every bond has "
      "one failing part, holds its whole cut and has cut(C) + c(C) distinctions; the least cut equals the least parity "
      "bond; B_par <= B_NAE <= W + 1; the enumeration and the tree rule's program return the least bond"] = (
        g1.get("draws", 0) == 150 and g1.get("patterns", 0) + g1.get("no state", 0) == 150
        and g1.get("knot pairs", 0) > 0 and g1.get("tree rule's program pairs", 0) > 0
        and all(g1.get(k, 0) == 0 for k in bad_keys))
    g["(ii) every part holding the outside knot meets its needs (2,000 draws of patterns, fixed sets and values)"] = (
        g2.get("draws", 0) == 2000 and g2.get("outside parts", 0) > 0
        and g2.get("outside parts that cannot be completed", 0) == 0)
    g["(iii) not-all-equal growth gives the same histories at every round read"] = all(
        r["same history under not-all-equal growth"] for r in rows)
    g["(iv) W agrees with the ruler study and every cheapest path's cut has its rest joined, at every pair"] = all(
        p["W agrees with the ruler study"] and p["path cut joined"] for r, p in pairs)
    g["(v) every cheapest path's cut is a not-all-equal bond, at every pair"] = all(p["path is a NAE bond"] for r, p in pairs)
    kt = [p[k] for r, p in pairs for k in ("path bond passes the canonical test", "NAE set passes the canonical test")
          if k in p]
    g["(vi) the canonical K1-K3 test passes on every path bond of at most %d distinctions on the rounds read in full and "
      "on every bond the tree rule's program finds below the path (at most 14)" % KNOT_TEST_MAX] = bool(kt) and all(kt)
    g["(vii) on the rounds read in full the least cut equals parity's least bond at every pair (absorption) and every "
      "least cut set checks"] = all(p["B_cut"] == p["B_par"] and p["cut set checked"] for r, p in pairs if "B_cut" in p)
    g["(viii) on those rounds the tree rule's program equals the enumeration at every departure"] = all(
        p["B_NAE"] == p["enumeration's B_NAE"] for r, p in pairs if "enumeration's B_NAE" in p)
    orb = collections.defaultdict(set)
    for r, p in pairs:
        if r["exact"] and p["departure"]:
            orb[(r["m"], r["round"], p["orbit"])].add(p["B_NAE"])
    g["(ix) B_NAE constant on every symmetry orbit of departures read in full"] = all(len(x) == 1 for x in orb.values())
    g["all gates"] = all(g.values())
    s["gate (vi) sets tested"] = len(kt)
    s["pattern gate"], s["lemma gate"] = g1, g2
    low = [(r, p) for r, p in pairs if p["B_NAE"] < 2 * p["s"] or (p["B_NAE"] == p["s"] + 1) != bool(p["offshoot pair"])]
    below = [(r, p) for r, p in pairs if p["B_NAE"] < p["B_par"]]
    s["corollaries (hand items 2-4, scored as checks)"] = {
        "B_NAE >= 2s everywhere and = s + 1 exactly at the offshoot pairs": not low,
        "B_NAE >= B_par everywhere": not below, "pairs": len(pairs)}
    dep = [(r, p) for r, p in pairs if p["departure"]]
    short = [(r, p) for r, p in dep if p["B_NAE"] < p["W"] + 1]
    s["P1"] = {"holds": not short, "departure pairs": len(dep), "departures read directly": sum(1 for r, p in dep
                                                                                              if p.get("read")),
               "departures with B_NAE < W + 1": len(short),
               "first": [{"m": r["m"], "round": r["round"], "names": p["names"], "s": p["s"], "W": p["W"],
                          "B_par": p["B_par"], "B_NAE": p["B_NAE"], "NAE knots": p.get("NAE knots")} for r, p in short[:12]]}
    table = {}
    for r in rows:
        ps = r["pairs"]
        dd = [p for p in ps if p["departure"]]
        table[f"m={r['m']} t={r['round']}"] = {
            "pairs": len(ps), "departures": len(dd), "read in full": r["exact"],
            "B_NAE - B_par at departures": dict(sorted(collections.Counter(p["B_NAE"] - p["B_par"] for p in dd).items())),
            "B_NAE - (W + 1) at departures": dict(sorted(collections.Counter(p["B_NAE"] - p["W"] - 1 for p in dd).items())),
            "sets listed by the enumeration": sorted(p["sets listed"] for p in ps if "sets listed" in p),
            "seconds": r["seconds"]}
    s["P2"] = table
    return g, s


if __name__ == "__main__":
    main()
