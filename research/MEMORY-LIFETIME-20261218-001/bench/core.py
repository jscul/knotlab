"""MEMORY-LIFETIME-20261218-001: shared machinery (writes nothing).

The law is bench/words.py, a byte-for-byte copy of COMBINE-AGAIN-20261215-001/words.py (sha256
d17e5805...3bde); bench/state.py is a byte-for-byte copy of DRAWN-CHOICE-20261218-001/bench/state.py
(sha256 7940cba2...1525), which rebuilds the state at the choice S from the seed.  Nothing from any
other study is imported; FOUR-RECEIVERS entrance_check.py is never imported or run.

What this module adds:
  * a state is held as a list of FACTORS, one diagram per part (connected set of the legal-pair
    graph), checked to multiply back to the whole table by an exact word count.  A payment acts on
    one factor (both payers lie in one part); the other factors are untouched, so the exterior's
    304 names are carried exactly without being re-built at every payment.
  * the transposition classes of a factor (names x, y with (x y) carrying the table onto itself,
    by law.swap), and the factor's TYPE FORM: each class word is read by its type
        0 = all zeros, 1 = all ones, 2 = mixed with even weight, 3 = mixed with odd weight,
    and the set T of type vectors that occur.  The form is exact when the number of missing words
    equals the sum over T of the product of class counts (checked every time it is used).
  * a renaming test: two tables are renamings of each other exactly when their parts can be paired
    with each pair isomorphic; a part isomorphism is a size-keeping bijection of transposition
    classes carrying T onto T (valid because every renaming carries transposition classes onto
    transposition classes, and the form is exact).
"""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import hashlib
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import state as S  # noqa: E402

law = S.law
sys.setrecursionlimit(200000)
ISS = 'UPQR'
KINDS = ('A5', 'B5', 'C', 'D')


def first_name(k):
    return 9 + 6 * (k - 1)


# ----------------------------------------------------------------------------- diagram readings
def reach(h):
    seen, st = set(), [h]
    while st:
        n = st.pop()
        if n in seen or n < 2:
            continue
        seen.add(n)
        _, a, b = law.nodes[n]
        st.append(a)
        st.append(b)
    return seen


def count(h):
    memo = {0: 0, 1: 1}
    for n in sorted(reach(h), key=lambda m: law.nodes[m][0]):
        _, a, b = law.nodes[n]
        memo[n] = memo[a] + memo[b]
    return memo[h]


def one_word(h):
    w = {}
    while h > 1:
        i, a, b = law.nodes[h]
        if a:
            w[i] = 0
            h = a
        else:
            w[i] = 1
            h = b
    return w


def restrict(h, assignment):
    """Cofactor: fix the names in `assignment` (dict name -> bit)."""
    return law.fixes(h, tuple(sorted(assignment.items(), reverse=True)))


def components(h):
    adj = law.menu(h)[0]
    left, out = set(adj), []
    while left:
        x = min(left)
        comp, st = {x}, [x]
        while st:
            y = st.pop()
            for z in law.positions(adj[y]):
                if z not in comp:
                    comp.add(z)
                    st.append(z)
        out.append(frozenset(comp))
        left -= comp
    return sorted(out, key=min)


def factorize(h):
    """Split a table into one diagram per part; check the product by an exact count."""
    comps = components(h)
    if len(comps) == 1:
        return [h]
    w = one_word(h)
    facs = []
    for c in comps:
        facs.append(restrict(h, {x: v for x, v in w.items() if x not in c}))
    tot = 1
    for f in facs:
        tot *= count(f)
    assert tot == count(h), 'the parts do not multiply back to the table'
    return facs


# ----------------------------------------------------------------------------- classes and types
def classes(f):
    """Transposition classes of a factor, by law.swap against one representative per class
    (names of different degree are never swapped)."""
    adj, deg, e, _ = law.menu(f)
    names = sorted(adj, reverse=True)
    reps = []   # (rep, members)
    for x in names:
        for r, mem in reps:
            if deg[r] == deg[x] and law.swap(f, r, x):
                mem.append(x)
                break
        else:
            reps.append((x, [x]))
    return sorted((sorted(m) for _, m in reps), key=lambda m: m[0])


def type_set(f, cls):
    """Set of type vectors (one type per class) over all missing words of factor f."""
    where = {}
    for ci, c in enumerate(cls):
        for x in c:
            where[x] = ci
    k = len(cls)
    # per class 3 bits: has0 (1), has1 (2), parity (4)
    memo = {1: frozenset([0])}
    for n in sorted(reach(f), key=lambda m: law.nodes[m][0]):
        i, a, b = law.nodes[n]
        sh = 3 * where[i]
        out = set()
        if a:
            for s in memo[a]:
                out.add(s | (1 << sh))
        if b:
            for s in memo[b]:
                out.add((s | (2 << sh)) ^ (4 << sh))
        memo[n] = frozenset(out)
    T = set()
    for s in memo[f]:
        t = []
        for ci in range(k):
            v = (s >> (3 * ci)) & 7
            h0, h1, p = v & 1, (v >> 1) & 1, (v >> 2) & 1
            t.append(2 + p if (h0 and h1) else (1 if h1 else 0))
        T.add(tuple(t))
    return T


