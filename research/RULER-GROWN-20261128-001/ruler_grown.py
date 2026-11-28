"""ruler_grown.py: bond distance on grown rosters (RULER-GROWN-20261128-001; README.md, frozen predictions G, P1-P3).

Under parity a bond (a set of distinctions whose allowed states, every other variable forgotten, form a knot) is a minimal
support of a sum of knot equations: the cut around a joined set T of knots, loose distinctions counting as meetings with
one outside knot, with the rest joined too. So the bond distance of two distinctions is the size of the smallest such cut
holding both, minus one. The member bond distance B(u, v) of two knots is the least bond distance between a distinction
u holds and one v holds. On the widening rosters of ordinary parity growth (m mutually sharing knots, two loose
distinctions each), B is compared with the witnessed steps s(u, v) between members of one round, and with W(u, v) + 1,
where W is the least sum of places minus two over the knots of a path from a knot meeting u to a knot meeting v (the cut
of such a path has W + 2 distinctions). Each is also read with the start knots and P_0 barred from the set and the path.
    ruler_grown.py [--out DIR] [--probe]
"""
import argparse
import collections
import gzip
import heapq
import itertools
import json
import random
import resource
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research" / "FORBID-EDITS-20261126-001"))
sys.path.insert(0, str(ROOT / "tools"))
import forbid  # noqa: E402  (supports_of, grown: the archived ordinary engine)
from knotlab.knots import check_knot  # noqa: E402  (the canonical K1-K3 test)
from knotlab.relations import Relation  # noqa: E402

PLAN = {3: 6, 4: 4}          # m: last round read
LOOSE_PLAN = {3: 5, 4: 3}    # m: last round at which the loose-only reading is also read (a scaffold check)
FULL_PLAN = {3: 4, 4: 3}     # m: last round at which every pair is read, and read again by the plain program
KNOT_TEST_MAX = 14           # least cuts of at most this many distinctions get the knot test (rounds read in full)
KNOT_REPORT_MAX = 8          # up to this size the test is knotlab's check_knot itself, with its full report


def start(m):
    """m knots, each pair sharing one distinction, two loose distinctions at each knot"""
    return (m, tuple((a, b, 1) for a, b in itertools.combinations(range(m), 2)), (2,) * m)


def grow(m, rounds):
    stages = [forbid.supports_of(start(m))]
    for _ in range(rounds):
        new, status, _ = forbid.grown(stages[-1], "parity", "ordinary")
        assert status == "funded", status
        stages.append(new)
    return stages


def edges_of(supports):
    """one edge per distinction: (a, b) for a shared one, (a, OUT) for a loose one; OUT = len(supports)"""
    hold = collections.defaultdict(list)
    for k, row in enumerate(supports):
        for d in row:
            hold[d].append(k)
    assert all(1 <= len(h) <= 2 for h in hold.values()), "a distinction with more than two holders"
    out = len(supports)
    return {d: (h[0], h[1] if len(h) == 2 else out) for d, h in sorted(hold.items())}


def roster_and_steps(stages, t):
    """the members of round t and their witnessed steps (a third knot sharing a distinction with both)"""
    sup = stages[t]
    members = list(range(len(stages[t - 1]), len(sup)))
    nbr = collections.defaultdict(set)
    for d, (a, b) in edges_of(sup).items():
        if b < len(sup):
            nbr[a].add(b)
            nbr[b].add(a)
    step = {u: set() for u in members}
    for u, v in itertools.combinations(members, 2):
        if any(w not in (u, v) for w in nbr[u] & nbr[v]):
            step[u].add(v)
            step[v].add(u)
    dist = {}
    for u in members:
        seen, frontier, d = {u: 0}, [u], 0
        while frontier:
            d += 1
            nxt = []
            for x in frontier:
                for y in step[x]:
                    if y not in seen:
                        seen[y] = d
                        nxt.append(y)
            frontier = nxt
        dist[u] = seen
    return members, step, dist


def meet_graph(sup):
    """neighbours (with multiplicity) and places of every knot; the outside knot is left out"""
    nbr = collections.defaultdict(collections.Counter)
    for d, (a, b) in edges_of(sup).items():
        if b < len(sup):
            nbr[a][b] += 1
            nbr[b][a] += 1
    return nbr, [len(row) for row in sup]


