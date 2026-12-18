"""Theorem 6.3 and Corollary 6.4 on the flip menu's own histories, at caps 3 to 6 (exhaustive, one history per choice
of holder classes) and on random deep histories at caps 3 to 8.

The flip menu is decided from its definition: under the odd rule the allowed words are an affine set (the projection of
M_A u + M_S s = 1), so flipping a set Z keeps the table exactly when the table is all words (inconsistent system) or
the holder masks of Z sum into the span of the spent names' holder masks.  No basis of checks and no syndrome is used.
At the first states the flip menu is also decided by brute force on the exact table (eng.System), under O and E.
"""
import random
import sys
from collections import defaultdict

from eng import System, count_rule, rank2, in_span

O = frozenset({1, 3, 5, 7})
E = frozenset({0, 2, 4, 6, 8})


class H:
    def __init__(self, cap):
        self.cap = cap
        self.hold = {n: [0] for n in range(1, 9)}
        self.knots = [list(range(1, 9))]
        self.nxt = 9

    def copy(self):
        h = H.__new__(H)
        h.cap, h.nxt = self.cap, self.nxt
        h.hold = {n: list(v) for n, v in self.hold.items()}
        h.knots = [list(k) for k in self.knots]
        return h

    def avail(self):
        return [n for n, v in self.hold.items() if len(v) < self.cap]

    def spent(self):
        return [n for n, v in self.hold.items() if len(v) >= self.cap]

    def birth(self, x, y):
        k = len(self.knots)
        assert x != y and len(self.hold[x]) < self.cap and len(self.hold[y]) < self.cap
        fresh = list(range(self.nxt, self.nxt + 6))
        self.nxt += 6
        self.hold[x].append(k)
        self.hold[y].append(k)
        for f in fresh:
            self.hold[f] = [k]
        self.knots.append([x, y] + fresh)

    def hmask(self, n):
        return sum(1 << v for v in self.hold[n])

    def consistent_odd(self):
        K = len(self.knots)
        cols = [self.hmask(n) for n in self.hold]
        return in_span((1 << K) - 1, cols)

    def keeps(self, Z):
        """Flipping Z keeps the odd-rule table."""
        if not self.consistent_odd():
            return True
        v = 0
        for z in Z:
            v ^= self.hmask(z)
        return in_span(v, [self.hmask(n) for n in self.spent()])

    def classes(self):
        by = defaultdict(list)
        for n in self.avail():
            by[tuple(self.hold[n])].append(n)
        return by

    def f_pairs_by_class(self):
        """F-legal pairs, one per pair of holder classes (lowest names)."""
        by = self.classes()
        keys = sorted(by)
        single = {key: not self.keeps([by[key][0]]) for key in keys}
        out = []
        for i, a in enumerate(keys):
            if len(by[a]) >= 2 and single[a] and self.keeps(by[a][:2]):
                out.append((by[a][0], by[a][1]))
            for b in keys[i + 1:]:
                if single[a] and single[b] and self.keeps([by[a][0], by[b][0]]):
                    out.append((by[a][0], by[b][0]))
        return out

    def checks(self):
        return len(self.knots) - rank2([self.hmask(n) for n in self.spent()])

    def blocks_ok(self):
        """Corollary 6.4 (iii): each block of the incidence graph that holds a spent name holds two spent names and
        exactly cap knots, and blocks and knots form a forest."""
        sp = self.spent()
        if not sp:
            return True, 0
        # incidence graph: vertices ('k', v), ('n', n); edges knot-spent name
        adj = defaultdict(set)
        for n in sp:
            for v in self.hold[n]:
                adj[('k', v)].add(('n', n))
                adj[('n', n)].add(('k', v))
        # Tarjan's biconnected components on edges
        index, low, stack, comps = {}, {}, [], []
        counter = [0]
        sys.setrecursionlimit(100000)

        def dfs(u, parent):
            index[u] = low[u] = counter[0]
            counter[0] += 1
            for w in adj[u]:
                if w == parent:
                    continue
                if w not in index:
                    stack.append((u, w))
                    dfs(w, u)
                    low[u] = min(low[u], low[w])
                    if low[w] >= index[u]:
                        comp = []
                        while True:
                            e = stack.pop()
                            comp.append(e)
                            if e == (u, w):
                                break
                        comps.append(comp)
                elif index[w] < index[u]:
                    stack.append((u, w))
                    low[u] = min(low[u], index[w])

        for u in list(adj):
            if u not in index:
                dfs(u, None)
        largest = 0
        bnodes = []
        for comp in comps:
            vs = {x for e in comp for x in e}
            kn = {x for x in vs if x[0] == 'k'}
            nm = {x for x in vs if x[0] == 'n'}
            if len(nm) != 2 or len(kn) != self.cap:
                return False, None
            bnodes.append(kn)
            largest = max(largest, len(kn))
        # forest test on the bipartite graph blocks--knots: edges = sum of block sizes, vertices = blocks + knots in
        # them, components counted by union-find
        parent = {}

        def find(a):
            while parent.setdefault(a, a) != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        edges = 0
        for i, kn in enumerate(bnodes):
            for k in kn:
                edges += 1
                ra, rb = find(('b', i)), find(k)
                if ra == rb:
                    return False, None
                parent[ra] = rb
        return True, largest

    def knot_graph_d0(self, x, y):
        return bool(set(self.hold[x]) & set(self.hold[y]))


