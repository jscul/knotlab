"""Scratch library: the block-and-rule tree of a state, its local tables, and one skew matrix glued from them.

Engine: the earlier studies' exact law (COMBINE-AGAIN words.py through FOUR-RECEIVERS prepare.py).  Nothing is written.
"""
import sys, random
from fractions import Fraction as Fr
from math import lcm
import numpy as np
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'FOUR-RECEIVERS-20261216-001'))
import prepare as P
law = P.law


# ---------------------------------------------------------------- states

def state(pairs):
    """Replay payments from the seed; None if one is refused."""
    h, k = law.seed(), 0
    for x, y in pairs:
        nxt = law.pay(h, x, y, P.first_name(k + 1))
        if not nxt:
            return None
        h, k = nxt, k + 1
    return h


def network(pairs, h):
    """Rules 0..R-1 (0 = seed), one link per spent name (issuer rule, payer rule), living names per rule."""
    R = len(pairs) + 1
    links = []
    for k, (x, y) in enumerate(pairs, 1):
        links += [(law.issue(x), k, x), (law.issue(y), k, y)]
    names = sorted(law.labels(h))
    exposed = [[] for _ in range(R)]
    for x in names:
        exposed[law.issue(x)].append(x)
    for v in range(R):
        assert len(exposed[v]) + sum(1 for a, b, _ in links if v in (a, b)) == 8
    return R, links, names, exposed


def missing_bitmap(h, names):
    """Boolean array over all 2^n words (bit k = names[k]) marking the missing words of words.py."""
    idx = {x: k for k, x in enumerate(names)}
    bm = np.zeros(1 << len(names), dtype=bool)

    def rec(node, acc):
        if node == 1:
            bm[acc] = True
            return
        i, a, b = law.nodes[node]
        if a:
            rec(a, acc)
        if b:
            rec(b, acc | (1 << idx[i]))
    rec(h, 0)
    return bm


# ---------------------------------------------------------------- blocks of the rule multigraph

def blocks(R, links):
    """Biconnected blocks (sets of rules, with their link ids) of the multigraph; parallel links are distinct."""
    adj = [[] for _ in range(R)]
    for e, (a, b, _) in enumerate(links):
        adj[a].append((b, e))
        adj[b].append((a, e))
    disc, low, out, stack, t = [-1] * R, [0] * R, [], [], [0]

    def dfs(u, pe):
        disc[u] = low[u] = t[0]; t[0] += 1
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
                        f = stack.pop(); comp.append(f)
                        if f == e:
                            break
                    out.append(comp)
            elif disc[w] < disc[u]:
                stack.append(e)
                low[u] = min(low[u], disc[w])
    sys.setrecursionlimit(10000)
    dfs(0, -1)
    assert all(d >= 0 for d in disc), 'rule network not connected'
    res = []
    for comp in out:
        rules = sorted({r for e in comp for r in links[e][:2]})
        res.append(dict(rules=rules, links=sorted(comp)))
    return res


# ---------------------------------------------------------------- local tables (BEYOND-EIGHT reduction/proof.md 13-35)

