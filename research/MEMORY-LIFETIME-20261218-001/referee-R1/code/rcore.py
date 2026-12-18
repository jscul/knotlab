"""Referee R1 of MEMORY-LIFETIME-20261218-001: shared machinery, written by the referee.

Imports only the law, code/words.py, a byte-for-byte copy of COMBINE-AGAIN-20261215-001/words.py
(sha256 d17e5805...3bde, checked at import).  Nothing from the study or any other study is
imported.  Writes nothing.

Contents
  * the written schedule that builds the state at the choice S (seed, 80 payments of the
    preparation, the 16-payment transfer with the across copy), rebuilt here from the records'
    description of it;
  * diagram readings: reachable nodes, word counts, words (small tables only), parity sets of
    blocks;
  * parts: connected sets of the legal-pair graph, with an exact check that the table equals the
    product of its parts (a walk over the diagram, not a count);
  * per part: transposition classes, the exact type form (checked by a count), the parity-part
    test and its canonical form, colour refinement and an exact class-bijection search; a registry
    gives every part an exact renaming-class id;
  * a World that keeps parts in the same order as the study's runs, so that seeds can be regrown.
"""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import hashlib
import sys

HERE = Path(__file__).resolve().parent
_law = HERE / 'words.py'
assert hashlib.sha256(_law.read_bytes()).hexdigest() == \
    'd17e58059390ef66e84b663b400acfd5b34fe0e214272b6002be046229993bde', 'law copy differs'
sys.path.insert(0, str(HERE))
import words as law  # noqa: E402

sys.setrecursionlimit(1_000_000)
ISS = 'UPQR'


def fname(k):
    """First name of the six issued by payment number k (k = 1, 2, ...)."""
    return 9 + 6 * (k - 1)


# ============================================================================ the written schedule
class Schedule:
    def __init__(self, k=1):
        self.k = k
        self.pairs = []

    def pay(self, x, y):
        six = list(range(fname(self.k), fname(self.k) + 6))
        self.pairs.append((x, y))
        self.k += 1
        return six

    def odd_test(self, X):
        # the five-payment test of a six: two doubles, a double of the first new six, the fifth
        # name with that six, then the second new six with the third
        a = self.pay(X[0], X[1])
        b = self.pay(X[2], X[3])
        c = self.pay(a[0], a[1])
        self.pay(X[4], a[2])
        self.pay(b[0], c[0])


def preparation():
    s = Schedule()
    Y = s.pay(1, 2)
    W, V, Sx, T = (s.pay(3 + i, Y[i]) for i in range(4))
    s.odd_test(W)
    six = [(V[0], V[1]), (V[2], V[3])] + [(Sx[i], T[i]) for i in range(4)]
    births = [s.pay(*p) for p in six]
    collect = [(V[4], V[5])]
    for i in range(3):
        a, b = births[2 * i], births[2 * i + 1]
        kids = [s.pay(a[j], b[j]) for j in range(3)]
        for z in kids:
            s.odd_test(z)
        s.pay(a[3], a[4])
        s.pay(b[3], b[4])
        collect.append((a[5], b[5]))
    receivers = [s.pay(*p) for p in collect]
    return s, dict(zip(ISS, receivers))


def transfer(s, receivers):
    """The across copy of each receiver, in the order U, P, Q, R: (x1,x2)->A, (x3,x4)->B,
    (a1,b1)->C, (x5,x6)->D.  Groups: A less a1, B less b1, C, D."""
    groups, outputs = {}, {}
    for X in ISS:
        r = receivers[X]
        A = s.pay(r[0], r[1])
        B = s.pay(r[2], r[3])
        C = s.pay(A[0], B[0])
        D = s.pay(r[4], r[5])
        groups[(X, 'A5')] = A[1:]
        groups[(X, 'B5')] = B[1:]
        groups[(X, 'C')] = C
        groups[(X, 'D')] = D
        outputs[X] = D
    return groups, outputs


def run_schedule(h, k, pairs, check_partners=True):
    for x, y in pairs:
        adj, deg, e, _ = law.menu(h)
        if check_partners:
            assert e == len(adj), 'a living name has no partner'
        assert adj[x] >> y & 1, ('refused', x, y)
        h = law.pay(h, x, y, fname(k))
        assert h
        k += 1
    return h, k


