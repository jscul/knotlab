"""evenbound.py: checks of the even-count bound (EVEN-BOUND-20261129-001; proof.md, README.md frozen gates and
predictions).

An even patch is a disc of three-place not-all-equal knots (pairs in at most two knots, one group of knots at each
distinction, Euler count 1) whose distinctions off the selvage all hold an even count of six or more. The proof says the
law has no shortcut on it. This program checks that, and the proof's lemmas, on every even patch up to a number of
knots (built one knot at a time; each patch kept once by a canonical code), on even patterns grown by the free-growth
study's disc rule with closings only at even counts of six or more, and measures shortcuts on general patches and on
the literature's wheels, with new knots on pairs of the wheel's knots that do not hold its closed distinction.
    evenbound.py [--out DIR] [--probe] [--even-knots 13] [--general-knots 11] [--workers 4]
"""
import argparse
import collections
import gzip
import heapq
import itertools
import json
import random
import resource
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KR_DIR = ROOT / "research" / "KEPT-RULER-20261128-001"
sys.path.insert(0, str(KR_DIR))
import keptruler as kr                                    # noqa: E402  (its Reader, the growth, census)
gc = kr.gc

OEIS_A000207 = [1, 1, 1, 3, 4, 12, 27, 82, 228, 733, 2282, 7528, 24834, 83898]   # n = 1, 2, ... triangles

# ---------------------------------------------------------------------------------------------------------------------
# patches built one knot at a time, each kept once


def pair_counts(T):
    return collections.Counter(frozenset(e) for t in T for e in itertools.combinations(t, 2))


def canon(T):
    """the least traversal code over every knot and each of its six orientations: knots are reached across shared
    pairs in a fixed order and distinctions named in order of first sight. Isomorphic patches get the same code, and the
    code lists the patch's knots, so different patches get different codes"""
    T = [tuple(t) for t in T]
    by_pair = collections.defaultdict(list)
    for t in T:
        for e in itertools.combinations(sorted(t), 2):
            by_pair[frozenset(e)].append(t)
    best = None
    for t0 in T:
        for a, b, c in itertools.permutations(t0):
            name = {a: 0, b: 1, c: 2}
            seen = {frozenset(t0)}
            queue = [(a, b, c)]
            code = [(0, 1, 2)]
            qi = 0
            while qi < len(queue):
                x, y, z = queue[qi]
                qi += 1
                for (p, q, r) in ((x, y, z), (y, z, x), (z, x, y)):
                    for u in by_pair[frozenset((p, q))]:
                        if frozenset(u) in seen:
                            continue
                        w = [v for v in u if v not in (p, q)][0]
                        seen.add(frozenset(u))
                        if w not in name:
                            name[w] = len(name)
                        queue.append((q, p, w))
                        code.append(tuple(sorted((name[q], name[p], name[w]))))
            key = tuple(code)
            if best is None or key < best:
                best = key
    return best


def moves(T, closing_ok):
    """one-knot extensions keeping a disc: a new distinction on a selvage pair, or a closing across a selvage
    distinction whose two selvage pairs lead to distinctions not yet co-knotted, allowed when closing_ok(count)"""
    mult = pair_counts(T)
    n_next = max(v for t in T for v in t) + 1
    sel = [tuple(sorted(e)) for e, m in mult.items() if m == 1]
    out = [tuple(sorted((a, b, n_next))) for a, b in sel]
    nb = collections.defaultdict(list)
    for a, b in sel:
        nb[a].append(b)
        nb[b].append(a)
    for v, ns in nb.items():
        if len(ns) != 2:
            continue
        p, q = ns
        if frozenset((p, q)) in mult:
            continue
        if closing_ok(sum(1 for t in T if v in t) + 1):
            out.append(tuple(sorted((v, p, q))))
    return out


def enumerate_patches(N, closing_ok):
    """every patch up to N knots (up to isomorphism) whose closings all pass closing_ok, by number of knots"""
    level = {canon([(0, 1, 2)]): [(0, 1, 2)]}
    out = {1: list(level.values())}
    for n in range(2, N + 1):
        nxt = {}
        for T in level.values():
            for t in moves(T, closing_ok):
                U = T + [t]
                key = canon(U)
                if key not in nxt:
                    nxt[key] = U
        level = nxt
        out[n] = list(level.values())
    return out


def even_ok(k):
    return k % 2 == 0 and k >= 6


def any_ok(k):
    return k >= 3


