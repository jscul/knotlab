"""Replay for the second draft of 'What Growth Reads of Its History'. Python 3.10+, standard library only.

Every number the paper states as computed is recomputed here, at small sizes: sections 2 and 3 with the law's own
engine (COMBINE-AGAIN-20261215-001/words.py, with the rule as a parameter; copied from the replay of the note
LAW-NOTE-20261218-001), sections 4 to 7 with THIRD-KNOT-20261218-001's engine variant.py (copied beside this file).
Run without -O (the checks are assertions).  `python3 replay.py --help` lists the parts.
"""
import math
from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction as Fr
from functools import cache
from itertools import combinations, permutations, product
from math import comb
import random
import sys
import time

sys.setrecursionlimit(100000)

# =====================================================================================================================
# The law's engine.  COMBINE-AGAIN-20261215-001/words.py, with the knot rule as a parameter (as KEEP-LINKS-20261218-001
# bench/words_w.py): W is the set of allowed counts of ones on a knot's eight places.  With W = W0 every function below
# is words.py's own.  A diagram stores the MISSING words; names are tested in descending order.
# =====================================================================================================================

W0 = frozenset({0, 1, 3, 5, 7, 8})          # the law: odd, or all letters alike

nodes = [(0, 0, 0), (0, 1, 1)]


@cache
def node(i, a, b):
    if not a and not b:
        return 0
    # Two missing words never differ in one letter (K2), so a node never has two equal nonempty successors.
    assert a != b and nodes[a][0] < i and nodes[b][0] < i
    nodes.append((i, a, b))
    return len(nodes) - 1


@cache
def intersect(a, b):
    if a == b:
        return a
    if not a or not b:
        return 0
    i, x, y = nodes[a]
    j, u, v = nodes[b]
    assert i == j > 0
    return node(i, intersect(x, u), intersect(y, v))


@cache
def fixes(root, marked):
    if not marked or not root:
        return root
    i, a, b = nodes[root]
    (j, v), *rest = marked
    assert i >= j > 0
    if i == j:
        return fixes(b if v else a, tuple(rest))
    return node(i, fixes(a, marked), fixes(b, marked))


def cofactors(h, x, y):
    return {bits: fixes(h, tuple(sorted(zip((x, y), bits), reverse=True))) for bits in product(range(2), repeat=2)}


def place(roots, top):
    # Add a word of length len(roots)-1 by its actual number of ones.
    if len(roots) == 1:
        return roots[0]
    return node(top, place(roots[:-1], top - 1), place(roots[1:], top - 1))


def seed(W=W0):
    return place(tuple(int(i not in W) for i in range(9)), 8)


@cache
def pay(h, x, y, first, W=W0):
    """The birth on available names x, y with fresh names first..first+5: the new missing table."""
    z = cofactors(h, x, y)
    rows = []
    for w in range(7):
        # A new word is missing when every completion the new knot allows is missing at the same remaining letters.
        candidates = [v for bits, v in z.items() if w + sum(bits) in W]
        t = candidates[0]
        for v in candidates[1:]:
            t = intersect(t, v)
        rows.append(t)
    return place(tuple(rows), first + 5)


@cache
def common(a, b):
    if not a or not b:
        return False
    if a == b:
        return True
    i, x, y = nodes[a]
    j, u, v = nodes[b]
    assert i == j > 0
    return common(x, u) or common(y, v)


@cache
def differs_once(a, b):
    """Union of names where two supported words can differ on that one name."""
    if not a or not b or a == b:
        return 0
    i, x, y = nodes[a]
    j, u, v = nodes[b]
    assert i == j > 0
    here = (1 << i) if common(x, v) or common(y, u) else 0
    return here | differs_once(x, u) | differs_once(y, v)


def positions(n):
    while n:
        low = n & -n
        yield low.bit_length() - 1
        n -= low


def issue(x):
    """The knot that issued name x: the seed (knot 0) issued 1..8, birth k issued 6k+3..6k+8."""
    return 0 if x <= 8 else (x - 9) // 6 + 1


def labels(root):
    names = []
    while root > 1:
        i, a, b = nodes[root]
        root = a or b
        names.append(i)
    return names


@cache
def menu(root):
    """words.py's menu: adj[i] has bit j when two missing words differ exactly at i and j (the pair may meet)."""
    live = labels(root)
    adj = {i: 0 for i in live}
    seen = {0, 1}
    pending = [root]
    while pending:
        h = pending.pop()
        if h in seen:
            continue
        seen.add(h)
        i, a, b = nodes[h]
        adj[i] |= differs_once(a, b)
        pending.extend([a, b])
    for i in reversed(live):
        for j in positions(adj[i]):
            assert i > j
            adj[j] |= 1 << i
    deg = {i: t.bit_count() for i, t in adj.items()}
    eligible = sum(d > 0 for d in deg.values())
    total = sum(deg.values()) // 2
    return adj, deg, eligible, total


def may_meet(h, x, y):
    return bool(menu(h)[0][max(x, y)] >> min(x, y) & 1)


@cache
def paths(root):
    """Number of missing words (every available name is tested on every path to a missing word)."""
    if root < 2:
        return root
    _, a, b = nodes[root]
    return paths(a) + paths(b)


def missing_words(root, names):
    """All missing words as bit masks over `names` (bit k = names[k])."""
    idx = {x: k for k, x in enumerate(names)}
    out = []

    def rec(n, acc):
        if n == 1:
            out.append(acc)
            return
        i, a, b = nodes[n]
        if a:
            rec(a, acc)
        if b:
            rec(b, acc | 1 << idx[i])
    if root:
        rec(root, 0)
    return out


def first_name(k):
    """Birth k (k >= 1) makes the fresh names 6k+3 .. 6k+8."""
    return 6 * k + 3


def replay(pairs, W=W0):
    """States after each birth on the given name pairs; asserts each pair may meet."""
    h = seed(W)
    out = [h]
    for k, (x, y) in enumerate(pairs, 1):
        assert h and may_meet(h, x, y), f"birth {k} on {(x, y)} may not meet"
        h = pay(h, x, y, first_name(k), W)
        out.append(h)
    return out


def table_of(pairs, W=W0):
    """The missing table after the births, computed under rule W (no legality check: a table under another rule)."""
    h = seed(W)
    for k, (x, y) in enumerate(pairs, 1):
        h = pay(h, x, y, first_name(k), W)
    return h


# =====================================================================================================================
# The knot multigraph, its blocks and the labelled block tree.  The note calls a block (the literature's block, or
# biconnected component) a "hank", a proposed word; the code keeps the literature's name.
# =====================================================================================================================

def partitions(total, smallest):
    """The ways to write `total` as a sum of parts at least `smallest`, in increasing order."""
    if total == 0:
        yield ()
        return
    for m in range(smallest, total + 1):
        for rest in partitions(total - m, m):
            yield (m,) + rest


def available(pairs):
    spent = {z for p in pairs for z in p}
    issued = range(1, first_name(len(pairs)) if pairs else 9)
    return [x for x in range(1, 9 + 6 * len(pairs)) if x not in spent]


class Net:
    """Knots 0..K-1 (0 the seed); one link per spent name, between the knot that issued it and the knot that spent it."""

    def __init__(self, pairs):
        self.pairs = [tuple(p) for p in pairs]
        self.K = len(pairs) + 1
        self.links = []                                    # (issuer, spender, name)
        for k, (x, y) in enumerate(pairs, 1):
            for z in (x, y):
                assert issue(z) < k
                self.links.append((issue(z), k, z))
        self.names = available(pairs)
        self.avail = [[] for _ in range(self.K)]
        for x in self.names:
            self.avail[issue(x)].append(x)
        self.blocks = self._blocks()                        # list of (frozenset knots, list of link ids)
        self.inc = []                                       # (knot v, block index, m_vB)
        for bi, (B, ls) in enumerate(self.blocks):
            for v in sorted(B):
                m = sum(1 for e in ls if v in self.links[e][:2])
                self.inc.append((v, bi, m))
        self.kinc = [[] for _ in range(self.K)]
        self.binc = [[] for _ in self.blocks]
        for i, (v, b, m) in enumerate(self.inc):
            self.kinc[v].append(i)
            self.binc[b].append(i)
        for v in range(self.K):
            assert len(self.avail[v]) + sum(self.inc[i][2] for i in self.kinc[v]) == 8
        assert len(self.inc) == self.K + len(self.blocks) - 1 or self.K == 1   # the incidence tree

    def _blocks(self):
        K, links = self.K, self.links
        if K == 1:
            return []
        adj = [[] for _ in range(K)]
        for e, (a, b, _) in enumerate(links):
            adj[a].append((b, e))
            adj[b].append((a, e))
        disc, low, out, stack, t = [-1] * K, [0] * K, [], [], [0]

        def dfs(u, pe):
            disc[u] = low[u] = t[0]
            t[0] += 1
            for w, e in adj[u]:
                if e == pe:
                    continue
                if disc[w] == -1:
                    stack.append(e)
                    dfs(w, e)
                    low[u] = min(low[u], low[w])
                    if low[w] >= disc[u]:
                        comp = []
                        while True:
                            f = stack.pop()
                            comp.append(f)
                            if f == e:
                                break
                        out.append(comp)
                elif disc[w] < disc[u]:
                    stack.append(e)
                    low[u] = min(low[u], disc[w])
        dfs(0, -1)
        assert all(d >= 0 for d in disc)
        return [(frozenset(v for e in comp for v in links[e][:2]), sorted(comp)) for comp in out]

    def labelled_key(self):
        """The labelled block tree, name for name: blocks as sets of knots with m_vB, and each knot's available names."""
        bl = frozenset((B, frozenset((v, m) for (v, b, m) in self.inc if b == bi)) for bi, (B, _) in enumerate(self.blocks))
        return bl, tuple(tuple(a) for a in self.avail)

    def side(self, i):
        """Knots on B's side of knot v, for incidence i = (v, B): the branch D(v, B)."""
        v, bi, _ = self.inc[i]
        seen = {v}
        todo = [w for w in self.blocks[bi][0] if w != v]
        seen |= set(todo)
        adj = defaultdict(set)
        for a, b, _ in self.links:
            adj[a].add(b)
            adj[b].add(a)
        while todo:
            r = todo.pop()
            for w in adj[r]:
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        return seen - {v}


def census(depth):
    """Every history through `depth` births, one per sequence of issuing knots; each birth spends the smallest
    available names of the knots it uses, and only pairs that may meet are used.  Yields (pairs, h)."""
    level = [((), seed())]
    yield level[0]
    for k in range(1, depth + 1):
        nxt = []
        for pairs, h in level:
            net_avail = defaultdict(list)
            for x in available(pairs):
                net_avail[issue(x)].append(x)
            knots = sorted(net_avail)
            for a, b in combinations(knots, 2):
                nxt.append((pairs + ((net_avail[a][0], net_avail[b][0]),), h))
            for a in knots:
                if len(net_avail[a]) >= 2:
                    nxt.append((pairs + ((net_avail[a][0], net_avail[a][1]),), h))
        level = []
        for pairs, h in nxt:
            x, y = pairs[-1]
            if not may_meet(h, x, y):           # first happens at the sixth birth
                assert k >= 6
                continue
            level.append((pairs, pay(h, x, y, first_name(k))))
            assert level[-1][1]
            yield level[-1]


def representative_pairs(pairs):
    """One candidate pair per pair of knots: the smallest available names (two of one knot for a same-knot pair)."""
    av = defaultdict(list)
    for x in available(pairs):
        av[issue(x)].append(x)
    ks = sorted(av)
    out = [(av[a][0], av[b][0]) for a, b in combinations(ks, 2)]
    out += [(av[a][0], av[a][1]) for a in ks if len(av[a]) >= 2]
    return out


# =====================================================================================================================
# Section 1: the local tables (BEYOND-EIGHT-20261215-001, reduction/proof.md, "Which exterior words are missing").
# =====================================================================================================================

@cache
def knot_rows(l, mask):
    """A knot with l available names and incidences with m_vB mod 2 = mask: for each incidence row y, the number of
    letter words x with (x, y) even, not the zero row and not the mask row (one on every name, mask on incidences)."""
    full = (1,) * l + tuple(mask)
    out = {}
    for y in product((0, 1), repeat=len(mask)):
        c = 0
        for x in product((0, 1), repeat=l):
            r = x + y
            if sum(r) % 2 or not any(r) or r == full:
                continue
            c += 1
        if c:
            out[y] = c
    return out


def local_count(net):
    """Number of solutions (x, y) of the local tables: messages on the incidence tree rooted at knot 0."""
    if net.K == 1:
        return sum(knot_rows(8, ()).values())

    def knot_msg(v, parent):
        rows = knot_rows(len(net.avail[v]), tuple(net.inc[i][2] % 2 for i in net.kinc[v]))
        child = {i: block_msg(net.inc[i][1], i) for i in net.kinc[v] if i != parent}
        res = [0, 0]
        for y, c in rows.items():
            p, pv = c, 0
            for pos, i in enumerate(net.kinc[v]):
                if i == parent:
                    pv = y[pos]
                else:
                    p *= child[i][y[pos]]
            res[pv] += p
        return res if parent is not None else sum(res)

    def block_msg(bi, parent):
        target = (len(net.blocks[bi][0]) - 1) % 2
        acc = [1, 0]                                     # ways by parity of the children's bits
        for i in net.binc[bi]:
            if i == parent:
                continue
            m = knot_msg(net.inc[i][0], i)
            acc = [acc[0] * m[0] + acc[1] * m[1], acc[0] * m[1] + acc[1] * m[0]]
        return [acc[target], acc[target ^ 1]]           # parent bit 0 needs children's parity = target

    return knot_msg(0, None)


def predicted_missing(net, w):
    """Is the word w (dict name -> letter) missing by the local tables?  Returns (missing, y) with y the unique bits."""
    q = [(1 + sum(w[x] for x in net.avail[v])) % 2 for v in range(net.K)]
    if sum(q) % 2 == 0:
        return False, None
    y = [sum(q[u] for u in net.side(i)) % 2 for i in range(len(net.inc))]
    for v in range(net.K):
        xs = tuple(w[x] for x in net.avail[v])
        ys = tuple(y[i] for i in net.kinc[v])
        mask = (1,) * len(xs) + tuple(net.inc[i][2] % 2 for i in net.kinc[v])
        row = xs + ys
        assert sum(row) % 2 == 0
        if not any(row) or row == mask:
            return False, y
    for bi, (B, _) in enumerate(net.blocks):
        assert sum(y[i] for i in net.binc[bi]) % 2 == (len(B) - 1) % 2
    return True, y


def check_local_tables(depth, quiet=False):
    states = 0
    for pairs, h in census(depth):
        net = Net(pairs)
        assert local_count(net) == paths(h), pairs
        states += 1
    # Word for word at 12 and 16 names.
    words_checked = 0
    for pairs, h in census(2):
        net = Net(pairs)
        if len(net.names) > 16:
            continue
        H = set(missing_words(h, net.names))
        for m in range(1 << len(net.names)):
            w = {x: m >> k & 1 for k, x in enumerate(net.names)}
            assert predicted_missing(net, w)[0] == (m in H)
            words_checked += 1
    if not quiet:
        print(f"§2 local tables: solution count = missing-word count in all {states} states through {depth} births; "
              f"word for word on {words_checked:,} words at 12 and 16 names.")
    assert states == {5: 2881, 6: 55555}[depth] and words_checked == 200960
    return states


