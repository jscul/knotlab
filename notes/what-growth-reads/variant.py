"""The eight-name law with a holder cap, copied from THIRD-KNOT-20261218-001/bench/variant.py for the replay of the
draft 'What Growth Reads of Its History'.  The only change: the knot rule is set by set_rule(W) (which empties the
diagram store and every cache) instead of the environment variable KNOT_W.

A name stays available until it has CAP holders (CAP = 2 is the law, CAP = 3 the variant of THIRD-KNOT).  Generalises
COMBINE-AGAIN-20261215-001/words.py.  A diagram stores the MISSING words over the available names, tested in
descending order (fresh names on top).  Changes from words.py:
  * diagrams are reduced ordered diagrams in which a name may be skipped (a skipped name means two missing words that
    differ in that one letter, which the law never has and the variant has from its first birth);
  * a birth on (x, y) adds a holder to each; a name is projected out (spent) when it reaches CAP holders;
  * the new table for fresh count w:
        both spent    rows[w] = AND over (a, b) with w+a+b in W of H|ab          (words.py's pay)
        one spent (y) rows[w] = (x = a) -> AND over b with w+a+b in W of H|ab
        none spent    rows[w] = H with each (a, b)-cofactor replaced by TRUE when w+a+b is not in W
  * the menu (legality L1, the law's reading): x, y may meet when two missing words differ exactly at x and y; computed
    in one pass over the diagram, with skipped names handled exactly.
"""
import os
from functools import cache
from itertools import product

W = frozenset({0, 1, 3, 5, 7, 8})

nodes = [(0, 0, 0), (0, 1, 1)]
_unique = {}


def node(i, a, b):
    if a == b:
        return a
    key = (i, a, b)
    r = _unique.get(key)
    if r is None:
        assert nodes[a][0] < i and nodes[b][0] < i
        nodes.append(key)
        r = len(nodes) - 1
        _unique[key] = r
    return r


def var(n):
    return nodes[n][0]


def cof(n, k):
    """Cofactors of n at name k (n does not test any name above k)."""
    i, a, b = nodes[n]
    if i == k:
        return a, b
    assert i < k
    return n, n


@cache
def AND(a, b):
    if a == b:
        return a
    if not a or not b:
        return 0
    if a == 1:
        return b
    if b == 1:
        return a
    if a > b:
        return AND(b, a)
    k = max(var(a), var(b))
    a0, a1 = cof(a, k)
    b0, b1 = cof(b, k)
    return node(k, AND(a0, b0), AND(a1, b1))


@cache
def OR(a, b):
    if a == b:
        return a
    if a == 1 or b == 1:
        return 1
    if not a:
        return b
    if not b:
        return a
    if a > b:
        return OR(b, a)
    k = max(var(a), var(b))
    a0, a1 = cof(a, k)
    b0, b1 = cof(b, k)
    return node(k, OR(a0, b0), OR(a1, b1))


@cache
def fixes(root, marked):
    """Restrict root to the letters in marked, a tuple of (name, bit) in descending order of name."""
    if not marked or root < 2:
        return root
    i, a, b = nodes[root]
    (j, v), *rest = marked
    if i < j:
        return fixes(root, tuple(rest))
    if i == j:
        return fixes(b if v else a, tuple(rest))
    return node(i, fixes(a, marked), fixes(b, marked))


def cofactors(h, x, y):
    return {bits: fixes(h, tuple(sorted(zip((x, y), bits), reverse=True))) for bits in product(range(2), repeat=2)}


@cache
def insert(x, lo, hi):
    """The function (x ? hi : lo), where lo and hi do not test x."""
    if lo == hi:
        return lo
    i = max(var(lo), var(hi))
    if i < x:
        return node(x, lo, hi)
    assert i != x
    l0, l1 = cof(lo, i)
    h0, h1 = cof(hi, i)
    return node(i, insert(x, l0, h0), insert(x, l1, h1))


