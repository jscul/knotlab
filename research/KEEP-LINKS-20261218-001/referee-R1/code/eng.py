"""Referee's own engine (written independently of bench/scan.py).

A state: living counts per knot (knot k = payment k, knot 0 = seed) and links (one per spent name, (issuer knot, payer knot)).
Rule W: bitmask over counts 0..8 (bit t set = count t allowed).
"""
import itertools
import numpy as np

FULL = (1 << 9) - 1


def wset(m):
    return [t for t in range(9) if m >> t & 1]


def wmask(ws):
    return sum(1 << t for t in ws)


def is_knot(m):
    # K1: not everything allowed (and something allowed, K3); K2: forgetting one place frees the rest:
    # for every count k of the other seven places, k or k+1 must be allowed.
    return 0 < m < FULL and all((m >> k & 1) or (m >> (k + 1) & 1) for k in range(8))


class St:
    def __init__(self, living, links):
        self.l = tuple(living)
        self.links = tuple(links)
        self.R = len(self.l)
        for v in range(self.R):
            assert self.l[v] + sum((a == v) + (b == v) for a, b in self.links) == 8
        self.shape = tuple(x + 1 for x in self.l)
        self._D = None
        self._C = None

    @property
    def D(self):
        if self._D is None:
            cur = {tuple([0] * self.R)}
            for a, b in self.links:
                nxt = set(cur)
                for d in cur:
                    e = list(d); e[a] += 1; e[b] += 1
                    nxt.add(tuple(e))
                cur = nxt
            self._D = np.array(sorted(cur), dtype=np.int16)
        return self._D

    @property
    def C(self):
        if self._C is None:
            g = np.indices(self.shape).reshape(self.R, -1).T
            self._C = g.astype(np.int16)
        return self._C

    def masks(self):
        """N x K array: bitmask of the knots' counts c_v + d_v for count vector c (row) and link vector d (column)."""
        S = self.C[:, None, :] + self.D[None, :, :]
        assert S.max() <= 8
        m = np.zeros(S.shape[:2], dtype=np.int32)
        for v in range(self.R):
            m |= (1 << S[:, :, v].astype(np.int32))
        return m

    def allowed_direct(self, W, masks=None):
        if masks is None:
            masks = self.masks()
        return ((masks & (~W & FULL)) == 0).any(axis=1).reshape(self.shape)

    def allowed_all(self):
        """(512, *shape) boolean: allowed under every mask W (zeta transform over subsets)."""
        masks = self.masks()
        N = masks.shape[0]
        T = np.zeros((N, 512), dtype=bool)
        rows = np.repeat(np.arange(N), masks.shape[1])
        T[rows, masks.ravel()] = True
        for bit in range(9):
            hi = [w for w in range(512) if w >> bit & 1]
            lo = [w ^ (1 << bit) for w in hi]
            T[:, hi] |= T[:, lo]
        return T.T.reshape((512,) + self.shape)

    def pay(self, a, b):
        l = list(self.l)
        l[a] -= 1; l[b] -= 1
        assert l[a] >= 0 and l[b] >= 0
        l.append(6)
        R = self.R
        return St(l, self.links + ((a, R), (b, R)))


SEED = St([8], [])


def legal(miss, l):
    """legal[a][b]: two missing words differ exactly at one name of knot a and one name of knot b (a == b: two names of a)."""
    R = len(l)
    out = np.zeros((R, R), dtype=bool)
    X = miss
    for a in range(R):
        for b in range(a, R):
            if a == b:
                if l[a] < 2:
                    continue
                # (0,1) <-> (1,0): one word, count 1..l-1, missing
                sl = [slice(None)] * R; sl[a] = slice(1, l[a])
                ok = X[tuple(sl)].any()
                # (0,0) <-> (1,1): counts c and c+2
                s1 = [slice(None)] * R; s2 = [slice(None)] * R
                s1[a] = slice(0, l[a] - 1); s2[a] = slice(2, l[a] + 1)
                ok = ok or (X[tuple(s1)] & X[tuple(s2)]).any()
            else:
                if l[a] < 1 or l[b] < 1:
                    continue
                ok = False
                # x: 0->1 or 1->0 ; y likewise. Pairs (c, c + sa e_a + sb e_b)
                for sa in (1, -1):
                    for sb in (1, -1):
                        s1 = [slice(None)] * R; s2 = [slice(None)] * R
                        s1[a] = slice(0, l[a]); s2[a] = slice(1, l[a] + 1)
                        if sa == -1:
                            s1[a], s2[a] = s2[a], s1[a]
                        s1[b] = slice(0, l[b]); s2[b] = slice(1, l[b] + 1)
                        if sb == -1:
                            s1[b], s2[b] = s2[b], s1[b]
                        ok = ok or (X[tuple(s1)] & X[tuple(s2)]).any()
            out[a, b] = out[b, a] = ok
    return out


