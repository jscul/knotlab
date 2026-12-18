"""Referee R1's own implementation (independent of bench/menu_tree.py).

law      : words.py pay() itself; legal = nonempty result; |H| = number of missing words (paths of the decision diagram).
tables   : BEYOND-EIGHT reduction/proof.md first section, built from scratch: blocks by networkx on the simple graph,
           each knot's table enumerated over its exposed letters x and incidence bits y (even rows, minus zero, minus mask).
exact    : sum-product count of solutions (x, y) on the knot-block incidence tree  (= |H| since y is unique given x).
gac      : queue-based generalised arc consistency on Boolean domains (knot tables as explicit row sets, blocks as parity).
build    : after GAC succeeds, a solution is built top-down from the root by picking supports, and checked.
"""
import sys, os, itertools, functools, random
from collections import deque
ROOT = '/home/jscul/p-vs-np-contact-first/research'
sys.path.insert(0, os.path.join(ROOT, 'COMBINE-AGAIN-20261215-001'))
import words as law
import networkx as nx
sys.setrecursionlimit(200000)


def first(k):
    return 9 + 6 * (k - 1)


def replay(pairs):
    h = law.seed()
    for k, (x, y) in enumerate(pairs, 1):
        h = law.pay(h, x, y, first(k))
        if not h:
            return 0
    return h


def net(pairs):
    R = len(pairs) + 1
    living = [8] + [6] * len(pairs)
    links = []
    for k, (x, y) in enumerate(pairs, 1):
        for z in (x, y):
            a = law.issue(z)
            assert 0 <= a < k
            living[a] -= 1
            links.append((a, k))
    return living, links


def knot_net(kpairs):
    """Network from a sequence of knot pairs (issuers) instead of names; no law involved."""
    R = len(kpairs) + 1
    living = [8] + [6] * len(kpairs)
    links = []
    for k, (a, b) in enumerate(kpairs, 1):
        for z in (a, b):
            living[z] -= 1
            links.append((z, k))
    return living, links


class Tree:
    def __init__(self, living, links):
        self.living = list(living)
        R = self.R = len(living)
        G = nx.Graph(); G.add_nodes_from(range(R)); G.add_edges_from(links)
        assert nx.is_connected(G)
        self.blocks = [frozenset(c) for c in nx.biconnected_components(G)] if R > 1 else []
        self.inc = []
        for bi, B in enumerate(self.blocks):
            for v in sorted(B):
                m = sum(1 for (a, b) in links if (a == v and b in B) or (b == v and a in B))
                assert m >= 1
                self.inc.append((v, bi, m))
        # every link in exactly one block; every knot has 8 places
        for (a, b) in links:
            assert sum(1 for B in self.blocks if a in B and b in B) == 1
        self.kinc = [[] for _ in range(R)]
        self.binc = [[] for _ in self.blocks]
        for i, (v, b, m) in enumerate(self.inc):
            self.kinc[v].append(i); self.binc[b].append(i)
        for v in range(R):
            assert self.living[v] + sum(self.inc[i][2] for i in self.kinc[v]) == 8, (v, self.living[v])
        # incidence structure is a tree (bipartite, connected, nodes - 1 edges)
        T = nx.Graph(); T.add_nodes_from([('k', v) for v in range(R)] + [('b', b) for b in range(len(self.blocks))])
        T.add_edges_from((('k', v), ('b', b)) for (v, b, m) in self.inc)
        assert nx.is_tree(T)
        self.mask = [tuple(self.inc[i][2] % 2 for i in self.kinc[v]) for v in range(R)]
        self.target = [(len(B) - 1) % 2 for B in self.blocks]


@functools.lru_cache(maxsize=None)
def ktable(l, mask):
    """Projected knot table with multiplicity: y -> number of x in {0,1}^l with (x, y) even, nonzero, not the mask row."""
    d = len(mask)
    full_mask = (1,) * l + tuple(mask)
    out = {}
    for y in itertools.product((0, 1), repeat=d):
        c = 0
        for x in itertools.product((0, 1), repeat=l):
            row = x + y
            if sum(row) % 2:
                continue
            if not any(row):
                continue
            if row == full_mask:
                continue
            c += 1
        if c:
            out[y] = c
    return out