def struct_patch(seed, max_distinctions=18, max_knots=40):
    """a seeded even patch with several distinctions off the selvage at counts 6 to 12: a selvage distinction is chosen
    with a target count of 6, 8, 10 or 12, new knots go on its selvage pairs until a closing at the target is possible,
    it is closed, and the next is chosen among its co-knotted selvage distinctions (else the one with the most knots)"""
    rng = random.Random(seed)
    T = [(0, 1, 2)]
    focus, target = None, None
    for _ in range(400):
        if len(T) >= max_knots:
            break
        mult = pair_counts(T)
        sel = [tuple(sorted(e)) for e, m in mult.items() if m == 1]
        nb = collections.defaultdict(list)
        for x, y in sel:
            nb[x].append(y)
            nb[y].append(x)
        count = collections.Counter(v for t in T for v in t)
        n_next = max(v for t in T for v in t) + 1
        if focus is None or focus not in nb:
            cand = sorted(nb, key=lambda v: (-count[v], rng.random()))
            focus, target = cand[0], rng.choice((6, 8, 10, 12))
        if len({v for t in T for v in t}) >= max_distinctions:
            break
        if rng.random() < 0.15:                                  # a new distinction on a random selvage pair
            x, y = rng.choice(sorted(sel))
            T.append(tuple(sorted((x, y, n_next))))
            continue
        ps = nb[focus]
        if count[focus] + 1 == target and len(ps) == 2 and frozenset(ps) not in mult:
            T.append(tuple(sorted((focus, ps[0], ps[1]))))      # close it at the target
            closed = focus
            focus = next((u for u in ps if u in nb and len(nb[u]) == 2), None)
            if focus is not None:
                target = rng.choice((6, 8, 10, 12))
            continue
        if count[focus] + 1 > target:
            focus = None
            continue
        x = rng.choice(ps)
        T.append(tuple(sorted((focus, x, n_next))))             # one more knot at the focus
    assert shape(T)["even patch"], T
    return T


# ---------------------------------------------------------------------------------------------------------------------
# what a patch is


def shape(T):
    """counts, the selvage, Euler count and whether (a)-(e) hold"""
    T = [tuple(sorted(t)) for t in T]
    V = sorted({v for t in T for v in t})
    mult = pair_counts(T)
    at = collections.defaultdict(list)
    for t in T:
        for v in t:
            at[v].append(t)
    kinds, counts = {}, {}
    grouped = True
    for v in V:
        link = collections.defaultdict(set)
        for t in at[v]:
            a, b = [w for w in t if w != v]
            link[a].add(b)
            link[b].add(a)
        seen, st = set(), [next(iter(link))]
        while st:
            u = st.pop()
            if u in seen:
                continue
            seen.add(u)
            st.extend(link[u] - seen)
        if len(seen) != len(link) or any(len(x) > 2 for x in link.values()):
            grouped = False
        kinds[v] = "off" if all(len(x) == 2 for x in link.values()) else "on"
        counts[v] = len(at[v])
    dual = collections.defaultdict(set)
    for e, m in mult.items():
        ks = [t for t in T if e <= set(t)]
        for a, b in itertools.combinations(ks, 2):
            dual[a].add(b)
            dual[b].add(a)
    seen, st = set(), [T[0]]
    while st:
        u = st.pop()
        if u in seen:
            continue
        seen.add(u)
        st.extend(dual[u] - seen)
    euler = len(V) - len(mult) + len(T)
    off = [counts[v] for v in V if kinds[v] == "off"]
    return {"distinctions": len(V), "knots": len(T), "euler count": euler,
            "connected through pairs": len(seen) == len(T), "pairs in at most two knots": max(mult.values()) <= 2,
            "one group at each distinction": grouped, "counts off the selvage": sorted(off),
            "counts on the selvage": sorted(counts[v] for v in V if kinds[v] == "on"),
            "even patch": (len(seen) == len(T) and max(mult.values()) <= 2 and grouped and euler == 1
                           and all(k % 2 == 0 and k >= 6 for k in off))}


# ---------------------------------------------------------------------------------------------------------------------
# exact reading by truth table


