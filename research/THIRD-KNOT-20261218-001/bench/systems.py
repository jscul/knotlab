"""Systems of knots with names of one, two or three holders, read by a count-vector engine (independent of variant.py).

A system: knots 0..R-1, each with eight places and the rule W (allowed counts of ones); names, each with a list of
distinct holders; a set of available names (the word's letters); every other name is spent (quantified away).
Since W only counts, names with equal holder sets are exchangeable: the table is a set of class-count vectors.

Generalises KEEP-LINKS-20261218-001/bench/scan.py (two holders, available names of one holder).
Also: the labelled hank data of a system (the scaffold of THIRD-KNOT's preregistration): the block-cut tree of the
incidence graph of knots and spent names, knots fixed, with m_vB at each knot of each block, and every available name
with its holders.
"""
import itertools
from math import comb
from collections import defaultdict
import numpy as np

W0 = frozenset({0, 1, 3, 5, 7, 8})


class System:
    def __init__(self, R, holders, available, W=W0):
        """holders: dict name -> tuple of knots; available: set of names."""
        self.R = R
        self.W = W
        self.holders = {k: tuple(sorted(v)) for k, v in holders.items()}
        self.available = set(available)
        for v in range(R):
            assert sum(1 for hs in self.holders.values() if v in hs) == 8, ('a knot has eight places', v)
        acl = defaultdict(list)
        scl = defaultdict(list)
        for nm, hs in self.holders.items():
            assert len(set(hs)) == len(hs)
            (acl if nm in self.available else scl)[hs].append(nm)
        self.aclasses = sorted((hs, sorted(nms)) for hs, nms in acl.items())
        self.sclasses = sorted((hs, len(nms)) for hs, nms in scl.items())
        D = set()
        for ts in itertools.product(*[range(s + 1) for _, s in self.sclasses]):
            d = [0] * R
            for (hs, _), t in zip(self.sclasses, ts):
                for v in hs:
                    d[v] += t
            D.add(tuple(d))
        self.D = np.array(sorted(D), dtype=np.int64).reshape(len(D), R)
        sizes = [len(nms) for _, nms in self.aclasses]
        self.box = list(itertools.product(*[range(s + 1) for s in sizes]))
        A = np.zeros((len(self.aclasses), R), dtype=np.int64)
        for c, (hs, _) in enumerate(self.aclasses):
            for v in hs:
                A[c, v] = 1
        C = np.array(self.box, dtype=np.int64).reshape(len(self.box), len(self.aclasses))
        self.K = C @ A                                    # knot counts of each box point
        wm = np.zeros(20, dtype=bool)
        for k in W:
            wm[k] = True
        allowed = np.zeros(len(self.box), dtype=bool)
        for d in self.D:
            allowed |= wm[self.K + d].all(axis=1)
        self.miss = ~allowed

    def key(self):
        """The table, name for name: classes with their names, and the missing class-count vectors."""
        return (tuple((hs, tuple(n)) for hs, n in self.aclasses), self.miss.tobytes())

    def words_missing(self):
        sizes = [len(nms) for _, nms in self.aclasses]
        tot = 0
        for cv, m in zip(self.box, self.miss):
            if m:
                p = 1
                for s, c in zip(sizes, cv):
                    p *= comb(s, c)
                tot += p
        return tot

    def missing_word(self, word):
        """word: dict available name -> bit."""
        cv = tuple(sum(word[n] for n in nms) for _, nms in self.aclasses)
        return bool(self.miss[self.box.index(cv)])

    def one_letter(self):
        """Is there a pair of missing words differing in one letter?"""
        idx = {cv: i for i, cv in enumerate(self.box)}
        sizes = [len(nms) for _, nms in self.aclasses]
        for cv, m in zip(self.box, self.miss):
            if not m:
                continue
            for c in range(len(sizes)):
                if cv[c] < sizes[c]:
                    c2 = list(cv); c2[c] += 1
                    if self.miss[idx[tuple(c2)]]:
                        return True
        return False


    def legal(self):
        """L1 by classes: legal[(a, b)] for class indices a <= b; single[a]: two missing words differ at one name of a."""
        idx = {cv: i for i, cv in enumerate(self.box)}
        sizes = [len(nms) for _, nms in self.aclasses]
        M = [cv for cv, m in zip(self.box, self.miss) if m]
        n = len(sizes)

        def miss(cv):
            i = idx.get(tuple(cv))
            return i is not None and bool(self.miss[i])

        out, single = {}, [False] * n
        for a in range(n):
            for cv in M:
                c2 = list(cv); c2[a] += 1
                if miss(c2):
                    single[a] = True; break
            for b in range(a, n):
                ok = False
                if a == b:
                    if sizes[a] >= 2:
                        for cv in M:
                            if 1 <= cv[a] <= sizes[a] - 1:
                                ok = True; break
                            c2 = list(cv); c2[a] += 2
                            if miss(c2):
                                ok = True; break
                else:
                    for cv in M:
                        for sa in (1, -1):
                            for sb in (1, -1):
                                c2 = list(cv); c2[a] += sa; c2[b] += sb
                                if min(c2) >= 0 and miss(c2):
                                    ok = True; break
                            if ok: break
                        if ok: break
                out[a, b] = ok
        return out, single