class Tree:
    """Bipartite tree of rule nodes and block nodes; incidence (v, B) carries the bit y_vB."""

    def __init__(self, pairs, h):
        self.pairs = pairs
        self.R, self.links, self.names, self.exposed = network(pairs, h)
        self.n = len(self.names)
        self.idx = {x: k for k, x in enumerate(self.names)}
        self.blocks = blocks(self.R, self.links)
        self.inc = []                                  # (rule v, block index b, m_vB)
        for bi, B in enumerate(self.blocks):
            for v in B['rules']:
                m = sum(1 for e in B['links'] if v in self.links[e][:2])
                self.inc.append((v, bi, m))
        self.inc_of_rule = [[k for k, (v, _, _) in enumerate(self.inc) if v == r] for r in range(self.R)]
        self.inc_of_block = [[k for k, (_, b, _) in enumerate(self.inc) if b == bi] for bi in range(len(self.blocks))]
        # side of incidence k: rules on the B side after deleting v
        self.side = []
        for (v, bi, _) in self.inc:
            seen = {v}
            stack = [r for r in self.blocks[bi]['rules'] if r != v]
            seen |= set(stack)
            while stack:
                r = stack.pop()
                for (a, b, _) in self.links:
                    for s, t in ((a, b), (b, a)):
                        if s == r and t not in seen:
                            seen.add(t); stack.append(t)
            self.side.append(sorted(seen - {v}))

    def name_mask(self, rules):
        return sum(1 << self.idx[x] for r in rules for x in self.exposed[r])

    def table_bitmap(self):
        """Missing words predicted by the local tables, vectorized over all 2^n words."""
        n = self.n
        W = np.arange(1 << n, dtype=np.uint32)

        def par(mask):
            x = W & np.uint32(mask)
            p = np.zeros_like(x)
            while mask:
                low = mask & -mask
                p ^= (x >> np.uint32(low.bit_length() - 1)) & np.uint32(1)
                mask ^= low
            return p.astype(bool)
        # q_v = 1 + parity of exposed names at v (all rules are O)
        q = [~par(self.name_mask([v])) for v in range(self.R)]
        total = np.zeros(1 << n, dtype=bool)
        for v in range(self.R):
            total ^= q[v]
        ok = total.copy()                              # potentially missing class: sum q = 1
        y = []
        for k, (v, bi, m) in enumerate(self.inc):
            s = np.zeros(1 << n, dtype=bool)
            for w in self.side[k]:
                s ^= q[w]
            y.append(s)
        for v in range(self.R):
            bits = [((W >> np.uint32(self.idx[x])) & np.uint32(1)).astype(bool) for x in self.exposed[v]]
            bits += [y[k] for k in self.inc_of_rule[v]]
            mask = [True] * len(self.exposed[v]) + [bool(self.inc[k][2] % 2) for k in self.inc_of_rule[v]]
            zero = np.ones(1 << n, dtype=bool)
            mrow = np.ones(1 << n, dtype=bool)
            for b, mb in zip(bits, mask):
                zero &= ~b
                mrow &= (b == mb)
            ok &= ~zero & ~mrow
        return ok

    def filling(self, word):
        """The unique incidence bits of an exterior word (dict name -> bit)."""
        q = [1 ^ (sum(word[x] for x in self.exposed[v]) & 1) for v in range(self.R)]
        return [sum(q[w] for w in self.side[k]) & 1 for k in range(len(self.inc))]


# ---------------------------------------------------------------- Pfaffians

def pf_all(A, n):
    """Principal Pfaffians of every even subset (list indexed by bit mask; odd masks hold 0)."""
    pf = [0] * (1 << n)
    pf[0] = 1
    for mask in range(1, 1 << n):
        if bin(mask).count('1') & 1:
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
                    total += a * p if k % 2 == 0 else -a * p
            m ^= jb
            k += 1
        pf[mask] = total
    return pf


def pf_one(A, idx):
    """Pfaffian of the principal submatrix on the index list idx (Fractions or ints)."""
    if not idx:
        return 1
    if len(idx) % 2:
        return 0
    i, rest = idx[0], idx[1:]
    total = 0
    for k, j in enumerate(rest):
        if A[i][j]:
            sub = rest[:k] + rest[k + 1:]
            term = A[i][j] * pf_one(A, sub)
            total += term if k % 2 == 0 else -term
    return total


def support_matrix(p, zeros, rng, tries=200):
    """Integer-or-rational skew p x p matrix whose even principal Pfaffians vanish exactly on the sets in zeros
    (bit masks over the p places; each nonempty and even)."""
    zeros = sorted(set(zeros), key=lambda z: bin(z).count('1'))
    assert all(z and bin(z).count('1') % 2 == 0 for z in zeros) and len(zeros) <= 2
    for _ in range(tries):
        A = [[Fr(0)] * p for _ in range(p)]
        for i in range(p):
            for j in range(i + 1, p):
                v = Fr(rng.choice([-1, 1]) * rng.randint(1, 30))
                A[i][j], A[j][i] = v, -v
        fixed = set()
        good = True
        for zi, z in enumerate(zeros):
            el = [k for k in range(p) if z >> k & 1]
            others = zeros[:zi]
            # choose an entry inside z that lies in no earlier zero set (so earlier vanishings are kept)
            cand = [(i, j) for a, i in enumerate(el) for j in el[a + 1:]
                    if (i, j) not in fixed and all(not (o >> i & 1 and o >> j & 1) for o in others)]
            if not cand:
                good = False; break
            i, j = rng.choice(cand)
            if len(el) == 2:
                A[i][j] = A[j][i] = Fr(0)
            else:
                A[i][j] = A[j][i] = Fr(0)
                c0 = pf_one(A, el)
                A[i][j], A[j][i] = Fr(1), Fr(-1)
                c1 = pf_one(A, el) - c0
                if c1 == 0 or c0 == 0:
                    good = False; break
                a = -c0 / c1
                A[i][j], A[j][i] = a, -a
            fixed.add((i, j))
        if not good:
            continue
        # check the whole support
        ok = True
        for mask in range(1 << p):
            if bin(mask).count('1') % 2:
                continue
            val = pf_one(A, [k for k in range(p) if mask >> k & 1])
            if (val == 0) != (mask in zeros):
                ok = False; break
        if ok:
            return A
    raise RuntimeError('no matrix found for p=%d zeros=%s' % (p, zeros))