# =====================================================================================================================
# Section 2: every missing table is the pattern of one free-fermion amplitude (SHARING-LINKS-20261217-001).
# =====================================================================================================================

def pf_all(A, n, mod=None):
    """Principal Pfaffians of every subset (bit masks over 0..n-1); odd subsets are zero."""
    pf = [0] * (1 << n)
    pf[0] = 1
    for mask in range(1, 1 << n):
        if mask.bit_count() & 1:
            continue
        low = mask & -mask
        i = low.bit_length() - 1
        rest = mask ^ low
        total, k, m = 0, 0, rest
        while m:
            jb = m & -m
            j = jb.bit_length() - 1
            a = A[i][j]
            if a:
                p = pf[rest ^ jb]
                if p:
                    total = total + a * p if k % 2 == 0 else total - a * p
            m ^= jb
            k += 1
        pf[mask] = total % mod if mod else total
    return pf


def support(A, n, mod=None):
    pf = pf_all(A, n, mod)
    return {m for m in range(1 << n) if pf[m]}


def even_sets(n):
    return {m for m in range(1 << n) if m.bit_count() % 2 == 0}


def solve(Mjj, Mjn):
    """Mjj^{-1} Mjn over the rationals (Gauss-Jordan)."""
    J, N = len(Mjj), len(Mjn[0]) if Mjn else 0
    aug = [list(Mjj[r]) + list(Mjn[r]) for r in range(J)]
    for c in range(J):
        piv = next(r for r in range(c, J) if aug[r][c] != 0)
        aug[c], aug[piv] = aug[piv], aug[c]
        inv = 1 / Fr(aug[c][c])
        aug[c] = [v * inv for v in aug[c]]
        for r in range(J):
            if r != c and aug[r][c] != 0:
                f = aug[r][c]
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    return [row[J:] for row in aug]


def pivot(A, X):
    """Principal pivot transform of a skew matrix on the index set X (A[X] nonsingular)."""
    n = len(A)
    X = sorted(X)
    Y = [i for i in range(n) if i not in X]
    Axx = [[Fr(A[i][j]) for j in X] for i in X]
    inv = solve(Axx, [[Fr(int(i == j)) for j in range(len(X))] for i in range(len(X))])
    Axy = [[A[i][j] for j in Y] for i in X]
    Ayx = [[A[i][j] for j in X] for i in Y]
    invAxy = [[sum(inv[r][t] * Axy[t][c] for t in range(len(X))) for c in range(len(Y))] for r in range(len(X))]
    out = [[Fr(0)] * n for _ in range(n)]
    for r, i in enumerate(X):
        for c, j in enumerate(X):
            out[i][j] = inv[r][c]
        for c, j in enumerate(Y):
            out[i][j] = -invAxy[r][c]
    for r, i in enumerate(Y):
        for c, j in enumerate(X):
            out[i][j] = sum(Ayx[r][t] * inv[t][c] for t in range(len(X)))
        for c, j in enumerate(Y):
            out[i][j] = A[i][j] - sum(Ayx[r][t] * invAxy[t][c] for t in range(len(X)))
    return out


def all_ones(n):
    return [[Fr(1) if i < j else Fr(-1) if i > j else Fr(0) for j in range(n)] for i in range(n)]


def node_matrix(p, Z, rng):
    """A rational skew p x p matrix whose principal Pfaffians are nonzero exactly on the even sets other than those in
    Z (at most two nonempty even sets, as bit masks): the node lemma, by the referee's pivot construction."""
    Z = sorted(set(Z))
    target = even_sets(p) - set(Z)
    if not Z:
        A = all_ones(p)
        assert support(A, p) == target
        return A
    z1 = Z[0]
    if len(Z) == 1:
        i, j = list(positions(z1))[:2]
        zp = None
    else:
        z2 = Z[1]
        D = z1 ^ z2
        dl = list(positions(D))
        if len(dl) >= 4:
            i, j = dl[:2]
        else:
            i = dl[0]
            j = next(t for t in range(p) if not D >> t & 1)
        zp = D ^ (1 << i) ^ (1 << j)
    X = z1 ^ (1 << i) ^ (1 << j)
    for _ in range(1000):
        A = [[Fr(0)] * p for _ in range(p)]
        for a, b in combinations(range(p), 2):
            v = Fr(rng.choice([-3, -2, -1, 1, 2, 3]))
            A[a][b], A[b][a] = v, -v
        A[i][j] = A[j][i] = Fr(0)
        if zp is not None:
            zl = list(positions(zp))
            k, l = next((k, l) for k, l in combinations(zl, 2) if {k, l} != {i, j})
            A[k][l] = A[l][k] = Fr(0)
            if len(zl) > 2:
                sub = sum(1 << t for t in zl)
                r = pf_all(A, p)[sub]
                A[k][l], A[l][k] = Fr(1), Fr(-1)
                c = pf_all(A, p)[sub] - r
                if c == 0:
                    continue
                A[k][l], A[l][k] = -r / c, r / c
        if X:
            if pf_all(A, p)[X] == 0:
                continue
            A = pivot(A, list(positions(X)))
        if support(A, p) == target:
            return A
    raise AssertionError("no node matrix found")


def node_lemma_census(max_places=8, quiet=False):
    """Every knot table of the law: l available names and an incidence mask, l + d <= 8 places; after twisting by any
    allowed row r, the table is the even sets except r and r ^ mask.  Build a matrix for every case up to renaming."""
    rng = random.Random(20261218)
    types = set()
    for p in range(1, max_places + 1):
        for z1 in range(1, 1 << p):
            if z1.bit_count() % 2:
                continue
            for z2 in range(z1, 1 << p):
                if z2.bit_count() % 2 or z2 == 0:
                    continue
                # up to renaming of places the pair is fixed by the sizes p, |z1|, |z2|, |z1 & z2|
                key = (p, min(z1.bit_count(), z2.bit_count()), max(z1.bit_count(), z2.bit_count()),
                       (z1 & z2).bit_count(), z1 == z2)
                if key in types:
                    continue
                types.add(key)
                node_matrix(p, [z1, z2], rng)
    if not quiet:
        print(f"§2 node lemma: a skew matrix with the exact support for all {len(types)} kinds of table "
              f"'every even set except one or two given nonempty sets' on at most {max_places} places.")
    assert len(types) == 67
    return len(types)


def reference(net, h):
    """A missing word w0 (the first path of the diagram) and its incidence bits y0."""
    root, w = h, {}
    while root > 1:
        i, a, b = nodes[root]
        w[i] = 0 if a else 1
        root = a or b
    ok, y = predicted_missing(net, w)
    assert ok
    return w, y


def glued_matrix(net, h, rng):
    """One skew matrix on the available names whose principal Pfaffian pattern, read from w0, is the missing table."""
    w0, y0 = reference(net, h)
    places = [('x', x) for x in net.names] + [(s, i) for i in range(len(net.inc)) for s in ('k', 'b')]
    index = {p: n for n, p in enumerate(places)}
    P = len(places)
    M = [[Fr(0)] * P for _ in range(P)]

    def put(local, A):
        for r, a in enumerate(local):
            for c, b in enumerate(local):
                M[index[a]][index[b]] = A[r][c]
    for v in range(net.K):
        local = [('x', x) for x in net.avail[v]] + [('k', i) for i in net.kinc[v]]
        row = [w0[x] for x in net.avail[v]] + [y0[i] for i in net.kinc[v]]
        mask = [1] * len(net.avail[v]) + [net.inc[i][2] % 2 for i in net.kinc[v]]
        r = sum(b << t for t, b in enumerate(row))
        mu = sum(b << t for t, b in enumerate(mask))
        put(local, node_matrix(len(local), [r, r ^ mu], rng))
    for bi in range(len(net.blocks)):
        put([('b', i) for i in net.binc[bi]], all_ones(len(net.binc[bi])))
    for i in range(len(net.inc)):                       # join the two copies of every incidence bit
        u, v = index[('k', i)], index[('b', i)]
        assert M[u][v] == 0
        M[u][v] += 1
        M[v][u] -= 1
    n = len(net.names)
    Jx = list(range(n, P))
    sol = solve([[M[a][b] for b in Jx] for a in Jx], [[M[a][b] for b in range(n)] for a in Jx])
    A = [[M[a][b] - sum(M[a][Jx[t]] * sol[t][b] for t in range(len(Jx))) for b in range(n)] for a in range(n)]
    for a in range(n):
        assert A[a][a] == 0 and all(A[a][b] == -A[b][a] for b in range(n))
    return A, sum(w0[x] << k for k, x in enumerate(net.names))


def to_mod(A, p):
    return [[(a.numerator * pow(a.denominator, -1, p)) % p for a in row] for row in A]


def check_free_fermion(quiet=False):
    rng = random.Random(1218)
    exact = modular = 0
    for pairs, h in census(3):
        net = Net(pairs)
        n = len(net.names)
        A, w0 = glued_matrix(net, h, rng)
        H = set(missing_words(h, net.names))
        if n <= 16:
            supp = support(A, n)
            exact += 1
        else:
            supp = support(to_mod(A, 2**61 - 1), n, 2**61 - 1)
            modular += 1
        assert {m ^ w0 for m in supp} == H, pairs
    if not quiet:
        print(f"§2 free-fermion form: pattern = missing table on every word in {exact} states up to 16 names "
              f"(exact rationals) and {modular} states at 20 names (modulo 2^61-1).")
    assert (exact, modular) == (5, 18)
    return exact, modular


def check_exchange(quiet=False):
    pairs = ((1, 2),)
    h = replay(pairs)[-1]
    names = available(pairs)
    H = missing_words(h, names)
    Hs = set(H)
    n = len(names)
    count = 0
    for w1 in H:
        nb = [sum(1 << j for j in range(n) if j != i and (w1 ^ (1 << i) ^ (1 << j)) in Hs) for i in range(n)]
        for w2 in H:
            d = w1 ^ w2
            for i in positions(d):
                assert nb[i] & d
            count += 1
    if not quiet:
        print(f"§2 exchange: all {count:,} ordered pairs of the {len(H):,} missing words at 12 names pass.")
    assert (len(H), count) == (1920, 3686400)
    return len(H), count


# =====================================================================================================================
# Section 3: which rules read only labelled blocks (KEEP-LINKS-20261218-001, ODD-EXCEPTIONS-20261211-001).
# =====================================================================================================================

def all_rules():
    return [frozenset(k for k in range(9) if s >> k & 1) for s in range(1, (1 << 9) - 1)]


def is_knot_rule(W):
    """K1-K3 on eight places for a rule fixed by its allowed counts: not everything, every {k, k+1} meets W."""
    return len(W) < 9 and all(k in W or k + 1 in W for k in range(8))


def one_parity(W):
    missing = set(range(9)) - set(W)
    return len({k % 2 for k in missing}) == 1


def check_rule_counts(quiet=False):
    rules = all_rules()
    knots = [W for W in rules if is_knot_rule(W)]
    odd_all = [W for W in knots if one_parity(W) and all(k in W for k in (1, 3, 5, 7))]
    even_all = [W for W in knots if one_parity(W) and all(k in W for k in (0, 2, 4, 6, 8))]
    assert (len(rules), len(knots), len(odd_all), len(even_all)) == (510, 88, 31, 15)
    if not quiet:
        print(f"§3 rules: {len(rules)} rules, {len(knots)} knot rules, {len(odd_all) + len(even_all)} whose missing "
              f"words share one parity ({len(odd_all)} allow every odd count, {len(even_all)} every even count).")
    return knots


def check_labelled_blocks(depth, knots, quiet=False):
    """Histories with the same labelled block tree, name for name, have the same table under every knot rule."""
    groups = defaultdict(list)
    for pairs, _ in census(depth):
        groups[(len(pairs), Net(pairs).labelled_key())].append(pairs)
    multi = [g for g in groups.values() if len(g) > 1]
    histories = sum(len(g) for g in multi)
    for g in multi:                              # the members differ in which knots their links join
        wirings = {tuple(sorted(tuple(sorted(l[:2])) for l in Net(p).links)) for p in g}
        assert len(wirings) == len(g)
    for W in knots:
        for g in multi:
            roots = {table_of(p, W) for p in g}
            assert len(roots) == 1, (sorted(W), g)
    if not quiet:
        print(f"§3 labelled hanks: through {depth} births, {len(multi)} groups ({histories} histories) share a "
              f"labelled hank tree name for name; under each of the {len(knots)} knot rules every group has one table.")
    if depth == 5:
        assert (len(multi), histories) == (544, 2079)
    return len(multi), histories


def check_wiring_example(knots, quiet=False):
    """Two histories with one labelled block tree and different links: X spends (4,10) then (16,11), Y the reverse."""
    start = [(1, 2), (3, 9)]
    X = start + [(4, 10), (16, 11)]
    Y = start + [(16, 11), (4, 10)]
    nx, ny = Net(X), Net(Y)
    assert nx.labelled_key() == ny.labelled_key()
    lx = {frozenset(l[:2]) for l in nx.links}
    ly = {frozenset(l[:2]) for l in ny.links}
    assert lx != ly
    for W in knots:
        assert table_of(X, W) == table_of(Y, W)
    # A ring and a ring with a chord on one labelled block tree, name for name (20 names).
    ring, chord = ((1, 2), (3, 4), (9, 15)), ((1, 2), (3, 9), (4, 15))
    assert Net(ring).labelled_key() == Net(chord).labelled_key()
    assert replay(ring)[-1] == replay(chord)[-1] and rings(Net(ring)) != rings(Net(chord))
    if not quiet:
        print(f"§3 example: X and Y link knot 3 to knots 0,1 and knot 4 to knots 1,2, or the reverse; one labelled "
              f"hank tree; equal tables under all {len(knots)} knot rules.  The ring (1,2),(3,4),(9,15) and the ring "
              f"with a chord (1,2),(3,9),(4,15) have one table, name for name, and their rings differ.")


ONE_SIDED = [frozenset(s) for s in ({0, 1, 3, 5, 7}, {1, 3, 5, 7, 8}, {0, 2, 4, 6, 7}, {0, 2, 4, 6, 7, 8},
                                    {1, 2, 4, 6, 8}, {0, 1, 2, 4, 6, 8})]
A_HIST = [(1, 2), (3, 4), (5, 6), (7, 9), (8, 15)]
B_HIST = [(1, 2), (3, 4), (5, 6), (7, 15), (8, 9)]


