"""Referee R1's own library (written independently of bench/fflib.py).

The law is used only through COMBINE-AGAIN-20261215-001/words.py (seed, pay, labels, issue, nodes).
Everything else here (state replay, bitmaps, rule multigraph, blocks, local tables, node matrices,
gluing, Pfaffians, ranks) is the referee's own code.
"""
import sys, os, random
import numpy as np
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'COMBINE-AGAIN-20261215-001'))
import words as law  # noqa: E402
sys.setrecursionlimit(100000)

P1 = 2147483629
P2 = 2147483587


# ------------------------------------------------------------------ states
def first(k):
    return 9 + 6 * (k - 1)


def replay(pairs):
    h = law.seed()
    for k, (x, y) in enumerate(pairs, 1):
        h = law.pay(h, x, y, first(k))
        if not h:
            return None
    return h


def living(h):
    return sorted(law.labels(h))


def bitmap(h, names):
    """uint8 array over 2^n words, bit k of the index = names[k]; 1 = missing (words.py)."""
    n = len(names)
    pos = {x: k for k, x in enumerate(names)}
    memo = {}

    def words(node):
        # returns an int64 array of partial indices over the variables at or below node's level
        if node == 1:
            return np.zeros(1, dtype=np.int64)
        if node == 0:
            return np.zeros(0, dtype=np.int64)
        if node in memo:
            return memo[node]
        i, a, b = law.nodes[node]
        wa = words(a)
        wb = words(b) | np.int64(1 << pos[i])
        r = np.concatenate([wa, wb])
        memo[node] = r
        return r
    w = words(h)
    bm = np.zeros(1 << n, dtype=np.uint8)
    bm[w] = 1
    return bm


def groups_of(names):
    g = {}
    for k, x in enumerate(names):
        g.setdefault(law.issue(x), []).append(k)
    return g


def swap_ok(bm, n, a, b):
    t = bm.reshape((2,) * n)
    return bool((t == np.swapaxes(t, n - 1 - a, n - 1 - b)).all())