def history(stages, m):
    """name every knot after the roster proof (start knots R_i, sums P_x for x in N^m, offshoots E_i^r) from the
    meetings alone, and list every way the grown history departs from the proof's parent lists"""
    sup = stages[-1]
    n = len(sup)
    t = len(stages) - 1
    nbr, places = meet_graph(sup)
    rnd = {}
    for r, st in enumerate(stages):
        for k in range(len(st)):
            rnd.setdefault(k, r)
    bad = []
    name = {}
    for k in range(m):
        name[k] = ("R", k)
    for k in range(n):
        for w, c in nbr[k].items():
            if c != 1:
                bad.append(("doubled meeting", k, w))
            if not (rnd[k] == rnd[w] == 0 or abs(rnd[k] - rnd[w]) == 1):
                bad.append(("meeting outside consecutive rounds", k, w))
    for r in range(1, t + 1):
        for k in (k for k in range(n) if rnd[k] == r):
            par = sorted(w for w in nbr[k] if rnd[w] == r - 1)
            pn = [name.get(w) for w in par]
            if r == 1:
                if len(par) == m:
                    name[k] = ("P", (0,) * m)
                elif len(par) == 1:
                    name[k] = ("E", pn[0][1], 1)
                else:
                    bad.append(("round-1 parents", k, pn))
                continue
            es = [q for q in pn if q[0] == "E"]
            ps = [q for q in pn if q[0] == "P"]
            if len(par) == 1 and es:
                name[k] = ("E", es[0][1], r)
            elif len(es) == 1 and len(ps) == 1:
                i, x = es[0][1], ps[0][1]
                y = tuple(xx + (j == i) for j, xx in enumerate(x))
                if x != tuple((r - 2) * (j == i) for j in range(m)):
                    bad.append(("pure sum's parents", k, pn))
                name[k] = ("P", y)
            elif len(ps) == len(par) >= 2:
                y = tuple(max(q[1][j] for q in ps) for j in range(m))
                want = sorted(tuple(yy - (j == i) for j, yy in enumerate(y)) for i in range(m) if y[i] > 0)
                if sorted(q[1] for q in ps) != want or sum(y) != r - 1:
                    bad.append(("sum's parents", k, pn))
                name[k] = ("P", y)
            else:
                bad.append(("parents", k, pn))
    if len(set(name.values())) != len(name) or len(name) != n:
        bad.append(("names not one to one", len(name), len(set(name.values()))))
    for r in range(1, t + 1):
        sums = sorted(q[1] for k, q in name.items() if rnd[k] == r and q[0] == "P")
        if sums != sorted(x for x in itertools.product(range(r), repeat=m) if sum(x) == r - 1):
            bad.append(("sums at level", r - 1))
    E = edges_of(sup)
    loose = collections.Counter(a for a, b in E.values() if b == n)
    for k in range(n):
        want = 0 if rnd[k] < t else (2 if name.get(k, ("?",))[0] == "E" else m)
        if loose[k] != want:
            bad.append(("loose count", k, loose[k], want))
    return name, rnd, bad


def least_bond(n, edges, need, ub=None, roots=None, barred=()):
    """the least cut around a set T of knots (OUT, numbered n, outside T) holding at least one edge of each group in
    need, with T joined and the rest joined to OUT; returns (size, T) or (None, None). Needs at least one loose edge.
    ub, when given, is a size the least cut is known not to exceed (a bond of that size exists); it changes no optimum.
    roots, when given, are knots one of which every admissible T contains (T's flow is rooted there); exact when the
    first need group is the edges at one knot u and roots are u and its knot neighbours, or the loose edges at u and
    roots is u alone. barred knots are kept out of T (they stay in the rest)."""
    E = list(edges)
    nE = len(E)
    OUT = n
    arcs = [(a, b) for a, b in E if b != OUT and a != b]
    arcs = arcs + [(b, a) for a, b in arcs]
    oarcs = [a for a, b in E if b == OUT]
    nA, nO = len(arcs), len(oarcs)
    iz, ic, ir, ip = 0, n, n + nE, n + nE + n
    i_f = ip + n
    i_g = i_f + nA
    i_o = i_g + nA
    nv = i_o + nO
    big = n + 1
    A, lo, hi = [], [], []

    def add(coef, l, h):
        row = np.zeros(nv)
        for jj, c in coef:
            row[jj] += c
        A.append(row)
        lo.append(l)
        hi.append(h)
    for e, (a, b) in enumerate(E):                       # c_e = z_a xor z_b, with z_OUT = 0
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
    add([(ir + k, 1) for k in range(n)], 1, 1)
    if roots is not None:
        add([(ir + k, 1) for k in range(n) if k not in set(roots)], 0, 0)
    for k in range(n):
        add([(ir + k, 1), (iz + k, -1)], -np.inf, 0)      # the root is in T
        add([(ip + k, 1), (ir + k, -big)], -np.inf, 0)    # only the root supplies
    for jj, (a, b) in enumerate(arcs):                   # flow f inside T
        add([(i_f + jj, 1), (iz + a, -big)], -np.inf, 0)
        add([(i_f + jj, 1), (iz + b, -big)], -np.inf, 0)
    for k in range(n):                                   # each knot of T takes one unit
        coef = [(i_f + jj, 1) for jj, (a, b) in enumerate(arcs) if b == k]
        coef += [(i_f + jj, -1) for jj, (a, b) in enumerate(arcs) if a == k]
        coef += [(ip + k, 1), (iz + k, -1)]
        add(coef, 0, 0)
    for jj, (a, b) in enumerate(arcs):                   # flow g outside T, from OUT
        add([(i_g + jj, 1), (iz + a, big)], -np.inf, big)
        add([(i_g + jj, 1), (iz + b, big)], -np.inf, big)
    for jj, a in enumerate(oarcs):
        add([(i_o + jj, 1), (iz + a, big)], -np.inf, big)
    for k in range(n):                                   # each knot outside T takes one unit
        coef = [(i_g + jj, 1) for jj, (a, b) in enumerate(arcs) if b == k]
        coef += [(i_g + jj, -1) for jj, (a, b) in enumerate(arcs) if a == k]
        coef += [(i_o + jj, 1) for jj, a in enumerate(oarcs) if a == k]
        add(coef + [(iz + k, 1)], 1, 1)
    cost = np.zeros(nv)
    cost[ic:ic + nE] = 1
    integ = np.zeros(nv)
    integ[:ip] = 1
    ub_v = np.full(nv, np.inf)
    ub_v[:ip] = 1
    for k in barred:
        ub_v[iz + k] = 0
    res = milp(cost, constraints=LinearConstraint(np.array(A), lo, hi), integrality=integ,
               bounds=Bounds(np.zeros(nv), ub_v), options={"time_limit": 1800})
    if res.status != 0 or res.x is None:
        return None, None
    z = res.x[:n] > 0.5
    return int(round(res.fun)), [k for k in range(n) if z[k]]


