"""ways.py: ways along and ways across.  WAYS-ACROSS-20261203-001.

Hinton's count with steps as the only distance.  For a pole p of a part, the profile is the number of members k steps
from p; Along(e) counts the members within e steps of p, Across(e) those within e of p's greatest distance D.  On the
round sphere of rods in d directions Across/Along tends to (d - 1)/a^(d - 2), a = e/(the pole's reach).

Library: growth (the reach study's engine, unchanged, read-only), the part read at one round, its witnessed steps,
the history's holder steps, the exact model of the proved rosters, and closed rows (returns of the step-by-step walk).
"""
import sys, os, itertools, collections
from math import comb
import numpy as np
from scipy.sparse import csr_matrix

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
X = ROOT + '/experiments/KNOTS-WITHIN-REACH-20261125-001A/KNOTS-WITHIN-REACH-20261125-001A-E001_knots_within_reach'
sys.dont_write_bytecode = True
sys.path.insert(0, X)
import kwr
pm = kwr.pm


def touching(m):
    """m knots of m + 1 places, each pair sharing one distinction of its own; two loose each (the roster probe's)."""
    d = itertools.count()
    pair = {frozenset(p): next(d) for p in itertools.combinations(range(m), 2)}
    return [[pair[frozenset((i, j))] for j in range(m) if j != i] + [next(d), next(d)] for i in range(m)]


def grow(key, law, rounds, knot_law='nae', knot_bound=None):
    """key 'census:N' or 'touching-m'; law a label of kwr.LAWS.  The engine stops after the first round leaving more
    than knot_bound knots (default the reach study's 50,000)."""
    S = pm.from_stars(touching(int(key.split('-')[1]))) if key.startswith('touching-') else None
    kb = kwr.KNOT_BOUND if knot_bound is None else knot_bound
    return kwr.Grown(key, kwr.make_law(law, knot_law), rounds, knot_bound=kb, S=S, parts_every_round=False)


def bfs(adj, src):
    dist = {src: 0}; q = collections.deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1; q.append(v)
    return dist


def part_at(G, t=None):
    """The largest part of the roster after round t (default: the last): members and witnessed steps (two members
    one step apart when some knot meets both, KD 1.4 of the reach study)."""
    t = len(G.members) - 1 if t is None else t
    S = G.S; members = G.members[t]; upto = G.n_knots[t]
    ms = kwr.met_sets(S, members, upto)
    adj = {u: set() for u in members}
    for w, M in ms.items():
        for a in M:
            adj[a] |= M - {a}
    parts = kwr.parts_of(S, members, upto, ms)
    big = set(max(parts, key=len))
    return {u: adj[u] & big for u in big}, len(parts), upto


def holder_adj(G, upto):
    """The history's holder steps: knots < upto, two knots one step apart when they share a distinction."""
    S = G.S
    adj = [set() for _ in range(upto)]
    for d in range(S.n_distinctions):
        hs = [w for w in S.holders[d] if w < upto]
        for a in hs:
            adj[a].update(h for h in hs if h != a)
    return adj


def poles_of(adj):
    """Members with a single member within one step (the chains' newest offshoots on the proved rosters)."""
    return sorted(u for u, nb in adj.items() if len(nb) == 1)


def profile(dist):
    D = max(dist.values())
    p = [0] * (D + 1)
    for k in dist.values():
        p[k] += 1
    return p


def along_across(p, e):
    D = len(p) - 1
    return sum(p[:e + 1]), sum(p[max(0, D - e):])


# ---------------------------------------------------------------- the proved rosters (WIDENING-ROSTERS, the four kinds)
def model_profile(m, n):
    """Profile from an extra member of the roster of m mutually sharing knots after round n + 1: the extra, then
    C(k + m - 2, m - 2) sums k + 1 steps away (k = 0..n), then the other m - 1 extras at n + 2."""
    p = [1] + [comb(k + m - 2, m - 2) for k in range(n + 1)] + [m - 1]
    return p


def model_graph(m, n):
    """The m-term sums of n with unit moves, one extra member on each pure sum (the proved description)."""
    def comps(s, k):
        if k == 1:
            yield (s,); return
        for i in range(s + 1):
            for rest in comps(s - i, k - 1):
                yield (i,) + rest
    V = list(comps(n, m))
    idx = {v: i for i, v in enumerate(V)}
    adj = {i: set() for i in range(len(V))}
    for v in V:
        for a in range(m):
            if v[a] == 0:
                continue
            for b in range(m):
                if b != a:
                    w = list(v); w[a] -= 1; w[b] += 1
                    adj[idx[v]].add(idx[tuple(w)])
    for a in range(m):
        x = len(adj); pure = tuple(n if i == a else 0 for i in range(m))
        adj[x] = {idx[pure]}; adj[idx[pure]].add(x)
    return adj


def rods(d, a):
    """Hinton's ratio for rods in d directions: the share within a of the widest slice over the share within a of
    the two poles, (d - 1)/a^(d - 2) to leading order; exactly cot(a/2) at d = 3."""
    return (d - 1) / a ** (d - 2)


# ------------------------------------------------------------------------------------------------------ closed rows
def closed_rows(adj, src, kmax):
    """P(k): the chance that the walk taking each step to one of the member's neighbours, each equally, is back at
    src after k steps (the literature's simple random walk on the step graph), k = 0..kmax."""
    nodes = sorted(adj); idx = {u: i for i, u in enumerate(nodes)}
    rows, cols, vals = [], [], []
    for u in nodes:
        nb = adj[u]
        for v in nb:
            rows.append(idx[v]); cols.append(idx[u]); vals.append(1.0 / len(nb))
    T = csr_matrix((vals, (rows, cols)), shape=(len(nodes), len(nodes)))
    x = np.zeros(len(nodes)); x[idx[src]] = 1.0
    out = [1.0]
    for _ in range(kmax):
        x = T @ x
        out.append(float(x[idx[src]]))
    return out


def slope(ks, ys):
    lk = np.log(np.asarray(ks, float)); ly = np.log(np.asarray(ys, float))
    return float(np.polyfit(lk, ly, 1)[0])
