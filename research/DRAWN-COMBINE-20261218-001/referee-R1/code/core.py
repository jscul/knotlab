"""Referee R1 for DRAWN-COMBINE-20261218-001: the states, written from the records' prose.

Imports only the law, COMBINE-AGAIN-20261215-001/words.py, loaded read-only by path (it writes
nothing at import).  Nothing of the study's bench/ and nothing of FOUR-RECEIVERS is imported.
The schedules are written here from the prose of FOUR-RECEIVERS collection.md / turnover.md and
DRAWN-CHOICE's preregistration, and checked against the recorded pairs of collect.json.
"""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import importlib.util
import json
import sys

ROOT = Path(__file__).resolve().parents[4]
LAWFILE = ROOT / 'research/COMBINE-AGAIN-20261215-001/words.py'
_spec = importlib.util.spec_from_file_location('words_law', LAWFILE)
law = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(law)
sys.setrecursionlimit(100000)

ISS = 'UPQR'
KINDS = ('A5', 'B5', 'C', 'D')


def six(k):
    """Names issued at birth k."""
    f = 9 + 6 * (k - 1)
    return list(range(f, f + 6))


class Sched:
    def __init__(self, k=1):
        self.k, self.pairs = k, []

    def pay(self, x, y):
        z = six(self.k)
        self.pairs.append((x, y, self.k))
        self.k += 1
        return z

    def odd_test(self, X):
        y = self.pay(X[0], X[1])
        z = self.pay(X[2], X[3])
        q = self.pay(y[0], y[1])
        self.pay(X[4], y[2])
        self.pay(z[0], q[0])

    def copy(self, X, within=False):
        A = self.pay(X[0], X[1])
        B = self.pay(X[2], X[3])
        C = self.pay(A[0], A[1]) if within else self.pay(A[0], B[0])
        D = self.pay(X[4], X[5])
        if within:
            return [A[2:], B, C, D]
        return [A[1:], B[1:], C, D]


def opening(s):
    Y = s.pay(1, 2)
    W, V, S_, T = (s.pay(3 + i, Y[i]) for i in range(4))
    return dict(Y=Y, W=W, V=V, S=S_, T=T)


def cut_schedule():
    """The 80 payments to the collected cut (history 1), from the prose."""
    s = Sched()
    o = opening(s)
    s.odd_test(o['W'])
    V, S_, T = o['V'], o['S'], o['T']
    earlier = [(V[0], V[1]), (V[2], V[3])] + [(S_[i], T[i]) for i in range(4)]
    births = [s.pay(x, y) for x, y in earlier]
    collect = [(V[4], V[5])]
    for i in range(3):
        a, b = births[2 * i], births[2 * i + 1]
        kids = [s.pay(a[j], b[j]) for j in range(3)]
        for z in kids:
            s.odd_test(z)
        s.pay(a[3], a[4])
        s.pay(b[3], b[4])
        collect.append((a[5], b[5]))
    receivers = [s.pay(x, y) for x, y in collect]
    return s, receivers


def run(h, pairs, price=True):
    """Pay every pair with the law's step; each must be legal.  Returns the state and the named product."""
    named = Q(1)
    for x, y, k in pairs:
        h, row = law.step(h, (x, y), six(k)[0])
        assert h, ('refused', x, y, k)
        named *= Q(row['named'])
    return h, named


def build(prep):
    """prep in S, wT, seven, odd.  Returns dict(h, k, groups (16 lists), issues)."""
    h = law.seed()
    if prep in ('S', 'wT'):
        s, rec = cut_schedule()
        rec_pairs = [(x, y) for x, y, _ in s.pairs]
        js = json.loads((ROOT / 'research/FOUR-RECEIVERS-20261216-001/collect.json').read_text())
        assert rec_pairs == [tuple(st['pair']) for st in js['history 1']['schedule']], 'schedule differs from record'
        issues = rec
    elif prep == 'seven':
        s = Sched()
        issues = [s.pay(2 * i + 1, 2 * i + 2) for i in range(4)]
    elif prep == 'odd':
        s = Sched()
        o = opening(s)
        issues = [o['W'], o['V'], o['S'], o['T']]
    else:
        raise ValueError(prep)
    h, named_cut = run(h, s.pairs)
    k0 = s.k
    t = Sched(k0)
    groups = []
    for X in issues:
        groups += t.copy(X, within=(prep == 'wT'))
    h, named_tr = run(h, t.pairs)
    return dict(prep=prep, h=h, k=t.k, groups=[list(g) for g in groups], issues=issues,
                cut_pairs=len(s.pairs), transfer_pairs=t.pairs, named_cut=named_cut, named_transfer=named_tr)


