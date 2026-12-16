"""Independent referee: a factored representation of the missing table.

Written from the stated law only.  A state is a set of living names and a
table H of missing words.  A payment of two living names issues q fresh names,
and afterwards (s, y) is missing exactly when y is mixed and (s, p) was missing
for both payer fillings p of parity 1 + parity(y).

Representation.  Every living name belongs to one *cell*: the surviving names
of one birth (the seed counts as one birth).  The missing table depends on a
word only through the *class* of its restriction to each cell:
    0 = all zero, 1 = all one, 2 = mixed with even weight, 3 = mixed with odd
    weight.
This is preserved by a payment, because the update reads the payers' values
and the class of what is left of their cells, and the class of a union is a
function of the classes of its pieces.  The table is stored as a product over
*factors*: each factor holds some cells and the set T of class tuples on them
for which the factor's restriction is missing.  The whole table is the set of
words whose restriction to every factor is missing there (a product of
missing sets).  After each payment the touched factor is split into its finest
product decomposition at the level of cells.

Nothing here is assumed about which pairs can pay: the menu is recomputed from
T, and referee_literal.py checks the whole representation against literal tables
of missing words at small sizes.
"""
from fractions import Fraction as Q
from itertools import product
import numpy as np

C0, C1, M0, M1 = 0, 1, 2, 3


def classes_for(m):
    """Possible classes of a word on m names."""
    if m == 1:
        return (C0, C1)
    if m == 2:
        return (C0, C1, M1)
    return (C0, C1, M0, M1)


def combine(r, m, v):
    """Class of (rest of class r on m names) plus one name of value v."""
    if m == 0:
        return C1 if v else C0
    if r == C0:
        return C0 if v == 0 else M1
    if r == C1:
        return C1 if v == 1 else (M0 if m % 2 == 0 else M1)
    if r == M0:
        return M0 if v == 0 else M1
    return M1 if v == 0 else M0


def class_of_word(bits):
    s = sum(bits)
    if s == 0:
        return C0
    if s == len(bits):
        return C1
    return M0 if s % 2 == 0 else M1


# inverse tables: INV1[(K, m, v)] = rest classes r on m names (m>=1) with
# combine(r, m, v) == K ; for m == 0 the rest is empty (marker None).
_INV1 = {}
_INV2 = {}


def inv1(K, m, v):
    key = (K, m, v)
    if key not in _INV1:
        if m == 0:
            _INV1[key] = (None,) if combine(None, 0, v) == K else ()
        else:
            _INV1[key] = tuple(r for r in classes_for(m) if combine(r, m, v) == K)
    return _INV1[key]


def inv2(K, m, vi, vj):
    """Rest classes on m-2 names such that adding vi then vj gives K (cell of size m)."""
    key = (K, m, vi, vj)
    if key not in _INV2:
        out = []
        if m - 2 == 0:
            if combine(combine(None, 0, vi), 1, vj) == K:
                out.append(None)
        else:
            for r in classes_for(m - 2):
                if combine(combine(r, m - 2, vi), m - 1, vj) == K:
                    out.append(r)
        _INV2[key] = tuple(out)
    return _INV2[key]


class Factor:
    """cells: tuple of (birth, names tuple); T: frozenset of class tuples."""
    __slots__ = ('cells', 'T', 'mcache')

    def __init__(self, cells, T):
        self.cells = tuple(cells)
        self.T = frozenset(T)
        self.mcache = None

    def size(self):
        return sum(len(c[1]) for c in self.cells)

    def names(self):
        return [x for c in self.cells for x in c[1]]


def finest(cells, T):
    """Finest product decomposition of T (vectorized; same algorithm as
    finest_slow, which it is checked against in check_finest.py)."""
    k = len(cells)
    if k == 0:
        return []
    if k > 30 or len(T) < 64:
        return finest_slow(cells, T)
    A = np.array(sorted(T), dtype=np.int64)
    w = 4 ** np.arange(k, dtype=np.int64)

    def ndistinct(rows, cols):
        if not cols:
            return 1
        code = rows[:, cols] @ w[:len(cols)]
        return np.unique(code).size

    blocks = []
    for c in range(k):
        idx = [i for b in blocks for i in b] + [c]
        code = A[:, idx] @ w[:len(idx)]
        _, first = np.unique(code, return_index=True)
        P = A[first][:, idx]
        pos = {i: n for n, i in enumerate(idx)}
        merged = [c]
        keep = []
        for b in blocks:
            bp = [pos[i] for i in b]
            op = [pos[i] for i in idx if i not in b]
            if ndistinct(P, bp) * ndistinct(P, op) == P.shape[0]:
                keep.append(b)
            else:
                merged.extend(b)
        blocks = keep + [sorted(merged)]
    out = []
    for b in blocks:
        out.append(Factor([cells[i] for i in b], {tuple(t[i] for i in b) for t in T}))
    return out