class Table:
    """every allowed state of a small pattern, as bit columns"""

    def __init__(self, T):
        self.T = [tuple(sorted(t)) for t in T]
        self.V = sorted({v for t in self.T for v in t})
        self.idx = {v: i for i, v in enumerate(self.V)}
        n = self.n = len(self.V)
        knots = [tuple(self.idx[v] for v in t) for t in self.T]
        by_last = collections.defaultdict(list)
        for t in knots:
            by_last[max(t)].append(t)
        sts, val = [], [0] * n

        def rec(i):
            if i == n:
                sts.append(val[:])
                return
            for b in (0, 1):
                val[i] = b
                if all(not (val[t[0]] == val[t[1]] == val[t[2]]) for t in by_last[i]):
                    rec(i + 1)
        rec(0)
        self.states = len(sts)
        self.cols = []
        for j in range(n):
            c = 0
            for s_i, st in enumerate(sts):
                if st[j]:
                    c |= 1 << s_i
            self.cols.append(c)
        self.full = (1 << len(sts)) - 1
        self.knots = set(knots)
        self.adj = [set() for _ in range(n)]
        for t in knots:
            for p, q in itertools.combinations(t, 2):
                self.adj[p].add(q)
                self.adj[q].add(p)
        self.dist = []
        for s0 in range(n):
            d, fr = {s0: 0}, [s0]
            while fr:
                nx = []
                for u in fr:
                    for w in self.adj[u]:
                        if w not in d:
                            d[w] = d[u] + 1
                            nx.append(w)
                fr = nx
            self.dist.append(d)
        self._free = {}

    def free(self, F):
        key = tuple(sorted(F))
        if key in self._free:
            return self._free[key]
        cols, full = self.cols, self.full

        def rec(i, mask):
            if i == len(key):
                return True
            c = cols[key[i]]
            a, b = mask & c, mask & ~c & full
            return bool(a) and bool(b) and rec(i + 1, a) and rec(i + 1, b)
        r = rec(0, full)
        self._free[key] = r
        return r

    def is_bond(self, F):
        return (not self.free(F)) and all(self.free(tuple(z for z in F if z != w)) for w in F) and self.states > 0

    def faithful(self):
        """no frozen distinction, no tied pair, and every constrained triple a knot"""
        if not self.states:
            return False
        if not all(self.free((i,)) for i in range(self.n)):
            return False
        if not all(self.free((i, j)) for i in range(self.n) for j in range(i + 1, self.n)):
            return False
        return all(self.free(t) or t in self.knots for t in itertools.combinations(range(self.n), 3))

    def shortcut(self, x, y):
        """the first bond holding x and y with at most s(x, y) + 1 members, or None"""
        s = self.dist[x].get(y)
        if s is None or s < 1:
            return None
        others = [z for z in range(self.n) if z not in (x, y)]
        for k in range(1, s):
            for e in itertools.combinations(others, k):
                F = (x, y) + e
                if self.is_bond(F):
                    return F
        return None

    def shortcuts(self):
        out = []
        for x in range(self.n):
            for y in range(x + 1, self.n):
                F = self.shortcut(x, y)
                if F is not None:
                    out.append({"x": self.V[x], "y": self.V[y], "steps": self.dist[x][y], "bond": [self.V[i] for i in F]})
        return out


# ---------------------------------------------------------------------------------------------------------------------
# the proof's lemmas, mechanically


def classes(T):
    """Lemma C: a map to three classes, each knot holding one of each, or None"""
    T = [tuple(sorted(t)) for t in T]
    by_pair = collections.defaultdict(list)
    for t in T:
        for e in itertools.combinations(t, 2):
            by_pair[frozenset(e)].append(t)
    c = {T[0][0]: 0, T[0][1]: 1, T[0][2]: 2}
    st, seen = [T[0]], {T[0]}
    while st:
        t = st.pop()
        for e in itertools.combinations(t, 2):
            for u in by_pair[frozenset(e)]:
                for v in u:
                    if v not in c:
                        ce = (c.get(e[0]), c.get(e[1]))
                        c[v] = 3 - ce[0] - ce[1] if None not in ce and ce[0] != ce[1] else None
                if u not in seen:
                    seen.add(u)
                    st.append(u)
    for t in T:
        if None in (c.get(v) for v in t) or len({c[v] for v in t}) != 3:
            return None
    return c