def relabel(h, names, mapping):
    """The missing table with every name x renamed mapping.get(x, x), a one-to-one map on `names`, as a diagram."""
    new_names = [mapping.get(x, x) for x in names]
    assert len(set(new_names)) == len(names)
    order = sorted(new_names, reverse=True)
    inverse = dict(zip(new_names, names))

    @cache
    def rec(k, cur):
        if cur < 2:
            assert cur == 0 or k == len(order)
            return cur
        y = order[k]
        x = inverse[y]
        assert nodes[cur][0] >= x            # a nonzero table depends on every available name (K2)
        return node(y, rec(k + 1, fixes(cur, ((x, 0),))), rec(k + 1, fixes(cur, ((x, 1),))))
    return rec(0, h)


def check_complement_mechanism(knots, quiet=False):
    na, nb = Net(A_HIST), Net(B_HIST)
    assert na.labelled_key() != nb.labelled_key()
    separating = sorted((sorted(W) for W in knots if table_of(A_HIST, W) != table_of(B_HIST, W)))
    assert separating == sorted(sorted(W) for W in ONE_SIDED), separating
    counts = {tuple(sorted(W)): (paths(table_of(A_HIST, W)), paths(table_of(B_HIST, W))) for W in [W0] + ONE_SIDED}
    assert counts[tuple(sorted(W0))] == (51894000, 51894000)
    assert counts[(0, 1, 3, 5, 7)] == counts[(1, 3, 5, 7, 8)] == (89602656, 89602656)
    for W in ONE_SIDED[2:]:
        assert counts[tuple(sorted(W))] == (13893386, 13893386)
    # The seed is spent; its blocks hold 3, 3 and 2 of its places in both histories, and every other knot lies in
    # one block (so its incidence bit is one plus its own charge, whatever the wiring).
    for net in (na, nb):
        assert not net.avail[0]
        assert sorted(net.inc[i][2] for i in net.kinc[0]) == [2, 3, 3]
        assert all(len(net.kinc[v]) == 1 for v in range(1, net.K))
    # Proposition 3.3 on every spent knot with exactly two odd blocks: with both constant exceptions (the law) the
    # table reads the two odd blocks' bits only through their sum; with one exception it reads them apart.
    def table(d, mask, exceptions):
        out = set()
        for y in product((0, 1), repeat=d):
            if sum(y) % 2 == 0 and not (0 in exceptions and not any(y)) and not (1 in exceptions and y == mask):
                out.add(y)
        return out
    spent_kinds = 0
    for ms in partitions(8, 1):
        d = len(ms)
        mask = tuple(m % 2 for m in ms)
        if sum(mask) == 2:
            spent_kinds += 1
            i, j = [k for k in range(d) if mask[k]]

            def flip(y):
                return tuple(1 - y[k] if k in (i, j) else y[k] for k in range(d))
            law, one0, one1 = table(d, mask, {0, 1}), table(d, mask, {0}), table(d, mask, {1})
            assert all((y in law) == (flip(y) in law) for y in product((0, 1), repeat=d))
            for t in (one0, one1):
                assert any((y in t) != (flip(y) in t) for y in product((0, 1), repeat=d))
    # One birth more on two names of knot 1 (32 names): knot 4 is linked to knot 1 in A, knot 5 is not.
    A1 = A_HIST + [(10, 11)]
    swap45 = {x: x + 6 for x in range(27, 33)} | {x: x - 6 for x in range(33, 39)}
    names1 = available(A1)
    verdicts = {}
    for W in [W0] + ONE_SIDED:
        h = table_of(A1, W)
        fixed = relabel(h, names1, swap45) == h
        verdicts[tuple(sorted(W))] = (fixed, may_meet(h, 12, 27), may_meet(h, 12, 33))
    assert verdicts[tuple(sorted(W0))] == (True, True, True)
    assert verdicts[(0, 2, 4, 6, 7)] == verdicts[(1, 2, 4, 6, 8)] == (False, True, False)
    assert verdicts[(0, 1, 3, 5, 7)] == (False, True, True)
    assert spent_kinds == 9
    if not quiet:
        print(f"§3 Proposition 3.3 holds on all {spent_kinds} kinds of spent knot with exactly two odd hanks.")
        print(f"§3 complement mechanism: A and B have one table under the law ({counts[tuple(sorted(W0))][0]:,} "
              f"missing words); exactly the six one-sided knot rules separate them.  After one more birth on (10,11), "
              f"under {{0,2,4,6,7}} and {{1,2,4,6,8}} the linked pair (12,27) may meet and the unlinked (12,33) may not; "
              f"under the law both may meet and exchanging knots 4 and 5 fixes the table.")
    return separating, counts, verdicts


def reset_engine():
    """Forget every diagram (between long growth samples, to bound memory)."""
    del nodes[2:]
    for f in (node, intersect, fixes, pay, common, differs_once, menu, paths):
        f.cache_clear()


def grow(W, seed_value, births):
    """KEEP-LINKS's draw: a name uniformly among those that may meet some name, then a partner uniformly among its
    partners.  Returns per-sample statistics at the end."""
    reset_engine()
    rng = random.Random(seed_value)
    h = seed(W)
    links = []
    same_knot = 0
    for k in range(1, births + 1):
        living = sorted(labels(h))
        adj, deg, n, total = menu(h)
        elig = sorted(v for v in living if deg.get(v, 0))
        assert elig
        x = rng.choice(elig)
        y = rng.choice(sorted(positions(adj[x])))
        a, b = issue(x), issue(y)
        same_knot += a == b
        h = pay(h, x, y, first_name(k), W)
        assert h
        links += [(a, k, x), (b, k, y)]
    adj, deg, n, total = menu(h)
    living = labels(h)
    spent = sum(1 for v in range(births + 1) if not any(issue(z) == v for z in living))
    return dict(spent=spent, complete=(total == comb(n, 2)), same_knot=same_knot)


def check_growth(samples=16, births=100, quiet=False):
    out = {}
    for W in (W0, frozenset({0, 1, 3, 5, 7}), frozenset({0, 2, 4, 6, 7})):
        rows = [grow(W, s, births) for s in range(1, samples + 1)]
        out[tuple(sorted(W))] = rows
    law = out[tuple(sorted(W0))]
    a = out[(0, 1, 3, 5, 7)]
    b = out[(0, 2, 4, 6, 7)]
    assert [r['spent'] for r in law] == [6, 6, 6, 8, 5, 7, 5, 4, 6, 6, 7, 5, 7, 8, 7, 5]
    assert [r['spent'] for r in a] == [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0]
    assert [r['spent'] for r in b] == [0] * 16
    assert sum(r['complete'] for r in law) == 0
    assert sum(r['complete'] for r in a) == 14 and sum(r['complete'] for r in b) == 10
    assert sum(r['same_knot'] for r in law) == 278 and sum(r['same_knot'] for r in a) == 75
    assert sum(r['same_knot'] for r in b) == 90
    if not quiet:
        print(f"§3 growth ({samples} samples of {births} births each): knots with every name spent at the end, "
              f"law {sum(r['spent'] for r in law)}, {{0,1,3,5,7}} {sum(r['spent'] for r in a)}, "
              f"{{0,2,4,6,7}} {sum(r['spent'] for r in b)}; samples in which every two names that can meet some name "
              f"can meet each other: 0, 14, 10; births within one knot: 278, 75, 90.")
    return out


SEVEN = [((1, 2), (3, 4), (9, 15)), ((1, 2), (9, 10), (3, 15)), ((4, 2), (10, 11), (1, 16)),
         ((1, 2), (3, 9), (4, 15)), ((1, 2), (3, 9), (10, 15)), ((3, 6), (2, 12), (18, 4)), ((1, 2), (3, 9), (4, 10))]
DRAW3, DRAW4 = SEVEN[5], SEVEN[2]


def rings(net):
    """Cyclic orders of the four knots of the block of four along their links; returns the non-neighbour pairings."""
    B = next(B for B, _ in net.blocks if len(B) == 4)
    adj = {frozenset(l[:2]) for l in net.links if l[0] in B and l[1] in B}
    a, *rest = sorted(B)
    out = set()
    for b, c, d in permutations(rest):
        if b < d and all(frozenset(p) in adj for p in ((a, b), (b, c), (c, d), (d, a))):
            out.add(frozenset({frozenset({a, c}), frozenset({b, d})}))
    return out


def knot_maps(n1, h1, n2, h2):
    """Renamings of knots (names of one knot sent to names of one knot) that carry one missing table to the other."""
    out = []
    for pi in permutations(range(n1.K)):
        if any(len(n1.avail[v]) != len(n2.avail[pi[v]]) for v in range(n1.K)):
            continue
        mapping = {x: y for v in range(n1.K) for x, y in zip(n1.avail[v], n2.avail[pi[v]])}
        if relabel(h1, n1.names, mapping) == h2:
            out.append(pi)
    return out


def check_junction_order(quiet=False):
    data = [(Net(p), replay(p)[-1]) for p in SEVEN]
    for net, _ in data:
        assert len(rings(net)) == 1
    # Classes of the seven 20-name states under renaming.
    classes = []
    for k in range(7):
        for cl in classes:
            if knot_maps(*data[cl[0]], *data[k]):
                cl.append(k)
                break
        else:
            classes.append([k])
    assert sorted(map(len, classes)) == [1, 6]
    n3, h3 = data[5]
    n4, h4 = data[2]
    maps = knot_maps(n3, h3, n4, h4)
    assert sorted(maps) == [(1, 0, 2, 3), (1, 2, 0, 3)]
    (r3,), (r4,) = rings(n3), rings(n4)
    for pi in maps:
        image = frozenset(frozenset(pi[v] for v in part) for part in r3)
        assert image != r4
    if not quiet:
        print("§3 rings: each of the seven 20-name states with a hank of four has exactly one ring; six share one "
              "missing table up to renaming; both renamings from draw 3 to draw 4 send draw 3's ring pairing to a "
              "pairing that is not draw 4's.")
    return classes, maps


def k2_rule(p, rng):
    """A random rule on p places with K2: its missing rows, no two of them one letter apart (any rule, not by counts)."""
    rows = list(range(1 << p))
    rng.shuffle(rows)
    miss = set()
    for r in rows:
        if rng.random() < 0.5 and all(r ^ (1 << i) not in miss for i in range(p)):
            miss.add(r)
    return frozenset(miss or {rows[0]})


class System:
    """A small connected system: knots with P[v] places, links joining places of two different knots, and for each
    knot the set of its MISSING rows (bit i of a row is place i).  Brute force only."""

    def __init__(self, P, link_places, missing_rows):
        self.K, self.P, self.miss, self.link_places = len(P), P, missing_rows, link_places
        used = {pl for lp in link_places for pl in lp}
        self.avail = [(v, i) for v in range(self.K) for i in range(P[v]) if (v, i) not in used]
        self.links = [(a[0], b[0]) for a, b in link_places]
        net = Net.__new__(Net)
        net.K, net.links = self.K, [(a, b, None) for a, b in self.links]
        try:
            self.blocks = net._blocks()
        except AssertionError:
            self.blocks = None

    def label(self):
        """The labelled block tree: the blocks, and for every place its block or 'name'."""
        lab = {pl: 'name' for pl in self.avail}
        for B, ls in self.blocks:
            for e in ls:
                for pl in self.link_places[e]:
                    lab[pl] = B
        return frozenset(B for B, _ in self.blocks), frozenset(lab.items())

    def row(self, v, val):
        return sum(val[(v, i)] << i for i in range(self.P[v]))

    def missing(self):
        out = set()
        for x in range(1 << len(self.avail)):
            val = {pl: x >> k & 1 for k, pl in enumerate(self.avail)}
            for s in range(1 << len(self.link_places)):
                for e, (a, b) in enumerate(self.link_places):
                    val[a] = val[b] = s >> e & 1
                if all(self.row(v, val) not in self.miss[v] for v in range(self.K)):
                    break
            else:
                out.add(x)
        return out

    def certificate(self):
        """The two tests of ODD-EXCEPTIONS-20261211-001 (messages/proof.md), by brute force over the incidence bits."""
        inc = [(v, bi) for bi, (B, _) in enumerate(self.blocks) for v in sorted(B)]
        group = [[pl[1] for e in self.blocks[bi][1] for pl in self.link_places[e] if pl[0] == v] for v, bi in inc]
        out = set()
        for x in range(1 << len(self.avail)):
            val = {pl: x >> k & 1 for k, pl in enumerate(self.avail)}
            for y in range(1 << len(inc)):
                if any((sum(y >> k & 1 for k, (_, b) in enumerate(inc) if b == bi) - len(B) + 1) % 2
                       for bi, (B, _) in enumerate(self.blocks)):
                    continue
                ok = True
                for v in range(self.K):
                    ks = [k for k, (u, _) in enumerate(inc) if u == v]
                    places = [i for k in ks for i in group[k]]
                    for s in range(1 << len(places)):
                        r = dict(val)
                        for t, i in enumerate(places):
                            r[(v, i)] = s >> t & 1
                        if all(sum(r[(v, i)] for i in group[k]) % 2 == (y >> k & 1) for k in ks) \
                                and self.row(v, r) not in self.miss[v]:
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    out.add(x)
                    break
        return out


def random_system(rng):
    K = rng.randint(2, 4)
    P = [rng.randint(3, 5) for _ in range(K)]
    free = [(v, i) for v in range(K) for i in range(P[v])]
    rng.shuffle(free)

    def take(v):
        for pl in free:
            if pl[0] == v:
                free.remove(pl)
                return pl
    order = list(range(K))
    rng.shuffle(order)
    lp = []
    for k in range(1, K):
        a, b = order[k], order[rng.randrange(k)]
        pa, pb = take(a), take(b)
        if pa is None or pb is None:
            return None
        lp.append((pa, pb))
    for _ in range(rng.randint(0, 3)):
        a, b = rng.sample(range(K), 2)
        pa, pb = take(a), take(b)
        if pa is None or pb is None:
            break
        lp.append((pa, pb))
    s = System(P, lp, [k2_rule(P[v], rng) for v in range(K)])
    if s.blocks is None or len(s.avail) > 9 or len(lp) > 9:
        return None
    return s


def rewire(s, rng):
    """Pair the link places of each block anew, keeping every place in its block; None unless the blocks survive."""
    lab = dict(s.label()[1])
    by_block = defaultdict(list)
    for a, b in s.link_places:
        by_block[lab[a]] += [a, b]
    new = []
    for pls in by_block.values():
        for _ in range(50):
            rng.shuffle(pls)
            pairs = [(pls[i], pls[i + 1]) for i in range(0, len(pls), 2)]
            if all(a[0] != b[0] for a, b in pairs):
                break
        else:
            return None
        new += pairs
    t = System(s.P, new, s.miss)
    if t.blocks is None or t.label() != s.label():
        return None
    if {frozenset(p) for p in t.link_places} == {frozenset(p) for p in s.link_places}:
        return None
    return t