def joined(nodes, E):
    nodes = set(nodes)
    if not nodes:
        return False
    adj = collections.defaultdict(set)
    for a, b in E:
        if a in nodes and b in nodes and a != b:
            adj[a].add(b)
            adj[b].add(a)
    s0 = next(iter(nodes))
    seen, st = {s0}, [s0]
    while st:
        x = st.pop()
        for y in adj[x] - seen:
            seen.add(y)
            st.append(y)
    return seen == nodes


def check_bond(n, edges, T, need):
    """independent check of a set: the cut, its two sides joined, and one edge of each group cut; returns (ok, size)"""
    E = list(edges)
    Ts = set(T)
    cut = [i for i, (a, b) in enumerate(E) if (a in Ts) != (b in Ts)]
    rest = set(range(n + 1)) - Ts
    return (joined(Ts, E) and joined(rest, E) and all(any(i in cut for i in g) for g in need)), len(cut)


def least_path(nbr, places, u, v, barred=()):
    """the least sum of places minus two over the knots of a path from a knot meeting u to a knot meeting v, avoiding
    u, v and the barred knots; returns (W, path)"""
    barred = set(barred)
    w = {k: places[k] - 2 for k in range(len(places))}
    best, prev, heap = {}, {}, []
    for x in nbr[u]:
        if x != v and x not in barred:
            best[x] = w[x]
            heapq.heappush(heap, (w[x], x))
    targets = set(nbr[v]) - {u} - barred
    while heap:
        d, x = heapq.heappop(heap)
        if d > best.get(x, 1e18):
            continue
        if x in targets:
            path = [x]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return d, path[::-1]
        for y in nbr[x]:
            if y in (u, v) or y in barred:
                continue
            nd = d + w[y]
            if nd < best.get(y, 1e18):
                best[y], prev[y] = nd, x
                heapq.heappush(heap, (nd, y))
    return None, None


def least_path_start_as_one(nbr, places, u, v, S, pure1, m):
    """the reviewer's count W°, measured only: a cheapest path with the start knots S counted as one knot of 2m places,
    less one for each step between S and a pure sum P_{e_i} on the path (pure1: those P_{e_i}); u and v avoided"""
    SIG = "S"
    S = set(S)

    def node(x):
        return SIG if x in S else x

    def wt(x):
        return 2 * m - 2 if x == SIG else places[x] - 2

    adj = collections.defaultdict(set)
    for x in list(nbr):
        for y in nbr[x]:
            a, b = node(x), node(y)
            if a != b:
                adj[a].add(b)
                adj[b].add(a)

    def step(a, b):
        return wt(b) - (1 if (a == SIG and b in pure1) or (b == SIG and a in pure1) else 0)
    best, heap = {}, []
    for x in {node(y) for y in nbr[u]} - {v}:
        best[x] = wt(x)
        heapq.heappush(heap, (wt(x), str(x), x))
    targets = {node(y) for y in nbr[v]} - {u}
    while heap:
        d, _, x = heapq.heappop(heap)
        if d > best.get(x, 1e18):
            continue
        if x in targets:
            return d
        for y in adj[x]:
            if y in (u, v):
                continue
            nd = d + step(x, y)
            if nd < best.get(y, 1e18):
                best[y] = nd
                heapq.heappush(heap, (nd, str(y), y))
    return None