def lemma_checks(T):
    """flagness and no four pairwise co-knotted (B); three classes (C); no level knot (5); D + D = 3 s (6)"""
    tb_adj = collections.defaultdict(set)
    Ts = [tuple(sorted(t)) for t in T]
    kset = set(Ts)
    for t in Ts:
        for p, q in itertools.combinations(t, 2):
            tb_adj[p].add(q)
            tb_adj[q].add(p)
    V = sorted(tb_adj)
    flag = all(tuple(sorted((a, b, c))) in kset for a in V for b in tb_adj[a] if b > a
               for c in tb_adj[a] & tb_adj[b] if c > b)
    no4 = not any(all(y in tb_adj[x] for x, y in itertools.combinations((a, b, c, d), 2))
                  for a in V for b in tb_adj[a] if b > a for c in tb_adj[a] & tb_adj[b] if c > b
                  for d in tb_adj[a] & tb_adj[b] & tb_adj[c] if d > c)
    cl = classes(Ts)
    out = {"flag (B)": flag, "no four pairwise co-knotted (B)": no4, "three classes (C)": cl is not None}
    dist = {}
    for s0 in V:
        d, fr = {s0: 0}, [s0]
        while fr:
            nx = []
            for u in fr:
                for w in tb_adj[u]:
                    if w not in d:
                        d[w] = d[u] + 1
                        nx.append(w)
            fr = nx
        dist[s0] = d
    out["no level knot (5)"] = all(len({dist[x][v] for v in t}) > 1 for x in V for t in Ts)
    # the cited bridged-graph facts: every ball convex, and the triangle condition
    convex, triangle = True, True
    for x in V:
        for t in range(0, max(dist[x].values()) + 1):
            ball = {v for v in V if dist[x][v] <= t}
            for u in ball:
                for v in ball:
                    if v <= u:
                        continue
                    duv = dist[u][v]
                    if any(dist[u][w] + dist[w][v] == duv and w not in ball for w in V):
                        convex = False
                        break
                if not convex:
                    break
            if not convex:
                break
        for a in V:
            for b in tb_adj[a]:
                ta = dist[x][a]
                if b > a and ta >= 1 and dist[x][b] == ta:
                    if not any(dist[x][w] == ta - 1 for w in tb_adj[a] & tb_adj[b]):
                        triangle = False
    out["balls convex (cited, 5)"] = convex
    out["triangle condition (cited, 5)"] = triangle
    if cl is None:
        out["D + D = 3 steps (6)"] = None
        return out
    Dall = {}
    for s0 in V:                                          # D by least weight: forward 1, backward 2
        D, pq = {s0: 0}, [(0, s0)]
        while pq:
            dd, u = heapq.heappop(pq)
            if dd > D.get(u, 1 << 30):
                continue
            for w in tb_adj[u]:
                step = 1 if (cl[w] - cl[u]) % 3 == 1 else 2
                if dd + step < D.get(w, 1 << 30):
                    D[w] = dd + step
                    heapq.heappush(pq, (dd + step, w))
        Dall[s0] = D
    ok6 = all(Dall[x][y] + Dall[y][x] == 3 * dist[x][y] for x in V for y in V if x < y)
    out["D + D = 3 steps (6)"] = ok6
    return out


def criterion_check(T, max_size=6):
    """Proposition 3 set by set: a set is constrained (truth table) exactly when some m >= 3 of its members have a
    cyclic order with D-sum at most 3(m - 2)"""
    cl = classes(T)
    tb = Table(T)
    n = tb.n
    D = []
    for s0 in range(n):
        Dd, pq = {s0: 0}, [(0, s0)]
        while pq:
            dd, u = heapq.heappop(pq)
            if dd > Dd.get(u, 1 << 30):
                continue
            for w in tb.adj[u]:
                step = 1 if (cl[tb.V[w]] - cl[tb.V[u]]) % 3 == 1 else 2
                if dd + step < Dd.get(w, 1 << 30):
                    Dd[w] = dd + step
                    heapq.heappush(pq, (dd + step, w))
        D.append(Dd)
    bad = 0
    sets = 0
    for k in range(1, max_size + 1):
        for S in itertools.combinations(range(n), k):
            sets += 1
            constrained = not tb.free(S)
            crit = False
            for m in range(3, k + 1):
                for sub in itertools.combinations(S, m):
                    first, rest = sub[0], sub[1:]
                    for perm in itertools.permutations(rest):
                        cyc = (first,) + perm
                        if sum(D[cyc[i]][cyc[(i + 1) % m]] for i in range(m)) <= 3 * (m - 2):
                            crit = True
                            break
                    if crit:
                        break
                if crit:
                    break
            bad += constrained != crit
    return sets, bad


# ---------------------------------------------------------------------------------------------------------------------
# grown even patterns: the free-growth disc rule, closings only at even counts of six or more