def check_state(h, brute=False):
    pairs = h.f_pairs_by_class()
    for x, y in pairs:
        assert h.knot_graph_d0(x, y), ('F pair without a shared holder', h.knots, x, y)
        assert h.hold[x] == h.hold[y], ('F pair with different holders', h.knots, x, y)
    # Corollary 6.4 (i): F equals "same holders" on classes
    by = h.classes()
    same = sorted((v[0], v[1]) for v in by.values() if len(v) >= 2)
    assert sorted(p for p in pairs if h.hold[p[0]] == h.hold[p[1]]) == same, ('(i) fails', h.knots)
    K, S = len(h.knots), len(h.spent())
    assert h.checks() == K - S // 2 and S % 2 == 0, ('(ii) fails', h.knots)
    ok, largest = h.blocks_ok()
    assert ok, ('(iii) fails', h.knots)
    assert pairs, ('(iv) fails', h.knots)
    if brute:
        for rule in (O, E):
            st = System(h.knots, [count_rule(8, rule)] * K, h.spent())
            av = st.avail
            for i, x in enumerate(av):
                for y in av[i + 1:]:
                    fx = (not st.flip_keeps([x])) and st.flip_keeps([x, y])
                    fs = (not h.keeps([x])) and h.keeps([x, y])
                    assert fx == fs, ('brute F differs from the span rule', rule, h.knots, x, y)
    return len(pairs)


def enumerate_own(cap, depth, brute_depth):
    level = [H(cap)]
    total = 1
    counts = [1]
    check_state(level[0], brute=True)
    for b in range(1, depth + 1):
        nxt = []
        for h in level:
            for x, y in h.f_pairs_by_class():
                g = h.copy()
                g.birth(x, y)
                check_state(g, brute=(b <= brute_depth))
                nxt.append(g)
        level = nxt
        counts.append(len(level))
        total += len(level)
    return counts, total


def random_tapes(cap, births, tapes, seed):
    rng = random.Random(seed)
    largest = 0
    for t in range(tapes):
        h = H(cap)
        for b in range(births):
            # all F-legal name pairs, uniformly (a different weighting from the named process)
            by = h.classes()
            pairs = []
            for x, y in h.f_pairs_by_class():
                if h.hold[x] == h.hold[y]:
                    grp = by[tuple(h.hold[x])]
                    pairs += [(grp[i], grp[j]) for i in range(len(grp)) for j in range(i + 1, len(grp))]
                else:
                    pairs.append((x, y))
            x, y = rng.choice(pairs)
            h.birth(x, y)
            if b % 10 == 9 or b == births - 1:
                check_state(h)
        largest = max(largest, h.blocks_ok()[1] or 0)
    return largest


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'enum':
        cap, depth = int(sys.argv[2]), int(sys.argv[3])
        counts, total = enumerate_own(cap, depth, brute_depth=2)
        print(f"cap {cap}: F's own histories through {depth} births: {counts} ({total} states); every F pair shares "
              f"its holders; (i)-(iv) hold at every state; exact F (brute force, O and E) = span rule through 2 births.")
    elif mode == 'tapes':
        for cap in range(3, 9):
            lg = random_tapes(cap, int(sys.argv[2]), int(sys.argv[3]), seed=cap)
            print(f"cap {cap}: {sys.argv[3]} random tapes of {sys.argv[2]} births (uniform over F pairs): every F pair "
                  f"shares its holders; (i)-(iv) checked every 10 births; largest hank {lg} knots.")
    elif mode == 'cap2':
        rng = random.Random(2)
        n = 0
        for t in range(200):
            h = H(2)
            for b in range(rng.randint(0, 3)):
                av = h.avail()
                x, y = rng.sample(av, 2)
                h.birth(x, y)
            st = System(h.knots, [count_rule(8, O)] * len(h.knots), h.spent())
            if st.L > 20:
                continue
            av = st.avail
            for i, x in enumerate(av):
                for y in av[i + 1:]:
                    assert (not st.flip_keeps([x])) and st.flip_keeps([x, y]), (h.knots, x, y)
            n += 1
        print(f"cap 2: exact F under O allows every pair at {n} random histories of 0 to 3 births.")
