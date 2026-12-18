"""The flip menu of FLIP-MENU-20261218-001: exact (from THIRD-KNOT's diagram engine) and by syndromes (linear algebra).

Exact flip menu F: available x != y may meet when flipping the letters of x and y in every word maps the table (the set of
missing words) onto itself, and flipping x alone does not (nor y alone).
Syndrome rule S (Lemma F1, odd or even rule): with the checks lambda_1..lambda_c (sets of knots holding every spent name an
even number of times), e(v) = membership vector of knot v, s(x) = sum of e(v) over the holders of x; x, y may meet when
s(x) = s(y) != 0, unless the system is inconsistent (some check holds every available name evenly and has an odd number
of knots), in which case the table is every word and F is empty.
Everything here is written independently of THIRD-KNOT's sep_hist_lib (no shared linear algebra).
"""
import os
import sys
from collections import defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
TK = os.path.normpath(os.path.join(HERE, '..', '..', 'THIRD-KNOT-20261218-001', 'bench'))
sys.path.insert(0, TK)
sys.setrecursionlimit(1000000)
import variant as vt            # noqa: E402  (reads KNOT_W at import)


# ---------------------------------------------------------------------------------------------------------------------
# linear algebra over the two-element field, vectors as Python ints
# ---------------------------------------------------------------------------------------------------------------------

def reduce_basis(vectors):
    """Row-reduced basis (dict pivot -> vector, pivot = highest set bit, each pivot cleared from every other vector)."""
    basis = {}
    for v in vectors:
        for p in sorted(basis, reverse=True):
            if v >> p & 1:
                v ^= basis[p]
        if v:
            p = v.bit_length() - 1
            for q in list(basis):
                if basis[q] >> p & 1:
                    basis[q] ^= v
            basis[p] = v
    return basis


def checks(R, holders, live):
    """Basis of the checks: lambda in GF(2)^R (bit v = knot v) with |lambda & holders(n)| even for every spent name n."""
    cols = []
    for n, hs in holders.items():
        if n not in live:
            m = 0
            for v in hs:
                m ^= 1 << v
            cols.append(m)
    piv = reduce_basis(cols)              # pivots: one knot per independent column
    free = [v for v in range(R) if v not in piv]
    out = []
    for f in free:
        lam = 1 << f
        for p, m in piv.items():          # constraint m: lambda . m = 0; m has pivot p and possibly bit f
            if m >> f & 1:
                lam ^= 1 << p
        out.append(lam)
    for lam in out:                        # self-check
        for m in cols:
            assert bin(lam & m).count('1') % 2 == 0
    return out


class Code:
    """The parity-check data of a state: checks, membership vectors, syndromes, consistency."""

    def __init__(self, R, holders, live):
        self.R = R
        self.live = sorted(live)
        self.lams = checks(R, holders, live)
        self.c = len(self.lams)
        self.e = [0] * R
        for i, lam in enumerate(self.lams):
            for v in range(R):
                if lam >> v & 1:
                    self.e[v] |= 1 << i
        self.s = {}
        for x in self.live:
            t = 0
            for v in holders[x]:
                t ^= self.e[v]
            self.s[x] = t
        # rows of H = Lambda A over the live names (bit j = j-th live name), with b_i = |lambda_i| mod 2
        idx = {x: j for j, x in enumerate(self.live)}
        rows = []
        for i, lam in enumerate(self.lams):
            r = 0
            for x in self.live:
                if self.s[x] >> i & 1:
                    r |= 1 << idx[x]
            rows.append((r, bin(lam).count('1') & 1))
        # consistency and rank: reduce (row | b) with b as an extra low bit after shifting rows up by one
        aug = reduce_basis([(r << 1) | b for r, b in rows])
        # a combination with H-part 0 and b = 1 reduces to the vector 1, whose pivot (highest bit) is bit 0
        # (fixed before the freeze: the draft tested key 1, the pivot of the lowest available name; the advisor found it)
        self.consistent = 0 not in aug
        self.rank = len([p for p in aug if p >= 1])

    def menu(self):
        """S as adjacency sets (empty when inconsistent)."""
        adj = {x: set() for x in self.live}
        if not self.consistent:
            return adj
        cls = defaultdict(list)
        for x in self.live:
            if self.s[x]:
                cls[self.s[x]].append(x)
        for members in cls.values():
            for x in members:
                adj[x] = set(members) - {x}
        return adj

    def allowed_count(self):
        L = len(self.live)
        return (1 << (L - self.rank)) if self.consistent else 0

    def is_missing(self, word):
        """word: dict live name -> bit.  Missing under the odd rule: H u != b."""
        if not self.consistent:
            return True
        for i, lam in enumerate(self.lams):
            t = bin(lam).count('1') & 1
            for x in self.live:
                if word[x] and self.s[x] >> i & 1:
                    t ^= 1
            if t:
                return True
        return False