def grow_even(bias, seed, rule="disc", law="NAE"):
    rng = random.Random(1000 * gc.RULES.index(rule) + 100 * gc.CLOSE_BIAS.index(bias) + seed + 20261115)
    w = gc.World()
    tries, refused_count, refused_faith, refused_rule = 0, 0, 0, 0
    while len(w.knots) < gc.N_KNOTS and tries < gc.MAX_TRIES:
        tries += 1
        offered = w.pairs(1) if rule in ("open", "disc") else w.pairs()
        if not offered:
            break
        x, y = rng.choice(sorted(offered))
        z = rng.randrange(w.V) if (rng.random() < bias and w.V > 3) else w.V
        t = tuple(sorted((x, y, z)))
        v_before = w.V
        if not gc.legal(w, t, rule):
            refused_rule += 1
            continue
        would_close = gc.closings(w, t)
        if any(not even_ok(k) for k in would_close):
            w.V = v_before
            refused_count += 1
            continue
        w.add(t)
        if not gc.faithful(w, law):
            w.remove(t)
            refused_faith += 1
            continue
        tries = 0
    T = sorted(w.knots)
    return {"bias": bias, "seed": seed, "knots": len(T), "refused by the count rule": refused_count,
            "refused by faithfulness": refused_faith, "refused by the disc rule": refused_rule,
            "faithful at end": gc.faithful(w, law), "T": [list(t) for t in T]}


def grown_task(args):
    bias, seed = args
    t0 = time.time()
    g = grow_even(bias, seed)
    g["shape"] = shape(g["T"]) if g["knots"] > 1 else None
    if g["knots"] > 4:
        rd = kr.read(g["T"], seed=seed + 1)
        g["shortcuts at three steps"] = rd["by steps"]["3"]["shortcuts"]
        g["shortcuts at four steps"] = rd["by steps"]["4"]["shortcuts"]
        g["pairs at three and four steps"] = [rd["by steps"]["3"]["pairs"], rd["by steps"]["4"]["pairs"]]
    g["seconds"] = round(time.time() - t0, 1)
    return g


# ---------------------------------------------------------------------------------------------------------------------
# the literature's wheels, with new knots on pairs that do not hold the closed distinction


def wheel_family(k):
    """a distinction at a cycle of k knots (the literature's wheel), with, for any set of those k knots, a new knot on
    each one's pair without that distinction, up to rotation and reflection"""
    rim = list(range(1, k + 1))
    W = [tuple(sorted((0, rim[i], rim[(i + 1) % k]))) for i in range(k)]
    seen, out = set(), []
    for mask in range(1 << k):
        bits = tuple((mask >> i) & 1 for i in range(k))
        rots = [bits[i:] + bits[:i] for i in range(k)]
        rots += [tuple(reversed(r)) for r in rots]
        key = min(rots)
        if key in seen:
            continue
        seen.add(key)
        T = list(W)
        nxt = k + 1
        for i in range(k):
            if bits[i]:
                T.append(tuple(sorted((rim[i], rim[(i + 1) % k], nxt))))
                nxt += 1
        out.append((bits, T))
    return out


def wheel_task(args):
    """such a pattern spans at most four steps; it is read exactly at two to four steps (two steps by faithfulness,
    three and four by the kept-ruler study's reader)"""
    k, bits, T = args
    t0 = time.time()
    faithful = gc.faithful(kr._world(T) if hasattr(kr, "_world") else _world(T), "NAE")
    rd = kr.read(T, seed=k)
    sh = [dict(q, steps=d) for d in ("3", "4") for q in rd["by steps"][d]["shortcuts"]]
    return {"k": k, "knots given a new knot on their pair without the closed distinction": list(bits), "knots": len(T), "faithful": faithful, "shortcuts": sh,
            "least steps of a shortcut": min((int(q["steps"]) for q in sh), default=None),
            "seconds": round(time.time() - t0, 2)}


def _world(T):
    w = gc.World()
    w.knots = set(tuple(sorted(t)) for t in T)
    w.mult = collections.Counter(e for t in w.knots for e in itertools.combinations(t, 2))
    w.V = max(v for t in T for v in t) + 1
    return w


# ---------------------------------------------------------------------------------------------------------------------
# the run


def patch_task(args):
    T, with_lemmas = args
    tb = Table(T)
    sh = tb.shortcuts()
    res = {"T": T, "shape": shape(T), "states": tb.states, "shortcuts": sh, "faithful": tb.faithful(),
           "pair steps": [tb.dist[x][y] for x in range(tb.n) for y in range(x + 1, tb.n) if y in tb.dist[x]]}
    if with_lemmas:
        res["lemmas"] = lemma_checks(T)
    return res