def type_set_block(f, block):
    """Set of types of one block of names over all missing words of f (other names ignored)."""
    inb = set(block)
    memo = {1: frozenset([0])}
    for n in sorted(reach(f), key=lambda m: law.nodes[m][0]):
        i, a, b = law.nodes[n]
        out = set()
        if i in inb:
            if a:
                out.update(s | 1 for s in memo[a])
            if b:
                out.update((s | 2) ^ 4 for s in memo[b])
        else:
            if a:
                out.update(memo[a])
            if b:
                out.update(memo[b])
        memo[n] = frozenset(out)
    T = set()
    for v in memo[f]:
        h0, h1, p = v & 1, (v >> 1) & 1, (v >> 2) & 1
        T.add(2 + p if (h0 and h1) else (1 if h1 else 0))
    return T


def class_count(n, t):
    if t == 0 or t == 1:
        return 1
    return sum(comb(n, w) for w in range(1, n) if w % 2 == t - 2)


def form_count(sizes, T):
    tot = 0
    for t in T:
        p = 1
        for n, ti in zip(sizes, t):
            p *= class_count(n, ti)
        tot += p
    return tot


class Part:
    """One factor with its classes and exact type form."""
    __slots__ = ('f', 'cls', 'sizes', 'T', 'names', 'n', 'key', 'words')

    def __init__(self, f, check=True):
        self.f = f
        self.cls = classes(f)
        self.sizes = [len(c) for c in self.cls]
        self.T = frozenset(type_set(f, self.cls))
        self.names = frozenset(x for c in self.cls for x in c)
        self.n = len(self.names)
        self.words = count(f)
        if check:
            assert form_count(self.sizes, self.T) == self.words, 'type form not exact'
        self.key = canon_key(self.sizes, self.T)

    def summary(self):
        return dict(n=self.n, sizes=sorted(self.sizes), types=len(self.T), key=self.key[:12])


# ----------------------------------------------------------------------------- invariants and isomorphism
def _h(x):
    return hashlib.sha1(repr(x).encode()).hexdigest()[:16]


def colours(sizes, T, rounds=4):
    k = len(sizes)
    vecs = list(T)
    col = []
    for g in range(k):
        hist = [0, 0, 0, 0]
        for v in vecs:
            hist[v[g]] += 1
        col.append(_h(('c', sizes[g], tuple(hist))))
    for _ in range(rounds):
        vcol = [_h(tuple(sorted((col[g], v[g]) for g in range(k)))) for v in vecs]
        new = []
        for g in range(k):
            new.append(_h((col[g], tuple(sorted((v[g], vc) for v, vc in zip(vecs, vcol))))))
        if len(set(new)) == len(set(col)):
            col = new
            break
        col = new
    return col


def canon_key(sizes, T):
    col = colours(sizes, T)
    return _h((tuple(sorted(sizes)), len(T), tuple(sorted(col))))


def part_iso(A, B):
    """A size-keeping bijection phi of classes with {v o phi^-1 : v in A.T} = B.T, or None."""
    if A.key != B.key or sorted(A.sizes) != sorted(B.sizes) or len(A.T) != len(B.T):
        return None
    ca, cb = colours(A.sizes, A.T), colours(B.sizes, B.T)
    k = len(A.sizes)
    va, vb = list(A.T), B.T
    order = sorted(range(k), key=lambda g: sum(cb[t] == ca[g] for t in range(k)))
    found = []

    def proj(vs, idx):
        return {tuple(v[i] for i in idx) for v in vs}

    def rec(j, phi):
        if found:
            return
        if j == k:
            img = set()
            for v in va:
                w = [0] * k
                for g in range(k):
                    w[phi[g]] = v[g]
                img.add(tuple(w))
            if img == vb:
                found.append(dict(phi))
            return
        g = order[j]
        dom = [order[i] for i in range(j + 1)]
        used = set(phi.values())
        for t in range(k):
            if t in used or cb[t] != ca[g] or B.sizes[t] != A.sizes[g]:
                continue
            phi[g] = t
            if proj(va, dom) == proj(vb, [phi[d] for d in dom]):
                rec(j + 1, phi)
            del phi[g]
    rec(0, {})
    return found[0] if found else None