def place(roots, top):
    # Add a word of length len(roots)-1 by its actual number of ones.
    if len(roots) == 1:
        return roots[0]
    return node(top, place(roots[:-1], top - 1), place(roots[1:], top - 1))


def seed():
    return place(tuple(int(i not in W) for i in range(9)), 8)


def AND_all(xs):
    t = 1
    for v in xs:
        t = AND(t, v)
    return t


@cache
def pay(h, x, y, first, sx, sy):
    """New missing table after a birth on available x, y with fresh names first..first+5; sx/sy: x/y become spent."""
    z = cofactors(h, x, y)
    rows = []
    for w in range(7):
        if sx and sy:
            c = [v for bits, v in z.items() if w + sum(bits) in W]
            assert c, 'a knot rule always allows some completion'
            t = AND_all(c)
        elif sy:                       # x kept, y spent
            part = [AND_all([z[a, b] for b in (0, 1) if w + a + b in W]) for a in (0, 1)]
            t = insert(x, part[0], part[1])
        elif sx:                       # y kept, x spent
            part = [AND_all([z[a, b] for a in (0, 1) if w + a + b in W]) for b in (0, 1)]
            t = insert(y, part[0], part[1])
        else:
            q = {bits: (v if w + sum(bits) in W else 1) for bits, v in z.items()}
            if x > y:
                f0 = insert(y, q[0, 0], q[0, 1]); f1 = insert(y, q[1, 0], q[1, 1])
                t = insert(x, f0, f1)
            else:
                f0 = insert(x, q[0, 0], q[1, 0]); f1 = insert(x, q[0, 1], q[1, 1])
                t = insert(y, f0, f1)
        rows.append(t)
    return place(tuple(rows), first + 5)


# ---------------------------------------------------------------------------------------------------------------------
# the menu (L1) and one-letter differences
# ---------------------------------------------------------------------------------------------------------------------

def span(lo, hi):
    """Bit mask of positions j with lo < j < hi (raw positions; intersect with the live mask before use)."""
    if hi <= lo + 1:
        return 0
    return ((1 << hi) - 1) ^ ((1 << (lo + 1)) - 1)


@cache
def common(a, b):
    if not a or not b:
        return False
    if a == b or a == 1 or b == 1:
        return True
    if a > b:
        return common(b, a)
    k = max(var(a), var(b))
    a0, a1 = cof(a, k)
    b0, b1 = cof(b, k)
    return common(a0, b0) or common(a1, b1)


def D(a, b, L):
    """Raw positions j < L such that a word of a and a word of b (both read on names below L) differ exactly at j."""
    if not a or not b:
        return 0
    k = max(var(a), var(b))
    return (span(k, L) if common(a, b) else 0) | G(a, b)


@cache
def G(a, b):
    """D(a, b, .) restricted to positions at or below the top name k of a, b."""
    if a > b:
        return G(b, a)
    k = max(var(a), var(b))
    if k == 0:
        return 0
    a0, a1 = cof(a, k)
    b0, b1 = cof(b, k)
    here = (1 << k) if (common(a0, b1) or common(a1, b0)) else 0
    return here | D(a0, b0, k) | D(a1, b1, k)


def positions(n):
    while n:
        low = n & -n
        yield low.bit_length() - 1
        n -= low