def criterion_five(T):
    return criterion_check(T, max_size=5)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--even-knots", type=int, default=13)
    ap.add_argument("--general-knots", type=int, default=11)
    ap.add_argument("--criterion-knots", type=int, default=9)
    ap.add_argument("--wheels", default="7,8,9,10,11")
    ap.add_argument("--grown-seeds", default="0-19")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seeds-small", type=int, default=2000)
    ap.add_argument("--seeds-large", type=int, default=400)
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out)
    summary, gates = {}, {}

    # 1. every even patch up to N knots
    even = enumerate_patches(a.even_knots, even_ok)
    trees = {n: sum(1 for T in Ts if not shape(T)["counts off the selvage"]) for n, Ts in even.items()}
    gates["(i) patches with no distinction off the selvage, by knots, equal the literature's counts (OEIS A000207)"] = all(
        trees[n] == OEIS_A000207[n - 1] for n in trees)
    summary["even patches by knots"] = {n: len(Ts) for n, Ts in even.items()}
    summary["of them with no distinction off the selvage"] = trees
    rng = random.Random(7)
    sample = [T for Ts in even.values() for T in Ts]
    inv = True
    for T in rng.sample(sample, min(300, len(sample))):
        V = sorted({v for t in T for v in t})
        perm = V[:]
        rng.shuffle(perm)
        mp = dict(zip(V, perm))
        inv &= canon([tuple(sorted(mp[v] for v in t)) for t in T]) == canon(T)
    gates["(ii) the canonical code is unchanged by relabelling (300 patches)"] = inv
    jobs = [(T, True) for n, Ts in even.items() for T in Ts if n >= 2]
    if a.probe:
        jobs = jobs[:400]
    with Pool(a.workers) as pool:
        even_res = list(pool.imap(patch_task, jobs, chunksize=64))
    print(f"even patches read: {len(even_res)} in {time.time() - t0:.0f}s", flush=True)
    gates["(iii) every patch enumerated as even satisfies (a)-(e)"] = all(r["shape"]["even patch"] for r in even_res)
    short_even = [r for r in even_res if r["shortcuts"]]
    summary["P1"] = {"holds": not short_even, "even patches read (2 to N knots)": len(even_res),
                     "with a shortcut": len(short_even), "first": [
                         {"T": r["T"], "shortcuts": r["shortcuts"][:3]} for r in short_even[:5]],
                     "with a distinction off the selvage at a count above six": sum(
                         1 for r in even_res if any(k > 6 for k in r["shape"]["counts off the selvage"])),
                     "with a selvage distinction of six or more knots": sum(
                         1 for r in even_res if any(k >= 6 for k in r["shape"]["counts on the selvage"]))}
    lemma_names = ["flag (B)", "no four pairwise co-knotted (B)", "three classes (C)", "no level knot (5)",
                   "balls convex (cited, 5)", "triangle condition (cited, 5)", "D + D = 3 steps (6)"]
    summary["P2 lemmas"] = {name: [sum(1 for r in even_res if r["lemmas"][name]), len(even_res)] for name in lemma_names}
    summary["P2 lemmas"]["faithful (Corollary 4 and Lemma B)"] = [sum(1 for r in even_res if r["faithful"]), len(even_res)]
    crit_jobs = [T for n, Ts in even.items() if 3 <= n <= a.criterion_knots for T in Ts]
    if a.probe:
        crit_jobs = crit_jobs[:40]
    with Pool(a.workers) as pool:
        crit = list(pool.imap(criterion_check, crit_jobs, chunksize=8))
    summary["P2 Proposition 3 set by set"] = {"patches": len(crit), "sets": sum(c[0] for c in crit),
                                              "sets where the criterion and the truth table differ": sum(c[1] for c in crit)}
    print(f"lemmas and criterion done in {time.time() - t0:.0f}s", flush=True)

    # 1b. a seeded sample of larger even patches with several distinctions off the selvage at counts 6 to 12
    seeded, seen_codes = [], set(canon(T) for Ts in even.values() for T in Ts)
    for lo_, n_, md in ((1000000, a.seeds_small, 18), (2000000, a.seeds_large, 21)):
        for sd in range(lo_, lo_ + (n_ if not a.probe else 20)):
            T = struct_patch(sd, max_distinctions=md)
            key = canon(T)
            if key in seen_codes:
                continue
            seen_codes.add(key)
            seeded.append(T)
    with Pool(a.workers) as pool:
        seed_res = list(pool.imap(patch_task, [(T, True) for T in seeded], chunksize=8))
    short_seed = [r for r in seed_res if r["shortcuts"]]
    summary["P1 seeded sample"] = {
        "distinct seeded patches, new to the list": len(seed_res), "with a shortcut": len(short_seed),
        "first": [{"T": r["T"], "shortcuts": r["shortcuts"][:3]} for r in short_seed[:5]],
        "knots, smallest and largest": [min((r["shape"]["knots"] for r in seed_res), default=None),
                                       max((r["shape"]["knots"] for r in seed_res), default=None)],
        "with two or more distinctions off the selvage, one above six": sum(
            1 for r in seed_res if len(r["shape"]["counts off the selvage"]) >= 2
            and max(r["shape"]["counts off the selvage"]) > 6),
        "counts off the selvage, pooled": dict(sorted(collections.Counter(
            k for r in seed_res for k in r["shape"]["counts off the selvage"]).items())),
        "pairs read by steps": dict(sorted(collections.Counter(
            st for r in seed_res for st in r["pair steps"]).items()))}
    summary["P1"]["holds"] = summary["P1"]["holds"] and not short_seed
    summary["P2 lemmas, seeded sample"] = {name: [sum(1 for r in seed_res if r["lemmas"][name]), len(seed_res)]
                                           for name in lemma_names}
    summary["P2 lemmas, seeded sample"]["faithful (Corollary 4 and Lemma B)"] = [
        sum(1 for r in seed_res if r["faithful"]), len(seed_res)]
    crit_seeded = random.Random(13).sample(seeded, min(100, len(seeded))) if not a.probe else seeded[:4]
    with Pool(a.workers) as pool:
        crit2 = list(pool.imap(criterion_five, crit_seeded))
    summary["P2 Proposition 3 set by set, seeded sample (sets of up to five)"] = {
        "patches": len(crit2), "sets": sum(c[0] for c in crit2),
        "sets where the criterion and the truth table differ": sum(c[1] for c in crit2)}
    summary["P2"] = {"holds": all(v[0] == v[1] for v in summary["P2 lemmas"].values())
                     and all(v[0] == v[1] for v in summary["P2 lemmas, seeded sample"].values())
                     and summary["P2 Proposition 3 set by set"]["sets where the criterion and the truth table differ"] == 0
                     and summary["P2 Proposition 3 set by set, seeded sample (sets of up to five)"][
                         "sets where the criterion and the truth table differ"] == 0}
    print(f"seeded sample done in {time.time() - t0:.0f}s", flush=True)

    # 2. general patches (closings at any count of three or more): controls and the measured map
    general = enumerate_patches(a.general_knots, any_ok)
    gjobs = [(T, False) for n, Ts in general.items() for T in Ts if n >= 2]
    if a.probe:
        gjobs = gjobs[:400]
    with Pool(a.workers) as pool:
        gen_res = list(pool.imap(patch_task, gjobs, chunksize=64))
    by_kind = collections.Counter()
    for r in gen_res:
        off = r["shape"]["counts off the selvage"]
        kind = ("even, six or more" if all(k % 2 == 0 and k >= 6 for k in off) else
                "a count under six" if any(k < 6 for k in off) else "an odd count above six, none under six")
        by_kind[(kind, bool(r["shortcuts"]))] += 1
    summary["P4 general patches by what their counts off the selvage are, with / without a shortcut"] = {
        k: [by_kind[(k, True)], by_kind[(k, False)]] for k in
        ("even, six or more", "a count under six", "an odd count above six, none under six")}
    single = {}
    for r in gen_res:
        off = r["shape"]["counts off the selvage"]
        if len(off) == 1 and r["shortcuts"] and (off[0] not in single or r["shape"]["knots"] < single[off[0]]["knots"]):
            single[off[0]] = {"knots": r["shape"]["knots"], "T": r["T"], "shortcuts": r["shortcuts"][:2]}
    summary["P4 smallest patch with one distinction off the selvage that reads short, by its count"] = dict(sorted(single.items()))
    gates["(iv) the controls read short: a patch with a single count of 3, 4, 5 and 7 off the selvage reads short"] = all(
        k in single for k in (3, 4, 5, 7))
    print(f"general patches read: {len(gen_res)} in {time.time() - t0:.0f}s", flush=True)

    # 3. wheels, with new knots on pairs that do not hold the closed distinction
    wjobs = [(k, bits, T) for k in (int(x) for x in a.wheels.split(",")) for bits, T in wheel_family(k)]
    if a.probe:
        wjobs = wjobs[:20]
    with Pool(a.workers) as pool:
        wres = list(pool.imap_unordered(wheel_task, wjobs))
    gates["(vii) every wheel read is faithful (so it has no two-step shortcut)"] = all(r["faithful"] for r in wres)
    summary["P4 wheels: configurations, with a shortcut, least steps of a shortcut, by k"] = {
        k: [sum(1 for r in wres if r["k"] == k), sum(1 for r in wres if r["k"] == k and r["shortcuts"]),
            min((r["least steps of a shortcut"] for r in wres if r["k"] == k and r["shortcuts"]), default=None)]
        for k in sorted({r["k"] for r in wres})}
    print(f"wheels read: {len(wres)} in {time.time() - t0:.0f}s", flush=True)

    # 4. grown even patterns
    lo, hi = (int(v) for v in a.grown_seeds.split("-"))
    gj = [(b, s) for b in (0.6, 0.9) for s in range(lo, hi + 1)]
    if a.probe:
        gj = gj[:2]
    with Pool(a.workers) as pool:
        grown = list(pool.imap_unordered(grown_task, gj))
    grown.sort(key=lambda g: (g["bias"], g["seed"]))
    gg = [g for g in grown if g["knots"] > 4]
    gates["(v) every grown pattern is an even patch and faithful at its end"] = all(
        g["shape"]["even patch"] and g["faithful at end"] for g in gg)
    summary["P3"] = {"holds": all(not g["shortcuts at three steps"] and not g["shortcuts at four steps"] for g in gg),
                     "growths": len(grown), "grown past four knots": len(gg),
                     "with a three- or four-step shortcut": sum(1 for g in gg if g["shortcuts at three steps"] or
                                                               g["shortcuts at four steps"]),
                     "pairs at three and four steps": [sum(g["pairs at three and four steps"][0] for g in gg),
                                                       sum(g["pairs at three and four steps"][1] for g in gg)],
                     "closed distinctions by count, pooled": dict(sorted(collections.Counter(
                         k for g in gg for k in g["shape"]["counts off the selvage"]).items())),
                     "largest selvage count": max((max(g["shape"]["counts on the selvage"]) for g in gg), default=None)}
    # gate: the truth table against the kept-ruler study's reader on enumerated patches at three and four steps
    agree, checked, kept, positive = True, 0, 0, 0
    pool_T = [T for n, Ts in even.items() if n >= 8 for T in Ts] + [T for n, Ts in general.items() if n >= 8 for T in Ts]
    for T in random.Random(11).sample(pool_T, min(300, len(pool_T))):
        tb = Table(T)
        if not tb.faithful():                         # the reader assumes a faithful base: a bond of three is a knot
            continue
        kept += 1
        r = kr.Reader(T, seed=3)
        for d in (3, 4):
            for x, y in r.pairs_at(d):
                checked += 1
                a_ = r.shortcut(x, y, d) is not None
                b_ = tb.shortcut(tb.idx[r.V[x]], tb.idx[r.V[y]]) is not None
                agree &= a_ == b_
                positive += b_
    gates["(vi) on faithful sampled patches, the truth table agrees with the kept-ruler study's reader at three and four steps, with some shortcuts among them"] = agree and positive > 0
    summary["gate (vi): faithful patches kept of 300 sampled; pairs compared; of them shortcuts"] = [kept, checked, positive]
    gates["all gates"] = all(gates.values())
    secs = round(time.time() - t0, 1)
    summary["seconds"] = secs
    summary["peak MiB (parent)"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    print(json.dumps(gates, indent=1))
    print(json.dumps({k: summary[k] for k in ("P1", "P2", "P3")}, indent=1)[:3000])
    print(f"done in {secs}s", flush=True)
    if a.probe:
        return
    (out / "gates.json").write_text(json.dumps(gates, indent=1) + "\n")
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    with gzip.open(out / "patches.json.gz", "wt") as fh:
        json.dump({"even": [{"T": r["T"], "shape": r["shape"], "states": r["states"], "shortcuts": r["shortcuts"],
                             "lemmas": r["lemmas"], "faithful": r["faithful"]} for r in even_res],
                   "seeded": [{"T": r["T"], "shape": r["shape"], "states": r["states"], "shortcuts": r["shortcuts"],
                               "lemmas": r["lemmas"], "faithful": r["faithful"]} for r in seed_res],
                   "general": [{"T": r["T"], "shape": r["shape"], "shortcuts": r["shortcuts"]} for r in gen_res]}, fh)
    with gzip.open(out / "wheels.json.gz", "wt") as fh:
        json.dump(wres, fh)
    with gzip.open(out / "grown.json.gz", "wt") as fh:
        json.dump(grown, fh)


if __name__ == "__main__":
    main()
