"""Referee's independent engine for THIRD-KNOT-20261218-001 (count vectors, numpy).

A system: knots 0..K-1, each with its names; every name has a holder list.  Spent names are given explicitly
(holders >= cap for histories).  W0 = {0,1,3,5,7,8} on eight places.  A word on the available names is ALLOWED when
some assignment of the spent names gives every knot a count in W0, MISSING otherwise.  Because W0 reads counts only,
a word acts through b_v = its ones at knot v's available places; spent names act through t_v = their ones at v.
allowed(b) = OR over achievable t of AND_v [b_v + t_v in W0].
"""
import itertools
import numpy as np
import networkx as nx
from math import comb

W0 = frozenset({0, 1, 3, 5, 7, 8})


class System:
    def __init__(self, knots, spent, W=W0):
        # knots: list of lists of names (each knot's places); spent: set of names
        self.knots = [list(k) for k in knots]
        self.K = len(self.knots)
        self.W = W
        self.holders = {}
        for v, nms in enumerate(self.knots):
            for n in nms:
                self.holders.setdefault(n, []).append(v)
        self.spent = set(spent)
        self.avail = sorted(n for n in self.holders if n not in self.spent)
        self.m = [sum(1 for n in nms if n not in self.spent) for nms in self.knots]
        self.shape = tuple(x + 1 for x in self.m)
        self._M = None

    # ---- spent side
    def spent_vectors(self):
        sp = sorted(self.spent)
        if not sp:
            return np.zeros((1, self.K), dtype=np.int64)
        N = np.zeros((len(sp), self.K), dtype=np.int64)
        for i, n in enumerate(sp):
            for v in self.holders[n]:
                N[i, v] += 1
        bits = ((np.arange(2 ** len(sp))[:, None] >> np.arange(len(sp))[None, :]) & 1)
        T = bits @ N
        return np.unique(T, axis=0)

    def missing(self):
        if self._M is not None:
            return self._M
        T = self.spent_vectors()
        allowed = np.zeros(self.shape, dtype=bool)
        for t in T:
            arr = np.ones(self.shape, dtype=bool)
            for v in range(self.K):
                ok = np.array([(b + t[v]) in self.W for b in range(self.shape[v])])
                sh = [1] * self.K
                sh[v] = self.shape[v]
                arr = arr & ok.reshape(sh)
            allowed |= arr
        self._M = ~allowed
        return self._M

    # ---- available side
    def classes(self):
        cl = {}
        for n in self.avail:
            cl.setdefault(tuple(sorted(self.holders[n])), []).append(n)
        return cl

    def hvec(self, hs):
        h = [0] * self.K
        for v in hs:
            h[v] += 1
        return tuple(h)

    def reach(self, counts, weighted=False):
        """counts: dict holder-tuple -> number of names.  Minkowski sum (bool) or word multiplicities (int/object)."""
        if weighted:
            R = np.zeros(self.shape, dtype=object)
            R[(0,) * self.K] = 1
        else:
            R = np.zeros(self.shape, dtype=bool)
            R[(0,) * self.K] = True
        for hs, n in counts.items():
            h = self.hvec(hs)
            if n == 0:
                continue
            new = np.zeros_like(R)
            for k in range(n + 1):
                d = tuple(k * x for x in h)
                src = tuple(slice(0, s - dd) for s, dd in zip(self.shape, d))
                dst = tuple(slice(dd, s) for s, dd in zip(self.shape, d))
                if any(s - dd <= 0 for s, dd in zip(self.shape, d)):
                    continue
                if weighted:
                    new[dst] = new[dst] + R[src] * comb(n, k)
                else:
                    new[dst] |= R[src]
            R = new
        return R

    def full_counts(self):
        return {hs: len(ns) for hs, ns in self.classes().items()}

    def n_missing(self):
        mult = self.reach(self.full_counts(), weighted=True)
        return int(np.sum(mult[self.missing()]))

    def table_key(self):
        R = self.reach(self.full_counts())
        M = self.missing()
        return (self.shape, np.packbits(R & M).tobytes())

    def shifted(self, A, d):
        out = np.zeros_like(A)
        src = tuple(slice(dd, s) for s, dd in zip(self.shape, d))
        dst = tuple(slice(0, s - dd) for s, dd in zip(self.shape, d))
        if any(s - dd <= 0 for s, dd in zip(self.shape, d)):
            return out
        out[dst] = A[src]
        return out

    def L1_class(self, A, B):
        """May a name of holder class A meet a (different) name of class B? (two missing words differ exactly there)"""
        cnt = self.full_counts()
        cnt[A] -= 1
        cnt[B] -= 1
        assert cnt[A] >= 0 and cnt[B] >= 0
        R = self.reach(cnt)
        M = self.missing()
        hA, hB = self.hvec(A), self.hvec(B)
        hAB = tuple(a + b for a, b in zip(hA, hB))
        test = (M & self.shifted(M, hAB)) | (self.shifted(M, hA) & self.shifted(M, hB))
        return bool(np.any(R & test))

    def class_pairs(self):
        cl = self.classes()
        keys = sorted(cl)
        out = []
        for i, A in enumerate(keys):
            for B in keys[i:]:
                if A == B and len(cl[A]) < 2:
                    continue
                out.append((A, B))
        return out

    def menu(self):
        """dict (A,B) -> L1, and the number of illegal name pairs, and total pairs"""
        cl = self.classes()
        res = {}
        illegal = 0
        L = len(self.avail)
        for A, B in self.class_pairs():
            ok = self.L1_class(A, B)
            res[(A, B)] = ok
            if not ok:
                illegal += comb(len(cl[A]), 2) if A == B else len(cl[A]) * len(cl[B])
        return res, illegal, comb(L, 2)

    def one_letter(self):
        """Some two missing words differing in exactly one letter?"""
        cnt = self.full_counts()
        M = self.missing()
        for A in cnt:
            c = dict(cnt)
            c[A] -= 1
            R = self.reach(c)
            if np.any(R & M & self.shifted(M, self.hvec(A))):
                return True
        return False

    # ---- checks (GF(2))
    def incidence_rows(self, cols=None):
        rows = []
        for n in self.spent:
            r = 0
            for v in self.holders[n]:
                if cols is None or v in cols:
                    r ^= 1 << v
            rows.append(r)
        return rows

    @staticmethod
    def rank(rows):
        basis = {}
        for r in rows:
            while r:
                p = r.bit_length() - 1
                if p in basis:
                    r ^= basis[p]
                else:
                    basis[p] = r
                    break
        return len(basis)

    def checks_dim(self, cols=None):
        cols = set(range(self.K)) if cols is None else set(cols)
        return len(cols) - self.rank(self.incidence_rows(cols))

    def check_basis(self):
        # null space of the spent x knots incidence (vectors over knots)
        K = self.K
        rows = [[(r >> v) & 1 for v in range(K)] for r in self.incidence_rows()]
        # gaussian elimination to RREF
        piv = []
        mat = [row[:] for row in rows]
        r = 0
        for c in range(K):
            p = None
            for i in range(r, len(mat)):
                if mat[i][c]:
                    p = i; break
            if p is None:
                continue
            mat[r], mat[p] = mat[p], mat[r]
            for i in range(len(mat)):
                if i != r and mat[i][c]:
                    mat[i] = [a ^ b for a, b in zip(mat[i], mat[r])]
            piv.append(c); r += 1
        free = [c for c in range(K) if c not in piv]
        basis = []
        for f in free:
            vec = [0] * K
            vec[f] = 1
            for i, c in enumerate(piv):
                if mat[i][f]:
                    vec[c] = 1
            basis.append(vec)
        return basis

    def own(self):
        o = [0] * self.K
        for n in self.avail:
            if len(self.holders[n]) == 1:
                o[self.holders[n][0]] += 1
        return o

    def full_knots(self):
        return [v for v, nms in enumerate(self.knots) if all(n not in self.spent for n in nms)]

    def rich(self, t=5):
        return [v for v, o in enumerate(self.own()) if o >= t]

    # ---- labelled hank data
    def hank_key(self, reading=1):
        G = nx.Graph()
        for v in range(self.K):
            G.add_node(('k', v))
        for n in self.spent:
            for v in self.holders[n]:
                G.add_edge(('k', v), ('n', n))
        blocks = [set(e) for e in nx.biconnected_component_edges(G)]
        # vertices of each block
        bverts = []
        for es in blocks:
            vs = set()
            for a, b in es:
                vs.add(a); vs.add(b)
            bverts.append(vs)
        vb = {}
        for i, vs in enumerate(bverts):
            for x in vs:
                vb.setdefault(x, []).append(i)
        cut = {x for x, bs in vb.items() if len(bs) >= 2}
        T = nx.Graph()
        lab = {}
        for i, es in enumerate(blocks):
            cntk = {}
            for a, b in es:
                k = a if a[0] == 'k' else b
                cntk[k[1]] = cntk.get(k[1], 0) + 1
            lab[('B', i)] = ('B', tuple(sorted(cntk.items())))
            T.add_node(('B', i))
        for x in cut:
            if x[0] == 'k':
                lab[x] = ('K', x[1])
            else:
                lab[x] = ('N',) if reading == 1 else ('N', tuple(sorted(self.holders[x[1]])))
            T.add_node(x)
            for i in vb[x]:
                T.add_edge(x, ('B', i))
        for v in range(self.K):
            if ('k', v) not in vb:  # isolated knot
                lab[('k', v)] = ('K', v)
                T.add_node(('k', v))

        def canon(u, p):
            ch = sorted(canon(w, u) for w in T[u] if w != p)
            return repr(lab[u]) + '(' + ','.join(ch) + ')'

        comps = []
        for comp in nx.connected_components(T):
            # root at the node holding the least knot
            best = None
            for u in comp:
                if u[0] == 'n':
                    continue
                if u[0] == 'k':
                    key = u[1]
                else:
                    key = min(k for k, _ in lab[u][1])
                if u[0] == 'k' and (best is None or (key, 0) < best[0]):
                    best = ((key, 0), u)
                elif u[0] == 'B' and (best is None or (key, 1) < best[0]):
                    best = ((key, 1), u)
            # if the least knot is a cut vertex it is a node and wins (0 < 1); else its unique block
            comps.append(canon(best[1], None))
        comps.sort()
        av = tuple((n, tuple(sorted(self.holders[n]))) for n in self.avail)
        return (tuple(comps), av)


# ---- variant histories
def history_system(pairs, cap=3):
    knots = [list(range(1, 9))]
    hold = {n: 1 for n in range(1, 9)}
    spent = set()
    for k, (x, y) in enumerate(pairs, start=1):
        assert x != y and x not in spent and y not in spent, (pairs, k)
        first = 9 + 6 * (k - 1)
        knots.append([x, y] + list(range(first, first + 6)))
        for n in (x, y):
            hold[n] += 1
            if hold[n] >= cap:
                spent.add(n)
        for f in range(first, first + 6):
            hold[f] = 1
    return System(knots, spent)
