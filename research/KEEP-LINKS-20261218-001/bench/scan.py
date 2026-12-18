"""Scan of rules fixed by their allowed counts of ones (W within 0..8) on the multigraphs the eight-name law makes.

A state is (living names per knot, links).  D = the vectors of on-link counts per knot over all settings of the spent names.
A count vector c (ones per knot among living names) is allowed under W when some d in D has c_v + d_v in W for every knot;
the missing table is the set of count vectors that are not allowed, each standing for the words with those counts.
Legal pair (the law's menu, generalised): two names are a legal pair when two missing words differ exactly at them.
"""
import sys, os, json, itertools
from math import comb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))

W0 = frozenset({0, 1, 3, 5, 7, 8})
ALL_W = [frozenset(k for k in range(9) if m >> k & 1) for m in range(1, 511)]   # not empty, not all


def is_knot_rule(W):
    return len(W) < 9 and all((k in W) or (k + 1 in W) for k in range(8))


class State:
    def __init__(self, living, links):
        self.living = list(living)            # living names per knot
        self.links = list(links)              # (a, b) per spent name
        self.R = len(self.living)
        D = set()
        L = len(self.links)
        for s in range(1 << L):
            d = [0] * self.R
            for i, (a, b) in enumerate(self.links):
                if s >> i & 1:
                    d[a] += 1; d[b] += 1
            D.add(tuple(d))
        self.D = sorted(D)
        self.box = list(itertools.product(*[range(l + 1) for l in self.living]))
        self.C = np.array(self.box, dtype=np.int64).reshape(len(self.box), self.R)

    def missing(self, W):
        """Boolean array over the box: True where the count vector is missing."""
        wm = np.zeros(20, dtype=bool)
        for k in W:
            wm[k] = True
        allowed = np.zeros(len(self.box), dtype=bool)
        for d in self.D:
            s = self.C + np.array(d, dtype=np.int64)
            allowed |= wm[s].all(axis=1)
        return ~allowed

    def words_missing(self, miss):
        w = np.array([np.prod([comb(l, c) for l, c in zip(self.living, cv)]) for cv in self.box], dtype=object)
        return int(sum(w[miss]))

    def legal(self, miss):
        """legal[a][b] for knots a, b (a == b means two names of one knot)."""
        index = {cv: i for i, cv in enumerate(self.box)}
        M = set(cv for cv, m in zip(self.box, miss) if m)
        R = self.R
        out = [[False] * R for _ in range(R)]
        for a in range(R):
            for b in range(a, R):
                ok = False
                if a == b:
                    if self.living[a] >= 2:
                        for c in M:
                            if 1 <= c[a] <= self.living[a] - 1:
                                ok = True; break
                            c2 = list(c); c2[a] += 2
                            if tuple(c2) in M:
                                ok = True; break
                else:
                    if self.living[a] >= 1 and self.living[b] >= 1:
                        for c in M:
                            for sa in (1, -1):
                                for sb in (1, -1):
                                    c2 = list(c); c2[a] += sa; c2[b] += sb
                                    if tuple(c2) in M:
                                        ok = True; break
                                if ok: break
                            if ok: break
                out[a][b] = out[b][a] = ok
        return out

    def chances(self, lg):
        deg = []
        for a in range(self.R):
            deg.append(sum(self.living[b] - (1 if b == a else 0) for b in range(self.R) if lg[a][b]))
        n = sum(self.living[a] for a in range(self.R) if deg[a] > 0)
        return deg, n

    def pay(self, a, b):
        living = list(self.living)
        living[a] -= 1; living[b] -= 1
        living.append(6)
        return State(living, self.links + [(a, b, )][:0] + [(a, self.R), (b, self.R)])


def canon_missing(st, miss):
    """Canonical form of the missing table under renamings mapping knots to knots (living counts preserved)."""
    best = None
    M = [cv for cv, m in zip(st.box, miss) if m]
    for perm in itertools.permutations(range(st.R)):
        # new knot i is old knot perm[i]; knots listed by number of living names
        if any(st.living[perm[i]] > st.living[perm[i + 1]] for i in range(st.R - 1)):
            continue
        key = tuple(sorted(tuple(cv[perm[i]] for i in range(st.R)) for cv in M))
        if best is None or key < best:
            best = key
    return (tuple(sorted(st.living)), best)


def law_state(pairs):
    """State of the law's history given by named pairs (names 1..8 at the seed, then 9 + 6(k-1) .. at payment k)."""
    issue = lambda x: 0 if x <= 8 else (x - 9) // 6 + 1
    R = len(pairs) + 1
    living = [8] + [6] * len(pairs)
    links = []
    for k, (x, y) in enumerate(pairs, 1):
        living[issue(x)] -= 1; living[issue(y)] -= 1
        links += [(issue(x), k), (issue(y), k)]
    return State(living, links)