def act(q, pi, m):
    """a knot's name under a permutation pi of the start knots"""
    if q[0] == "P":
        return ("P", tuple(q[1][pi[j]] for j in range(m)))
    return (q[0], pi.index(q[1])) + tuple(q[2:])


def carried(T, src, dst, names, m):
    """the set T of the pair src carried to the pair dst by the permutation of the start knots taking one to the other
    (added after the referee, R1: a copied set must be the representative's set carried to the displayed pair)"""
    by_name = {q: k for k, q in names.items()}
    want = sorted((names[dst[0]], names[dst[1]]))
    for pi in itertools.permutations(range(m)):
        if sorted((act(names[src[0]], pi, m), act(names[src[1]], pi, m))) == want:
            return sorted(by_name[act(names[k], pi, m)] for k in T)
    return None


def pair_orbits(names, members, m):
    """the pairs of members up to permuting the m start knots (a symmetry of the start, the law and the history)"""
    def act(q, pi):
        if q[0] == "P":
            return ("P", tuple(q[1][pi[j]] for j in range(m)))
        return (q[0], pi.index(q[1])) + tuple(q[2:])
    orbit = {}
    for u, v in itertools.combinations(members, 2):
        orbit[(u, v)] = min(tuple(sorted((act(names[u], pi), act(names[v], pi))))
                            for pi in itertools.permutations(range(m)))
    return orbit


def meeting_distances(nbr, members):
    """steps through meetings between members, the outside knot left out"""
    out = {}
    for u in members:
        seen, frontier, d = {u: 0}, [u], 0
        while frontier:
            d += 1
            nxt = []
            for x in frontier:
                for y in nbr[x]:
                    if y not in seen:
                        seen[y] = d
                        nxt.append(y)
            frontier = nxt
        out[u] = seen
    return out


def ball_max(members, dist, r):
    return max(sum(1 for v in members if dist[u].get(v, 1e9) <= r) for u in members)


def cycles_in(T, E):
    """independent cycles of meetings inside T"""
    Ts = set(T)
    inside = sum(1 for a, b in E if a in Ts and b in Ts and a != b)
    return inside - len(Ts) + 1


# ---------------------------------------------------------------- the knot test on a cut

def kernel_basis(sup, ndist):
    """a basis (as int bitmasks over distinctions) of the allowed states of the homogeneous parity system; the growth's
    constants only translate the states, which changes no projection's K1-K3 verdict"""
    rows = []
    for row in sup:
        mask = 0
        for d in row:
            mask ^= 1 << d
        rows.append(mask)
    pivots = {}
    for r in rows:
        for p, pr in pivots.items():
            if r >> p & 1:
                r ^= pr
        if r:
            p = r.bit_length() - 1
            for q in list(pivots):
                if pivots[q] >> p & 1:
                    pivots[q] ^= r
            pivots[p] = r
    free = [d for d in range(ndist) if d not in pivots]
    basis = []
    for f in free:
        x = 1 << f
        for p, pr in pivots.items():
            if pr >> f & 1:
                x |= 1 << p
        basis.append(x)
    return basis


def cut_is_knot(sup, cut):
    """the canonical K1-K3 test on the allowed states projected onto the distinctions of a cut"""
    ndist = 1 + max(d for row in sup for d in row)
    basis = kernel_basis(sup, ndist)
    proj = []
    for b in basis:
        v = 0
        for j, d in enumerate(cut):
            if b >> d & 1:
                v |= 1 << j
        proj.append(v)
    span = {0}
    for v in proj:
        if v and v not in span:
            span |= {x ^ v for x in span}
    names = [f"d{d}" for d in cut]
    rows = frozenset(tuple(bool(x >> j & 1) for j in range(len(cut))) for x in span)
    rel = Relation(tuple(names), rows)
    if len(cut) <= KNOT_REPORT_MAX:
        return check_knot(rel, names[:-1], names[-1]).is_knot
    # check_knot's forgetting branch, without the report's width and closure fields (exponential at these sizes)
    return (not rel.is_full() and not rel.is_empty()
            and all(rel.project([x for x in names if x != dropped]).is_full() for dropped in names))


# ---------------------------------------------------------------- the gate on random patterns