def build_S():
    s, rec = preparation()
    n_prep = len(s.pairs)
    groups, outputs = transfer(s, rec)
    h, k = run_schedule(law.seed(), 1, s.pairs[:n_prep], check_partners=True)
    h, k = run_schedule(h, k, s.pairs[n_prep:], check_partners=True)
    assert k == s.k
    lineage = {x: X for (X, _), g in groups.items() for x in g}
    return dict(h=h, k=k, groups=groups, outputs=outputs, lineage=lineage, receivers=rec,
                n_prep=n_prep, n_transfer=len(s.pairs) - n_prep)


# ============================================================================ diagram readings
def reach(h):
    seen, st = set(), [h]
    while st:
        n = st.pop()
        if n < 2 or n in seen:
            continue
        seen.add(n)
        _, a, b = law.nodes[n]
        st.append(a)
        st.append(b)
    return seen


def bottom_up(h):
    return sorted(reach(h), key=lambda m: law.nodes[m][0])


def count(h):
    memo = {0: 0, 1: 1}
    for n in bottom_up(h):
        _, a, b = law.nodes[n]
        memo[n] = memo[a] + memo[b]
    return memo[h]


def names_of(h):
    out = []
    while h > 1:
        i, a, b = law.nodes[h]
        out.append(i)
        h = a or b
    return out          # descending


def words(h):
    """All missing words of a small table, as dicts name -> bit."""
    out = []

    def rec(n, acc):
        if n == 0:
            return
        if n == 1:
            out.append(dict(acc))
            return
        i, a, b = law.nodes[n]
        acc[i] = 0
        rec(a, acc)
        acc[i] = 1
        rec(b, acc)
        del acc[i]
    rec(h, {})
    return out


def parity_set(h, block):
    """Set of parities of the total over `block` across the missing words of h."""
    blk = set(block)
    memo = {1: frozenset([0])}
    for n in bottom_up(h):
        i, a, b = law.nodes[n]
        s = set()
        if a:
            s |= memo[a]
        if b:
            s |= (memo[b] if i not in blk else frozenset(1 - p for p in memo[b]))
        memo[n] = frozenset(s)
    return memo[h] if h else frozenset()


def parity_vectors(h, blocks):
    """Set of parity vectors (one bit per block) over the missing words of h."""
    where = {}
    for j, b in enumerate(blocks):
        for x in b:
            where[x] = j
    memo = {1: frozenset([0])}
    for n in bottom_up(h):
        i, a, b = law.nodes[n]
        s = set()
        if a:
            s |= memo[a]
        if b:
            f = (1 << where[i]) if i in where else 0
            s |= {v ^ f for v in memo[b]}
        memo[n] = frozenset(s)
    return {tuple((v >> j) & 1 for j in range(len(blocks))) for v in memo[h]}


# ============================================================================ parts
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


def product_check(h, comps, facs):
    """Exact: the table h is the product of the factors (each over its component's names).
    Walks h together with one node of each factor."""
    where = {}
    for j, c in enumerate(comps):
        for x in c:
            where[x] = j
    seen = set()
    st = [(h, tuple(facs))]
    while st:
        n, state = st.pop()
        key = (n, state)
        if key in seen:
            continue
        seen.add(key)
        if any(s == 0 for s in state):
            if n != 0:
                return False
            continue
        if n == 0:
            return False
        if n == 1:
            if any(s != 1 for s in state):
                return False
            continue
        i, a, b = law.nodes[n]
        j = where[i]
        s = state[j]
        if s < 2 or law.nodes[s][0] != i:
            return False
        _, sa, sb = law.nodes[s]
        st.append((a, state[:j] + (sa,) + state[j + 1:]))
        st.append((b, state[:j] + (sb,) + state[j + 1:]))
    return True


def factor(h, check=True):
    comps = components(h)
    if len(comps) == 1:
        return [h]
    w = one_word(h)
    facs = []
    for c in comps:
        marked = tuple(sorted(((x, v) for x, v in w.items() if x not in c), reverse=True))
        facs.append(law.fixes(h, marked))
    if check:
        assert product_check(h, comps, facs), 'the table is not the product of its parts'
    return facs


# ============================================================================ classes, types, renamings
def transposition_classes(f):
    adj, deg, e, _ = law.menu(f)
    reps = []
    for x in names_of(f):
        for r, mem in reps:
            if deg[r] == deg[x] and law.swap(f, r, x):
                mem.append(x)
                break
        else:
            reps.append((x, [x]))
    return sorted((sorted(m) for _, m in reps), key=lambda m: m[0])