def finest_slow(cells, T):
    """Finest product decomposition of T (a set of tuples over cells)."""
    k = len(cells)
    if k == 0:
        return []
    T = list(T)
    blocks = []          # list of lists of cell indices
    for c in range(k):
        upto = blocks and [i for b in blocks for i in b] or []
        idx = upto + [c]
        proj = {tuple(t[i] for i in idx) for t in T}
        pos = {i: n for n, i in enumerate(idx)}
        merged = [c]
        keep = []
        for b in blocks:
            bp = [pos[i] for i in b]
            op = [pos[i] for i in idx if i not in b]
            pb = {tuple(t[i] for i in bp) for t in proj}
            po = {tuple(t[i] for i in op) for t in proj}
            if len(pb) * len(po) == len(proj):
                keep.append(b)
            else:
                merged.extend(b)
        blocks = keep + [sorted(merged)]
    out = []
    for b in blocks:
        out.append(Factor([cells[i] for i in b], {tuple(t[i] for i in b) for t in T}))
    return out


def merged_factor(f, g):
    if f is g:
        return f
    return Factor(f.cells + g.cells, {a + b for a in f.T for b in g.T})


def pay_factor(F, i, j, newcell):
    """Apply a payment of names i, j (both in factor F) issuing newcell.
    Returns the new (unsplit) cells list and T (possibly empty)."""
    ci = next(n for n, c in enumerate(F.cells) if i in c[1])
    cj = next(n for n, c in enumerate(F.cells) if j in c[1])
    q = len(newcell[1])
    newcells = []
    sizes = []
    for n, (b, names) in enumerate(F.cells):
        rest = tuple(x for x in names if x != i and x != j)
        newcells.append((b, rest))
        sizes.append(len(names))
    drop = [n for n, c in enumerate(newcells) if not c[1]]
    D = {}
    for t in F.T:
        for vi in (0, 1):
            for vj in (0, 1):
                bit = 1 << (2 * vi + vj)
                if ci == cj:
                    opts = [(r,) for r in inv2(t[ci], sizes[ci], vi, vj)]
                    places = (ci,)
                else:
                    opts = [(ri, rj) for ri in inv1(t[ci], sizes[ci] - 1, vi)
                            for rj in inv1(t[cj], sizes[cj] - 1, vj)]
                    places = (ci, cj)
                for o in opts:
                    u = list(t)
                    for p, r in zip(places, o):
                        u[p] = r
                    u = tuple(x for n, x in enumerate(u) if n not in drop)
                    D[u] = D.get(u, 0) | bit
    # 00 is bit 1, 01 bit 2, 10 bit 4, 11 bit 8
    T2 = set()
    for u, bits in D.items():
        if bits & 9 == 9:      # both even fillings missing -> y of odd parity
            T2.add(u + (M1,))
        if bits & 6 == 6:      # both odd fillings missing -> y of even parity
            T2.add(u + (M0,))
    cells2 = [c for n, c in enumerate(newcells) if n not in drop] + [newcell]
    return cells2, T2


def legal_in_factor(F, i, j):
    cells, T = pay_factor(F, i, j, (-1, (-1, -2, -3, -4, -5, -6)))
    return bool(T)