def exact_count(T):
    """Number of solutions (x, y) of the local-table system (sum-product on the incidence tree, rooted at knot 0)."""
    def knot_msg(v, pi):
        tab = ktable(T.living[v], T.mask[v])
        child = {i: block_msg(T.inc[i][1], i) for i in T.kinc[v] if i != pi}
        res = [0, 0]
        for y, c in tab.items():
            p, pv = c, 0
            for pos, i in enumerate(T.kinc[v]):
                if i == pi:
                    pv = y[pos]
                else:
                    p *= child[i][y[pos]]
                    if not p:
                        break
            res[pv] += p
        return res

    def block_msg(b, pi):
        acc = [1, 0]
        for i in T.binc[b]:
            if i == pi:
                continue
            m = knot_msg(T.inc[i][0], i)
            acc = [acc[0] * m[0] + acc[1] * m[1], acc[0] * m[1] + acc[1] * m[0]]
        t = T.target[b]
        return [acc[t], acc[t ^ 1]]
    r = knot_msg(0, None)
    return r[0] + r[1]


def brute_count(T):
    """Brute force over all incidence bits (small trees only)."""
    n = len(T.inc)
    tot = 0
    for ys in itertools.product((0, 1), repeat=n):
        ok = all(sum(ys[i] for i in T.binc[b]) % 2 == T.target[b] for b in range(len(T.blocks)))
        if not ok:
            continue
        p = 1
        for v in range(T.R):
            p *= ktable(T.living[v], T.mask[v]).get(tuple(ys[i] for i in T.kinc[v]), 0)
            if not p:
                break
        tot += p
    return tot


def gac(T, trace=False):
    """Generalised arc consistency.  Returns (consistent, domains, info)."""
    rows = [list(ktable(T.living[v], T.mask[v]).keys()) for v in range(T.R)]
    info = dict(empty_table=any(not r for r in rows), pruned=0, knot_relays=0, block_relays=0)
    if info['empty_table']:
        return False, None, info
    dom = [{0, 1} for _ in T.inc]
    q = deque([('k', v) for v in range(T.R)] + [('b', b) for b in range(len(T.blocks))])
    inq = set(q)
    while q:
        c = q.popleft(); inq.discard(c)
        kind, n = c
        if kind == 'k':
            vs = T.kinc[n]
            narrowed_in = any(len(dom[i]) < 2 for i in vs)
            ok = [r for r in rows[n] if all(r[p] in dom[i] for p, i in enumerate(vs))]
            if not ok:
                return False, dom, info
            for p, i in enumerate(vs):
                sup = {r[p] for r in ok}
                if sup != dom[i]:
                    dom[i] = dom[i] & sup
                    info['pruned'] += 1
                    if narrowed_in:
                        info['knot_relays'] += 1
                    if not dom[i]:
                        return False, dom, info
                    nb = ('b', T.inc[i][1])
                    if nb not in inq:
                        q.append(nb); inq.add(nb)
        else:
            vs = T.binc[n]; t = T.target[n]
            for i in vs:
                others = [dom[j] for j in vs if j != i]
                for val in sorted(dom[i]):
                    if any(len(d) == 2 for d in others):
                        continue
                    if any(len(d) == 0 for d in others):
                        return False, dom, info
                    s = sum(next(iter(d)) for d in others)
                    if (s + val) % 2 != t:
                        dom[i] = dom[i] - {val}
                        info['pruned'] += 1; info['block_relays'] += 1
                        nk = ('k', T.inc[i][0])
                        if nk not in inq:
                            q.append(nk); inq.add(nk)
                if not dom[i]:
                    return False, dom, info
    return True, dom, info


def rounds_to_decide(T):
    """Jacobi-style rounds (all constraints read the domains of the previous round). Returns (consistent, rounds)."""
    rows = [list(ktable(T.living[v], T.mask[v]).keys()) for v in range(T.R)]
    if any(not r for r in rows):
        return False, 0
    dom = [frozenset({0, 1}) for _ in T.inc]
    rnd = 0
    while True:
        rnd += 1
        new = list(dom)
        for v in range(T.R):
            vs = T.kinc[v]
            ok = [r for r in rows[v] if all(r[p] in dom[i] for p, i in enumerate(vs))]
            if not ok:
                return False, rnd
            for p, i in enumerate(vs):
                new[i] = new[i] & frozenset(r[p] for r in ok)
        for b in range(len(T.blocks)):
            vs = T.binc[b]; t = T.target[b]
            for i in vs:
                others = [dom[j] for j in vs if j != i]
                if any(len(d) == 2 for d in others) or any(len(d) == 0 for d in others):
                    continue
                s = sum(next(iter(d)) for d in others)
                new[i] = new[i] & frozenset({(t - s) % 2})
        if any(not d for d in new):
            return False, rnd
        if new == dom:
            return True, rnd
        dom = new


