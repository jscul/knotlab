"""Independent implementation of the payment law for the four-issue check.

Written from the definitions in the frozen design and the baseline records,
importing nothing from the authors' code.

Representation.  A state is a product of parts.  Inside a part, the living
names are kept in groups: a group is the set of living names born at one
payment (or the seed), all interchangeable.  The table of missing words of a
part depends on each group only through its class:
    0 = all zero, 1 = all one, 2 = mixed and even, 3 = mixed and odd.
(The rule on 2 + q names allows every odd word and both constant words, so
a fresh issue enters only through "mixed" and its parity; a payer leaving a
group changes the group's class as a function of its own letter and of the
class of the remainder.)  The table of a part is a boolean array with
one axis per group; each axis lists only the classes that occur in some
missing word (the others are never missing).

A payment of payers a, b issuing q fresh names y: (s, y) is missing after
exactly when y is mixed and (s, p) was missing for both payer fillings p of
parity 1 + parity(y).  It is legal exactly when some word is missing after.
All probabilities are Fractions.
"""
from fractions import Fraction
from itertools import combinations
import numpy as np

ZERO, ONE, MEVEN, MODD = 0, 1, 2, 3


def realizable(n):
    if n == 1:
        return [ZERO, ONE]
    if n == 2:
        return [ZERO, ONE, MODD]
    return [ZERO, ONE, MEVEN, MODD]


def class_count(n, c):
    if c in (ZERO, ONE):
        return 1
    if c == MEVEN:
        return (1 << (n - 1)) - 1 - (1 if n % 2 == 0 else 0)
    return (1 << (n - 1)) - (1 if n % 2 == 1 else 0)


def word_class(bits):
    s, n = sum(bits), len(bits)
    if s == 0:
        return ZERO
    if s == n:
        return ONE
    return MEVEN if s % 2 == 0 else MODD


def f1(x, r, m):
    """Class of the group (x, r) where the remainder r has size m, class r."""
    if m == 0:
        return ZERO if x == 0 else ONE
    if r == ZERO:
        return ZERO if x == 0 else MODD
    if r == ONE:
        return ONE if x == 1 else (MEVEN if m % 2 == 0 else MODD)
    if r == MEVEN:
        return MEVEN if x == 0 else MODD
    return MODD if x == 0 else MEVEN


def f2(x, xp, r, m):
    return f1(x, f1(xp, r, m), m + 1)


class Part:
    __slots__ = ("gids", "cls", "T")

    def __init__(self, gids, cls, T):
        self.gids = list(gids)
        self.cls = [list(c) for c in cls]
        self.T = T

    def copy(self):
        return Part(self.gids, self.cls, self.T.copy())


def take_class(T, axis_cls, c):
    """Slice of T (last axis) at class c, or all-False if c is not active."""
    if c in axis_cls:
        return T[..., axis_cls.index(c)]
    return np.zeros(T.shape[:-1], dtype=bool)


def take_class2(T, cls_a, cls_b, ca, cb):
    if ca in cls_a and cb in cls_b:
        return T[..., cls_a.index(ca), cls_b.index(cb)]
    return np.zeros(T.shape[:-2], dtype=bool)


def prune(part):
    """Drop classes that occur in no missing word."""
    T = part.T
    cls = []
    for k in range(T.ndim):
        others = tuple(j for j in range(T.ndim) if j != k)
        act = T.any(axis=others) if others else T
        keep = [i for i in range(T.shape[k]) if act[i]]
        T = np.take(T, keep, axis=k)
        cls.append([part.cls[k][i] for i in keep])
    return Part(part.gids, cls, T)