# ------------------------------------------------------------------ rule multigraph and blocks (own method)
class Net:
    """General connected system: rules with arity and type ('O' or 'E'); links = list of (u, v, label) with u != v;
    exposed[v] = list of exterior name labels at rule v.  Blocks found by the closure of
    'two links meeting at a vertex lie on a common cycle'."""

    def __init__(self, R, types, links, exposed):
        self.R, self.types, self.links, self.exposed = R, types, links, exposed
        self.blocks = self._blocks()
        self.inc = []          # (v, block index, m_vB)
        for bi, B in enumerate(self.blocks):
            for v in B['rules']:
                self.inc.append((v, bi, sum(1 for e in B['links'] if v in links[e][:2])))
        self.inc_rule = {v: [k for k, t in enumerate(self.inc) if t[0] == v] for v in range(R)}
        self.inc_block = {bi: [k for k, t in enumerate(self.inc) if t[1] == bi] for bi in range(len(self.blocks))}
        self.side = [self._side(v, bi) for (v, bi, _) in self.inc]
        self.ext = [x for v in range(R) for x in exposed[v]]

    def _reach(self, start, banned):
        seen = set(start)
        st = list(start)
        while st:
            a = st.pop()
            for (u, w, _) in self.links:
                for s, t in ((u, w), (w, u)):
                    if s == a and t not in seen and t not in banned:
                        seen.add(t); st.append(t)
        return seen

    def _blocks(self):
        L = len(self.links)
        parent = list(range(L))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]; a = parent[a]
            return a
        for e in range(L):
            for f in range(e + 1, L):
                a, b, _ = self.links[e]
                c, d, _ = self.links[f]
                common = {a, b} & {c, d}
                for m in common:
                    x = a if b == m else b
                    y = c if d == m else d
                    if x == y or y in self._reach([x], {m}):
                        parent[find(e)] = find(f)
        comps = {}
        for e in range(L):
            comps.setdefault(find(e), []).append(e)
        out = []
        for c in comps.values():
            out.append(dict(rules=sorted({r for e in c for r in self.links[e][:2]}), links=sorted(c)))
        if not out:  # a single rule
            return []
        return out

    def _side(self, v, bi):
        others = [r for r in self.blocks[bi]['rules'] if r != v]
        return sorted(self._reach(others, {v}))

    # ---------------- BEYOND-EIGHT local tables, checked in full (parities included)
    def table(self, word):
        """word: dict ext name -> bit.  Returns True when the local tables (with y = side sums of q) accept."""
        t = {v: (1 if self.types[v] == 'O' else 0) for v in range(self.R)}
        q = {v: (t[v] + sum(word[x] for x in self.exposed[v])) & 1 for v in range(self.R)}
        if sum(q.values()) % 2 != 1:
            return False
        y = [sum(q[w] for w in self.side[k]) & 1 for k in range(len(self.inc))]
        for v in range(self.R):
            row = [word[x] for x in self.exposed[v]] + [y[k] for k in self.inc_rule[v]]
            if self.types[v] == 'O':
                if sum(row) % 2:
                    return False
                if not any(row):
                    return False
                mask = [1] * len(self.exposed[v]) + [self.inc[k][2] % 2 for k in self.inc_rule[v]]
                if row == mask:
                    return False
            else:
                if sum(row) % 2 != 1:
                    return False
        for bi, B in enumerate(self.blocks):
            if sum(y[k] for k in self.inc_block[bi]) % 2 != (len(B['rules']) - 1) % 2:
                return False
        return True

    def filling(self, word):
        t = {v: (1 if self.types[v] == 'O' else 0) for v in range(self.R)}
        q = {v: (t[v] + sum(word[x] for x in self.exposed[v])) & 1 for v in range(self.R)}
        return [sum(q[w] for w in self.side[k]) & 1 for k in range(len(self.inc))]


def law_net(pairs, h):
    R = len(pairs) + 1
    links = []
    for k, (x, y) in enumerate(pairs, 1):
        links += [(law.issue(x), k, x), (law.issue(y), k, y)]
    names = living(h)
    exposed = [[] for _ in range(R)]
    for x in names:
        exposed[law.issue(x)].append(x)
    return Net(R, ['O'] * R, links, exposed)


# ------------------------------------------------------------------ modular linear algebra
def mm(A, B, p):
    """Exact modular matrix product (object arithmetic, no int64 overflow)."""
    return (np.asarray(A).astype(object) @ np.asarray(B).astype(object) % p).astype(np.int64)


def inv_mod(a, p):
    return pow(int(a) % p, p - 2, p)


def mat_inv_mod(M, p):
    n = M.shape[0]
    A = np.concatenate([M % p, np.eye(n, dtype=np.int64)], axis=1)
    for c in range(n):
        piv = np.nonzero(A[c:, c])[0]
        if len(piv) == 0:
            raise ZeroDivisionError
        r = c + piv[0]
        if r != c:
            A[[c, r]] = A[[r, c]]
        A[c] = (A[c] * inv_mod(A[c, c], p)) % p
        f = A[:, c].copy(); f[c] = 0
        A = (A - (f[:, None] * A[c][None, :]) % p) % p
    return A[:, n:]


def det_nz(M, p):
    A = M.copy() % p
    n = A.shape[0]
    for c in range(n):
        piv = np.nonzero(A[c:, c])[0]
        if len(piv) == 0:
            return False
        r = c + piv[0]
        if r != c:
            A[[c, r]] = A[[r, c]]
        f = (A[c + 1:, c] * inv_mod(A[c, c], p)) % p
        A[c + 1:] = (A[c + 1:] - (f[:, None] * A[c][None, :]) % p) % p
    return True