def living(h):
    return law.labels(h)


def factor(h, top):
    """The table on the names `top` (a separate factor above every other living name), with the
    lower factor replaced by the terminal.  Returns (F, G): F on `top`, G the lower factor."""
    top = set(top)
    seen, out, st = set(), set(), [h]
    while st:
        n = st.pop()
        if n in seen:
            continue
        seen.add(n)
        if n > 1 and law.nodes[n][0] in top:
            st.extend(law.nodes[n][1:])
        else:
            out.add(n)
    out.discard(0)
    assert len(out) == 1, 'not a separate factor'
    G = out.pop()
    memo = {0: 0, G: 1}

    def conv(n):
        if n in memo:
            return memo[n]
        i, a, b = law.nodes[n]
        r = law.node(i, conv(a), conv(b))
        memo[n] = r
        return r
    # iterative bottom-up to avoid deep recursion
    order = sorted((n for n in seen if n > 1 and law.nodes[n][0] in top), key=lambda m: law.nodes[m][0])
    for n in order:
        conv(n)
    return conv(h), G


def projection(h, blocks):
    """Exact set of parity vectors (bit j = parity of block j) over the missing words of h.
    Names of h in no block are summed over (ignored)."""
    where = {}
    for j, b in enumerate(blocks):
        for x in b:
            where[x] = 1 << j
    memo = {0: frozenset(), 1: frozenset([0])}
    st, seen = [h], set()
    while st:
        n = st.pop()
        if n in seen or n < 2:
            continue
        seen.add(n)
        st.extend(law.nodes[n][1:])
    for n in sorted(seen, key=lambda m: law.nodes[m][0]):
        i, a, b = law.nodes[n]
        f = where.get(i, 0)
        A, B = memo[a], memo[b]
        if f:
            memo[n] = A | frozenset(v ^ f for v in B)
        else:
            memo[n] = A | B
    return set(memo[h])


def count_words(h):
    memo = {0: 0, 1: 1}
    st, seen = [h], set()
    while st:
        n = st.pop()
        if n in seen or n < 2:
            continue
        seen.add(n)
        st.extend(law.nodes[n][1:])
    for n in sorted(seen, key=lambda m: law.nodes[m][0]):
        _, a, b = law.nodes[n]
        memo[n] = memo[a] + memo[b]
    return memo[h]


def mixed_count(size, parity):
    from math import comb
    c = sum(comb(size, w) for w in range(1, size) if w % 2 == parity)
    return c


def every_mixed_word(F, groups, V):
    """True when the table F is exactly every word with each group mixed and vector in V:
    (i) no missing word has a constant group; (ii) the count equals the count of that set."""
    for g in groups:
        for c in (0, 1):
            marked = tuple(sorted(((x, c) for x in g), reverse=True))
            if law.fixes(F, marked):
                return False
    total = 0
    for v in V:
        p = 1
        for j, g in enumerate(groups):
            p *= mixed_count(len(g), (v >> j) & 1)
        total += p
    return total == count_words(F)


def automorphisms(V, sizes):
    """Every permutation phi of the groups (phi[j] = image of group j) with equal sizes that maps V
    onto itself.  Backtracking with exact projections onto the assigned groups."""
    n = len(sizes)
    vecs = list(V)

    def proj(src):
        return {tuple((v >> g) & 1 for g in src) for v in vecs}
    found = []

    def rec(phi):
        m = len(phi)
        if m == n:
            img = {sum(((v >> j) & 1) << phi[j] for j in range(n)) for v in vecs}
            if img == V:
                found.append(tuple(phi))
            return
        for t in range(n):
            if t in phi or sizes[t] != sizes[m]:
                continue
            if proj(range(m + 1)) == proj(phi + [t]):
                rec(phi + [t])
    rec([])
    return found


GP = [(g, h) for g in range(16) for h in range(g, 16)]


def gimg(phi, G):
    return tuple(sorted((phi[G[0]], phi[G[1]])))


def classes(autos):
    """Orbits of unordered pairs of group pairs (with repetition) under the automorphisms."""
    seen = {}
    reps = []
    for i, A in enumerate(GP):
        for B in GP[i:]:
            key = (A, B)
            if key in seen:
                continue
            orb = set()
            for p in autos:
                a2, b2 = gimg(p, A), gimg(p, B)
                orb.add(tuple(sorted((a2, b2))))
            for o in orb:
                seen[o] = len(reps)
            reps.append(dict(rep=key, size=len(orb), members=sorted(orb)))
    return reps