class State:
    def __init__(self, seed_size=8, q=6):
        self.q = q
        self.next_name = seed_size + 1
        self.groups = {0: list(range(1, seed_size + 1))}
        self.group_of = {n: 0 for n in range(1, seed_size + 1)}
        self.birth_payers = {0: None}
        self.npay = 0
        self.parts = [Part([0], [[MEVEN]], np.ones(1, dtype=bool))]
        self.log = []

    def copy(self):
        s = State.__new__(State)
        s.q = self.q
        s.next_name = self.next_name
        s.groups = {g: list(v) for g, v in self.groups.items()}
        s.group_of = dict(self.group_of)
        s.birth_payers = dict(self.birth_payers)
        s.npay = self.npay
        s.parts = [p.copy() for p in self.parts]
        s.log = list(self.log)
        return s

    def living(self):
        return sorted(self.group_of)

    def part_index_of_group(self, g):
        for i, p in enumerate(self.parts):
            if g in p.gids:
                return i
        raise KeyError(g)

    def part_names(self, i):
        out = []
        for g in self.parts[i].gids:
            out += self.groups[g]
        return sorted(out)

    def _merged(self, i, j):
        A, B = self.parts[i], self.parts[j]
        return Part(A.gids + B.gids, A.cls + B.cls, np.logical_and.outer(A.T, B.T))

    def _update(self, part, a, b):
        ga, gb = self.group_of[a], self.group_of[b]
        gids, T, q = part.gids, part.T, self.q
        n_ax = len(gids)
        newY = [c for c in (MEVEN, MODD) if c in realizable(q)]
        if ga != gb:
            ia, ib = gids.index(ga), gids.index(gb)
            ma, mb = len(self.groups[ga]) - 1, len(self.groups[gb]) - 1
            others = [k for k in range(n_ax) if k not in (ia, ib)]
            Tm = np.moveaxis(T, [ia, ib], [n_ax - 2, n_ax - 1])
            cls_a, cls_b = part.cls[ia], part.cls[ib]
            ra_list = realizable(ma) if ma > 0 else [None]
            rb_list = realizable(mb) if mb > 0 else [None]
            out = np.zeros(Tm.shape[:-2] + ((len(ra_list),) if ma > 0 else ()) +
                           ((len(rb_list),) if mb > 0 else ()) + (len(newY),), dtype=bool)
            for iy, Y in enumerate(newY):
                c = (1 + (0 if Y == MEVEN else 1)) % 2
                fill = [(pa, pb) for pa in (0, 1) for pb in (0, 1) if (pa + pb) % 2 == c]
                for ira, ra in enumerate(ra_list):
                    for irb, rb in enumerate(rb_list):
                        acc = None
                        for pa, pb in fill:
                            ca = f1(pa, ra, ma)
                            cb = f1(pb, rb, mb)
                            v = take_class2(Tm, cls_a, cls_b, ca, cb)
                            acc = v if acc is None else (acc & v)
                        idx = (Ellipsis,) + ((ira,) if ma > 0 else ()) + ((irb,) if mb > 0 else ()) + (iy,)
                        out[idx] = acc
            new_gids = [gids[k] for k in others] + ([ga] if ma > 0 else []) + ([gb] if mb > 0 else []) + ["NEW"]
            new_cls = [part.cls[k] for k in others] + ([ra_list] if ma > 0 else []) + ([rb_list] if mb > 0 else []) + [newY]
            return prune(Part(new_gids, new_cls, out))
        ig = gids.index(ga)
        m = len(self.groups[ga]) - 2
        others = [k for k in range(n_ax) if k != ig]
        Tm = np.moveaxis(T, ig, n_ax - 1)
        cls_g = part.cls[ig]
        r_list = realizable(m) if m > 0 else [None]
        out = np.zeros(Tm.shape[:-1] + ((len(r_list),) if m > 0 else ()) + (len(newY),), dtype=bool)
        for iy, Y in enumerate(newY):
            c = (1 + (0 if Y == MEVEN else 1)) % 2
            fill = [(pa, pb) for pa in (0, 1) for pb in (0, 1) if (pa + pb) % 2 == c]
            for ir, r in enumerate(r_list):
                acc = None
                for pa, pb in fill:
                    cg = f2(pa, pb, r, m) if m > 0 else f1(pa, ZERO if pb == 0 else ONE, 1)
                    v = take_class(Tm, cls_g, cg)
                    acc = v if acc is None else (acc & v)
                idx = (Ellipsis,) + ((ir,) if m > 0 else ()) + (iy,)
                out[idx] = acc
        new_gids = [gids[k] for k in others] + ([ga] if m > 0 else []) + ["NEW"]
        new_cls = [part.cls[k] for k in others] + ([r_list] if m > 0 else []) + [newY]
        return prune(Part(new_gids, new_cls, out))

    def legal_groups(self, ga, gb):
        """Legality by the definition: some word is missing afterwards."""
        a = self.groups[ga][0]
        b = self.groups[gb][1] if ga == gb else self.groups[gb][0]
        ia, ib = self.part_index_of_group(ga), self.part_index_of_group(gb)
        part = self.parts[ia] if ia == ib else self._merged(ia, ib)
        return bool(self._update(part, a, b).T.any())

    def pay(self, a, b, check=True):
        assert a != b and a in self.group_of and b in self.group_of, (a, b)
        ga, gb = self.group_of[a], self.group_of[b]
        ia, ib = self.part_index_of_group(ga), self.part_index_of_group(gb)
        part = self.parts[ia] if ia == ib else self._merged(ia, ib)
        newp = self._update(part, a, b)
        if not newp.T.any():
            return False, None
        self.npay += 1
        g_new = self.npay
        fresh = list(range(self.next_name, self.next_name + self.q))
        self.next_name += self.q
        newp.gids = [g_new if g == "NEW" else g for g in newp.gids]
        for nm in (a, b):
            g = self.group_of.pop(nm)
            self.groups[g].remove(nm)
        for g in (ga, gb):
            if g in self.groups and not self.groups[g]:
                del self.groups[g]
        self.groups[g_new] = list(fresh)
        for nm in fresh:
            self.group_of[nm] = g_new
        self.birth_payers[g_new] = (a, b, ga, gb)
        rest = [p for k, p in enumerate(self.parts) if k not in (ia, ib)]
        self.parts = rest + decompose(newp)
        if check:
            self.check_erasures()
        self.log.append((a, b))
        return True, fresh

    def check_erasures(self):
        """Full one-letter erasures: no two missing words differ at one name."""
        for p in self.parts:
            for k, g in enumerate(p.gids):
                m = len(self.groups[g]) - 1
                Tm = np.moveaxis(p.T, k, -1)
                for r in (realizable(m) if m > 0 else [None]):
                    c0 = f1(0, r, m)
                    c1 = f1(1, r, m)
                    bad = take_class(Tm, p.cls[k], c0) & take_class(Tm, p.cls[k], c1)
                    assert not bad.any(), ("erasure violated", g)
        return True

    def menu(self):
        legal = {}
        for p in self.parts:
            gs = p.gids
            for i, g in enumerate(gs):
                for h in gs[i:]:
                    if g == h and len(self.groups[g]) < 2:
                        continue
                    legal[(g, h)] = self.legal_groups(g, h)
        deg = {}
        for p in self.parts:
            for g in p.gids:
                d = 0
                for h in p.gids:
                    key = (g, h) if (g, h) in legal else (h, g)
                    if legal.get(key, False):
                        d += len(self.groups[h]) - (1 if h == g else 0)
                for nm in self.groups[g]:
                    deg[nm] = d
        e = sum(1 for nm in deg if deg[nm] > 0)
        return legal, deg, e

    def pair_price(self, a, b, menu=None):
        legal, deg, e = menu if menu is not None else self.menu()
        ga, gb = self.group_of[a], self.group_of[b]
        key = (ga, gb) if (ga, gb) in legal else (gb, ga)
        if not legal.get(key, False):
            return Fraction(0)
        return Fraction(1, e) * (Fraction(1, deg[a]) + Fraction(1, deg[b]))

    def origin_multiplicity(self, a, b):
        ga, gb = self.group_of[a], self.group_of[b]
        if ga == gb:
            n = len(self.groups[ga])
            return n * (n - 1) // 2
        return len(self.groups[ga]) * len(self.groups[gb])

    def part_summary(self):
        out = []
        for i, p in enumerate(self.parts):
            out.append((len(self.part_names(i)), sorted((g, len(self.groups[g])) for g in p.gids)))
        return sorted(out, key=lambda t: (-t[0], t[1]))

    def missing_count(self, i):
        p = self.parts[i]
        sizes = [len(self.groups[g]) for g in p.gids]
        tot = 0
        for row in np.argwhere(p.T):
            c = 1
            for k, ci in enumerate(row):
                c *= class_count(sizes[k], p.cls[k][int(ci)])
            tot += c
        return tot

    def part_relation(self, i):
        """Set of tuples of classes (in gid order sorted) that are missing."""
        p = self.parts[i]
        order = sorted(range(len(p.gids)), key=lambda k: (1, str(p.gids[k])) if isinstance(p.gids[k], str) else (0, p.gids[k]))
        rows = set()
        for row in np.argwhere(p.T):
            rows.add(tuple(p.cls[k][int(row[k])] for k in order))
        return [p.gids[k] for k in order], rows