def pf_rec(A, idx, p):
    """Pfaffian mod p by expansion (small sizes only)."""
    if not idx:
        return 1
    if len(idx) % 2:
        return 0
    i, rest = idx[0], idx[1:]
    tot = 0
    for k, j in enumerate(rest):
        a = int(A[i][j]) % p
        if a:
            s = pf_rec(A, rest[:k] + rest[k + 1:], p)
            tot += a * s if k % 2 == 0 else -a * s
    return tot % p


def pf_all_vec(A, n, p):
    """All principal Pfaffians mod p, vectorized by layers of equal size.  Returns int64 array over 2^n masks."""
    A = np.asarray(A, dtype=np.int64) % p
    N = 1 << n
    masks = np.arange(N, dtype=np.int64)
    pc = np.bitwise_count(masks.astype(np.uint64)).astype(np.int64)
    pf = np.zeros(N, dtype=np.int64)
    pf[0] = 1
    for k in range(2, n + 1, 2):
        L = masks[pc == k]
        low = (L & -L)
        i = np.log2(low.astype(np.float64)).astype(np.int64)
        rest = L ^ low
        acc = np.zeros(len(L), dtype=np.int64)
        for j in range(n):
            sel = ((rest >> j) & 1).astype(bool)
            if not sel.any():
                continue
            r = rest[sel]
            below = np.bitwise_count((r & ((1 << j) - 1)).astype(np.uint64)).astype(np.int64)
            a = A[i[sel], j]
            v = (a * pf[r ^ (1 << j)]) % p
            v = np.where(below % 2 == 0, v, (p - v) % p)
            acc[sel] = (acc[sel] + v) % p
        pf[L] = acc
    return pf


# ------------------------------------------------------------------ node matrices (own construction: twist + one solved entry)
def ppt(A, X, p):
    """Principal pivot transform of A (mod p) on index list X: det(B[S]) = det(A[S ^ X]) / det(A[X])."""
    n = A.shape[0]
    Y = [k for k in range(n) if k not in X]
    AXX = A[np.ix_(X, X)]
    Ai = mat_inv_mod(AXX, p)
    AXY = A[np.ix_(X, Y)]
    AYX = A[np.ix_(Y, X)]
    AYY = A[np.ix_(Y, Y)]
    B = np.zeros_like(A)
    B[np.ix_(X, X)] = Ai
    B[np.ix_(X, Y)] = (-mm(Ai, AXY, p)) % p
    B[np.ix_(Y, X)] = mm(AYX, Ai, p)
    B[np.ix_(Y, Y)] = (AYY - mm(mm(AYX, Ai, p), AXY, p)) % p
    return B % p


def bits(m):
    return [k for k in range(m.bit_length()) if m >> k & 1]