# --------------------------------------------------------------- histories (own enumeration)

def all_histories(depth, keep=None):
    """Every sequence of knot pairs (a <= b) through `depth` payments.  keep(state, a, b) -> bool filters a payment.
    Returns dict: tuple of pairs -> St (all prefixes included)."""
    out = {(): SEED}
    frontier = [((), SEED)]
    for _ in range(depth):
        nf = []
        for key, st in frontier:
            for a in range(st.R):
                for b in range(a, st.R):
                    if a == b and st.l[a] < 2:
                        continue
                    if st.l[a] < 1 or st.l[b] < 1:
                        continue
                    if keep is not None and not keep(st, a, b):
                        continue
                    ns = st.pay(a, b)
                    k2 = key + ((a, b),)
                    out[k2] = ns
                    nf.append((k2, ns))
        frontier = nf
    return out


# --------------------------------------------------------------- canonical forms

def wiring_key(st):
    """Multigraph with living counts, up to renaming knots."""
    best = None
    for p in itertools.permutations(range(st.R)):
        inv = [0] * st.R
        for i, v in enumerate(p):
            inv[v] = i
        key = (tuple(st.l[p[i]] for i in range(st.R)),
               tuple(sorted(tuple(sorted((inv[a], inv[b]))) for a, b in st.links)))
        if best is None or key < best:
            best = key
    return best


def knot_canon(X, l):
    """Canonical form of a count-table X (shape l+1) under renamings mapping knots to knots."""
    R = len(l)
    best = None
    for p in itertools.permutations(range(R)):
        if any(l[p[i]] > l[p[i + 1]] for i in range(R - 1)):
            continue
        Y = np.ascontiguousarray(np.transpose(X, p))
        key = Y.tobytes()
        if best is None or key < best:
            best = key
    return (tuple(sorted(l)), best)


def twin_classes(X, l):
    """Union knots whose names are interchangeable in the table (swap one name of a with one of b)."""
    R = len(l)
    par = list(range(R))

    def f(x):
        while par[x] != x:
            x = par[x]
        return x
    for a in range(R):
        for b in range(a + 1, R):
            if l[a] == 0 or l[b] == 0:
                continue
            # c with c_a >= 1, c_b <= l_b - 1 : X[c] == X[c - e_a + e_b]
            s1 = [slice(None)] * R; s2 = [slice(None)] * R
            s1[a] = slice(1, l[a] + 1); s2[a] = slice(0, l[a])
            s1[b] = slice(0, l[b]); s2[b] = slice(1, l[b] + 1)
            if np.array_equal(X[tuple(s1)], X[tuple(s2)]):
                par[f(a)] = f(b)
    cls = {}
    for v in range(R):
        if l[v] > 0:
            cls.setdefault(f(v), []).append(v)
    return sorted(cls.values())


def merged_table(X, l, classes):
    """Table as a function of the counts of ones per twin class; checks consistency."""
    R = len(l)
    sizes = [sum(l[v] for v in c) for c in classes]
    G = -np.ones(tuple(s + 1 for s in sizes), dtype=np.int8)
    C = np.indices(X.shape).reshape(R, -1).T
    vals = X.reshape(-1)
    idx = tuple(np.array([C[:, c].sum(axis=1) for c in classes]))
    G[idx] = vals.astype(np.int8)
    # consistency: every merged cell got one value
    G2 = np.zeros_like(G); G2[idx] = 1
    chk = np.zeros(G.shape, dtype=np.int64); np.add.at(chk, idx, vals.astype(np.int64))
    cnt = np.zeros(G.shape, dtype=np.int64); np.add.at(cnt, idx, 1)
    assert ((chk == 0) | (chk == cnt)).all(), 'twin merge inconsistent'
    assert (cnt > 0).all()
    return G.astype(bool), sizes


def general_canon(X, l):
    """Canonical form under every renaming of names (twin classes, then class permutations)."""
    cl = twin_classes(X, l)
    if not cl:
        return ((), X.tobytes())
    G, sizes = merged_table(X, l, cl)
    return knot_canon(G, sizes)