def check_any_k2_rule(quiet=False):
    """Theorem 3.1 on random small systems of rules with K2 (any arity 3 to 5, not fixed by counts), and a control."""
    rng = random.Random(7)
    cert = rewired = 0
    for _ in range(4000):
        s = random_system(rng)
        if s is None:
            continue
        H = s.missing()
        assert s.certificate() == H
        cert += 1
        t = rewire(s, rng)
        if t is not None:
            assert t.missing() == H
            rewired += 1
    differ = tried = 0
    for _ in range(3000):                         # control: rules that may fail K2
        s = random_system(rng)
        if s is None:
            continue
        s.miss = [frozenset(r for r in range(1 << s.P[v]) if rng.random() < 0.3) or frozenset({0}) for v in range(s.K)]
        t = rewire(s, rng)
        if t is None:
            continue
        t.miss = s.miss
        tried += 1
        differ += t.missing() != s.missing()
    assert (cert, rewired, differ, tried) == (3665, 2184, 335, 1645), (cert, rewired, differ, tried)
    if not quiet:
        print(f"§3 any rule with K2: the two tests decide the table in all {cert:,} random systems; {rewired:,} "
              f"re-pairings inside hanks leave the table unchanged.  Control without K2: {differ} of {tried:,} "
              f"re-pairings change it.")
    return cert, rewired, differ, tried


# =====================================================================================================================
# Section 4: the menu is propagation on the block tree (MENU-TREE-20261218-001).
# =====================================================================================================================

def projected(l, mask):
    """A knot's table on its incidence bits alone (its letters forgotten): the rows y with some letter word."""
    return frozenset(knot_rows(l, mask))


def propagate(net):
    """Forced-bit propagation through knot tables and block parities.  Returns 'empty', 'contradiction' or 'ok',
    with the number of synchronous rounds used."""
    tabs = []
    for v in range(net.K):
        t = projected(len(net.avail[v]), tuple(net.inc[i][2] % 2 for i in net.kinc[v]))
        if not t:
            return 'empty', 0, ('knot', v)
        tabs.append(t)
    fixed = {}
    rounds = 0
    while True:
        new = {}
        for v in range(net.K):
            inc = net.kinc[v]
            rows = [r for r in tabs[v] if all(fixed.get(i, b) == b for i, b in zip(inc, r))]
            if not rows:
                return 'contradiction', rounds + 1, ('knot', v)
            for pos, i in enumerate(inc):
                vals = {r[pos] for r in rows}
                if len(vals) == 1 and i not in fixed:
                    new[i] = vals.pop()
        for bi, (B, _) in enumerate(net.blocks):
            inc = net.binc[bi]
            free = [i for i in inc if i not in fixed]
            par = (len(B) - 1 + sum(fixed[i] for i in inc if i in fixed)) % 2
            if not free and par:
                return 'contradiction', rounds + 1, ('block', bi)
            if len(free) == 1:
                i = free[0]
                if i in new and new[i] != par:
                    return 'contradiction', rounds + 1, ('block', bi)
                new[i] = par
        conflict = [i for i in new if i in fixed and fixed[i] != new[i]]
        if conflict:
            return 'contradiction', rounds + 1, ('incidence', conflict[0])
        fresh = {i: b for i, b in new.items() if i not in fixed}
        if not fresh:
            return 'ok', rounds, None
        fixed.update(fresh)
        rounds += 1


def single_step(net):
    """The simpler rule: no empty knot table, and no block whose incidences are all forced by their own knot's table
    alone with the wrong parity."""
    forced = {}
    for v in range(net.K):
        inc = net.kinc[v]
        t = projected(len(net.avail[v]), tuple(net.inc[i][2] % 2 for i in inc))
        if not t:
            return False
        for pos, i in enumerate(inc):
            vals = {r[pos] for r in t}
            if len(vals) == 1:
                forced[i] = vals.pop()
    for bi, (B, _) in enumerate(net.blocks):
        inc = net.binc[bi]
        if all(i in forced for i in inc) and (sum(forced[i] for i in inc) - len(B) + 1) % 2:
            return False
    return True


def check_forcing_cases(quiet=False):
    """Every knot table of the law, by its number l of available names and the counts m of its places in its blocks."""
    parts = partitions
    empty, forcing, transparent, rows_ge6 = [], [], 0, True
    kinds = with_three = 0
    for l in range(0, 9):
        for ms in parts(8 - l, 1):
            if not ms:
                continue
            kinds += 1
            mask = tuple(m % 2 for m in ms)
            t = projected(l, mask)
            d = len(ms)
            if l + d >= 4:
                rows_ge6 &= sum(knot_rows(l, mask).values()) >= 6 and all(len({r[p] for r in t}) == 2 for p in range(d))
            if not t:
                empty.append((l, ms))
                continue
            f = tuple(sorted((ms[p], r) for p in range(d) for r in [{x[p] for x in t}] if len(r) == 1))
            if f:
                forcing.append((l, ms, tuple(1 for _ in f)))
            if l >= 3:
                with_three += 1
                transparent += len(t) == 2 ** d
    # Empty: one available name in one block; no available names in one block; or in two blocks both odd.
    assert sorted((l, len(ms), tuple(m % 2 for m in ms)) for l, ms in empty) == sorted(
        [(1, 1, (1,)), (0, 1, (0,))] + [(0, 2, (1, 1))] * sum(1 for ms in parts(8, 1) if len(ms) == 2 and ms[0] % 2))
    shapes = {(l, len(ms), tuple(sorted(m % 2 for m in ms))) for l, ms, _ in forcing}
    assert shapes == {(0, 2, (0, 0)), (2, 1, (0,)), (1, 2, (0, 1)), (0, 3, (0, 1, 1))}
    for l, ms, f in forcing:                    # the forced value is always one, on the even blocks
        t = projected(l, tuple(m % 2 for m in ms))
        for p in range(len(ms)):
            vals = {r[p] for r in t}
            if len(vals) == 1:
                assert vals == {1} and ms[p] % 2 == 0
    assert rows_ge6 and kinds == 66 and transparent == with_three   # every knot with l >= 3 allows every row
    # The spent knot with three even blocks (2, 2, 4): three rows, nothing forced alone, one received 0 forces the
    # other two bits to 1, and two received 0s leave no row.
    t = projected(0, (0, 0, 0))
    assert t == {(0, 1, 1), (1, 0, 1), (1, 1, 0)}
    assert all(len({r[p] for r in t}) == 2 for p in range(3))
    assert {r for r in t if r[0] == 0} == {(0, 1, 1)} and not {r for r in t if r[0] == r[1] == 0}
    if not quiet:
        print(f"§3 knot tables: of {kinds} kinds (available names, hank counts), the empty ones and the four forcing "
              f"kinds are as stated; every forced bit is a one; tables with four or more places force nothing.")
    return kinds


def check_menu_census(depth, quiet=False):
    states = pairs_n = legal = by_prop = 0
    for pairs, h in census(depth):
        states += 1
        for x, y in representative_pairs(pairs):
            k = len(pairs) + 1
            net = Net(pairs + ((x, y),))
            verdict, _, _ = propagate(net)
            law = may_meet(h, x, y)
            assert law == (verdict == 'ok'), (pairs, x, y)
            assert law == bool(pay(h, x, y, first_name(k))) if k <= 4 else True
            pairs_n += 1
            legal += law
            by_prop += (not law) and verdict == 'contradiction'
    assert (states, pairs_n, legal, by_prop) == {5: (2881, 58043, 55554, 0), 6: (55555, 1492433, 1353280, 0)}[depth]
    if not quiet:
        print(f"§3 menu: {states:,} states through {depth} births, {pairs_n:,} candidate pairs (one per pair of knots), "
              f"{legal:,} may meet; propagation agrees on every pair; illegal pairs without an empty knot table: "
              f"{by_prop}.")
    return states, pairs_n, legal, by_prop


HANDBUILT = [(1, 2), (3, 4), (5, 6), (7, 8), (21, 27), (9, 10), (11, 39), (12, 45), (13, 51), (14, 57), (15, 16),
             (17, 69), (18, 75)]


def check_handbuilt(quiet=False):
    h = replay(HANDBUILT)[-1]
    assert not may_meet(h, 19, 81)
    assert not pay(h, 19, 81, first_name(len(HANDBUILT) + 1))
    net = Net(HANDBUILT + [(19, 81)])
    verdict, rounds, site = propagate(net)
    assert verdict == 'contradiction' and site == ('knot', 0) and single_step(net)
    assert not net.avail[0] and sorted(net.inc[i][2] for i in net.kinc[0]) == [2, 2, 4] and rounds == 3
    if not quiet:
        print(f"§3 hand-built history: after 13 births the pair (19,81) may not meet; no knot table is empty, the "
              f"one-step rule calls it legal, and propagation finds the contradiction at the seed in round {rounds}.")
    return rounds


# =====================================================================================================================
# Section 5: what the full states keep (LINK-COUNT-20261217-001).
# =====================================================================================================================

def full_state_counts(pairs):
    """Z = number of full allowed states (available and spent names), and C(x, y) = agreements - disagreements for one
    representative pair of names per pair of knots."""
    net = Net(pairs)
    K = net.K
    l = [len(a) for a in net.avail]
    spent = net.links

    def N(v, c):
        return sum(comb(l[v], k) for k in range(l[v] + 1) if k + c in W0)

    def T(v, c):                       # sum over allowed letter words at v of (-1)^(first letter)
        return sum(comb(l[v] - 1, k) - (comb(l[v] - 1, k - 1) if k else 0) for k in range(l[v] + 1) if k + c in W0)

    def S(v, c):                       # sum of (-1)^(x1 + x2) for two names of v
        return sum((comb(l[v] - 2, k) - 2 * (comb(l[v] - 2, k - 1) if k else 0) + (comb(l[v] - 2, k - 2) if k >= 2 else 0))
                   for k in range(l[v] + 1) if k + c in W0)
    Z = 0
    C = defaultdict(int)
    for s in product((0, 1), repeat=len(spent)):
        c = [0] * K
        for bit, (a, b, _) in zip(s, spent):
            c[a] += bit
            c[b] += bit
        base = [N(v, c[v]) for v in range(K)]
        prod_all = 1
        for x in base:
            prod_all *= x
        Z += prod_all
        for u, v in combinations(range(K), 2):
            p = T(u, c[u]) * T(v, c[v])
            for w in range(K):
                if w not in (u, v):
                    p *= base[w]
            C[u, v] += p
        for v in range(K):
            if l[v] >= 2:
                p = S(v, c[v])
                for w in range(K):
                    if w != v:
                        p *= base[w]
                C[v, v] += p
    return Z, dict(C)


def check_link_counts(quiet=False):
    expected_Z = [4464786, 4464786, 4464786, 4463762, 4463762, 4463762, 4463778]
    sums = []
    for pairs, z in zip(SEVEN, expected_Z):
        Z, C = full_state_counts(pairs)
        assert Z == z
        net = Net(pairs)
        h = replay(pairs)[-1]
        links = defaultdict(int)
        for a, b, _ in net.links:
            links[frozenset((a, b))] += 1
        linked = sorted((c for (u, v), c in C.items() if u != v and links.get(frozenset((u, v)))), reverse=True)
        unlinked = sorted(c for (u, v), c in C.items() if u != v and not links.get(frozenset((u, v))))
        kind = {4464786: 0, 4463762: 1, 4463778: 2}[Z]
        assert (linked, unlinked) == [([2146, 2146, 1074, 1074], [66, 82]), ([2146, 1122, 1106, 1090, 1074], [50]),
                                      ([2178, 1106, 1106, 1106, 1106], [34])][kind]
        for (u, v), c in C.items():
            if u != v and links.get(frozenset((u, v)), 0) == 2:
                assert c >= 2146
        sums.append({p: C[min(a), max(a)] + C[min(b), max(b)]
                     for p, (a, b) in {'01|23': ((0, 1), (2, 3)), '02|13': ((0, 2), (1, 3)),
                                       '03|12': ((0, 3), (1, 2))}.items()})
    assert sums[0] == {'01|23': 3220, '02|13': 3220, '03|12': 148}
    assert sums[1] == sums[2] == {'01|23': 3220, '02|13': 148, '03|12': 3220}
    assert sums[3] == sums[5] == {'01|23': 3220, '02|13': 1172, '03|12': 2196}
    assert sums[4] == {'01|23': 3220, '02|13': 2196, '03|12': 1172}
    assert sums[6] == {'01|23': 2212, '02|13': 2212, '03|12': 2212}
    for k, net in enumerate(Net(p) for p in SEVEN[:6]):     # the least sum falls on the ring's pairing in kind one
        (ring,) = rings(net)
        name = '|'.join(''.join(str(v) for v in sorted(part)) for part in sorted(ring, key=min))
        assert min(sums[k], key=sums[k].get) == name
    # Counting each allowed word once instead: draws 3 and 4 agree under both renamings.
    n3, h3 = Net(DRAW3), replay(DRAW3)[-1]
    n4, h4 = Net(DRAW4), replay(DRAW4)[-1]

    def words_once(net, h):
        H = missing_words(h, net.names)
        out = {}
        for u, v in combinations(range(net.K), 2):
            i, j = net.names.index(net.avail[u][0]), net.names.index(net.avail[v][0])
            out[u, v] = -sum(1 if (m >> i & 1) == (m >> j & 1) else -1 for m in H)
        return out
    o3, o4 = words_once(n3, h3), words_once(n4, h4)
    _, C3 = full_state_counts(DRAW3)
    _, C4 = full_state_counts(DRAW4)
    for pi in [(1, 0, 2, 3), (1, 2, 0, 3)]:
        assert all(o3[u, v] == o4[tuple(sorted((pi[u], pi[v])))] for u, v in o3)
        assert any(C3[u, v] != C4[tuple(sorted((pi[u], pi[v])))] for u, v in o3)
    # A birth on (i, j) gives each full state 32 + [x_i = x_j] completions under the law, so weighting a pair by the
    # full-state count after its birth separates a linked pair from an unlinked one only by about 1 + 7e-6.
    Z0, C0 = full_state_counts(SEVEN[0])
    for (x, y), (u, v) in [((5, 10), (0, 1)), ((10, 16), (1, 2))]:
        Z1, _ = full_state_counts(SEVEN[0] + ((x, y),))
        assert 2 * Z1 == 64 * Z0 + Z0 + C0[u, v]
    ratio = Fr(64 * Z0 + Z0 + C0[0, 1], 64 * Z0 + Z0 + C0[1, 2])
    assert Fr(7, 10**6) < ratio - 1 < Fr(72, 10**7)
    cs = [c for (u, v), c in C0.items() if u != v]
    ratio_max = Fr(65 * Z0 + max(cs), 65 * Z0 + min(cs))          # over every pair of knots, 2,146 against 66
    assert (max(cs), min(cs)) == (2146, 66) and Fr(716, 10**8) < ratio_max - 1 < Fr(717, 10**8)
    if not quiet:
        print(f"§3 weighting by joint states: after a birth each allowed joint state has 32 + [x_i = x_j] completions; in the "
              f"ring history the pair from knots 0, 1 outweighs the pair from knots 1, 2 by a factor 1 + {float(ratio - 1):.2e}, "
              f"and any two pairs differ by at most 1 + {float(ratio_max - 1):.3e}.")
        print("§3 joint states: the totals 4,464,786, 4,463,762 and 4,463,778, linked pairs of knots at least 1,074 "
              "(doubled at least 2,146) and unlinked at most 82, the pairing sums 148 against 3,220, and words "
              "counted once agreeing under the renaming, all as stated.")
    return sums