def types(f, cls):
    """Set of type vectors: per class 0 all zeros, 1 all ones, 2 mixed even, 3 mixed odd."""
    where = {}
    for j, c in enumerate(cls):
        for x in c:
            where[x] = j
    k = len(cls)
    # state per class: two bits (seen0, seen1) and a parity bit, packed in 3 bits
    memo = {1: frozenset([0])}
    for n in bottom_up(f):
        i, a, b = law.nodes[n]
        sh = 3 * where[i]
        s = set()
        if a:
            s.update(v | (1 << sh) for v in memo[a])
        if b:
            s.update((v | (2 << sh)) ^ (4 << sh) for v in memo[b])
        memo[n] = frozenset(s)
    T = set()
    for v in memo[f]:
        t = []
        for j in range(k):
            q = (v >> (3 * j)) & 7
            s0, s1, p = q & 1, (q >> 1) & 1, (q >> 2) & 1
            t.append(2 + p if (s0 and s1) else (1 if s1 else 0))
        T.add(tuple(t))
    return frozenset(T)


def ways(n, t):
    if t in (0, 1):
        return 1
    return sum(comb(n, w) for w in range(1, n) if w % 2 == t - 2)


def form_count(sizes, T):
    tot = 0
    for v in T:
        p = 1
        for n, t in zip(sizes, v):
            p *= ways(n, t)
        tot += p
    return tot


def type_parity(n, t):
    return {0: 0, 1: n & 1, 2: 0, 3: 1}[t]


_sig = {}


def _code(x):
    if x not in _sig:
        _sig[x] = len(_sig)
    return _sig[x]


def refine(sizes, T):
    k = len(sizes)
    vs = list(T)
    col = []
    for g in range(k):
        h = [0, 0, 0, 0]
        for v in vs:
            h[v[g]] += 1
        col.append(_code(('init', sizes[g], tuple(h))))
    for _ in range(k + 1):
        vsig = [_code(tuple(sorted((col[g], v[g]) for g in range(k)))) for v in vs]
        new = [_code((col[g], tuple(sorted((v[g], s) for v, s in zip(vs, vsig))))) for g in range(k)]
        stable = len(set(new)) == len(set(col))
        col = new
        if stable:
            break
    return col


class Part:
    __slots__ = ('f', 'cls', 'sizes', 'T', 'names', 'n', 'words', 'parity', 'col', 'inv')

    def __init__(self, f):
        self.f = f
        self.cls = transposition_classes(f)
        self.sizes = [len(c) for c in self.cls]
        self.T = types(f, self.cls)
        self.names = frozenset(x for c in self.cls for x in c)
        self.n = len(self.names)
        self.words = count(f)
        assert form_count(self.sizes, self.T) == self.words, 'type form not exact'
        self.parity = parity_form(self)
        if self.parity is not None:
            self.col = None
            self.inv = ('P',) + self.parity
        else:
            self.col = refine(self.sizes, self.T)
            self.inv = ('G', tuple(sorted(self.sizes)), len(self.T), tuple(sorted(self.col)))


def parity_form(P):
    """(sorted sizes of the mixed classes, number of free names, total parity c) when the part is
    a parity part (every class of two or more names mixed, single names free, total parity fixed;
    free single names may form one class), else None.  Exact: the words lie in the candidate set
    and the counts agree."""
    tot = set()
    for v in P.T:
        tot.add(sum(type_parity(n, t) for n, t in zip(P.sizes, v)) & 1)
    if len(tot) != 1:
        return None
    c = tot.pop()
    free = [g for g, n in enumerate(P.sizes) if n == 1 or any(v[g] < 2 for v in P.T)]
    ev, od = 1, 0
    for g, n in enumerate(P.sizes):
        if g in free:
            e1 = o1 = 2 ** (n - 1)
        else:
            e1 = sum(comb(n, w) for w in range(2, n, 2))
            o1 = sum(comb(n, w) for w in range(1, n, 2))
        ev, od = ev * e1 + od * o1, ev * o1 + od * e1
    if (od if c else ev) != P.words:
        return None
    mixed = tuple(sorted(n for g, n in enumerate(P.sizes) if g not in free))
    nfree = sum(P.sizes[g] for g in free)
    return (mixed, nfree, c)