def pick(groups, G, used, high=False):
    """Names for a payment between groups G[0], G[1] avoiding `used` (lowest, or highest)."""
    if G[0] == G[1]:
        c = [x for x in groups[G[0]] if x not in used]
        c = c[-2:] if high else c[:2]
        return tuple(c)
    c0 = [x for x in groups[G[0]] if x not in used]
    c1 = [x for x in groups[G[1]] if x not in used]
    return (c0[-1], c1[-1]) if high else (c0[0], c1[0])


def lists(K):
    """Sign lists (sigma_U .. sigma_R) of a set of 16-group vectors, as strings."""
    out = set()
    for v in K:
        s = ''.join(str(sum((v >> (4 * i + j)) & 1 for j in range(4)) % 2) for i in range(4))
        out.add(s)
    return sorted(out)


def fvec(groups, pair):
    gi = {x: j for j, g in enumerate(groups) for x in g}
    g, h = gi[pair[0]], gi[pair[1]]
    return 0 if g == h else (1 << g) | (1 << h)


_MASKS = {}


def _mask(nb, j):
    """Bitset over 2**nb indices: the indices with bit j equal to 0."""
    key = (nb, j)
    if key not in _MASKS:
        block = (1 << (1 << j)) - 1            # 2**j ones
        period = 1 << (j + 1)
        m = 0
        for start in range(0, 1 << nb, period):
            m |= block << start
        _MASKS[key] = m
    return _MASKS[key]


def projection_bits(h, blocks):
    """The same set as projection(), computed with bitsets over the 2**len(blocks) vectors."""
    nb = len(blocks)
    where = {}
    for j, b in enumerate(blocks):
        for x in b:
            where[x] = j
    memo = {0: 0, 1: 1}
    st, seen = [h], set()
    while st:
        n = st.pop()
        if n in seen or n < 2:
            continue
        seen.add(n)
        st.extend(law.nodes[n][1:])
    sh = {j: 1 << j for j in range(nb)}
    for n in sorted(seen, key=lambda m: law.nodes[m][0]):
        i, a, b = law.nodes[n]
        A, B = memo[a], memo[b]
        j = where.get(i)
        if j is not None and B:
            M = _mask(nb, j)
            s = sh[j]
            B = ((B & M) << s) | ((B >> s) & M)
        memo[n] = A | B
    out = memo[h]
    return set(law.positions(out))


LIN = None


def lin_table():
    global LIN
    if LIN is None:
        LIN = [sum((bin((v >> (4 * i)) & 15).count('1') & 1) << i for i in range(4)) for v in range(1 << 16)]
    return LIN


def lists_fast(K):
    T = lin_table()
    return sorted({format(T[v], '04b')[::-1] for v in K})


def projection2(h, blocks):
    """The same set as projection(), memoised only where the block changes: inside a run of levels
    of one block only the parity of the run is tracked."""
    where = {}
    for j, b in enumerate(blocks):
        for x in b:
            where[x] = j
    nodes = law.nodes
    exits = {}          # inner memo: node -> {exit_node: parity bitmask (bit p set when parity p reachable)}

    def blk(n):
        return where.get(nodes[n][0], -1) if n > 1 else None

    def ex(n, j):
        """Exits from node n (whose level is in block j) out of the run of block j."""
        key = n
        if key in exits:
            return exits[key]
        stack = [n]
        order = []
        seen = set()
        while stack:
            m = stack.pop()
            if m in seen or m in exits:
                continue
            seen.add(m)
            order.append(m)
            for c in nodes[m][1:]:
                if c > 1 and blk(c) == j:
                    stack.append(c)
        for m in sorted(order, key=lambda q: nodes[q][0]):
            i, a, b = nodes[m]
            d = {}
            for c, flip in ((a, 0), (b, 1)):
                if c == 0:
                    continue
                if c > 1 and blk(c) == j:
                    for e, pm in exits[c].items():
                        if flip and j >= 0:
                            pm = ((pm & 1) << 1) | ((pm >> 1) & 1)
                        d[e] = d.get(e, 0) | pm
                else:
                    d[c] = d.get(c, 0) | (2 if (flip and j >= 0) else 1)
            exits[m] = d
        return exits[key]

    memo = {1: frozenset([0])}
    # boundary nodes: the root and every exit; process bottom-up
    bnodes, st = set(), [h]
    while st:
        n = st.pop()
        if n in bnodes or n < 2:
            continue
        bnodes.add(n)
        st.extend(ex(n, blk(n)).keys())
    for n in sorted(bnodes, key=lambda q: nodes[q][0]):
        j = blk(n)
        acc = set()
        for e, pm in ex(n, j).items():
            M = memo[e]
            if pm & 1:
                acc |= M
            if pm & 2:
                f = 1 << j
                acc |= {v ^ f for v in M}
        memo[n] = frozenset(acc)
    return set(memo[h]) if h else set()