# =====================================================================================================================

# =====================================================================================================================
# Sections 6 to 8 of the paper: three holders (THIRD-KNOT-20261218-001), the flip menu (FLIP-MENU-20261218-001) and
# the referee's probe of three-name flips (FLIP-MENU referee, section 7b).  Tables come from THIRD-KNOT's own engine,
# variant.py (copied beside this file, with the rule set by set_rule); holders, checks and hanks are computed here.
# The code keeps the literature's names (block, check) in its identifiers.
# =====================================================================================================================

import os
from collections import Counter, deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variant as vt                     # noqa: E402

ODD = frozenset({1, 3, 5, 7})
EVEN = frozenset({0, 2, 4, 6, 8})


def ones(m):
    return bin(m).count('1')


def rank2(vectors):
    """Rank over the two-element field of vectors given as bit masks."""
    basis = {}
    for v in vectors:
        while v:
            p = v.bit_length() - 1
            if p in basis:
                v ^= basis[p]
            else:
                basis[p] = v
                break
    return len(basis)


def kernel2(n, cols):
    """A basis of the checks: lam in GF(2)^n (bit v = knot v) with |lam & c| even for every column c."""
    piv = {}
    for v in cols:
        for p in sorted(piv, reverse=True):
            if v >> p & 1:
                v ^= piv[p]
        if v:
            p = v.bit_length() - 1
            for q in list(piv):
                if piv[q] >> p & 1:
                    piv[q] ^= v
            piv[p] = v
    out = []
    for f in range(n):
        if f in piv:
            continue
        lam = 1 << f
        for p, m in piv.items():
            if m >> f & 1:
                lam ^= 1 << p
        out.append(lam)
    assert all(ones(lam & c) % 2 == 0 for lam in out for c in cols)
    return out


class Span:
    """The span of the spent names' holder sets, with a canonical remainder (the FLIP-MENU referee's method): two names
    have equal syndromes exactly when their holder sets have equal remainders (FLIP-MENU finding, 'Intuition')."""

    def __init__(self, cols):
        self.basis = {}
        for c in cols:
            while c:
                lb = c & -c
                if lb in self.basis:
                    c ^= self.basis[lb]
                else:
                    self.basis[lb] = c
                    break
        self.piv = sorted(self.basis)

    def canon(self, c):
        for lb in self.piv:
            if c & lb:
                c ^= self.basis[lb]
        return c


def mask(hs):
    m = 0
    for v in hs:
        m ^= 1 << v
    return m


class Hist:
    """The holders of every name of a history under a holder cap; no table."""

    def __init__(self, cap=3, pairs=()):
        self.cap = cap
        self.holders = {n: (0,) for n in range(1, 9)}
        self.names = {0: tuple(range(1, 9))}
        self.live = set(range(1, 9))
        self.K = 1
        self.pairs = []
        for x, y in pairs:
            self.birth(x, y)

    def birth(self, x, y):
        assert x != y and x in self.live and y in self.live, (x, y)
        k = self.K
        for z in (x, y):
            self.holders[z] += (k,)
            if len(self.holders[z]) >= self.cap:
                self.live.discard(z)
        first = 9 + 6 * (k - 1)
        self.names[k] = (x, y) + tuple(range(first, first + 6))
        for f in range(first, first + 6):
            self.holders[f] = (k,)
            self.live.add(f)
        self.K = k + 1
        self.pairs.append((x, y))
        return self

    def spent(self):
        return [n for n in self.holders if n not in self.live]

    def cols(self, knots=None):
        m = -1 if knots is None else mask(knots)
        return [mask(self.holders[n]) & m for n in self.spent()]

    def T(self):
        return sum(1 for n in self.live if len(self.holders[n]) >= 2)

    def checks_dim(self, knots=None):
        n = self.K if knots is None else len(knots)
        return n - rank2(self.cols(knots))

    def own(self):
        o = [0] * self.K
        for n in self.live:
            if len(self.holders[n]) == 1:
                o[self.holders[n][0]] += 1
        return o

    def full(self):
        return [v for v in range(self.K) if all(n in self.live for n in self.names[v])]

    def classes(self):
        by = defaultdict(list)
        for n in sorted(self.live):
            by[self.holders[n]].append(n)
        return sorted(by.items())

    def lemma_a(self):
        """Lemma A's condition: two full knots, or a full knot holding both or neither name of every pair."""
        fk = set(self.full())
        if len(fk) >= 2:
            return True
        if not fk:
            return False
        cl = [set(h) for h, _ in self.classes()]
        return all(not (fk <= (cl[i] ^ cl[j])) for i in range(len(cl)) for j in range(i + 1, len(cl)))

    def lemma_b(self):
        """Lemma B's condition: the checks made only of rich knots (five or more own names) have dimension two or more."""
        o = self.own()
        return self.checks_dim([v for v in range(self.K) if o[v] >= 5]) >= 2

    def knot_graph(self):
        adj = [set() for _ in range(self.K)]
        for hs in self.holders.values():
            if len(hs) >= 2:
                for a in hs:
                    adj[a].update(b for b in hs if b != a)
        return adj

    def d(self, x, y, adj=None):
        """Least steps from a holder of x to a holder of y in the knot graph (0 when they share a holder)."""
        adj = adj or self.knot_graph()
        A, B = set(self.holders[x]), set(self.holders[y])
        if A & B:
            return 0
        seen = {a: 0 for a in A}
        q = deque(A)
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w not in seen:
                    seen[w] = seen[u] + 1
                    if w in B:
                        return seen[w]
                    q.append(w)
        return -1

    def syndrome_keys(self):
        sp = Span(self.cols())
        return {n: sp.canon(mask(self.holders[n])) for n in self.live}

    def s_menu(self):
        """The syndrome rule S (FLIP-MENU, Lemma F1): x, y may meet when their syndromes are equal and nonzero."""
        key = self.syndrome_keys()
        by = defaultdict(list)
        for n in sorted(self.live):
            if key[n]:
                by[key[n]].append(n)
        adj = {n: set() for n in self.live}
        for grp in by.values():
            for n in grp:
                adj[n] = set(grp) - {n}
        return adj, key

    def allowed_bound(self):
        """log2 of the bound of Lemma 5.7 on the allowed share a, minimised over R = knots with at least t own names."""
        o = self.own()
        best = 0.0
        for t in range(3, 9):
            R = [v for v in range(self.K) if o[v] >= t]
            if not R:
                continue
            val = -self.checks_dim(R) + sum(math.log2(1 + 2.0 ** (2 - o[v])) for v in R)
            best = min(best, val)
        return best

    def blocks(self):
        """Blocks of the incidence graph of knots and spent names: list of edge lists ((knot, name) pairs)."""
        edges = [(v, n) for n in self.spent() for v in self.holders[n]]
        verts = [('k', v) for v in range(self.K)] + [('n', n) for n in self.spent()]
        adj = defaultdict(list)
        for e, (v, n) in enumerate(edges):
            adj[('k', v)].append((('n', n), e))
            adj[('n', n)].append((('k', v), e))
        disc, low, out, stack, t = {}, {}, [], [], [0]

        def dfs(u, pe):
            disc[u] = low[u] = t[0]
            t[0] += 1
            for w, e in adj[u]:
                if e == pe:
                    continue
                if w not in disc:
                    stack.append(e)
                    dfs(w, e)
                    low[u] = min(low[u], low[w])
                    if low[w] >= disc[u]:
                        comp = []
                        while True:
                            f = stack.pop()
                            comp.append(edges[f])
                            if f == e:
                                break
                        out.append(comp)
                elif disc[w] < disc[u]:
                    stack.append(e)
                    low[u] = min(low[u], disc[w])
        for u in verts:
            if u not in disc:
                dfs(u, None)
        return out

    def largest_hank_knots(self):
        bl = self.blocks()
        return max((len({v for v, _ in comp}) for comp in bl), default=0)

    def hank_key(self, reading=1):
        """Labelled hank data with three holders (THIRD-KNOT's reading 1; its referee's reading 2, where a spent name that
        is a cut point also records its holders), ported from THIRD-KNOT referee-R1/code/eng.py."""
        bl = self.blocks()
        vb = defaultdict(list)
        lab, tree = {}, defaultdict(set)
        for i, comp in enumerate(bl):
            cnt = Counter(v for v, _ in comp)
            lab[('B', i)] = ('B', tuple(sorted(cnt.items())))
            tree[('B', i)]
            for v, n in comp:
                for x in (('k', v), ('n', n)):
                    if i not in vb[x]:
                        vb[x].append(i)
        for x, bs in vb.items():
            if len(bs) >= 2:
                lab[x] = ('K', x[1]) if x[0] == 'k' else (('N',) if reading == 1 else ('N', self.holders[x[1]]))
                for i in bs:
                    tree[x].add(('B', i))
                    tree[('B', i)].add(x)
        for v in range(self.K):
            if ('k', v) not in vb:
                lab[('k', v)] = ('K', v)
                tree[('k', v)]

        def canon(u, p):
            return repr(lab[u]) + '(' + ','.join(sorted(canon(w, u) for w in tree[u] if w != p)) + ')'
        seen, comps = set(), []
        for u0 in list(tree):
            if u0 in seen:
                continue
            comp, todo = {u0}, [u0]
            while todo:
                u = todo.pop()
                for w in tree[u]:
                    if w not in comp:
                        comp.add(w)
                        todo.append(w)
            seen |= comp
            best = None
            for u in comp:
                if u[0] == 'k':
                    key = (u[1], 0)
                elif u[0] == 'B':
                    key = (min(k for k, _ in lab[u][1]), 1)
                else:
                    continue
                if best is None or key < best[0]:
                    best = (key, u)
            comps.append(canon(best[1], None))
        av = tuple((n, self.holders[n]) for n in sorted(self.live))
        return tuple(sorted(comps)), av


def vt_state(pairs, cap=3):
    st = vt.State(cap=cap)
    for x, y in pairs:
        st.birth(x, y)
    return st


def class_children(st, adj):
    """One child per legal pair of holder classes, on the lowest names (THIRD-KNOT's enumeration)."""
    by = defaultdict(list)
    for v in sorted(st.live):
        by[tuple(st.holders[v])].append(v)
    cl = sorted(by.items())
    out = []
    for i in range(len(cl)):
        for j in range(i, len(cl)):
            na, nb = cl[i][1], cl[j][1]
            if i == j and len(na) < 2:
                continue
            x, y = (na[0], na[1]) if i == j else (na[0], nb[0])
            if adj(x, y):
                out.append((x, y))
    return out


def cap3_census(depth):
    """Every history of the variant (cap three, W0, legality L1) through `depth` births, one per legal pair of holder
    classes on the lowest names.  Returns (pairs, root, menu adjacency, one-letter mask, live names) per state."""
    vt.set_rule(W0)
    out = []
    front = [vt.State(cap=3)]
    for d in range(depth + 1):
        nxt = []
        for st in front:
            adj, single = st.menu()
            out.append((list(st.pairs), st.h, adj, single, sorted(st.live)))
            if d < depth:
                for x, y in class_children(st, lambda a, b: adj[a] >> b & 1):
                    nxt.append(st.copy().birth(x, y))
        front = nxt
    return out


def check_third_census(depth, quiet=False):
    """Through `depth` births: the identity T + 2S = 2(K - 1); Lemmas A and B against the exact menu; the post hoc account
    (two or more checks: complete; one check: the parity rule); one-letter differences; separations under both readings."""
    states = cap3_census(depth)
    per = Counter(len(p) for p, *_ in states)
    tab = Counter()
    groups = {1: defaultdict(list), 2: defaultdict(list)}
    c1_pairs = 0
    for pairs, root, adj, single, live in states:
        H = Hist(3, pairs)
        K, S, T = H.K, len(H.spent()), H.T()
        assert T + 2 * S == 2 * (K - 1)
        c = H.checks_dim()
        assert c >= 1 + T // 2 and T % 2 == 0
        L = len(live)
        complete = all(ones(adj[v]) == L - 1 for v in live)
        a, b = H.lemma_a(), H.lemma_b()
        tab['complete'] += complete
        tab['A'] += a
        tab['B'] += b
        if a or b:
            assert complete, ('Lemma A or B refuted', pairs)
        if c >= 2:
            tab['c>=2'] += 1
            assert complete, ('two checks, incomplete', pairs)
        else:
            assert c == 1
            tab['c=1'] += 1
            lam = kernel2(K, H.cols())[0]
            par = {n: ones(mask(H.holders[n]) & lam) % 2 for n in live}
            for i, x in enumerate(live):
                for y in live[i + 1:]:
                    c1_pairs += 1
                    assert bool(adj[x] >> y & 1) == (par[x] == par[y]), ('parity rule', pairs, x, y)
        if pairs:
            tab['one-letter'] += single != 0
        menu_sig = tuple(adj[v] for v in live)
        for r in (1, 2):
            groups[r][H.hank_key(r)].append((pairs, root, menu_sig))
    res = {}
    for r in (1, 2):
        top = {k: g for k, g in groups[r].items() if len(g[0][0]) == depth}      # the histories with `depth` births
        multi = [g for g in top.values() if len(g) > 1]
        sep = sum(1 for g in multi if len({root for _, root, _ in g}) > 1)
        allsep = sum(1 for g in multi if len({root for _, root, _ in g}) == len(g))
        msep = sum(1 for g in multi if len({m for *_, m in g}) > 1)
        res[r] = (len(top), len(multi), sum(len(g) for g in multi), sep, allsep, msep)
        assert all(len(g) == 1 for k, g in groups[r].items() if len(g[0][0]) < depth)
    if depth == 4:
        assert [per[d] for d in range(5)] == [1, 1, 6, 81, 2023]
        assert (tab['complete'], tab['A'], tab['B'], tab['c>=2'], tab['c=1'], c1_pairs) == (2100, 958, 1781, 2099, 13, 4314)
        assert tab['one-letter'] == 2111
        assert res[1] == (1906, 79, 196, 79, 79, 3) and res[2] == (2007, 5, 21, 5, 5, 3)
    if not quiet:
        print(f"§4-5 census (cap three, W0, L1) through {depth} births: {sum(per.values())} states "
              f"({', '.join(str(per[d]) for d in range(depth + 1))}); T + 2S = 2(K - 1) and c >= 1 + T/2 at every one; "
              f"Lemma A's condition at {tab['A']}, Lemma B's at {tab['B']}, never with an incomplete menu; "
              f"{tab['complete']} complete; c >= 2 at {tab['c>=2']} (all complete); c = 1 at {tab['c=1']}, the parity rule "
              f"exact on all {c1_pairs:,} pairs; two missing words one letter apart at {tab['one-letter']} of "
              f"{len(states) - 1} states after the first birth.")
        for r in (1, 2):
            g, m, h, s, a, ms = res[r]
            print(f"§4 separation at {depth} births, {('coarse', 'fine')[r - 1]} hank data: {g:,} groups, {m} of two or more ({h} histories); {s} "
                  f"hold two different tables ({a} with every member's table different); menus differ in {ms}.")
    return states, groups, res