def state_key(parts):
    return _h(tuple(sorted(p.key for p in parts)))


def renamings(parts1, parts2):
    """True when the two tables (lists of Parts) are renamings of each other."""
    if state_key(parts1) != state_key(parts2):
        return False
    left = list(parts2)
    for a in sorted(parts1, key=lambda p: p.key):
        for j, b in enumerate(left):
            if b.key == a.key and part_iso(a, b) is not None:
                del left[j]
                break
        else:
            return False
    return True


# ----------------------------------------------------------------------------- pure parity parts
def pure_parity(P):
    """Every class of two or more names mixed, single names free, and the total parity fixed:
    the part is then fixed up to renaming by its class sizes and that constant.  Returns the
    constant, else None."""
    c = total_parity(P)
    if c is None:
        return None
    opts = 1
    two = False
    for n in P.sizes:
        if n == 2:
            continue
        opts *= 2
        two = True
    for t in P.T:
        for n, ti in zip(P.sizes, t):
            if n >= 2 and ti < 2:
                return None
    need = opts // 2 if two else 1
    return c if len(P.T) == need else None


def total_parity(P):
    """The parity of the total weight over the part, when it is the same on every missing word."""
    par = set()
    for t in P.T:
        tot = 0
        for n, ti in zip(P.sizes, t):
            if ti == 0:
                p = 0
            elif ti == 1:
                p = n & 1
            else:
                p = ti - 2
            tot ^= p
        par.add(tot)
    return par.pop() if len(par) == 1 else None


# ----------------------------------------------------------------------------- the state at the choice
def state_S():
    st = S.state_at_the_choice(1)
    cp = st['copies']
    groups = {(X, KINDS[j]): list(g) for X in ISS for j, g in enumerate(cp[X]['groups'])}
    lineage = {x: X for (X, _), g in groups.items() for x in g}
    return dict(h=st['h'], k=st['k'], groups=groups, outputs={X: list(cp[X]['D']) for X in ISS},
                lineage=lineage)


class World:
    """A state as factors, with the next birth number and the lineage of every descendant name
    (a new six is counted with its second payer's lineage; exterior names have lineage 'X')."""

    def __init__(self, factors, k, lineage, hist=None):
        self.factors = list(factors)
        self.k = k
        self.lineage = dict(lineage)
        self.hist = list(hist or [])
        self._menus = None

    def copy(self):
        return World(self.factors, self.k, self.lineage, self.hist)

    def menus(self):
        if self._menus is None:
            self._menus = [law.menu(f) for f in self.factors]
        return self._menus

    def eligible(self):
        return sum(m[2] for m in self.menus())

    def living(self):
        return sum(len(m[0]) for m in self.menus())

    def factor_of(self, x):
        for i, m in enumerate(self.menus()):
            if x in m[0]:
                return i
        raise KeyError(x)

    def chance(self, x, y):
        i = self.factor_of(x)
        adj, deg, e, _ = self.menus()[i]
        if not (adj[x] >> y & 1):
            return F(0)
        return (F(1, deg[x]) + F(1, deg[y])) / self.eligible()

    def pay(self, x, y):
        """Pay x (first) with y (second).  Returns the new World (self unchanged) or None."""
        i = self.factor_of(x)
        f = self.factors[i]
        adj = self.menus()[i][0]
        assert y in adj, 'payers in different parts'
        first = first_name(self.k)
        g = law.pay(f, x, y, first)
        assert bool(g) == bool(adj[x] >> y & 1)
        if not g:
            return None
        new = factorize(g)
        lin = dict(self.lineage)
        for z in range(first, first + 6):
            lin[z] = lin.get(y, 'X')
        lin.pop(x, None)
        lin.pop(y, None)
        w = World(self.factors[:i] + new + self.factors[i + 1:], self.k + 1, lin, self.hist + [(x, y)])
        return w


def world_S():
    s = state_S()
    facs = factorize(s['h'])
    return World(facs, s['k'], s['lineage']), s


def lineage_lists(w):
    """Lists of (sigma_U, sigma_P, sigma_Q, sigma_R): the parities of the totals over each lineage's
    living names, over every missing word (the exterior ignored).  Computed factor by factor and
    combined (the factors are independent)."""
    sets = []
    for f in w.factors:
        names = set(law.menu(f)[0])
        blocks = [[x for x in names if w.lineage.get(x) == X] for X in ISS]
        if not any(blocks):
            continue
        pv = S.parity_projection(f, blocks)
        sets.append(pv)
    out = {(0, 0, 0, 0)}
    for pv in sets:
        out = {tuple(a ^ b for a, b in zip(u, v)) for u in out for v in pv}
    return sorted(''.join(map(str, v)) for v in out)