# ---------------------------------------------------------------------------------------------------------------------
# the exact flip menu from the diagram
# ---------------------------------------------------------------------------------------------------------------------

def depends(h, x):
    return vt.fixes(h, ((x, 0),)) != vt.fixes(h, ((x, 1),))


def flip_legal(h, x, y, dep):
    if not (dep[x] and dep[y]):
        return False
    z = vt.cofactors(h, x, y)
    return z[0, 0] == z[1, 1] and z[0, 1] == z[1, 0]


def exact_menu(h, live, pairs=None):
    """Exact F: adjacency sets over live names; if pairs is given, only those pairs are decided (others left out)."""
    live = sorted(live)
    dep = {x: depends(h, x) for x in live}
    adj = {x: set() for x in live}
    it = pairs if pairs is not None else [(x, y) for i, x in enumerate(live) for y in live[i + 1:]]
    for x, y in it:
        if flip_legal(h, x, y, dep):
            adj[x].add(y); adj[y].add(x)
    return adj, dep


def evaluate(h, word):
    """Value of the diagram (1 = missing) at a word given as dict live name -> bit."""
    while h >= 2:
        i, a, b = vt.nodes[h]
        h = b if word.get(i, 0) else a
    return h


# ---------------------------------------------------------------------------------------------------------------------
# structure: knot graph distances, holder classes, invariants of Lemma F2
# ---------------------------------------------------------------------------------------------------------------------

def knot_adj(holders, R):
    adj = [set() for _ in range(R)]
    for hs in holders.values():
        if len(hs) >= 2:
            for a in hs:
                for b in hs:
                    if a != b:
                        adj[a].add(b)
    return adj


def dist_from(adj, sources):
    R = len(adj)
    d = [-1] * R
    q = deque()
    for s in sources:
        d[s] = 0; q.append(s)
    while q:
        u = q.popleft()
        for w in adj[u]:
            if d[w] < 0:
                d[w] = d[u] + 1; q.append(w)
    return d


def pair_d(adj, hx, hy):
    d = dist_from(adj, hx)
    best = -1
    for v in hy:
        if d[v] >= 0 and (best < 0 or d[v] < best):
            best = d[v]
    return best


def holder_classes(holders, live):
    by = defaultdict(list)
    for v in sorted(live):
        by[tuple(holders[v])].append(v)
    return sorted(by.items())


def invariants(code, holders):
    """Lemma F2's I1 (knot vectors nonzero and distinct) and I2 (names with >= 2 holders and nonzero syndrome come in
    twin pairs with equal holders, their syndrome no knot's vector and nobody else's)."""
    ev = code.e
    i1 = all(ev) and len(set(ev)) == len(ev)
    knotvecs = set(ev)
    by_s = defaultdict(list)
    for x in code.live:
        if code.s[x]:
            by_s[code.s[x]].append(x)
    i2 = True
    for x in code.live:
        if len(holders[x]) >= 2 and code.s[x]:
            grp = by_s[code.s[x]]
            if len(grp) != 2 or code.s[x] in knotvecs or tuple(holders[grp[0]]) != tuple(holders[grp[1]]):
                i2 = False
                break
    return i1, i2


def f3_bound(code, holders):
    """Lemma F3's B = |X0| + floor((M0 + 6|X0|)/2), with M0 as the advisor amended it (no hypothesis needed): one-holder
    names whose syndrome class holds a name with a different holder set.  Also returns the draft's M0 (one-holder names
    with a same-syndrome partner sharing no holder), equal to the amended one when every knot's vector is nonzero."""
    X0 = [x for x in code.live if len(holders[x]) >= 2 and code.s[x]]
    by_s = defaultdict(list)
    for x in code.live:
        if code.s[x]:
            by_s[code.s[x]].append(x)
    M0 = M0_draft = 0
    for x in code.live:
        if len(holders[x]) == 1 and code.s[x]:
            hx = set(holders[x])
            grp = by_s[code.s[x]]
            M0 += any(tuple(holders[y]) != tuple(holders[x]) for y in grp)
            M0_draft += any(y != x and not (hx & set(holders[y])) for y in grp)
    return len(X0) + (M0 + 6 * len(X0)) // 2, len(X0), M0, M0_draft


def same_holder_menu(holders, live):
    """The advisor's corollary of Lemma F2: two names may meet when they have the same holders."""
    by = defaultdict(list)
    for v in sorted(live):
        by[tuple(holders[v])].append(v)
    adj = {x: set() for x in live}
    for members in by.values():
        for x in members:
            adj[x] = set(members) - {x}
    return adj