def system_table(knots, spent, W=W0):
    """Brute force for a small system that need not be a history: knots as lists of names, spent names quantified
    away.  Returns (available names, set of missing words as bit masks over them)."""
    names = sorted({n for k in knots for n in k} - set(spent))
    sp = sorted(spent)
    idx = {n: i for i, n in enumerate(names)}
    sidx = {n: i for i, n in enumerate(sp)}
    amask = [sum(1 << idx[n] for n in k if n in idx) for k in knots]
    smask = [sum(1 << sidx[n] for n in k if n in sidx) for k in knots]
    reach = {tuple(ones(t & m) for m in smask) for t in range(1 << len(sp))}
    memo = {}

    def allowed(p):
        if p not in memo:
            memo[p] = any(all(a + b in W for a, b in zip(p, t)) for t in reach)
        return memo[p]
    missing = {u for u in range(1 << len(names)) if not allowed(tuple(ones(u & m) for m in amask))}
    return names, missing


def system_menu(names, missing):
    """L1 on a brute-force table: x, y may meet when two missing words differ exactly at x and y."""
    out = {}
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            e = (1 << i) | (1 << j)
            out[names[i], names[j]] = any((u ^ e) in missing for u in missing)
    return out


def missing_count(st):
    return vt.count_words(st.h, st.live)


def pair_weight(st, x, y):
    """Unordered pairs of missing words that differ exactly at x and y."""
    z = vt.cofactors(st.h, x, y)
    rest = set(st.live) - {x, y}
    return vt.count_words(vt.AND(z[0, 0], z[1, 1]), rest) + vt.count_words(vt.AND(z[0, 1], z[1, 0]), rest)


def class_pairs(H):
    cl = H.classes()
    out = []
    for i in range(len(cl)):
        for j in range(i, len(cl)):
            na, nb = cl[i][1], cl[j][1]
            if i == j and len(na) < 2:
                continue
            out.append(((na[0], na[1]) if i == j else (na[0], nb[0]),
                        comb(len(na), 2) if i == j else len(na) * len(nb)))
    return out


def check_third_examples(quiet=False):
    """The engine at cap two; the separating systems and histories; Lemma A outside histories; the menu account outside
    histories; the count weights at two states against the bound of Proposition 6.6."""
    vt.set_rule(W0)
    law_states = 0
    for pairs, h in census(4):                       # cap two is the law, diagram for diagram
        st = vt_state(pairs, cap=2)
        assert vt.count_words(st.h, st.live) == paths(h)
        adj, single = st.menu()
        ladj = menu(h)[0]
        assert single == 0 and all(adj[v] == ladj[v] for v in st.live)
        law_states += 1
    assert law_states == 203
    # three knots: three names held by all three, against three names held by two and one held by all three
    own = lambda v: [100 + 10 * v + i for i in range(5)]
    _, mA = system_table([[1, 2, 3] + own(v) for v in range(3)], {1, 2, 3})
    _, mB = system_table([[1, 2, 4] + own(0), [1, 3, 4] + own(1), [1, 2, 3] + own(2)], {1, 2, 3, 4})
    assert (len(mA), len(mB)) == (22950, 0)
    # two histories of five knots with equal labelled hank data (reading 1), and two inside one hank (reading 2)
    out = {}
    for p, q in [([(1, 2), (3, 4), (5, 1), (3, 5)], [(1, 2), (3, 4), (5, 3), (1, 5)]),
                 ([(1, 2), (3, 4), (1, 3), (2, 4)], [(1, 2), (3, 1), (4, 2), (3, 4)])]:
        Hp, Hq = Hist(3, p), Hist(3, q)
        assert Hp.checks_dim() == Hq.checks_dim() == 2           # two checks, yet a is 0.270 and 0.290
        sp, sq = vt_state(p), vt_state(q)
        assert sp.live == sq.live and sp.h != sq.h
        n = missing_count(sp)
        assert n == missing_count(sq)
        r1, r2 = Hp.hank_key(1) == Hq.hank_key(1), Hp.hank_key(2) == Hq.hank_key(2)
        weights, wq = {}, {}
        for (x, y), _ in class_pairs(Hp):
            weights[x, y] = pair_weight(sp, x, y)
            wq[x, y] = pair_weight(sq, x, y)
        assert [xy for xy, _ in class_pairs(Hp)] == [xy for xy, _ in class_pairs(Hq)]
        ndiff = sum(weights[k] != wq[k] for k in weights)
        L = len(sp.live)
        a = 1 - Fr(n, 2 ** L)
        bound = (1 - a) / (1 - 2 * a)
        ratio = Fr(max(weights.values()), min(weights.values()))
        assert ratio <= bound
        out[tuple(p)] = (n, r1, r2, L, float(a), float(bound), float(ratio), len(weights), ndiff)
    (n1, r11, r12, L1, a1, b1, q1, c1, e1), (n2, r21, r22, L2, a2, b2, q2, c2, e2) = out.values()
    assert (c1, e1, c2, e2) == (26, 8, 15, 4)                     # press.txt: weights differ for 8 of 26 and 4 of 15
    assert (n1, r11, r12, n2, r21, r22) == (391835672, True, False, 190576656, True, True)
    assert (round(q1, 4), round(q2, 4)) == (1.5491, 1.5974)       # referee-R1/out/press.txt, lines 3 and 4
    assert (round(b1, 3), round(b2, 3)) == (1.588, 1.691)
    joined = []
    for p in ([(1, 2), (3, 4), (1, 3), (2, 4)], [(1, 2), (3, 1), (4, 2), (3, 4)]):
        H = Hist(3, p)
        joined.append(sorted({tuple(sorted(hs[1:])) for n, hs in H.holders.items() if n in H.spent()}))
    assert joined == [[(1, 3), (1, 4), (2, 3), (2, 4)], [(1, 2), (1, 3), (2, 4), (3, 4)]]
    # Lemma A needs the history: two full knots on the same eight names
    namesA, mA2 = system_table([list(range(1, 9)), list(range(1, 9)), [9] + list(range(20, 27)),
                                list(range(20, 27)) + [10]], set(range(20, 27)))
    legalA = system_menu(namesA, mA2)
    assert len(mA2) == 504 and not legalA[1, 9] and sum(not v for v in legalA.values()) == 16 and len(legalA) == 45
    # the post hoc account fails outside histories: two checks, an incomplete menu
    K1 = [[1000, 1001, 1002, 1003, 1009, 1010, 1011, 1012], [1008, 1013, 1014, 1015, 1016, 1017, 1018, 1019],
          [1000, 1004, 1005, 1006, 1007, 1020, 1021, 1022], [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008]]
    sp1 = set(range(1000, 1008))
    names1, m1 = system_table(K1, sp1)
    legal1 = system_menu(names1, m1)
    cols = [mask([v for v, k in enumerate(K1) if n in k]) for n in sorted(sp1)]
    assert 4 - rank2(cols) == 2 and len(m1) == 16128
    assert sum(not v for v in legal1.values()) == 56 and len(legal1) == 105
    if not quiet:
        print(f"§4 engine: at cap two it gives the law's table and menu on all {law_states} histories through four births.")
        print(f"§4-5 systems: three knots sharing three names held three times miss {len(mA):,} words; the same hank data "
              f"with names held twice and once three times miss {len(mB)}.  Two full knots on one set of names (not a "
              f"history): (1,9) may not meet, 16 of 45 pairs illegal.  Two checks and an incomplete menu (not a history): "
              f"56 of 105 pairs illegal.")
        print(f"§4 histories: (1,2),(3,4),(5,1),(3,5) and (1,2),(3,4),(5,3),(1,5) have equal coarse, not fine, hank data and miss "
              f"{n1:,} words each with different tables; (1,2),(3,4),(1,3),(2,4) and (1,2),(3,1),(4,2),(3,4) have equal "
              f"fine hank data, join born knots {joined[0]} against {joined[1]}, and miss {n2:,} words each with different "
              f"tables.")
        print(f"§5 count weights (Proposition 5.6): the two histories of each pair weigh {e1} of {c1} and {e2} of {c2} "
              f"pairs of holder classes differently; within one history max/min = {q1:.4f} and {q2:.4f}, within the "
              f"bounds (1 - a)/(1 - 2a) = {b1:.4f} and {b2:.4f} (allowed shares a = {a1:.4f}, {a2:.4f}).")


def check_allowed_bound_random(count=400, quiet=False):
    """Lemma 5.7 on random small systems that need not be histories (names with one to three holders, any spent set),
    under W0, with the bound minimised over every set R of knots with two or more own names."""
    rng = random.Random(57)
    done = 0
    while done < count:
        K = rng.randint(2, 5)
        knots, holders = [[] for _ in range(K)], {}
        for _ in range(rng.randint(1, 10)):
            hs = rng.sample(range(K), rng.randint(2, min(3, K)))
            if all(len(knots[v]) < 8 for v in hs):
                n = len(holders)
                holders[n] = hs
                for v in hs:
                    knots[v].append(n)
        for v in range(K):
            while len(knots[v]) < 8:
                n = len(holders)
                holders[n] = [v]
                knots[v].append(n)
        order = list(holders)
        rng.shuffle(order)
        spent = set(order[:rng.randint(0, min(10, len(order)))])
        if len(holders) - len(spent) > 16:
            continue
        names, missing = system_table(knots, spent)
        a = 1 - Fr(len(missing), 2 ** len(names))
        own = [0] * K
        for n in names:
            if len(holders[n]) == 1:
                own[holders[n][0]] += 1
        cols = [mask(holders[n]) for n in sorted(spent)]
        best = 0.0
        cand = [v for v in range(K) if own[v] >= 2]
        for r in range(1, len(cand) + 1):
            for R in combinations(cand, r):
                m = mask(R)
                val = -(len(R) - rank2([c & m for c in cols])) + sum(math.log2(1 + 2.0 ** (2 - own[v])) for v in R)
                best = min(best, val)
        assert a <= 2 ** best * (1 + 1e-12), (knots, spent)
        done += 1
    if not quiet:
        print(f"§5 Lemma 5.7 on {count} random systems that are not histories (W0, one to three holders per name): "
              f"the bound holds on every one.")


def third_tape(seed, cap, births, mode):
    """THIRD-KNOT's tapes (bench/grow2.py, grow.py): mode 'blind' draws a name uniformly, then a partner uniformly; mode
    'menu' draws by the named draw on L1, from the complete menu when Lemma A (two full knots) or Lemma B certifies it,
    and from the exact diagram otherwise (asserted to happen only within twelve births)."""
    rng = random.Random(seed)
    H = Hist(cap)
    rec = dict(pairs=[], d=[], cert=Counter(), exact=[])
    for k in range(1, births + 1):
        live = sorted(H.live)
        if mode == 'blind':
            how = 'blind'
        elif len(H.full()) >= 2 or H.K == 1:
            how = 'A'
        elif H.lemma_b():
            how = 'B'
        else:
            how = 'exact'
        rec['cert'][how] += 1
        adj = H.knot_graph()
        if how != 'exact':
            x = rng.choice(live)
            y = rng.choice([v for v in live if v != x])
        else:
            assert H.K - 1 <= 12, 'uncertified state beyond the exact range'
            st = vt_state(H.pairs, cap)
            madj, _ = st.menu()
            deg = {v: ones(madj[v]) for v in live}
            elig = [v for v in live if deg[v]]
            n = len(elig)
            ill = comb(len(live), 2) - sum(deg.values()) // 2
            p_link = sum((1 / deg[u] + 1 / deg[w]) / n for u in elig for w in vt.positions(madj[u])
                         if w > u and H.d(u, w, adj) == 1)
            b_link = sum(1 for i, u in enumerate(live) for w in live[i + 1:] if H.d(u, w, adj) == 1) / comb(len(live), 2)
            rec['exact'].append((k, ill, comb(len(live), 2), p_link, b_link))
            x = rng.choice(elig)
            y = rng.choice(sorted(vt.positions(madj[x])))
        rec['pairs'].append((x, y))
        rec['d'].append(H.d(x, y, adj))
        H.birth(x, y)
    rec['H'] = H
    return rec


def share(ds, pred):
    return sum(1 for d in ds if pred(d)) / len(ds)