def _count(T):
    return int(T.sum())


def is_product(T, S):
    m = T.ndim
    Sc = [k for k in range(m) if k not in S]
    if not S or not Sc:
        return True
    return _count(T) == _count(T.any(axis=tuple(Sc))) * _count(T.any(axis=tuple(S)))


def decompose(part):
    """Finest product decomposition of a nonempty part table over whole groups.

    Incremental: add the axes one at a time.  If B_1..B_m is the finest
    decomposition of the projection on the first k axes, then in the
    projection on the first k+1 axes the new axis joins exactly the blocks
    B_i that cannot be split off from the rest (count test), and the other
    B_i stay blocks.  (A block of the larger projection not containing the
    new axis projects to a union of B's that factors, so it is a single B.)"""
    T = part.T
    m = T.ndim
    if m == 1:
        return [part]
    blocks = []
    for x in range(m):
        others = tuple(k for k in range(x + 1, m))
        R = T.any(axis=others) if others else T          # axes 0..x
        total = _count(R)
        keep, join = [], [x]
        for B in blocks:
            rest = [k for k in range(x + 1) if k not in B]
            pB = R.any(axis=tuple(rest))
            pR = R.any(axis=tuple(B))
            if _count(pB) * _count(pR) == total:
                keep.append(B)
            else:
                join += B
        blocks = keep + [sorted(join)]
    out = []
    for B in blocks:
        others = tuple(k for k in range(m) if k not in B)
        TB = T.any(axis=others) if others else T
        out.append(Part([part.gids[k] for k in B], [part.cls[k] for k in B], TB))
    prod = None
    for B, P in zip(blocks, out):
        shape = [1] * m
        for k in B:
            shape[k] = T.shape[k]
        PB = P.T.reshape(shape)
        prod = PB if prod is None else (prod & PB)
    assert np.array_equal(np.broadcast_to(prod, T.shape), T), "decomposition failed"
    return out


