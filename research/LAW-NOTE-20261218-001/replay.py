"""Replay for the draft 'What the Law Can See'. Python 3.10+, standard library only.

Every number the note states as computed is recomputed here from the law's own engine, at small sizes.
Run without -O (the checks are assertions).  `python3 replay.py --help` lists the parts.
"""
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
        print(f"S1 local tables: solution count = missing-word count in all {states} states through {depth} births; "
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
        print(f"S2 node lemma: a skew matrix with the exact support for all {len(types)} kinds of table "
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
        print(f"S2 free-fermion form: pattern = missing table on every word in {exact} states up to 16 names "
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
        print(f"S2 exchange: all {count:,} ordered pairs of the {len(H):,} missing words at 12 names pass.")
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
        print(f"S3 rules: {len(rules)} rules, {len(knots)} knot rules, {len(odd_all) + len(even_all)} whose missing "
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
        print(f"S3 labelled hanks: through {depth} births, {len(multi)} groups ({histories} histories) share a "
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
        print(f"S3 example: X and Y link knot 3 to knots 0,1 and knot 4 to knots 1,2, or the reverse; one labelled "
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
    # Proposition 1 on every spent knot with exactly two odd blocks: with both constant exceptions (the law) the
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
        print(f"S3 Proposition 1 holds on all {spent_kinds} kinds of spent knot with exactly two odd hanks.")
        print(f"S3 complement mechanism: A and B have one table under the law ({counts[tuple(sorted(W0))][0]:,} "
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
        print(f"S3 growth ({samples} samples of {births} births each): knots with every name spent at the end, "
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
        print("S3 rings: each of the seven 20-name states with a hank of four has exactly one ring; six share one "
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
    """Theorem 4 on random small systems of rules with K2 (any arity 3 to 5, not fixed by counts), and a control."""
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
        print(f"S3 any rule with K2: the two tests decide the table in all {cert:,} random systems; {rewired:,} "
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
        print(f"S4 knot tables: of {kinds} kinds (available names, hank counts), the empty ones and the four forcing "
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
        print(f"S4 menu: {states:,} states through {depth} births, {pairs_n:,} candidate pairs (one per pair of knots), "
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
        print(f"S4 hand-built history: after 13 births the pair (19,81) may not meet; no knot table is empty, the "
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
    if not quiet:
        print(f"S5 weighting by full states: after a birth each full state has 32 + [x_i = x_j] completions; in the "
              f"ring history a linked pair outweighs an unlinked one by a factor 1 + {float(ratio - 1):.2e}.")
        print("S5 full states: the totals 4,464,786, 4,463,762 and 4,463,778, linked pairs of knots at least 1,074 "
              "(doubled at least 2,146) and unlinked at most 82, the pairing sums 148 against 3,220, and words "
              "counted once agreeing under the renaming, all as stated.")
    return sums


# =====================================================================================================================

PARTS = ['local', 'freefermion', 'rules', 'rings', 'menu', 'counts', 'growth']


def main():
    if not __debug__:
        raise SystemExit("Run Python without -O so the checks are enabled.")
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--only', choices=PARTS, action='append', help='run only these parts (repeatable)')
    ap.add_argument('--quick', action='store_true',
                    help='census through five births instead of six, and no growth samples (under a minute)')
    o = ap.parse_args()
    parts = o.only or [p for p in PARTS if not (o.quick and p == 'growth')]
    depth = 5 if o.quick else 6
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
    print(f"All checks passed in {time.time() - t0:.0f} s.")


if __name__ == '__main__':
    main()