def brute_bond_distance(holders, x, y, max_size=8):
    """the least minimal support of a sum of knot equations holding x and y, minus one"""
    knots = collections.defaultdict(set)
    for d, hs in holders.items():
        for k in hs:
            knots[k].add(d)
    kl = sorted(knots)
    vecs = set()
    for mask in range(1, 1 << len(kl)):
        s = set()
        for j, k in enumerate(kl):
            if mask >> j & 1:
                s ^= knots[k]
        if s:
            vecs.add(frozenset(s))
    minimal = [v for v in vecs if not any(w < v for w in vecs)]
    sizes = [len(v) for v in minimal if x in v and y in v and len(v) <= max_size]
    return min(sizes) - 1 if sizes else None


def exhaustive(n, edges, need, barred=()):
    """the least cut over every joined set of knots with the rest joined (outside knot in the rest), avoiding barred"""
    best = None
    for mask in range(1, 1 << n):
        T = [k for k in range(n) if mask >> k & 1]
        if set(T) & set(barred):
            continue
        ok, size = check_bond(n, edges, T, need)
        if ok and (best is None or size < best):
            best = size
    return best


def gate_brute(rng, trials=300):
    """the program against brute force on random small joined patterns (each distinction held by one or two knots):
    pairs of distinctions against minimal supports and against every set of knots; pairs of knots' whole stars and
    their loose distinctions, plain, rooted, bounded and with a barred knot, against every set of knots"""
    tally = collections.Counter()
    for _ in range(trials):
        n = rng.randint(3, 6)
        nd = rng.randint(n, 2 * n + 3)
        holders = {}
        for d in range(nd):
            if rng.random() < 0.3:
                holders[d] = (rng.randrange(n),)
            else:
                holders[d] = tuple(rng.sample(range(n), 2))
        edges = [(h[0], h[1]) if len(h) == 2 else (h[0], n) for d, h in sorted(holders.items())]
        if len({k for h in holders.values() for k in h}) < n or not joined(range(n + 1), edges):
            continue
        tally["patterns"] += 1
        nbr = collections.defaultdict(set)
        at, lat = collections.defaultdict(list), collections.defaultdict(list)
        for i, (a, b) in enumerate(edges):
            at[a].append(i)
            if b != n:
                at[b].append(i)
                nbr[a].add(b)
                nbr[b].add(a)
            else:
                lat[a].append(i)
        x, y = rng.sample(range(nd), 2)
        roots = [k for k in edges[x] if k != n]
        a, _ = least_bond(n, edges, [[x], [y]])
        b, _ = least_bond(n, edges, [[x], [y]], roots=roots)
        brute = brute_bond_distance(holders, x, y, max_size=nd)
        ex = exhaustive(n, edges, [[x], [y]])
        tally["distinction pairs"] += 1
        tally["distinction pairs disagreeing"] += not (
            (a is None and brute is None and ex is None) or (a is not None and a - 1 == brute and a == ex == b))
        k1, k2 = rng.sample(range(n), 2)
        for need, rts in (([at[k1], at[k2]], [k1] + sorted(nbr[k1])), ([lat[k1], lat[k2]], [k1])):
            if not need[0] or not need[1]:
                continue
            ex = exhaustive(n, edges, need)
            p0, _ = least_bond(n, edges, need)
            p1, _ = least_bond(n, edges, need, roots=rts)
            p2, _ = least_bond(n, edges, need, roots=rts, ub=ex) if ex is not None else (None, None)
            bar = rng.choice([k for k in range(n) if k not in (k1, k2)] or [None])
            exb = exhaustive(n, edges, need, barred=[bar]) if bar is not None else None
            p3, _ = least_bond(n, edges, need, roots=rts, barred=[bar]) if bar is not None else (None, None)
            tally["knot pairs"] += 1
            tally["knot pairs disagreeing"] += not (p0 == p1 == ex and (ex is None or p2 == ex) and p3 == exb)
    return dict(tally)


# ---------------------------------------------------------------- one round