def build_solution(T, dom):
    """Top-down construction from GAC domains; returns the y assignment (checked) or None."""
    y = [None] * len(T.inc)
    rows = [list(ktable(T.living[v], T.mask[v]).keys()) for v in range(T.R)]
    stack = [('k', 0, None)]
    while stack:
        kind, n, pi = stack.pop()
        if kind == 'k':
            vs = T.kinc[n]
            cand = [r for r in rows[n] if all(r[p] in dom[i] for p, i in enumerate(vs))
                    and (pi is None or r[vs.index(pi)] == y[pi])]
            if not cand:
                return None
            r = cand[0]
            for p, i in enumerate(vs):
                y[i] = r[p]
                if i != pi:
                    stack.append(('b', T.inc[i][1], i))
        else:
            vs = [i for i in T.binc[n] if i != pi]
            need = (T.target[n] - y[pi]) % 2
            free = [i for i in vs if len(dom[i]) == 2]
            s = sum(next(iter(dom[i])) for i in vs if len(dom[i]) == 1)
            for i in vs:
                if len(dom[i]) == 1:
                    y[i] = next(iter(dom[i]))
            if free:
                for i in free[:-1]:
                    y[i] = 0
                y[free[-1]] = (need - s) % 2
            elif s % 2 != need:
                return None
            for i in vs:
                stack.append(('k', T.inc[i][0], i))
    # check every table
    for b in range(len(T.blocks)):
        if sum(y[i] for i in T.binc[b]) % 2 != T.target[b]:
            return None
    for v in range(T.R):
        if tuple(y[i] for i in T.kinc[v]) not in ktable(T.living[v], T.mask[v]):
            return None
    return y


def advisor_rules(T):
    """Rule 3 and rule 4 of preregistration.md, written from its text."""
    nb = [[(T.inc[i][1], T.inc[i][2]) for i in T.kinc[v]] for v in range(T.R)]
    base = True
    for v in range(T.R):
        if T.living[v] == 1 and len(nb[v]) == 1:
            base = False
        if T.living[v] == 0:
            ok = len(nb[v]) >= 3 or (len(nb[v]) == 2 and all(m % 2 == 0 for _, m in nb[v]))
            if not ok:
                base = False
    if not base:
        return False, False
    spent2even = {v for v in range(T.R) if T.living[v] == 0 and len(nb[v]) == 2}   # even, by the clause above
    r3 = True
    for b, B in enumerate(T.blocks):
        if len(B) == 2 and all(v in spent2even for v in B):
            r3 = False
    r4 = True
    for b, B in enumerate(T.blocks):
        if all(v in spent2even for v in B):
            r4 = False
    return r3, r4


_cnt = {0: 0, 1: 1}


def law_count(h):
    stack = [h]
    while stack:
        n = stack[-1]
        if n in _cnt:
            stack.pop(); continue
        i, a, b = law.nodes[n]
        if a in _cnt and b in _cnt:
            _cnt[n] = _cnt[a] + _cnt[b]; stack.pop()
        else:
            if a not in _cnt: stack.append(a)
            if b not in _cnt: stack.append(b)
    return _cnt[h]


def check_levels(h):
    """Every node's children sit at the next living name (no skipped levels), so paths = words."""
    names = sorted(law.labels(h), reverse=True)
    nxt = {names[k]: (names[k + 1] if k + 1 < len(names) else None) for k in range(len(names))}
    seen = set(); st = [h]
    while st:
        n = st.pop()
        if n in seen or n < 2:
            continue
        seen.add(n)
        i, a, b = law.nodes[n]
        for c in (a, b):
            if c >= 2:
                assert law.nodes[c][0] == nxt[i]
                st.append(c)
            else:
                if c == 1:
                    assert nxt[i] is None
    return True


def candidates(h):
    """One representative pair per pair of knots with living names (same order as the study's bench, for replication)."""
    by = {}
    for x in sorted(law.labels(h)):
        by.setdefault(law.issue(x), []).append(x)
    R = max(by) + 1 if by else 1
    out = []
    for a in range(R):
        for b in range(a, R):
            if a == b:
                if len(by.get(a, [])) >= 2:
                    out.append((by[a][0], by[a][1]))
            elif by.get(a) and by.get(b):
                out.append((by[a][0], by[b][0]))
    return out