# ---------------------------------------------------------------- the glued matrix

def glued_matrix(T, rng):
    """One skew matrix on the exterior names whose Pfaffian support, twisted by the base word, should be the table."""
    tb = T.table_bitmap()
    base = int(np.nonzero(tb)[0][0])
    word = {x: (base >> T.idx[x]) & 1 for x in T.names}
    y0 = T.filling(word)
    places = []                                   # (node kind, node id, what): what = name or incidence id
    node_places = {}
    for v in range(T.R):
        ps = [('r', v, ('x', x)) for x in T.exposed[v]] + [('r', v, ('y', k)) for k in T.inc_of_rule[v]]
        node_places[('r', v)] = list(range(len(places), len(places) + len(ps)))
        places += ps
    for bi in range(len(T.blocks)):
        ps = [('b', bi, ('y', k)) for k in T.inc_of_block[bi]]
        node_places[('b', bi)] = list(range(len(places), len(places) + len(ps)))
        places += ps
    N = len(places)
    M = [[Fr(0)] * N for _ in range(N)]
    # node matrices in the frame twisted by the base row
    for (kind, nid), pl in node_places.items():
        p = len(pl)
        base_row = 0
        for a, gi in enumerate(pl):
            what = places[gi][2]
            bit = word[what[1]] if what[0] == 'x' else y0[what[1]]
            base_row |= bit << a
        if kind == 'r':
            mask = 0
            for a, gi in enumerate(pl):
                what = places[gi][2]
                mb = 1 if what[0] == 'x' else T.inc[what[1]][2] % 2
                mask |= mb << a
            # table = even rows except 0 and mask; twisted by base_row
            zeros = {base_row ^ 0, base_row ^ mask}
            assert bin(base_row).count('1') % 2 == 0 and base_row not in (0, mask)
        else:
            zeros = set()
            assert bin(base_row).count('1') % 2 == (len(T.blocks[nid]['rules']) - 1) % 2
        A = support_matrix(p, zeros, rng) if p else []
        for a in range(p):
            for b in range(p):
                M[pl[a]][pl[b]] = A[a][b]
    # glue each incidence: rule place u with block place w, coupling +1, Schur complement on {u, w}
    alive = list(range(N))
    pos = {('r', k): next(gi for gi in node_places[('r', T.inc[k][0])] if places[gi][2] == ('y', k)) for k in range(len(T.inc))}
    pos.update({('b', k): next(gi for gi in node_places[('b', T.inc[k][1])] if places[gi][2] == ('y', k)) for k in range(len(T.inc))})
    for k in range(len(T.inc)):
        u, w = pos[('r', k)], pos[('b', k)]
        assert M[u][w] == 0
        M[u][w], M[w][u] = Fr(1), Fr(-1)
        # inverse of [[0, 1], [-1, 0]] is [[0, -1], [1, 0]]
        rest = [g for g in alive if g not in (u, w)]
        newM = [row[:] for row in M]
        for e in rest:
            for f in rest:
                # C[e][f] = M[e][u]*(-1)*M[w][f] + M[e][w]*(1)*M[u][f]
                c = -M[e][u] * M[w][f] + M[e][w] * M[u][f]
                if c:
                    newM[e][f] = M[e][f] - c
        M = newM
        for g in (u, w):
            for e in range(N):
                M[g][e] = M[e][g] = Fr(0)
        alive = rest
    # remaining places are the exterior names
    ext = {places[g][2][1]: g for g in alive}
    assert sorted(ext) == T.names
    order = [ext[x] for x in T.names]
    A = [[M[a][b] for b in order] for a in order]
    den = 1
    for row in A:
        for v in row:
            den = lcm(den, v.denominator)
    Ai = [[int(v * den) for v in row] for row in A]
    return Ai, base, tb


def check_state(pairs, rng, want_pf=True):
    h = state(pairs)
    if h is None:
        return None
    T = Tree(pairs, h)
    bm = missing_bitmap(h, T.names)
    tb = T.table_bitmap()
    res = dict(pairs=pairs, n=T.n, words=int(bm.sum()), tree_equal=bool((bm == tb).all()),
               blocks=[len(B['rules']) for B in T.blocks])
    if want_pf:
        Ai, base, _ = glued_matrix(T, rng)
        pf = pf_all(Ai, T.n)
        n = T.n
        sup = np.zeros(1 << n, dtype=bool)
        for mask in range(1 << n):
            if pf[mask]:
                sup[mask ^ base] = True
        res['pfaffian_equal'] = bool((sup == bm).all())
        res['pf_support'] = int(sup.sum())
    return res