def menu(root, live):
    """adj[x] = bit mask of legal partners of x; single = mask of names where two missing words differ in that letter."""
    live = sorted(live)
    lmask = 0
    for v in live:
        lmask |= 1 << v
    adj = {v: 0 for v in live}
    single = 0
    if not root:
        return adj, single
    top = live[-1] + 1
    order = [root]
    seen = {root}
    i = 0
    while i < len(order):
        h = order[i]; i += 1
        if h < 2:
            continue
        _, a, b = nodes[h]
        for c in (a, b):
            if c and c not in seen:
                seen.add(c); order.append(c)
    # ctx[h] = the largest name of a parent of h (top for the root); parents come first in decreasing order of name
    ctx = {root: top}
    for h in sorted(seen, key=lambda n: -var(n)):
        if h < 2:
            continue
        k, a, b = nodes[h]
        for c in (a, b):
            if c and ctx.get(c, -1) < k:
                ctx[c] = k
    for h in seen:
        k = var(h)
        if h >= 2:
            _, a, b = nodes[h]
            adj[k] |= D(a, b, k) & lmask
            if common(a, b):
                single |= 1 << k
        # names skipped above h: h does not test them
        sk = span(k, ctx[h]) & lmask
        if sk:
            single |= sk
            gh = G(h, h) if h >= 2 else 0
            for x in positions(sk):
                adj[x] |= (span(k, x) | gh) & lmask
    for x in live:                       # ascending: adj[x] still holds only lower names here
        for j in positions(adj[x]):
            assert j < x, (j, x)
            adj[j] |= 1 << x
    return adj, single


def count_words(root, live):
    """Number of missing words over the live names."""
    import bisect
    live = sorted(live)

    def below(k):            # number of live names < k
        return bisect.bisect_left(live, k)

    memo = {0: 0, 1: 1}

    def cnt(n):              # assignments of the live names <= var(n)
        if n in memo:
            return memo[n]
        k, a, b = nodes[n]
        bk = below(k)
        ca = cnt(a) << (bk - below(var(a)) - (1 if var(a) else 0))
        cb = cnt(b) << (bk - below(var(b)) - (1 if var(b) else 0))
        memo[n] = ca + cb
        return memo[n]

    if not root:
        return 0
    k = var(root)
    return cnt(root) << (len(live) - below(k) - (1 if k else 0))


def forall(h, v):
    return AND(fixes(h, ((v, 0),)), fixes(h, ((v, 1),)))


def issue(x):
    return 0 if x <= 8 else (x - 9) // 6 + 1


class State:
    """A history under the holder cap: its table, live names and holders."""

    def __init__(self, cap=3):
        self.cap = cap
        self.h = seed()
        self.live = set(range(1, 9))
        self.holders = {v: [0] for v in range(1, 9)}
        self.births = 0
        self.pairs = []

    def copy(self):
        s = State.__new__(State)
        s.cap = self.cap; s.h = self.h; s.live = set(self.live)
        s.holders = {k: list(v) for k, v in self.holders.items()}
        s.births = self.births; s.pairs = list(self.pairs)
        return s

    def birth(self, x, y):
        assert x != y and x in self.live and y in self.live
        k = self.births + 1
        first = 9 + 6 * (k - 1)
        sx = len(self.holders[x]) + 1 >= self.cap
        sy = len(self.holders[y]) + 1 >= self.cap
        self.h = pay(self.h, x, y, first, sx, sy)
        self.holders[x].append(k); self.holders[y].append(k)
        if sx:
            self.live.discard(x)
        if sy:
            self.live.discard(y)
        for f in range(first, first + 6):
            self.live.add(f); self.holders[f] = [k]
        self.births = k
        self.pairs.append((x, y))
        return self

    def menu(self):
        return menu(self.h, self.live)

    def spent(self):
        return {v: hs for v, hs in self.holders.items() if v not in self.live}


def reset():
    """Empty the diagram store and every cache (node ids restart; use only with content hashes across resets)."""
    del nodes[2:]
    _unique.clear()
    for f in (AND, OR, fixes, insert, pay, common, G):
        f.cache_clear()


def content_hash(root, memo):
    """A hash of the function a diagram stores, equal for equal functions across resets of the store."""
    import hashlib
    if root < 2:
        return bytes([root]) * 16
    if root in memo:
        return memo[root]
    i, a, b = nodes[root]
    h = hashlib.blake2b(i.to_bytes(4, 'little') + content_hash(a, memo) + content_hash(b, memo), digest_size=16).digest()
    memo[root] = h
    return h


def set_rule(rule):
    """Set the knot rule (allowed counts of ones on eight places) and empty the store, since tables depend on it."""
    global W
    W = frozenset(rule)
    reset()