# ---------------------------------------------------------------------------------------------------------------------
# labelled hank data (scaffold: hank = block of the incidence graph of knots and spent names)
# ---------------------------------------------------------------------------------------------------------------------

def blocks(vertices, edges):
    """Biconnected components of a simple graph given by an edge list; returns list of edge lists."""
    adj = defaultdict(list)
    for e, (a, b) in enumerate(edges):
        adj[a].append((b, e)); adj[b].append((a, e))
    disc, low = {}, {}
    out, stack = [], []
    t = [0]

    def dfs(u, pe):
        disc[u] = low[u] = t[0]; t[0] += 1
        for w, e in adj[u]:
            if e == pe:
                continue
            if w not in disc:
                stack.append(e)
                dfs(w, e)
                low[u] = min(low[u], low[w])
                if low[w] >= disc[u]:
                    comp = []
                    while True:
                        f = stack.pop(); comp.append(f)
                        if f == e:
                            break
                    out.append(comp)
            elif disc[w] < disc[u]:
                stack.append(e)
                low[u] = min(low[u], disc[w])

    for v in vertices:
        if v not in disc and adj[v]:
            dfs(v, None)
    return out


def hank_data(R, holders, available):
    """Canonical labelled hank data, name for name (knots fixed; spent names and blocks anonymous)."""
    spent = sorted(n for n in holders if n not in available)
    edges = []
    for n in spent:
        for v in holders[n]:
            edges.append((('k', v), ('s', n)))
    verts = [('k', v) for v in range(R)] + [('s', n) for n in spent]
    bl = blocks(verts, edges)
    # block-cut tree
    vb = defaultdict(set)              # vertex -> blocks
    binfo = []
    for b, comp in enumerate(bl):
        vs = set()
        m = defaultdict(int)
        for e in comp:
            a, s = edges[e]
            vs.add(a); vs.add(s)
            m[a[1]] += 1
        for v in vs:
            vb[v].add(b)
        binfo.append((vs, tuple(sorted(m.items()))))
    cut = {v for v, bs in vb.items() if len(bs) > 1}
    tadj = defaultdict(set)
    for b, (vs, _) in enumerate(binfo):
        for v in vs:
            if v in cut:
                tadj[('B', b)].add(('C', v)); tadj[('C', v)].add(('B', b))

    def label(t):
        if t[0] == 'B':
            return ('B', binfo[t[1]][1])
        v = t[1]
        return ('K', v[1]) if v[0] == 'k' else ('N',)

    def canon(t, parent):
        return (label(t), tuple(sorted(canon(c, t) for c in tadj[t] if c != parent)))

    comps = []
    done = set()
    tnodes = [('B', b) for b in range(len(binfo))] + [('C', v) for v in cut]
    for t in tnodes:
        if t in done:
            continue
        # component of t
        comp, stack = [], [t]
        done.add(t)
        while stack:
            u = stack.pop(); comp.append(u)
            for w in tadj[u]:
                if w not in done:
                    done.add(w); stack.append(w)
        # root: the tree node holding the least knot (a cut knot itself, or the block of a non-cut knot)
        best = None
        for u in comp:
            if u[0] == 'C' and u[1][0] == 'k':
                cand = (u[1][1], 0, u)
            elif u[0] == 'B':
                ks = [v for v, _ in binfo[u[1]][1] if ('k', v) not in cut]
                cand = (min(ks), 1, u) if ks else None
            else:
                cand = None
            if cand and (best is None or cand[:2] < best[:2]):
                best = cand
        comps.append(canon(best[2], None))
    avail = tuple(sorted((n, tuple(sorted(holders[n]))) for n in available))
    return (tuple(sorted(comps)), avail)