def decompose_by_subsets(part):
    """The earlier exact search over unions of pairwise components (kept for
    the cross-check in four_literal.py; exponential in the worst case)."""
    T = part.T
    m = T.ndim
    if m == 1:
        return [part]
    parent = list(range(m))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(m):
        for j in range(i + 1, m):
            if find(i) == find(j):
                continue
            others = tuple(k for k in range(m) if k not in (i, j))
            Pij = T.any(axis=others) if others else T
            if _count(Pij) != _count(Pij.any(axis=1)) * _count(Pij.any(axis=0)):
                parent[find(i)] = find(j)
    comps = {}
    for i in range(m):
        comps.setdefault(find(i), []).append(i)
    comps = list(comps.values())
    blocks = []
    remaining = list(range(len(comps)))
    Tcur, axes_cur = T, list(range(m))
    while remaining:
        first, rest, found = remaining[0], remaining[1:], None
        for size in range(0, len(rest) + 1):
            for extra in combinations(rest, size):
                chosen = [first] + list(extra)
                S_axes = sorted(a for c in chosen for a in comps[c])
                if is_product(Tcur, [axes_cur.index(a) for a in S_axes]):
                    found = chosen
                    break
            if found is not None:
                break
        S_axes = sorted(a for c in found for a in comps[c])
        blocks.append(S_axes)
        S_loc = [axes_cur.index(a) for a in S_axes]
        if len(S_loc) < len(axes_cur):
            Tcur = Tcur.any(axis=tuple(S_loc))
            axes_cur = [a for a in axes_cur if a not in S_axes]
        remaining = [c for c in remaining if c not in found]
    out = []
    for B in blocks:
        others = tuple(k for k in range(m) if k not in B)
        TB = T.any(axis=others) if others else T
        out.append(Part([part.gids[k] for k in B], [part.cls[k] for k in B], TB))
    # verify the product equals T
    prod = None
    for B, P in zip(blocks, out):
        shape = [1] * m
        for k in B:
            shape[k] = T.shape[k]
        PB = P.T.reshape(shape)
        prod = PB if prod is None else (prod & PB)
    assert np.array_equal(np.broadcast_to(prod, T.shape), T), "decomposition failed"
    return out