def node_matrix(pl, zeros, rng, p, tries=50):
    """Skew pl x pl matrix mod p whose even principal Pfaffians vanish exactly at the sets in zeros
    (nonempty even bit masks, at most two).  Construction: twist so that one zero set is a pair {i,j}
    (entry set to zero) and the other is z' with {i,j} not inside z' (one entry solved), then pivot back."""
    zeros = sorted(set(zeros))
    for _ in range(tries):
        A = np.zeros((pl, pl), dtype=np.int64)
        for i in range(pl):
            for j in range(i + 1, pl):
                v = rng.randrange(1, p); A[i, j] = v; A[j, i] = (-v) % p
        if not zeros:
            B = A
        else:
            if len(zeros) == 1:
                z = zeros[0]; e = bits(z)
                i, j = e[0], e[1]
                X = z ^ (1 << i) ^ (1 << j)
                A[i, j] = A[j, i] = 0
            else:
                z1, z2 = zeros
                D = z1 ^ z2; d = bits(D)
                if len(d) >= 4:
                    i, j = d[0], d[1]
                else:
                    i = d[0]; j = next(k for k in range(pl) if not D >> k & 1)
                X = z1 ^ (1 << i) ^ (1 << j)
                zp = z2 ^ X
                A[i, j] = A[j, i] = 0
                ez = bits(zp)
                assert not (zp >> i & 1 and zp >> j & 1)
                if len(ez) == 2:
                    A[ez[0], ez[1]] = A[ez[1], ez[0]] = 0
                else:
                    k, l = ez[0], ez[1]
                    A[k, l] = A[l, k] = 0
                    c0 = pf_rec(A, ez, p)
                    A[k, l] = 1; A[l, k] = p - 1
                    c1 = (pf_rec(A, ez, p) - c0) % p
                    if c1 == 0:
                        continue
                    a = (-c0 * inv_mod(c1, p)) % p
                    A[k, l] = a; A[l, k] = (-a) % p
            Xl = bits(X)
            if Xl:
                if not det_nz(A[np.ix_(Xl, Xl)], p):
                    continue
                B = ppt(A, Xl, p)
            else:
                B = A
        assert ((B + B.T) % p == 0).all()
        pf = pf_all_vec(B, pl, p) if pl else np.ones(1, dtype=np.int64)
        ok = all((pf[m] == 0) == (m in zeros) for m in range(1 << pl) if bin(m).count('1') % 2 == 0)
        if ok:
            return B
    raise RuntimeError('node_matrix failed: pl=%d zeros=%s' % (pl, zeros))


# ------------------------------------------------------------------ the glued matrix (own: one big coupled matrix)
def coupled(net, word0, rng, p):
    """Big skew matrix on (exterior places, internal places) with a +1 coupling at each incidence.
    Returns (M, ext_index list in net.ext order, internal index list)."""
    y0 = net.filling(word0)
    places, nodes = [], []
    for v in range(net.R):
        ps = [('x', x) for x in net.exposed[v]] + [('yr', k) for k in net.inc_rule[v]]
        nodes.append(('r', v, list(range(len(places), len(places) + len(ps))))); places += ps
    for bi in range(len(net.blocks)):
        ps = [('yb', k) for k in net.inc_block[bi]]
        nodes.append(('b', bi, list(range(len(places), len(places) + len(ps))))); places += ps
    N = len(places)
    M = np.zeros((N, N), dtype=np.int64)
    for kind, nid, pl in nodes:
        row = 0
        for a, g in enumerate(pl):
            t, ref = places[g]
            row |= (word0[ref] if t == 'x' else y0[ref]) << a
        zeros = set()
        if kind == 'r' and net.types[nid] == 'O':
            mask = 0
            for a, g in enumerate(pl):
                t, ref = places[g]
                mask |= (1 if t == 'x' else net.inc[ref][2] % 2) << a
            assert bin(row).count('1') % 2 == 0 and row != 0 and row != mask, (row, mask)
            zeros = {row, row ^ mask}
        B = node_matrix(len(pl), zeros, rng, p) if pl else None
        for a in range(len(pl)):
            for b in range(len(pl)):
                M[pl[a], pl[b]] = B[a, b]
    where = {pl: g for g, pl in enumerate(places)}
    for k in range(len(net.inc)):
        u, w = where[('yr', k)], where[('yb', k)]
        assert M[u, w] == 0
        M[u, w] = 1; M[w, u] = p - 1
    ext = [where[('x', x)] for x in net.ext]
    internal = [g for g in range(N) if places[g][0] != 'x']
    return M, ext, internal


def schur_all(M, ext, internal, p):
    """One-shot Schur complement onto the exterior places: C = M_EE - M_EI M_II^{-1} M_IE (mod p)."""
    MII = M[np.ix_(internal, internal)]
    Inv = mat_inv_mod(MII, p)
    MEI = M[np.ix_(ext, internal)]
    MIE = M[np.ix_(internal, ext)]
    C = (M[np.ix_(ext, ext)] - mm(mm(MEI, Inv, p), MIE, p)) % p
    assert ((C + C.T) % p == 0).all()
    return C
