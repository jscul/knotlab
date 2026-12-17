"""Referee R1 (JUNCTION-ORDER-20261217-001): own engine.

The law is used only through COMBINE-AGAIN-20261215-001/words.py (seed, pay, labels, issue, nodes).  Nothing from the
study's bench (order.py, fflib.py, divisions.py) is imported here.

Witness counts are computed in compressed form.  Every rule is symmetric in its eight places, so the number of settings
of the spent names that satisfy every rule depends on a living word only through its weight at each rule (the number of
its living names set to one).  The table over all 2^n words is the compressed table with repeated rows and columns, so
ranks across any division that is a union of whole rule groups are exact ranks of the compressed table.
"""
import sys, os, itertools
from fractions import Fraction as Fr
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'COMBINE-AGAIN-20261215-001'))
import words as law  # noqa: E402
sys.setrecursionlimit(100000)


def first(k):
    return 9 + 6 * (k - 1)


def replay(pairs):
    h = law.seed()
    for k, (x, y) in enumerate(pairs, 1):
        h = law.pay(h, x, y, first(k))
        if not h:
            return None
    return h


class System:
    def __init__(self, pairs):
        self.pairs = [tuple(p) for p in pairs]
        self.h = replay(self.pairs)
        assert self.h
        self.R = len(self.pairs) + 1
        self.members = [list(range(1, 9))] + [[x, y] + list(range(first(k), first(k) + 6))
                                              for k, (x, y) in enumerate(self.pairs, 1)]
        self.spent = sorted({z for p in self.pairs for z in p})
        self.names = sorted(law.labels(self.h))
        own = sorted(set(z for m in self.members for z in m) - set(self.spent))
        assert own == self.names, 'living names differ from words.py'
        self.living = [[x for x in m if x not in self.spent] for m in self.members]
        # links: one per spent name, (issuer rule, payer rule)
        self.links = []
        for k, (x, y) in enumerate(self.pairs, 1):
            for z in (x, y):
                self.links.append((law.issue(z), k, z))
        self.ell = [len(l) for l in self.living]

    # ------------------------------------------------ compressed witness counts
    def counts(self):
        """c[w_0, ..., w_{R-1}] = number of settings of the spent names satisfying every rule, w_v = weight at rule v."""
        R = self.R
        shape = tuple(l + 1 for l in self.ell)
        c = np.zeros(shape, dtype=np.int64)
        grids = np.meshgrid(*[np.arange(s) for s in shape], indexing='ij')
        spent_of = [[z for z in self.members[v] if z in self.spent] for v in range(R)]
        for hv in range(1 << len(self.spent)):
            val = {z: (hv >> i) & 1 for i, z in enumerate(self.spent)}
            ok = np.ones(shape, dtype=bool)
            for v in range(R):
                wt = grids[v] + sum(val[z] for z in spent_of[v])
                ok &= (wt % 2 == 1) | (wt == 0) | (wt == 8)
            c += ok
        return c

    def full_counts(self, c=None):
        """Expand to all 2^n words (bit k = names[k])."""
        if c is None:
            c = self.counts()
        n = len(self.names)
        W = np.arange(1 << n, dtype=np.int64)
        idx = []
        pos = {x: k for k, x in enumerate(self.names)}
        for v in range(self.R):
            m = sum(1 << pos[x] for x in self.living[v])
            idx.append(np.bitwise_count((W & m).astype(np.uint64)).astype(np.int64))
        return c[tuple(idx)]

    def missing_bitmap(self):
        """Own traversal of the words.py decision diagram: True = missing word."""
        n = len(self.names)
        pos = {x: k for k, x in enumerate(self.names)}
        bm = np.zeros(1 << n, dtype=bool)
        stack = [(self.h, 0)]
        while stack:
            node, acc = stack.pop()
            if node == 1:
                bm[acc] = True
                continue
            i, a, b = law.nodes[node]
            if a:
                stack.append((a, acc))
            if b:
                stack.append((b, acc | (1 << pos[i])))
        return bm

    # ------------------------------------------------ blocks of the rule multigraph (own: common-cycle closure)
    def blocks(self):
        L = len(self.links)
        par = list(range(L))

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        def reach(start, banned):
            seen = {start}
            st = [start]
            while st:
                a = st.pop()
                for (u, w, _) in self.links:
                    for s, t in ((u, w), (w, u)):
                        if s == a and t not in seen and t not in banned:
                            seen.add(t); st.append(t)
            return seen
        for e in range(L):
            for f in range(e + 1, L):
                a, b, _ = self.links[e]
                c, d, _ = self.links[f]
                for m in {a, b} & {c, d}:
                    x = a if b == m else b
                    y = c if d == m else d
                    if x == y or y in reach(x, {m}):
                        par[find(e)] = find(f)
        comps = {}
        for e in range(L):
            comps.setdefault(find(e), []).append(e)
        out = []
        for cmp in comps.values():
            rules = sorted({r for e in cmp for r in self.links[e][:2]})
            out.append(dict(rules=rules, links=sorted(cmp)))
        return out

    def branch(self, B, v):
        """Rules on v's side when the block B is cut at v: v and everything reachable from v avoiding B's other rules."""
        others = set(B['rules']) - {v}
        seen = {v}
        st = [v]
        while st:
            a = st.pop()
            for (u, w, _) in self.links:
                for s, t in ((u, w), (w, u)):
                    if s == a and t not in seen and t not in others:
                        seen.add(t); st.append(t)
        return sorted(seen)


def rings(rules, pairs_linked):
    """Hamiltonian rings of the simple graph on `rules` (cyclic orders up to rotation and reversal)."""
    es = {frozenset(e) for e in pairs_linked}
    out = set()
    a = rules[0]
    m = len(rules)
    for perm in itertools.permutations(rules[1:]):
        cyc = (a,) + perm
        if all(frozenset((cyc[i], cyc[(i + 1) % m])) in es for i in range(m)):
            if cyc[1] > cyc[-1]:
                cyc = (a,) + tuple(reversed(perm))
            out.add(cyc)
    return sorted(out)


def rank_exact(M):
    """Exact rank over Q (Bareiss on Python integers)."""
    A = [[int(v) for v in row] for row in M]
    if not A or not A[0]:
        return 0
    rows, cols = len(A), len(A[0])
    r, prev = 0, 1
    for c in range(cols):
        piv = next((i for i in range(r, rows) if A[i][c] != 0), None)
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        for i in range(r + 1, rows):
            for j in range(c + 1, cols):
                A[i][j] = (A[i][j] * A[r][c] - A[i][c] * A[r][j]) // prev
            A[i][c] = 0
        prev = A[r][c]
        r += 1
        if r == rows:
            break
    return r


def side_rank(c, side_rules, R):
    """Rank of the compressed count table with rows = weights at the rules in side_rules, columns = the rest."""
    S = sorted(side_rules)
    T = [v for v in range(R) if v not in S]
    M = np.transpose(c, S + T).reshape(int(np.prod([c.shape[v] for v in S])), -1)
    M = np.unique(M, axis=0)
    M = np.unique(M, axis=1)
    return rank_exact(M.tolist())


def table_rank_bool(bm_c, side_rules, R):
    return side_rank(bm_c.astype(np.int64), side_rules, R)