class State:
    """Immutable-style state: factors (list), births, next name."""

    def __init__(self, factors, births, nxt, q=6, order=None):
        self.factors = list(factors)
        self.births = dict(births)      # birth -> dict(payers, origin births, rank, names)
        self.nxt = nxt
        self.q = q
        self._loc = None
        self._menu = None

    @staticmethod
    def seed(n=8, q=6):
        F = Factor([(0, tuple(range(1, n + 1)))], {(M0,)})
        return State([F], {0: dict(payers=None, origins=None, rank=0,
                                   names=tuple(range(1, n + 1)))}, n + 1, q)

    def loc(self):
        if self._loc is None:
            L = {}
            for fi, F in enumerate(self.factors):
                for ci, (b, names) in enumerate(F.cells):
                    for x in names:
                        L[x] = (fi, ci, b)
            self._loc = L
        return self._loc

    def living(self):
        return sorted(self.loc())

    def birth_of(self, x):
        return self.loc()[x][2]

    def pay(self, i, j):
        """Return the new State, or None if the payment is refused."""
        L = self.loc()
        fi, _, bi = L[i]
        fj, _, bj = L[j]
        if fi != fj:
            # A pair from two different factors is never legal: if both
            # fillings of one parity were missing at a setting, the two
            # missing words would restrict to words of one factor differing
            # at one letter.  Checked literally in referee_literal.py.
            return None
        F = self.factors[fi]
        newb = max(self.births) + 1
        names = tuple(range(self.nxt, self.nxt + self.q))
        cells, T = pay_factor(F, i, j, (newb, names))
        if not T:
            return None
        parts = finest(cells, T)
        fs = [G for n, G in enumerate(self.factors) if n != fi] + parts
        births = dict(self.births)
        births[newb] = dict(payers=(i, j), origins=(bi, bj), rank=len(births),
                            names=names)
        return State(fs, births, self.nxt + self.q, self.q)

    # ---- menu ----------------------------------------------------------
    def factor_menu(self, fi):
        """Legal cell pairs inside factor fi: set of (ci, cj) with ci <= cj."""
        F = self.factors[fi]
        if F.mcache is not None:
            return F.mcache
        out = set()
        for a in range(len(F.cells)):
            for b in range(a, len(F.cells)):
                na, nb = F.cells[a][1], F.cells[b][1]
                if a == b and len(na) < 2:
                    continue
                i = na[0]
                j = na[1] if a == b else nb[0]
                if legal_in_factor(F, i, j):
                    out.add((a, b))
        F.mcache = out
        return out

    def menu(self):
        """degree of every living name, and the legal-cell-pair structure."""
        if self._menu is None:
            deg = {}
            menus = []
            for fi, F in enumerate(self.factors):
                m = self.factor_menu(fi)
                menus.append(m)
                for ci, (b, names) in enumerate(F.cells):
                    d = 0
                    for cj, (b2, n2) in enumerate(F.cells):
                        key = (min(ci, cj), max(ci, cj))
                        if key in m:
                            d += len(n2) - (1 if ci == cj else 0)
                    for x in names:
                        deg[x] = d
            self._menu = (deg, menus)
        return self._menu

    def legal(self, i, j):
        L = self.loc()
        if L[i][0] != L[j][0]:
            return False
        fi, ci, _ = L[i]
        _, cj, _ = L[j]
        key = (min(ci, cj), max(ci, cj))
        return key in self.menu()[1][fi]

    def eligible(self):
        deg = self.menu()[0]
        return sum(1 for d in deg.values() if d > 0)

    def price(self, i, j):
        """Global named price of the unordered pair under uniform eligible
        first name then uniform legal partner."""
        if not self.legal(i, j):
            return Q(0)
        deg = self.menu()[0]
        e = self.eligible()
        return Q(1, e) * (Q(1, deg[i]) + Q(1, deg[j]))

    def components(self):
        """Menu components on names (union-find over legal pairs)."""
        deg, menus = self.menu()
        parent = {x: x for x in self.loc()}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for fi, F in enumerate(self.factors):
            for (a, b) in menus[fi]:
                na, nb = F.cells[a][1], F.cells[b][1]
                for x in na + nb:
                    ra, rb = find(na[0]), find(x)
                    if ra != rb:
                        parent[rb] = ra
        comp = {}
        for x in parent:
            comp.setdefault(find(x), []).append(x)
        return sorted((sorted(v) for v in comp.values()), key=lambda v: v[0])

    def factor_of(self, x):
        return self.factors[self.loc()[x][0]]

    def complete_menus(self):
        """True if every menu component is a complete menu (all pairs legal)."""
        deg, menus = self.menu()
        for comp in self.components():
            for x in comp:
                if len(comp) > 1 and deg[x] != len(comp) - 1:
                    return False
        return True

    def expand_factor(self, F):
        """Literal missing set of one factor as a set of bit tuples (small only)."""
        names = F.names()
        out = set()
        for w in product((0, 1), repeat=len(names)):
            val = dict(zip(names, w))
            t = tuple(class_of_word([val[x] for x in c[1]]) for c in F.cells)
            if t in F.T:
                out.add(w)
        return names, out
