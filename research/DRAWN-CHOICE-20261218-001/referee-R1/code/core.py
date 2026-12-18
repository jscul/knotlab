"""Referee R1 of DRAWN-CHOICE-20261218-001: shared helpers, written independently.

Imports only the law, research/COMBINE-AGAIN-20261215-001/words.py (read-only; it defines functions
and a global node table and writes nothing).  Everything else here is the referee's own code:
the state is rebuilt from the records (collect.json's 80 payments of history 1, then the frozen
transfer as written in FOUR-RECEIVERS turnover.md), and every reading is computed by the
referee's own traversals of the law's diagram.  Nothing here writes a file.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb, prod
from pathlib import Path
import json
import sys

ROOT = Path('/home/jscul/p-vs-np-contact-first')
sys.path.insert(0, str(ROOT / 'research' / 'COMBINE-AGAIN-20261215-001'))
import words as law  # noqa: E402

sys.setrecursionlimit(100000)
ISS = 'UPQR'
REC = {'U': list(range(465, 471)), 'P': list(range(471, 477)),
       'Q': list(range(477, 483)), 'R': list(range(483, 489))}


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


def living(h):
    return sorted({law.nodes[n][0] for n in reach(h)})


def check_levels(h):
    """Every path to the terminal visits every living name (no skipped name): a nonzero child
    of a node at name i sits at the next living name below i, or is the terminal at the bottom."""
    names = living(h)
    below = {names[k]: (names[k - 1] if k else None) for k in range(len(names))}
    for n in reach(h):
        i, a, b = law.nodes[n]
        for c in (a, b):
            if c == 0:
                continue
            if below[i] is None:
                assert c == 1, 'bottom name with a non-terminal child'
            else:
                assert c > 1 and law.nodes[c][0] == below[i], 'a skipped name'
    return True


def parity_vectors(h, blocks):
    """The set of parity vectors (one bit per block) over all missing words; blocks are disjoint
    sets of living names; names outside every block are ignored."""
    where = {}
    for bi, bl in enumerate(blocks):
        for x in bl:
            assert x not in where
            where[x] = bi
    nodes = sorted(reach(h), key=lambda n: law.nodes[n][0])
    memo = {0: frozenset(), 1: frozenset([0])}
    for n in nodes:
        i, a, b = law.nodes[n]
        f = (1 << where[i]) if i in where else 0
        memo[n] = memo[a] | frozenset(v ^ f for v in memo[b])
    k = len(blocks)
    return {tuple((v >> j) & 1 for j in range(k)) for v in memo[h]}


def frontier(h, low):
    """Nonzero nodes reached first at a name below `low` (exterior names are all below)."""
    out, seen, st = set(), set(), [h]
    while st:
        n = st.pop()
        if n in seen:
            continue
        seen.add(n)
        if n > 1 and law.nodes[n][0] >= low:
            st.extend(law.nodes[n][1:])
        elif n:
            out.add(n)
    return out


def count_to(h, stop):
    """Number of paths from h to the node `stop` (treated as the terminal)."""
    lvl = law.nodes[stop][0] if stop > 1 else -1
    memo = {0: 0, 1: 1 if stop == 1 else 0, stop: 1}
    for n in sorted(reach(h), key=lambda m: law.nodes[m][0]):
        if n == stop:
            continue
        i, a, b = law.nodes[n]
        if i <= lvl:
            memo[n] = 0
            continue
        memo[n] = memo[a] + memo[b]
    return memo[h]


def menu(h):
    adj, deg, e, total = law.menu(h)
    return adj, deg, e, total


def parts(h):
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
        out.append(comp)
        left -= comp
    return out


def mixed(n, b):
    return sum(comb(n, w) for w in range(1, n) if w % 2 == b)


# ----------------------------------------------------------------------------- paying
class Run:
    """A state with its next fresh name; pays a written list of pairs with every competitor counted."""

    def __init__(self, h, nxt):
        self.h, self.nxt = h, nxt

    def pay(self, x, y):
        adj, deg, e, _ = law.menu(self.h)
        assert x in adj and y in adj, (x, y)
        offered = bool(adj[x] >> y & 1)
        new = law.pay(self.h, x, y, self.nxt)
        assert offered == bool(new)
        price = (F(1, deg[x]) + F(1, deg[y])) / e if offered else F(0)
        row = dict(pair=[x, y], first=self.nxt, legal=offered, named=str(price), degrees=[deg[x], deg[y]],
                   eligible=e, living=len(adj))
        if not offered:
            return None, row
        Z = list(range(self.nxt, self.nxt + 6))
        self.h, self.nxt = new, self.nxt + 6
        return Z, row

    def schedule(self, pairs_fn):
        """pairs_fn: list of (x, y) or callables receiving the list of issued sixes so far."""
        rows, issued = [], []
        for p in pairs_fn:
            x, y = p(issued) if callable(p) else p
            Z, row = self.pay(x, y)
            rows.append(row)
            if Z is None:
                return False, rows, issued
            issued.append(Z)
        return True, rows, issued


def product_named(rows):
    v = F(1)
    for r in rows:
        v *= F(r['named'])
    return v


# ----------------------------------------------------------------------------- the state at the choice
def build_S(within=False, check_records=True):
    sched = json.loads((ROOT / 'research/FOUR-RECEIVERS-20261216-001/collect.json').read_text())['history 1']
    run = Run(law.seed(), 9)
    for st, rec in zip(sched['schedule'], sched['steps']):
        assert st['first'] == run.nxt
        Z, row = run.pay(*st['pair'])
        assert Z is not None
        if check_records:
            assert row['named'] == rec['named'], (st, row, rec['named'])
    cut_h, cut_nxt = run.h, run.nxt
    assert cut_nxt == 489
    groups, copies, rows = {}, {}, []
    for X in ISS:
        x = REC[X]
        A, r1 = run.pay(x[0], x[1])
        B, r2 = run.pay(x[2], x[3])
        C, r3 = run.pay(A[0], A[1] if within else B[0])
        D, r4 = run.pay(x[4], x[5])
        rows += [r1, r2, r3, r4]
        if within:
            comps = [A[2:], B, C]
        else:
            comps = [A[1:], B[1:], C]
        copies[X] = dict(A=A, B=B, C=C, D=D)
        for kk, g in zip(('A5', 'B5', 'C', 'D'), comps + [D]):
            groups[(X, kk)] = list(g)
    return dict(h=run.h, nxt=run.nxt, groups=groups, copies=copies, transfer_rows=rows, cut_h=cut_h)


def gkeys():
    return [(X, kk) for X in ISS for kk in ('A5', 'B5', 'C', 'D')]


def s(v):
    return ''.join(map(str, v))


# ----------------------------------------------------------------------------- group renamings
def group_autos(pv, sizes):
    """All permutations phi of block indices (sizes kept) with {w: w[phi[g]] = v[g]} = pv."""
    n = len(sizes)
    vecs = list(pv)
    out = []

    def proj(vs, idx):
        return {tuple(v[i] for i in idx) for v in vs}

    def rec(phi):
        m = len(phi)
        if m == n:
            img = set()
            for v in vecs:
                w = [0] * n
                for g in range(n):
                    w[phi[g]] = v[g]
                img.add(tuple(w))
            if img == pv:
                out.append(tuple(phi))
            return
        for t in range(n):
            if t in phi or sizes[t] != sizes[m]:
                continue
            # the image of the first m+1 blocks must project the same way
            if proj(vecs, range(m + 1)) == proj(vecs, phi + [t]):
                rec(phi + [t])
    rec([])
    return out


def wl_colours(pv, sizes, rounds=6):
    """Colour refinement of blocks from the vector set: an invariant of every size-keeping
    bijection carrying one vector set onto another (colours comparable within one process)."""
    n = len(sizes)
    vecs = list(pv)
    col = [hash(('size', sizes[g], sum(v[g] for v in vecs))) for g in range(n)]
    for _ in range(rounds):
        vcol = [hash(tuple(sorted(col[g] for g in range(n) if v[g]))) for v in vecs]
        col = [hash((col[g], tuple(sorted((v[g], vc) for v, vc in zip(vecs, vcol))))) for g in range(n)]
    return col


def group_iso(pv1, sizes1, pv2, sizes2):
    """One bijection of blocks keeping sizes and carrying pv1 onto pv2, or None; pruned by
    colour refinement computed jointly (same hashing on both sides)."""
    n = len(sizes1)
    if n != len(sizes2) or sorted(sizes1) != sorted(sizes2) or len(pv1) != len(pv2):
        return None, 'sizes or counts differ'
    c1, c2 = wl_colours(pv1, sizes1), wl_colours(pv2, sizes2)
    if sorted(c1) != sorted(c2):
        return None, 'colour refinement differs'
    v1, v2 = list(pv1), set(pv2)
    found = []

    def proj(vs, idx):
        return {tuple(v[i] for i in idx) for v in vs}

    order = sorted(range(n), key=lambda g: sum(c2[t] == c1[g] for t in range(n)))

    def rec(k, phi):
        if found:
            return
        if k == n:
            img = set()
            for v in v1:
                w = [0] * n
                for g in range(n):
                    w[phi[g]] = v[g]
                img.add(tuple(w))
            if img == v2:
                found.append(dict(phi))
            return
        g = order[k]
        dom = [order[j] for j in range(k + 1)]
        for t in range(n):
            if t in phi.values() or c2[t] != c1[g] or sizes2[t] != sizes1[g]:
                continue
            phi[g] = t
            if proj(v1, dom) == proj(v2, [phi[d] for d in dom]):
                rec(k + 1, phi)
            del phi[g]
    rec(0, {})
    return (found[0] if found else None), ('found' if found else 'searched, none')