def class_bijection(A, B):
    """A size-keeping bijection of classes carrying A.T onto B.T, or None (exact search)."""
    if A.inv != B.inv:
        return None
    k = len(A.sizes)
    order = sorted(range(k), key=lambda g: (sum(1 for t in range(k) if B.col[t] == A.col[g]), g))
    va, vb = list(A.T), B.T

    def proj(vs, idx):
        return {tuple(v[i] for i in idx) for v in vs}
    found = []

    def rec(j, phi, used):
        if found:
            return
        if j == k:
            img = set()
            for v in va:
                w = [0] * k
                for g in range(k):
                    w[phi[g]] = v[g]
                img.add(tuple(w))
            if img == set(vb):
                found.append(dict(phi))
            return
        g = order[j]
        dom = order[:j + 1]
        for t in range(k):
            if t in used or B.col[t] != A.col[g] or B.sizes[t] != A.sizes[g]:
                continue
            phi[g] = t
            if proj(va, dom) == proj(vb, [phi[d] for d in dom]):
                rec(j + 1, phi, used | {t})
            del phi[g]
    rec(0, {}, frozenset())
    return found[0] if found else None


class Registry:
    """Exact renaming-class ids of parts: parity parts by their canonical form, other parts by an
    exact class-bijection search among parts with the same invariant."""

    def __init__(self):
        self.by_node = {}
        self.reps = {}
        self.parts = {}
        self.isos = 0

    def part(self, f):
        if f not in self.parts:
            self.parts[f] = Part(f)
        return self.parts[f]

    def cid(self, f):
        if f in self.by_node:
            return self.by_node[f]
        P = self.part(f)
        if P.parity is not None:
            key = P.inv
        else:
            lst = self.reps.setdefault(P.inv, [])
            key = None
            for j, R in enumerate(lst):
                self.isos += 1
                if class_bijection(P, R) is not None:
                    key = P.inv + (j,)
                    break
            if key is None:
                lst.append(P)
                key = P.inv + (len(lst) - 1,)
        self.by_node[f] = key
        return key


# ============================================================================ a world of parts
class World:
    """Parts in the order the study's runs keep them (components sorted by least name, a paid part
    replaced in place by its own parts sorted by least name); names within a part in descending
    order; partners ascending.  `lin` maps descendant names to U, P, Q, R (a new six with its
    second payer), and `grp` maps descendant names to their natural group."""

    def __init__(self, parts, k, lin, grp, gnext):
        self.parts = list(parts)
        self.k = k
        self.lin = dict(lin)
        self.grp = dict(grp)
        self.gnext = gnext
        self._m = [None] * len(self.parts)

    def menu(self, i):
        if self._m[i] is None:
            self._m[i] = law.menu(self.parts[i])
        return self._m[i]

    def eligible(self):
        return sum(self.menu(i)[2] for i in range(len(self.parts)))

    def where(self, x):
        for i in range(len(self.parts)):
            if x in self.menu(i)[0]:
                return i
        return None

    def chance(self, x, y):
        i = self.where(x)
        adj, deg, _, _ = self.menu(i)
        if y not in adj or not (adj[x] >> y & 1):
            return F(0)
        return (F(1, deg[x]) + F(1, deg[y])) / self.eligible()

    def pay(self, x, y, check=True):
        i = self.where(x)
        adj = self.menu(i)[0]
        if y not in adj or not (adj[x] >> y & 1):
            return None
        z0 = fname(self.k)
        g = law.pay(self.parts[i], x, y, z0)
        assert g
        new = factor(g, check)
        w = World(self.parts[:i] + new + self.parts[i + 1:], self.k + 1, self.lin, self.grp, self.gnext)
        w._m = self._m[:i] + [None] * len(new) + self._m[i + 1:]
        if x in self.lin:
            for z in range(z0, z0 + 6):
                w.lin[z] = self.lin[y]
                w.grp[z] = self.gnext
            w.gnext += 1
            for v in (x, y):
                w.lin.pop(v, None)
                w.grp.pop(v, None)
        return w

    def desc_parts(self):
        return [i for i in range(len(self.parts)) if next(iter(self.menu(i)[0])) in self.lin]


def world_S(check=True):
    s = build_S()
    parts = factor(s['h'], check)
    grp = {}
    for j, (key, g) in enumerate(sorted(s['groups'].items())):
        for x in g:
            grp[x] = j
    w = World(parts, s['k'], s['lineage'], grp, 1000)
    return w, s


def output_reading(w, six):
    """'spent' if a name of the six is no longer living, else 'pays' when its part admits an odd
    word on the six, 'refused' when it does not."""
    i = w.where(six[0])
    if i is None or not set(six) <= set(w.menu(i)[0]):
        return 'spent'
    return 'pays' if 1 in parity_set(w.parts[i], six) else 'refused'