def read_round(stages, t, m, probe, loose_too, full):
    sup = stages[t]
    n = len(sup)
    E = edges_of(sup)
    dlist = sorted(E)
    edges = [E[d] for d in dlist]
    at = collections.defaultdict(list)
    loose_at = collections.defaultdict(list)
    for i, (a, b) in enumerate(edges):
        at[a].append(i)
        if b != n:
            at[b].append(i)
        else:
            loose_at[a].append(i)
    members, step, dist = roster_and_steps(stages, t)
    nbr, places = meet_graph(sup)
    name, rnd, bad = history(stages[:t + 1], m)
    S = [k for k, q in name.items() if q[0] == "R" or q == ("P", (0,) * m)]
    pure1 = {k for k, q in name.items() if q[0] == "P" and sum(q[1]) == 1}
    comp = {}                                             # parts of the knots once S is removed
    for k0 in range(n):
        if k0 in comp or k0 in S:
            continue
        comp[k0], stack = k0, [k0]
        while stack:
            x = stack.pop()
            for y in nbr[x]:
                if y not in comp and y not in S:
                    comp[y] = k0
                    stack.append(y)
    md = meeting_distances(nbr, members)
    offshoot_pairs = set()
    for u, v in itertools.combinations(members, 2):
        nu, nv = name.get(u), name.get(v)
        for a, b in ((nu, nv), (nv, nu)):
            if a and b and a[0] == "E" and b[0] == "P" and b[1] == tuple((t - 1) * (j == a[1]) for j in range(m)):
                offshoot_pairs.add((u, v))
    orbit = pair_orbits(name, members, m)
    seen_orbits = set()
    pairs = []
    t0 = time.time()
    for j, (u, v) in enumerate(itertools.combinations(members, 2)):
        rep_pair = orbit[(u, v)] not in seen_orbits
        seen_orbits.add(orbit[(u, v)])
        row = {"u": u, "v": v, "orbit": str(orbit[(u, v)]), "s": dist[u].get(v), "places": [places[u], places[v]],
               "meeting steps": md[u].get(v), "offshoot pair": (u, v) in offshoot_pairs,
               "names": [name.get(u), name.get(v)], "separated by S": comp[u] != comp[v]}
        wu, wv = places[u] - 2, places[v] - 2
        row["W start as one"] = least_path_start_as_one(nbr, places, u, v, S, pure1, m)
        for tag, bar in (("", ()), (" S", S)):
            if tag and row["separated by S"]:
                continue
            W, path = least_path(nbr, places, u, v, barred=bar)
            row["W" + tag], row["path" + tag] = W, path
            ok, size = check_bond(n, edges, path, [at[u], at[v]]) if path else (False, None)
            row["path bond" + tag] = ok and size == W + 2
            if loose_too:
                ok, size = check_bond(n, edges, [u] + path + [v], [loose_at[u], loose_at[v]]) if path else (False, None)
                row["loose path bond" + tag] = ok and size == W + wu + wv + 2
        if not (full or rep_pair):
            pairs.append(row)
            continue
        row["read"] = True
        readings = [("B", [at[u], at[v]], [u] + list(nbr[u]), "W", "path bond", 2)]
        if loose_too:
            readings.append(("B loose", [loose_at[u], loose_at[v]], [u], "W", "loose path bond", wu + wv + 2))
        for key, need, roots, wkey, okkey, extra in readings:
            for tag, bar in (("", ()), (" S", S)):
                if tag and row["separated by S"]:
                    continue
                ub = row[wkey + tag] + extra if row[okkey + tag] else None
                size, T = least_bond(n, edges, need, ub=ub, roots=roots, barred=bar)
                ok, csize = check_bond(n, edges, T, need) if T is not None else (False, None)
                row[key + tag] = None if size is None else size - 1
                row[key + tag + " checked"] = ok and csize == size and not (set(T or []) & set(bar))
                row[key + tag + " set"] = T
                if T is not None:
                    row[key + tag + " cycles"] = cycles_in(T, edges)
                    row[key + tag + " holds a start knot"] = bool(set(T) & set(S))
                if full:
                    ps, _ = least_bond(n, edges, need, barred=bar)
                    row[key + tag + " plain"] = None if ps is None else ps - 1
                    if T is not None and size <= KNOT_TEST_MAX and tag == "":
                        cut = [dlist[i] for i, (a, b) in enumerate(edges) if (a in set(T)) != (b in set(T))]
                        row[key + " cut is a knot"] = cut_is_knot(sup, cut)
        pairs.append(row)
        if probe and j >= 20:
            break
    by_orbit = {}
    for row in pairs:
        if row.get("read"):
            by_orbit.setdefault(row["orbit"], row)
    needs = {"B": lambda u, v: [at[u], at[v]], "B loose": lambda u, v: [loose_at[u], loose_at[v]]}
    for row in pairs:
        if not row.get("read") and row["orbit"] in by_orbit:
            src = by_orbit[row["orbit"]]
            for k in src:
                if not k.startswith("B"):
                    continue
                if k.endswith(" set"):
                    T = src[k]
                    row[k] = None if T is None else carried(T, (src["u"], src["v"]), (row["u"], row["v"]), name, m)
                elif not k.endswith(" checked"):
                    row[k] = src[k]
            for key in ("B", "B S", "B loose", "B loose S"):
                if key + " set" in row and row[key + " set"] is not None:
                    base = key.replace(" S", "")
                    ok, size = check_bond(n, edges, row[key + " set"], needs[base](row["u"], row["v"]))
                    row[key + " checked"] = ok and size == row[key] + 1
            row["from orbit"] = True
    return {"round": t, "full": full, "loose": loose_too, "knots": n, "distinctions": len(edges),
            "members": len(members), "start knots": S,
            "ball counts": {r: ball_max(members, dist, r) for r in range(0, 4)},
            "history departures": [list(map(str, b)) for b in bad], "offshoot pairs": len(offshoot_pairs),
            "seconds": round(time.time() - t0, 1), "pairs": pairs}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    rng = random.Random(20261128)
    t0 = time.time()
    gate = gate_brute(rng, 40 if a.probe else 300)
    print(f"brute-force gate: {gate}", flush=True)
    rows = []
    for m, last in PLAN.items():
        stages = grow(m, last if not a.probe else min(last, 4))
        for t in range(2, len(stages)):
            r = read_round(stages, t, m, a.probe, t <= LOOSE_PLAN[m], t <= FULL_PLAN[m])
            r["m"] = m
            rows.append(r)
            print(f"m={m} t={t}: {r['knots']} knots, {r['members']} members, {len(r['pairs'])} pairs, "
                  f"{sum(1 for p in r['pairs'] if p.get('read'))} read, {r['seconds']}s", flush=True)
    secs = round(time.time() - t0, 1)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    if a.probe:
        print(f"probe done in {secs}s, peak {peak} MiB; nothing written", flush=True)
        return
    out = Path(a.out)
    g, s = summarise(rows, gate)
    s["seconds"], s["peak MiB"] = secs, peak
    (out / "gates.json").write_text(json.dumps(g, indent=1) + "\n")
    (out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    with gzip.open(out / "rounds.json.gz", "wt") as fh:
        json.dump(rows, fh)
    print(f"done in {secs}s, peak {peak} MiB", flush=True)


def summarise(rows, gate):
    from math import comb
    g, s = {}, {}
    pairs = [(r, p) for r in rows for p in r["pairs"]]
    loose = [(r, p) for r, p in pairs if r["loose"]]
    g["(i) the program equals brute force on random small joined patterns (distinction pairs against minimal parity "
      "supports and every set of knots; knot pairs plain, rooted, bounded and barred against every set of knots)"] = (
        gate.get("distinction pairs", 0) > 0 and gate.get("knot pairs", 0) > 0
        and gate.get("distinction pairs disagreeing", 1) == 0 and gate.get("knot pairs disagreeing", 1) == 0)
    g["(ii) roster sizes C(t+m-2, m-1) + m at every round read"] = all(
        r["members"] == comb(r["round"] + r["m"] - 2, r["m"] - 1) + r["m"] for r in rows)
    g["(iii) m = 3: the greatest count within r steps is 3r^2 + 3r + 1 where 3r <= t - 1"] = all(
        r["ball counts"][rr] == 3 * rr * rr + 3 * rr + 1 for r in rows if r["m"] == 3 for rr in range(0, 4)
        if 3 * rr <= r["round"] - 1)
    def keys(r, p):
        ks = ["B"] + (["B loose"] if r["loose"] else [])
        return ks + ([k + " S" for k in ks] if not p["separated by S"] else [])
    g["(iv) every pair solved, and every returned set checked independently, in every reading (the start-barred "
      "readings at the pairs S does not separate)"] = all(
        p.get(k) is not None and p.get(k + " checked") for r, p in pairs for k in keys(r, p))
    g["(v) the history is the roster proof's parent lists, with m offshoot pairs at every round"] = all(
        not r["history departures"] and r["offshoot pairs"] == r["m"] for r in rows)

    def top_offshoots(r, p):
        return all(q and q[0] == "E" and q[2] == r["round"] for q in p["names"])
    g["(vi) members s witnessed steps apart are 2s meetings apart, two newest offshoots 2s - 1"] = all(
        p["meeting steps"] == 2 * p["s"] - top_offshoots(r, p) for r, p in pairs)
    g["(vii) every cheapest path's set is a bond of W + 2 distinctions (loose reading: with u and v, W + w(u) + "
      "w(v) + 2), with and without the start knots barred"] = all(
        p.get("path bond") and (not r["loose"] or p.get("loose path bond"))
        and (p["separated by S"] or (p.get("path bond S") and (not r["loose"] or p.get("loose path bond S"))))
        for r, p in pairs)
    orb = collections.defaultdict(set)
    for r, p in pairs:
        orb[(r["m"], r["round"], p["orbit"], "W")].add((p["W"], p.get("W S"), p["W start as one"]))
        if r["full"]:
            orb[(r["m"], r["round"], p["orbit"], "B")].add(tuple(p.get(k) for k in ("B", "B S", "B loose", "B loose S")))
    g["(viii) W is constant on every symmetry orbit, and so are the B on the rounds read in full"] = all(
        len(x) == 1 for x in orb.values())
    g["(ix) on the rounds read in full every bounded, rooted program equals the plain program"] = all(
        p[k] == p[k + " plain"] for r, p in pairs if r["full"] for k in keys(r, p))
    kt = [p[k] for r, p in pairs if r["full"] for k in ("B cut is a knot", "B loose cut is a knot") if k in p]
    g["(x) every least cut of at most %d distinctions on the rounds read in full passes the canonical K1-K3 test" %
      KNOT_TEST_MAX] = bool(kt) and all(kt)
    g["all gates"] = all(g.values())
    s["gate (x) cuts tested"] = len(kt)
    s["brute-force gate"] = gate

    def wl(p):
        return p["places"][0] + p["places"][1] - 4
    joint = [(r, p) for r, p in pairs if not p["separated by S"]]
    held = [(r, p) for r, p in joint if p.get("W S") is None or p["B S"] != p["W S"] + 1]
    lj = [(r, p) for r, p in joint if r["loose"]]
    lse = [(r, p) for r, p in lj if p.get("W S") is None or p["B loose S"] != p["W S"] + wl(p) + 1]
    s["P1"] = {"holds": not held and not lse, "pairs separated by S (outside P1)": len(pairs) - len(joint),
               "held reading, start barred: pairs read, B != W + 1": [len(joint), len(held)],
               "loose reading, start barred: pairs read, B != W + w(u) + w(v) + 1": [len(lj), len(lse)],
               "first departures": [{"m": r["m"], "round": r["round"], **{k: p.get(k) for k in (
                   "names", "s", "B S", "W S", "B S set", "path S", "B loose S")}} for r, p in (held + lse)[:12]]}
    low = [(r, p) for r, p in pairs if p["B"] < 2 * p["s"]]
    ruler = {(r["m"], r["round"], p["u"], p["v"]) for r, p in pairs if p["B"] == p["s"] + 1}
    offs = {(r["m"], r["round"], p["u"], p["v"]) for r, p in pairs if p["offshoot pair"]}
    s["P2"] = {"holds": not low and ruler == offs, "pairs": len(pairs), "pairs with B < 2s": len(low),
               "pairs with B = s + 1": len(ruler), "offshoot pairs": len(offs),
               "B = s + 1 away from the offshoot pairs": sorted(map(list, ruler - offs))[:12],
               "first pairs with B < 2s": [{"m": r["m"], "round": r["round"], "names": p["names"], "s": p["s"],
                                            "B": p["B"]} for r, p in low[:12]]}
    table = {}
    for r in rows:
        by_s = collections.defaultdict(list)
        for p in r["pairs"]:
            by_s[p["s"]].append(p)
        ss = sorted(by_s)
        rd = [p for p in r["pairs"] if p.get("read")]
        table[f"m={r['m']} t={r['round']}"] = {
            "knots": r["knots"], "distinctions": r["distinctions"], "members": r["members"], "pairs": len(r["pairs"]),
            "pairs read": len(rd), "read in full": r["full"],
            "B by s": {str(k): dict(sorted(collections.Counter(p["B"] for p in by_s[k]).items())) for k in ss},
            "mean B by s": {str(k): round(sum(p["B"] for p in by_s[k]) / len(by_s[k]), 3) for k in ss},
            "B a function of s": all(len({p["B"] for p in by_s[k]}) == 1 for k in ss),
            "B - (W + 1) over pairs": dict(sorted(collections.Counter(p["B"] - p["W"] - 1 for p in r["pairs"]).items())),
            "B - (W° + 1) over pairs (W°: start counted as one knot, measured only)": dict(sorted(collections.Counter(
                p["B"] - p["W start as one"] - 1 for p in r["pairs"]).items())),
            "pairs separated by S": sum(p["separated by S"] for p in r["pairs"]),
            "start barred: B - (W + 1) over pairs": dict(sorted(collections.Counter(
                p["B S"] - p["W S"] - 1 for p in r["pairs"] if not p["separated by S"]).items())),
            "pairs with B < W + 1 whose least set (pairs read) holds a start knot": [
                sum(1 for p in rd if p["B"] < p["W"] + 1 and p["B holds a start knot"]),
                sum(1 for p in rd if p["B"] < p["W"] + 1)],
            "B by s, start barred": {str(k): dict(sorted(collections.Counter(
                p["B S"] for p in by_s[k] if not p["separated by S"]).items())) for k in ss},
            "cycles in the least set (pairs read)": dict(sorted(collections.Counter(
                p.get("B cycles") for p in rd).items())),
            "B loose - B by s": {str(k): dict(sorted(collections.Counter(p["B loose"] - p["B"] for p in by_s[k]
                                                                       if "B loose" in p).items())) for k in ss},
            "seconds": r["seconds"]}
    s["P3"] = table
    return g, s


if __name__ == "__main__":
    main()