def check_third_tapes(births=100, seeds=range(1, 17), quiet=False):
    """Growth of the variant against the blind draw (THIRD-KNOT (c)): sixteen tapes at caps three and four."""
    vt.set_rule(W0)
    short = lambda d: d in (1, 2)
    res = {}
    for cap in (3, 4):
        rows = []
        for s in seeds:
            b = third_tape(s, cap, births, 'blind')
            m = third_tape(s, cap, births, 'menu')
            H = m['H']
            rows.append(dict(seed=s, same=m['pairs'] == b['pairs'], ms=share(m['d'], short), bs=share(b['d'], short),
                             ml=share(m['d'], lambda d: d == 1), bl=share(b['d'], lambda d: d == 1), cert=m['cert'],
                             exact=m['exact'], S=len(H.spent()), T=H.T(), c=H.checks_dim(), full=len(H.full()),
                             hank=H.largest_hank_knots() / H.K, bound=H.allowed_bound()))
        res[cap] = rows
    r3, r4 = res[3], res[4]
    full = len(list(seeds)) == 16 and births == 100
    if full:
        assert sum(r['same'] for r in r3) == 15 and [r['seed'] for r in r3 if not r['same']] == [9]
        assert sum(r['cert']['A'] for r in r3) == 1565 and sum(r['cert']['B'] for r in r3) == 34
        assert sum(r['cert']['exact'] for r in r3) == 1
        (k, ill, tot, pl, bl), = [e for r in r3 for e in r['exact']]
        assert (k, ill, tot, round(pl, 3), round(bl, 3)) == (4, 90, 253, 0.552, 0.783)
        t9 = [r for r in r3 if r['seed'] == 9][0]
        assert (t9['ms'], t9['bs'], t9['ml'], t9['bl']) == (0.43, 0.46, 0.14, 0.18)
        assert sum(r['ms'] > r['bs'] for r in r3) == 0 and sum(r['ml'] > r['bl'] for r in r3) == 0
        assert (min(r['S'] for r in r3), max(r['S'] for r in r3)) == (36, 49)
        assert (min(r['full'] for r in r3), max(r['full'] for r in r3)) == (19, 42)
        assert all(r['c'] >= 1 + r['T'] // 2 >= 52 for r in r3)
        assert sum(r['same'] for r in r4) == 16 and sum(r['cert']['exact'] for r in r4) == 0
        assert (round(min(r['bs'] for r in r3), 2), round(max(r['bs'] for r in r3), 2)) == (0.33, 0.47)
        assert (round(min(r['bs'] for r in r4), 2), round(max(r['bs'] for r in r4), 2)) == (0.36, 0.56)
    worst = max(r['bound'] for r in r3)
    if full:
        assert -22.16 < worst < -22.15 and 2 ** worst / (1 - 2 * 2 ** worst) < 2.2e-7   # a <= 2^-22.1, 1 + 2.2e-7
    if not quiet:
        mean = lambda key, rows: sum(r[key] for r in rows) / len(rows)
        print(f"§5 samples, cap three ({len(r3)} x {births} births): {sum(r['same'] for r in r3)} pick the blind "
              f"process's pair at every birth; states certified by Lemma A {sum(r['cert']['A'] for r in r3)}, by Lemma B "
              f"{sum(r['cert']['B'] for r in r3)}, by the exact menu {sum(r['cert']['exact'] for r in r3)} "
              f"{[e[:3] for r in r3 for e in r['exact']]}; short share above the blind sample's on "
              f"{sum(r['ms'] > r['bs'] for r in r3)}, linked on {sum(r['ml'] > r['bl'] for r in r3)}; means "
              f"{mean('ms', r3):.3f} against {mean('bs', r3):.3f} (short), {mean('ml', r3):.3f} against "
              f"{mean('bl', r3):.3f} (linked).")
        print(f"§5 samples at {births} births: spent names {min(r['S'] for r in r3)} to {max(r['S'] for r in r3)}, "
              f"c >= 1 + T/2 >= {min(1 + r['T'] // 2 for r in r3)}, full knots {min(r['full'] for r in r3)} to "
              f"{max(r['full'] for r in r3)}, largest hank {min(r['hank'] for r in r3):.2f} to "
              f"{max(r['hank'] for r in r3):.2f} of the knots; allowed share a <= 2^{worst:.3f} at the end of every sample "
              f"(Lemma 5.7), so count weights lie within a factor 1 + {2 ** worst / (1 - 2 * 2 ** worst):.3e}.")
        print(f"§5 samples, cap four: {sum(r['same'] for r in r4)} of {len(r4)} are the blind samples, every state "
              f"certified; blind short shares {min(r['bs'] for r in r4):.2f} to {max(r['bs'] for r in r4):.2f}.")
    return res


def check_allowed_bound(states, quiet=False):
    """Lemma 5.7 against the exact allowed share at every census state (call before the store is reset)."""
    worst, tight = -1e9, 0
    for pairs, root, adj, single, live in states:
        a = 1 - Fr(vt.count_words(root, live), 2 ** len(live))
        lb = Hist(3, pairs).allowed_bound()
        assert a <= 2 ** lb * (1 + 1e-12), (pairs, float(a), lb)
        if a:
            worst = max(worst, math.log2(a) - lb)
            tight += math.log2(a) - lb > -1e-9
    assert tight >= 1                                   # the seed: a = 130/256 = (1 + 2^-6)/2 exactly
    if not quiet:
        print(f"§5 Lemma 5.7: the bound holds at all {len(states):,} census states, with equality at {tight} "
              f"(the seed among them).")


def depends(h, x):
    return vt.fixes(h, ((x, 0),)) != vt.fixes(h, ((x, 1),))


def flip_keeps(h, x, y):
    z = vt.cofactors(h, x, y)
    return z[0, 0] == z[1, 1] and z[0, 1] == z[1, 0]


def exact_flip(st, H):
    """The exact flip menu on pairs of holder classes: {(x, y): legal} on representatives, with name-pair counts."""
    h = st.h
    dep = {}
    out = {}
    for (x, y), cnt in class_pairs(H):
        for z in (x, y):
            if z not in dep:
                dep[z] = depends(h, z)
        out[x, y] = (dep[x] and dep[y] and flip_keeps(h, x, y), cnt)
    return out, dep


def check_flip_seed(knots, quiet=False):
    """At the seed the flip menu is nonempty exactly under the two parity rules (FLIP-MENU referee, section 7a)."""
    nonempty = []
    for W in knots:
        vt.set_rule(W)
        h = vt.seed()
        legal = depends(h, 1) and depends(h, 2) and flip_keeps(h, 1, 2)
        formula = (all((m in W) == (m + 2 in W) for m in range(7)) and not all((m in W) == (m + 1 in W) for m in range(8)))
        assert legal == formula
        if legal:
            nonempty.append(tuple(sorted(W)))
    assert sorted(nonempty) == [(0, 2, 4, 6, 8), (1, 3, 5, 7)]
    if not quiet:
        print(f"§6 seed (Proposition 6.1): of the {len(knots)} knot rules fixed by counts, the flip menu is nonempty at the seed under "
              f"exactly two, {nonempty[0]} and {nonempty[1]}.")


def check_flip_census(states, groups, quiet=False):
    """On THIRD-KNOT's census states: under the odd rule F = S (Lemma F1), with the distances of its pairs; the joins it
    reads (both readings); and the even rule gives the odd rule's F.  Call while the census store is live (W0 roots)."""
    w0_roots = {tuple(pairs): root for pairs, root, *_ in states}
    vt.set_rule(ODD)
    tab = Counter()
    fmenu = {}
    o_roots = {}
    for pairs, root, adj, single, live in states:
        H = Hist(3, pairs)
        st = vt_state(pairs)
        assert sorted(st.live) == live
        L, c = len(live), H.checks_dim()
        assert vt.count_words(st.h, st.live) == 2 ** L - 2 ** (L - c)          # the odd system is consistent
        f, _ = exact_flip(st, H)
        sadj, key = H.s_menu()
        kadj = H.knot_graph()
        legal = set()
        far = 0
        for (x, y), (ok, cnt) in f.items():
            assert ok == (y in sadj[x]), ('F != S', pairs, x, y)
            tab['pairs'] += cnt
            if ok:
                d = H.d(x, y, kadj)
                tab[f'd={d}'] += cnt
                tab['legal'] += cnt
                far += d >= 1
                legal.add((x, y))
        if far:
            tab[f'far at {len(pairs)}'] += 1
        fmenu[tuple(pairs)] = frozenset(legal)
        o_roots[tuple(pairs)] = st.h
    full = len(states) == 2112
    if full:
        assert (tab['pairs'], tab['legal'], tab['d=0'], tab['d=1'], tab['d=2']) == (922413, 163650, 118336, 26680, 18634)
        assert (tab['far at 2'], tab['far at 3'], tab['far at 4']) == (2, 50, 1597)
    sep = {}
    for r in (1, 2):
        multi = [g for k, g in groups[r].items() if len(g) > 1]
        gs = sum(1 for g in multi if len({fmenu[tuple(p)] for p, *_ in g}) > 1)
        told = untold = same_odd = 0
        for g in multi:
            for i in range(len(g)):
                for j in range(i + 1, len(g)):
                    p, q = tuple(g[i][0]), tuple(g[j][0])
                    if fmenu[p] != fmenu[q]:
                        told += 1
                    else:
                        untold += 1
                        same_odd += o_roots[p] == o_roots[q] and w0_roots[p] != w0_roots[q]
        sep[r] = (len(multi), gs, told, told + untold, same_odd)
    if full:
        assert sep[1] == (79, 79, 194, 197, 3) and sep[2] == (5, 5, 45, 48, 3)
    # the advisor's worked case, and the three history pairs no reading of the odd table tells apart
    wc = []
    for p in ([(1, 2), (3, 4), (1, 3), (2, 4)], [(1, 2), (3, 1), (4, 2), (3, 4)]):
        H, st = Hist(3, p), vt_state(p)
        sadj, key = H.s_menu()
        o = H.own()
        knot_pairs = sorted({tuple(sorted((H.holders[x][0], H.holders[y][0]))) for x in sadj for y in sadj[x]
                             if len(H.holders[x]) == 1 and len(H.holders[y]) == 1 and H.holders[x] != H.holders[y]})
        ds = {H.d(x, y) for x in sadj for y in sadj[x] if H.holders[x] != H.holders[y]}
        wc.append((knot_pairs, ds, vt.count_words(st.h, st.live)))
    assert wc[0] == ([(1, 2), (3, 4)], {2}, 2 ** 28 - 2 ** 26) and wc[1] == ([(1, 4), (2, 3)], {2}, 2 ** 28 - 2 ** 26)
    norm = lambda h: tuple(tuple(sorted(xy)) for xy in h)
    p, q = [(1, 2), (1, 3), (2, 9), (3, 9)], [(1, 2), (1, 9), (2, 3), (3, 9)]
    byn = {norm(h): h for h in o_roots}
    if full:
        assert o_roots[byn[norm(p)]] == o_roots[byn[norm(q)]] and w0_roots[byn[norm(p)]] != w0_roots[byn[norm(q)]]
    # the even rule gives the odd rule's flip menu (Lemma F1), checked through three births
    vt.set_rule(EVEN)
    for pairs, root, adj, single, live in states:
        if len(pairs) <= 3:
            H, st = Hist(3, pairs), vt_state(pairs)
            f, _ = exact_flip(st, H)
            assert frozenset(xy for xy, (ok, _) in f.items() if ok) == fmenu[tuple(pairs)]
    if not quiet:
        print(f"§6 odd rule (Lemma 6.2): F = S on all {tab['pairs']:,} name pairs; F allows {tab['legal']:,} ({tab['d=0']:,} at d = 0, "
              f"{tab['d=1']:,} at d = 1, {tab['d=2']:,} at d = 2); states with an F pair at d >= 1: {tab['far at 2']}, "
              f"{tab['far at 3']}, {tab['far at 4']:,} at two, three, four births; the odd system is consistent and misses "
              f"2^L - 2^(L - c) words at every state; the even rule gives the same F through three births.")
        for r in (1, 2):
            g, gs, told, tot, so = sep[r]
            print(f"§6 joins read, {('coarse', 'fine')[r - 1]} hank data: F separates {gs} of {g} groups and tells apart {told} of {tot} history "
                  f"pairs; the other {tot - told} have equal odd tables and different W0 tables.")
        print(f"§6 inside one hank: F pairs the own names of born knots {wc[0][0]} in one history and {wc[1][0]} in the "
              f"other, at d = 2; {wc[0][2]:,} = 2^28 - 2^26 missing words under the odd rule.")
    return fmenu


def f_invariants(H):
    """Lemma F2's invariants I1, I2 and the corollary (i), (ii), (iii) at a state."""
    lams = kernel2(H.K, H.cols())
    e = [sum(1 << i for i, lam in enumerate(lams) if lam >> v & 1) for v in range(H.K)]
    s = {n: 0 for n in H.live}
    for n in H.live:
        for v in H.holders[n]:
            s[n] ^= e[v]
    i1 = all(e) and len(set(e)) == len(e)
    by = defaultdict(list)
    for n in H.live:
        if s[n]:
            by[s[n]].append(n)
    i2 = all(len(by[s[n]]) == 2 and s[n] not in set(e) and len({H.holders[m] for m in by[s[n]]}) == 1
             for n in H.live if len(H.holders[n]) >= 2 and s[n])
    sadj, _ = H.s_menu()
    same = {n: {m for m in H.live if m != n and H.holders[m] == H.holders[n]} for n in H.live}
    cor1 = all(sadj[n] == same[n] for n in H.live)
    cor2 = 2 * H.checks_dim() == 2 * H.K - len(H.spent())
    hanks = [{v for v, _ in comp} for comp in H.blocks()]
    cor3 = all(len(b) == H.cap for b in hanks if len(b) > 1)
    return i1, i2, cor1, cor2, cor3


def check_flip_own(quiet=False):
    """F's own histories from the seed under the odd rule: exact through four births, by S through six (caps 3, 4)."""
    vt.set_rule(ODD)
    res = {}
    for cap in (3, 4):
        front = [[]]
        exact_states = exact_pairs = 0
        per = []
        for d in range(7):
            per.append(len(front))
            nxt = []
            for pairs in front:
                H = Hist(cap, pairs)
                sadj, _ = H.s_menu()
                kadj = H.knot_graph()
                assert all(H.d(x, y, kadj) == 0 for x in sadj for y in sadj[x])
                assert all(f_invariants(H))
                if d <= 4:
                    st = vt_state(pairs, cap)
                    f, _ = exact_flip(st, H)
                    for (x, y), (ok, cnt) in f.items():
                        assert ok == (y in sadj[x])
                        exact_pairs += cnt
                    exact_states += 1
                if d < 6:
                    for x, y in class_children(H, lambda a, b: b in sadj[a]):
                        nxt.append(pairs + [(x, y)])
            front = nxt
        res[cap] = (per, exact_states, exact_pairs)
    assert res[3] == ([1, 1, 3, 13, 77, 571, 5078], 95, 39094)
    assert res[4] == ([1, 1, 3, 14, 88, 697, 6641], 107, 48167)
    if not quiet:
        for cap in (3, 4):
            per, es, ep = res[cap]
            print(f"§6 F's own histories, cap {cap}: {sum(per):,} states through six births ({', '.join(map(str, per))}); "
                  f"exact F = S at the {es} states through four births ({ep:,} name pairs); no pair at d >= 1, and I1, I2 and "
                  f"the corollary (i) to (iii) hold, at every state.")


def flip_tape(seed, cap, births):
    """The named draw on F (by S): a name with a partner uniformly (ascending), then a partner uniformly (ascending)."""
    rng = random.Random(seed)
    H = Hist(cap)
    ds = []
    for k in range(births):
        sadj, key = H.s_menu()
        assert 2 * H.checks_dim() == 2 * H.K - len(H.spent())
        elig = [n for n in sorted(H.live) if sadj[n]]
        x = rng.choice(elig)
        y = rng.choice(sorted(sadj[x]))
        ds.append(H.d(x, y))
        H.birth(x, y)
    sadj, key = H.s_menu()
    return ds, H, len({key[n] for n in H.live if key[n]})


def check_flip_tapes(births=100, seeds=range(1, 17), quiet=False):
    rows = {}
    for cap in (3, 4):
        rows[cap] = []
        for s in seeds:
            ds, H, ncls = flip_tape(s, cap, births)
            rows[cap].append(dict(d0=all(d == 0 for d in ds), c=H.checks_dim(), cls=ncls, S=len(H.spent()),
                                  hank=H.largest_hank_knots()))
    r3, r4 = rows[3], rows[4]
    assert all(r['d0'] for r in r3 + r4)
    assert all(r['hank'] == 3 for r in r3) and all(r['hank'] == 4 for r in r4)
    if len(list(seeds)) == 16 and births == 100:
        assert (min(r['c'] for r in r3), max(r['c'] for r in r3)) == (77, 85)
        assert (min(r['cls'] for r in r3), max(r['cls'] for r in r3)) == (144, 163)
        assert (min(r['S'] for r in r3), max(r['S'] for r in r3)) == (32, 48)
    if not quiet:
        print(f"§6 flip samples ({len(r3)} x {births} births, caps three and four): every birth at d = 0, so the short "
              f"share is 0 on every sample; largest hank 3 and 4 knots; at cap three c = {min(r['c'] for r in r3)} to "
              f"{max(r['c'] for r in r3)}, {min(r['cls'] for r in r3)} to {max(r['cls'] for r in r3)} syndrome classes, "
              f"{min(r['S'] for r in r3)} to {max(r['S'] for r in r3)} names spent.")


def probe_menus(H):
    """The FLIP-MENU referee's probe: F (equal nonzero syndromes) and T (x, y with different nonzero syndromes and some
    other available z with s(z) = s(x) + s(y))."""
    key = H.syndrome_keys()
    cls = defaultdict(list)
    for n in sorted(H.live):
        cls[key[n]].append(n)
    ks = [k for k in cls if k]
    F = {n: set() for n in H.live}
    T = {n: set() for n in H.live}
    for k in ks:
        for n in cls[k]:
            F[n] = set(cls[k]) - {n}
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            if ks[i] ^ ks[j] in cls:
                for x in cls[ks[i]]:
                    T[x] |= set(cls[ks[j]])
                for y in cls[ks[j]]:
                    T[y] |= set(cls[ks[i]])
    return F, T


def probe_tape(seed, births, mode, marks=()):
    rng = random.Random(seed)
    H = Hist(3)
    ds, apart = [], {}
    for k in range(1, births + 1):
        if mode == 'blind':
            live = sorted(H.live)
            x = rng.choice(live)
            y = rng.choice([v for v in live if v != x])
        else:
            F, T = probe_menus(H)
            adj = {n: (T[n] if mode == 'T' else F[n] | T[n]) for n in H.live}
            elig = [n for n in sorted(H.live) if adj[n]]
            if not elig:
                return ds, apart, k
            x = rng.choice(elig)
            y = rng.choice(sorted(adj[x]))
        ds.append(H.d(x, y))
        H.birth(x, y)
        if k in marks:
            g = H.knot_graph()
            tot = cnt = 0
            for a in range(H.K):
                dist = {a: 0}
                q = deque([a])
                while q:
                    u = q.popleft()
                    for w in g[u]:
                        if w not in dist:
                            dist[w] = dist[u] + 1
                            q.append(w)
                assert len(dist) == H.K
                tot += sum(v for b, v in dist.items() if b > a)
                cnt += sum(1 for b in dist if b > a)
            apart[k] = tot / cnt
    return ds, apart, None


def check_lemma_71(births=100, seeds=range(1, 17), quiet=False):
    """Lemma 7.1 (THREE-FLIP-20261218-001's T1) at every birth of 16 samples of each arm, F or F3 (FT) and F3 alone with F
    only when F3 is empty (TF), under the named process at cap three with this file's random calls (these are not
    THREE-FLIP's tapes, which use a faster draw of the same weighting)."""
    effects = Counter()
    merges = fallback = 0
    for mode in ('FT', 'TF'):
        for seed in seeds:
            rng = random.Random(seed)
            H = Hist(3)
            for k in range(births):
                F, T = probe_menus(H)
                if mode == 'FT':
                    adj = {n: F[n] | T[n] for n in H.live}
                elif any(T.values()):
                    adj = T
                else:
                    adj, fallback = F, fallback + 1
                elig = [n for n in sorted(H.live) if adj[n]]
                x = rng.choice(elig)
                y = rng.choice(sorted(adj[x]))
                key0, c0 = H.syndrome_keys(), H.checks_dim()
                old = [n for n in H.live if n not in (x, y)]
                a, b = key0[x], key0[y]
                spends = sum(len(H.holders[z]) + 1 >= 3 for z in (x, y))
                H.birth(x, y)
                key1, c1 = H.syndrome_keys(), H.checks_dim()
                merge = spends == 2 and a != b
                expected = 1 if spends == 0 else (-1 if merge else 0)
                assert c1 - c0 == expected, (mode, seed, k)
                d = a ^ b
                orbit = (lambda u: min(u, u ^ d)) if merge else (lambda u: u)
                to_new = {}
                for n in old:
                    to_new.setdefault(orbit(key0[n]), set()).add(key1[n])
                    if merge and key0[n] == d:
                        assert key1[n] == 0                      # the witness's class closes
                assert all(len(v) == 1 for v in to_new.values())
                assert len({next(iter(v)) for v in to_new.values()}) == len(to_new)   # no other merge
                merges += merge
                effects[c1 - c0] += 1
                if merge:
                    assert y in T[x]                             # an F3 birth spending both names
    if births == 100 and len(list(seeds)) == 16:
        assert (effects[1], effects[0], effects[-1], merges, fallback) == (2048, 1037, 115, 115, 16)
    if not quiet:
        print(f"§7 Lemma 7.1 at every birth of 32 samples of {births} births (FT and TF, named process, cap three): c "
              f"rose at {effects[1]:,}, stayed at {effects[0]:,} and fell at {effects[-1]:,} births, as the lemma predicts; "
              f"classes merged exactly at the {merges} F3 births that spent both names, and the witness class closed each "
              f"time; TF fell back to F at {fallback} births.")


def check_probe(births=100, seeds=range(1, 17), growth=True, quiet=False):
    """The referee's exploratory probe of three-name flips (FLIP-MENU referee-R1, section 7b; not a frozen design)."""
    _, _, stop = probe_tape(1, births, 'T')
    assert stop == 1                                   # T alone is empty at the seed
    rows = []
    for s in seeds:
        ft, _, st = probe_tape(s, births, 'FT')
        bl, _, _ = probe_tape(s, births, 'blind')
        assert st is None
        rows.append((share(ft, lambda d: d in (1, 2)), share(bl, lambda d: d in (1, 2)), share(ft, lambda d: d == 1),
                     sum(1 for d in ft if d == 0)))
    above = sum(a > b for a, b, _, _ in rows)
    rng_ = lambda i: (min(r[i] for r in rows), max(r[i] for r in rows))
    if len(list(seeds)) == 16 and births == 100:
        assert above == 16 and tuple(round(v, 2) for v in rng_(0)) == (0.42, 0.67)
        assert tuple(round(v, 2) for v in rng_(1)) == (0.33, 0.47) and tuple(round(v, 2) for v in rng_(2)) == (0.27, 0.56)
        assert rng_(3) == (27, 46)
    msg = (f"§7 probe: F3 (the referee's T) alone is empty at the seed; F or F3 beats the blind process's short share on {above} of {len(rows)} "
           f"samples ({rng_(0)[0]:.2f} to {rng_(0)[1]:.2f} against {rng_(1)[0]:.2f} to {rng_(1)[1]:.2f}; linked "
           f"{rng_(2)[0]:.2f} to {rng_(2)[1]:.2f}; {rng_(3)[0]} to {rng_(3)[1]} births at d = 0).")
    if growth:
        marks = (25, 50, 100, 200)
        mean = {}
        for mode in ('FT', 'blind'):
            per = [probe_tape(s, 200, mode, marks)[1] for s in range(1, 5)]
            mean[mode] = [sum(p[m] for p in per) / 4 for m in marks]
        assert [round(v, 2) for v in mean['FT']] == [2.83, 3.89, 4.74, 5.53]
        assert [round(v, 2) for v in mean['blind']] == [2.32, 2.83, 3.23, 3.67]
        inc = [mean['FT'][i + 1] - mean['FT'][i] for i in range(3)]
        msg += (f"  Mean holder steps between knots at 25, 50, 100, 200 births (samples 1 to 4): "
                f"{', '.join(f'{v:.2f}' for v in mean['FT'])} against {', '.join(f'{v:.2f}' for v in mean['blind'])}; "
                f"increments {', '.join(f'{v:.3f}' for v in inc)}.")
    if not quiet:
        print(msg)
def check_flip_w0(states, quiet=False):
    """Under W0 the flip menu is empty and the table depends on every available name (each state in a fresh store)."""
    n = 0
    for pairs, *_ in states:
        vt.set_rule(W0)
        st = vt_state(pairs)
        H = Hist(3, pairs)
        f, dep = exact_flip(st, H)
        assert not any(ok for ok, _ in f.values())
        assert all(depends(st.h, x) for x in st.live)
        n += 1
    if not quiet:
        print(f"§6 W0: the flip menu is empty, and the table depends on every available name, at all {n:,} census states.")


# =====================================================================================================================
# Section 7, the bound as the size grows (HEIGHT-BOUND-20261218-001): Propositions 7.4 and 7.5 at small sizes.
# =====================================================================================================================

def first_held(H, names):
    """For each knot, how many of the given available names it holds first (its maker or, at the seed, the seed)."""
    out = Counter(H.holders[x][0] for x in names)
    return out


def charge_depth(H, charges):
    """Largest depth in the charge tree, given the knot each birth was charged to (birth k charged to charges[k-1])."""
    h = [0]
    for c in charges:
        h.append(h[c] + 1)
    return max(h)


def check_height_bound(states, births=100, seeds=range(1, 17), quiet=False):
    """Proposition 7.4 (counts of available names; the charge constant of the named and blind processes) and Proposition
    7.5 (i)-(iv) (names with a partner) at small sizes; the largest depth in the charge tree, reported."""
    worst = {}
    depth = {}
    # 7.4 and the blind process at caps three and four; the charge: the first holder of the first name drawn
    for cap in (3, 4):
        for s_ in seeds:
            rng = random.Random(s_)
            H = Hist(cap)
            charges = []
            for k in range(births):
                n, live = H.K - 1, sorted(H.live)
                L = len(live)
                assert L >= 8 + 6 * n - 2 * n / (cap - 1)
                fh = first_held(H, live)
                assert max(fh.values()) <= 8
                C = (n + 1) * max(fh.values()) / L
                assert C <= 8 * (n + 1) / L and (cap > 3 or C < 8 / 5)
                worst[('blind', cap)] = max(worst.get(('blind', cap), 0), C)
                x = rng.choice(live)
                y = rng.choice([v for v in live if v != x])
                charges.append(H.holders[x][0])
                H.birth(x, y)
            depth.setdefault(('blind', cap), []).append(charge_depth(H, charges))
    # 7.5 (i): on the flip menu's own samples every available name has a partner; the named process's charge constant
    for cap in (3, 4):
        for s_ in seeds:
            rng = random.Random(s_)
            H = Hist(cap)
            for k in range(births):
                sadj, _ = H.s_menu()
                live = sorted(H.live)
                withp = [x for x in live if sadj[x]]
                assert len(withp) == len(live)
                n = H.K - 1
                C = (n + 1) * max(first_held(H, withp).values()) / len(withp)
                assert C <= 8 * (n + 1) / len(withp)
                worst[('F', cap)] = max(worst.get(('F', cap), 0), C)
                x = rng.choice(withp)
                y = rng.choice(sorted(sadj[x]))
                H.birth(x, y)
    # 7.5 (ii): under F or F3, names with a partner number at least 3n + 7 - Z_n
    lowest = None
    for s_ in seeds:
        rng = random.Random(s_)
        H = Hist(3)
        for k in range(births):
            F, T = probe_menus(H)
            adj = {x: F[x] | T[x] for x in H.live}
            key = H.syndrome_keys()
            n, Z = H.K - 1, sum(1 for x in H.live if key[x] == 0)
            Np = sum(1 for x in H.live if adj[x])
            assert Np >= 3 * n + 7 - Z, (s_, k)
            slack = Np - (3 * n + 7 - Z)
            lowest = slack if lowest is None else min(lowest, slack)
            elig = [x for x in sorted(H.live) if adj[x]]
            x = rng.choice(elig)
            y = rng.choice(sorted(adj[x]))
            H.birth(x, y)
    # 7.5 (iv): under W0, N_p = L at every census state with a full knot and L >= 10 (the census menus)
    iv = 0
    for pairs, root, adj, single, live in states:
        H = Hist(3, pairs)
        if H.full() and len(live) >= 10:
            assert sum(1 for x in live if adj[x]) == len(live)
            iv += 1
    # 7.5 (iii): under the odd rule, N_p >= L - 2 at every census history (the exact menu, rebuilt under O)
    vt.set_rule(ODD)
    iii = 0
    for pairs, *_ in states:
        st = vt_state(pairs)
        madj, _ = st.menu()
        assert sum(1 for x in st.live if madj[x]) >= len(st.live) - 2
        iii += 1
    if len(states) == 2112:
        assert (iii, iv) == (2112, 1500)
    if births == 100 and len(list(seeds)) == 16:
        assert round(worst[('blind', 3)], 3) == 1.391 and round(worst[('F', 3)], 3) == 1.444 and lowest == 1
    if not quiet:
        print(f"§7 Proposition 7.4: on {len(list(seeds))} blind samples of {births} births at caps three and four, "
              f"L >= 8 + 6n - 2n/(cap - 1) and each knot first holds at most eight available names at every state; the "
              f"charge constant C_n is at most {worst[('blind', 3)]:.3f} (cap three, below 8/5) and "
              f"{worst[('blind', 4)]:.3f} (cap four); largest charge-tree depth at {births} births "
              f"{min(depth[('blind', 3)])} to {max(depth[('blind', 3)])} (cap three).")
        print(f"§7 Proposition 7.5: (i) on the flip menu's own samples every available name has a partner at every "
              f"state (caps three and four; C_n at most {worst[('F', 3)]:.3f} and {worst[('F', 4)]:.3f}); (ii) under F or F3 "
              f"N_p >= 3n + 7 - Z_n at every state of {len(list(seeds))} samples (least slack {lowest}); (iii) under the "
              f"odd rule N_p >= L - 2 at all {iii:,} census histories; (iv) under W0, N_p = L at all {iv:,} census "
              f"histories with a full knot.")


PARTS = ['local', 'freefermion', 'rules', 'rings', 'menu', 'counts', 'growth', 'third', 'flip', 'probe', 'height']


def main():
    if not __debug__:
        raise SystemExit("Run Python without -O so the checks are enabled.")
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--only', choices=PARTS, action='append', help='run only these parts (repeatable)')
    ap.add_argument('--quick', action='store_true',
                    help='censuses through five births (law) and three (cap three), no growth samples of the law, '
                         'no flip-menu check under W0 at four births and no probe to 200 births')
    o = ap.parse_args()
    parts = o.only or [p for p in PARTS if not (o.quick and p == 'growth')]
    depth = 5 if o.quick else 6
    depth3 = 3 if o.quick else 4
    t0 = time.time()
    if 'local' in parts:
        check_local_tables(depth)
    if 'freefermion' in parts:
        node_lemma_census()
        check_free_fermion()
        check_exchange()
    if 'rules' in parts:
        knots = check_rule_counts()
        check_labelled_blocks(5, knots)
        check_wiring_example(knots)
        check_complement_mechanism(knots)
        check_any_k2_rule()
    if 'rings' in parts:
        check_junction_order()
    if 'menu' in parts:
        check_forcing_cases()
        check_menu_census(depth)
        check_handbuilt()
    if 'counts' in parts:
        check_link_counts()
    if 'growth' in parts:
        check_growth()
    if 'third' in parts or 'flip' in parts or 'height' in parts:
        states, groups, _ = check_third_census(depth3, quiet='third' not in parts)
        if 'third' in parts:
            check_allowed_bound(states)
            check_allowed_bound_random(300 if o.quick else 2000)
        if 'flip' in parts:
            check_flip_census(states, groups)          # switches the store to the odd rule
        if 'third' in parts:
            check_third_examples()
            check_third_tapes()
        if 'flip' in parts:
            check_flip_seed([W for W in all_rules() if is_knot_rule(W)])
            check_flip_own()
            check_flip_tapes()
            check_flip_w0(states)
    if 'probe' in parts:
        check_probe(growth=not o.quick)
        check_lemma_71()
    if 'height' in parts:
        check_height_bound(states)
    print(f"All checks passed in {time.time() - t0:.0f} s.")


if __name__ == '__main__':
    main()
