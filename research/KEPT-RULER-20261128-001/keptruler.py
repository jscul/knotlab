"""keptruler.py: a growth that keeps its ruler (KEPT-RULER-20261128-001; README.md, frozen gates and predictions).

The free-growth study's growth (GROW-COUNT-20261111-001A, census.py, used as it is: one knot, then knots {x, y, z} on a
co-knotted pair, z an existing distinction at the closing bias or a new one, each kept only while the not-all-equal law
reads the pattern faithfully; 80 knots, or 400 rejections in a row) with one more test: a knot is kept only if, after
it, no pair of distinctions three steps apart lies in a bond of four, so the law has no shortcut within three steps.
The grown bases are then read at three and four steps, and so are the free-growth study's bases from the same seeds.

Bonds are read exactly: a pool of sampled states, closed under flipping every value, only witnesses that a pattern
extends; every exclusion is proved by satisfiability, and K2 is checked on every proper subset of a constrained set.
    keptruler.py [--out DIR] [--probe] [--seeds 0-9] [--biases 0.6,0.9] [--rules disc]
"""
import argparse
import collections
import gzip
import itertools
import json
import random
import resource
import sys
import time
from pathlib import Path

import numpy as np
from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GC_DIR = ROOT / "experiments" / "GROW-COUNT-20261111-001A" / "GROW-COUNT-20261111-001A-E001_count_from_growth"
CENSUS = ROOT / "artifacts" / "GROW-COUNT-20261111-001A" / "GROW-COUNT-20261111-001A-E001_count_from_growth" / "census.json"
sys.path.insert(0, str(GC_DIR))
import census as gc                                       # noqa: E402

POOL = 300                     # sampled states per reader, each with its flip (a witness of extension only)


class Reader:
    """exact bonds of a base of three-place not-all-equal knots, by pooled states and satisfiability"""

    def __init__(self, T, seed=0, pool=POOL):
        self.T = sorted(tuple(sorted(t)) for t in T)
        self.V = sorted({x for t in self.T for x in t})
        self.n = len(self.V)
        self.idx = {x: i for i, x in enumerate(self.V)}
        self.knots = {tuple(sorted(self.idx[x] for x in t)) for t in self.T}
        self.solver = Minisat22()
        for t in self.T:
            a, b, c = (self.idx[x] + 1 for x in t)
            self.solver.add_clause([a, b, c])
            self.solver.add_clause([-a, -b, -c])
        self.adj = [set() for _ in range(self.n)]
        for t in self.knots:
            for p, q in itertools.combinations(t, 2):
                self.adj[p].add(q)
                self.adj[q].add(p)
        self.dist = []
        for s in range(self.n):
            d, fr = {s: 0}, [s]
            while fr:
                nx = []
                for u in fr:
                    for w in self.adj[u]:
                        if w not in d:
                            d[w] = d[u] + 1
                            nx.append(w)
                fr = nx
            self.dist.append(d)
        self.sat_calls = 0
        self.buf = np.zeros((4 * pool + 64, self.n), dtype=np.float32)
        self.count = 0
        if not self.solver.solve():
            raise ValueError("a base with no state")
        rng = random.Random(seed)
        tries = 0
        while self.count < 2 * pool and tries < 4 * pool:
            tries += 1
            k = rng.randint(1, max(1, self.n // 3))
            ass = [(i + 1) if rng.random() < 0.5 else -(i + 1) for i in rng.sample(range(self.n), k)]
            if self.solver.solve(assumptions=ass):
                self._add(self.solver.get_model())

    def _add(self, model):
        if self.count + 2 > self.buf.shape[0]:
            self.buf = np.concatenate([self.buf, np.zeros_like(self.buf)])
        r = np.array([1.0 if l > 0 else 0.0 for l in model[:self.n]], dtype=np.float32)
        self.buf[self.count] = r
        self.buf[self.count + 1] = 1.0 - r
        self.count += 2

    def matrix(self):
        return self.buf[:self.count]

    def seen_since(self, start, F, p):
        """a state added since row start shows pattern p on F"""
        if self.count <= start:
            return False
        return bool((self.buf[start:self.count][:, list(F)] == np.array(p, dtype=np.float32)).all(axis=1).any())

    def extends(self, F, vals):
        self.sat_calls += 1
        ok = self.solver.solve(assumptions=[(i + 1) if v else -(i + 1) for i, v in zip(F, vals)])
        if ok:
            self._add(self.solver.get_model())
        return ok

    def free(self, F):
        """every pattern on F extends"""
        S = self.matrix()
        seen = set(map(tuple, S[:, list(F)].astype(np.int8).tolist()))
        return all(p in seen or self.extends(F, p) for p in itertools.product((0, 1), repeat=len(F)))

    def is_bond(self, F, unseen, start=None):
        """K1 (one of the unseen patterns, or its flip, is excluded) and K2 (every set of |F| - 1 is free); K3 holds
        since the base has a state. States found since row start are looked at before the solver is asked"""
        if start is None:
            start = self.count
        if all(self.seen_since(start, F, p) or self.extends(F, p) for p in unseen):
            return False
        return all(self.free(tuple(z for z in F if z != w)) for w in F)

    def slices(self, x, y):
        """the pool's states with x = 0 and y = 0, then y = 1 (their flips give x = 1)"""
        S = self.matrix()
        out = []
        for vy in (0, 1):
            R = S[(S[:, x] == 0) & (S[:, y] == vy)]
            out.append((vy, R))
        return out

    def bond4(self, x, y):
        """the first bond {x, y, a, b} (by a, then b), or None"""
        cand = {}
        start = self.count
        for vy, R in self.slices(x, y):
            k = R.shape[0]
            nn = R.sum(0)
            C = R.T @ R
            cnt = {(1, 1): C, (1, 0): nn[:, None] - C, (0, 1): nn[None, :] - C, (0, 0): k - nn[:, None] - nn[None, :] + C}
            for (va, vb), M in cnt.items():
                for a, b in zip(*np.nonzero(M < 0.5)):
                    if a < b and a not in (x, y) and b not in (x, y):
                        cand.setdefault((int(a), int(b)), []).append((0, vy, va, vb))
        for a, b in sorted(cand):
            if tuple(sorted((x, a, b))) in self.knots or tuple(sorted((y, a, b))) in self.knots:
                continue
            F = (x, y, a, b)
            if self.is_bond(F, cand[(a, b)], start):
                return F
        return None

    def bond5(self, x, y):
        """the first bond {x, y, a, b, c} (by a, b, then c), or None"""
        n = self.n
        if getattr(self, "_mask3", None) is None:
            i = np.arange(n)
            self._mask3 = (i[:, None, None] < i[None, :, None]) & (i[None, :, None] < i[None, None, :])
        mask = self._mask3.copy()
        mask[[x, y], :, :] = False
        mask[:, [x, y], :] = False
        mask[:, :, [x, y]] = False
        cand = {}
        start = self.count
        for vy, R in self.slices(x, y):
            k = R.shape[0]
            nn = R.sum(0)
            C = R.T @ R
            P = (R[:, :, None] * R[:, None, :]).reshape(k, n * n)
            T3 = (P.T @ R).reshape(n, n, n)
            Cab, Cac, Cbc = C[:, :, None], C[:, None, :], C[None, :, :]
            na, nb, nc = nn[:, None, None], nn[None, :, None], nn[None, None, :]
            cnt = {(1, 1, 1): T3, (1, 1, 0): Cab - T3, (1, 0, 1): Cac - T3, (0, 1, 1): Cbc - T3,
                   (1, 0, 0): na - Cab - Cac + T3, (0, 1, 0): nb - Cab - Cbc + T3, (0, 0, 1): nc - Cac - Cbc + T3,
                   (0, 0, 0): k - na - nb - nc + Cab + Cac + Cbc - T3}
            for pat, M in cnt.items():
                for a, b, c in zip(*np.nonzero((M < 0.5) & mask)):
                    cand.setdefault((int(a), int(b), int(c)), []).append((0, vy) + pat)
        for a, b, c in sorted(cand):
            F = (x, y, a, b, c)
            if any(tuple(sorted(q)) in self.knots for q in itertools.combinations(F, 3)):
                continue
            if self.is_bond(F, cand[(a, b, c)], start):
                return F
        return None

    def pairs_at(self, d):
        return [(u, v) for u in range(self.n) for v, dv in self.dist[u].items() if v > u and dv == d]

    def shortcut(self, x, y, d):
        """the first bond holding x and y with at most d + 1 members, by size, for x and y at d = 3 or 4 steps; a bond
        of three on a faithful base is a knot, so its pair is one step apart"""
        if d >= 3:
            F = self.bond4(x, y)
            if F is not None:
                return F
        if d >= 4:
            return self.bond5(x, y)
        return None

    def names(self, F):
        return [self.V[i] for i in F]


def first_short3(T, seed, near=()):
    """the first three-step shortcut of the base (pairs touching the distinctions near the new knot first), or None"""
    r = Reader(T, seed=seed)
    nearset = {r.idx[z] for z in near if z in r.idx}
    ring = set(nearset)
    for _ in range(2):
        ring |= {w for u in ring for w in r.adj[u]}
    pairs = r.pairs_at(3)
    pairs.sort(key=lambda p: (not (p[0] in ring or p[1] in ring), p))
    for x, y in pairs:
        F = r.bond4(x, y)
        if F is not None:
            return r.names(F), r.sat_calls
    return None, r.sat_calls


def grow_kept(rule, bias, seed, ruler=True, law="NAE"):
    """census.grow with the ruler test after faithfulness; the growth's random choices use the free-growth study's own
    stream, and the readers' pools a separate one. A knot refused by the ruler leaves the distinction count as it was
    before the proposal; every other step is census.grow's, so with the ruler off this is census.grow exactly"""
    rng = random.Random(1000 * gc.RULES.index(rule) + 100 * gc.CLOSE_BIAS.index(bias) + seed + 20261115)
    w = gc.World()
    tries, accepted, rej_faith, rej_rule, rej_ruler, sat_calls = 0, 0, 0, 0, 0, 0
    closed_ok, closed_no_faith, closed_no_ruler = collections.Counter(), collections.Counter(), collections.Counter()
    events = []
    while len(w.knots) < gc.N_KNOTS and tries < gc.MAX_TRIES:
        tries += 1
        offered = w.pairs(1) if rule in ("open", "disc") else w.pairs()
        if not offered:
            break
        x, y = rng.choice(sorted(offered))
        if rng.random() < bias and w.V > 3:
            z = rng.randrange(w.V)
        else:
            z = w.V
        t = tuple(sorted((x, y, z)))
        v_before = w.V                                       # before legal() and closings(), which raise it
        if not gc.legal(w, t, rule):
            rej_rule += 1
            continue
        would_close = gc.closings(w, t)
        w.add(t)
        if not gc.faithful(w, law):
            w.remove(t)                                      # as census.grow: the count stays raised
            rej_faith += 1
            closed_no_faith.update(would_close)
            continue
        if ruler:
            F, calls = first_short3(sorted(w.knots), seed=len(w.knots) * 7919 + seed, near=t)
            sat_calls += calls
            if F is not None:
                w.remove(t)
                w.V = v_before                               # a ruler refusal leaves no unused distinction label
                rej_ruler += 1
                closed_no_ruler.update(would_close)
                events.append({"knots": len(w.knots), "knot": list(t), "would close": would_close, "shortcut": F,
                               "candidate": [list(u) for u in sorted(w.knots | {t})]})
                continue
        accepted += 1
        tries = 0
        closed_ok.update(would_close)
    T = sorted(w.knots)
    return {"rule": rule, "bias": bias, "seed": seed, "ruler": ruler, "knots": len(T), "stalled": len(T) < gc.N_KNOTS,
            "accepted": accepted, "rejected by rule": rej_rule, "rejected by faithfulness": rej_faith,
            "rejected by the ruler": rej_ruler, "closings kept by count": dict(sorted(closed_ok.items())),
            "closings refused by faithfulness by count": dict(sorted(closed_no_faith.items())),
            "closings refused by the ruler by count": dict(sorted(closed_no_ruler.items())),
            "ruler refusals": events, "SAT calls of the ruler": sat_calls, "faithful at end": gc.faithful(w, law),
            "unused distinction labels": w.V - len({v for t in T for v in t}), "T": [list(t) for t in T]}


def holds(T):
    """what a base keeps: per distinction its knots in one cycle (closed), one path (on the selvage) or otherwise"""
    w = gc.World()
    w.knots = set(tuple(t) for t in T)
    w.mult = collections.Counter(e for t in w.knots for e in itertools.combinations(t, 2))
    V = sorted({x for t in T for x in t})
    closed, selvage, other = collections.Counter(), collections.Counter(), 0
    for v in V:
        comps, ok, cycle = w.link_components(v)
        k = sum(1 for t in w.knots if v in t)
        if cycle:
            closed[k] += 1
        elif comps == 1 and ok:
            selvage[k] += 1
        else:
            other += 1
    E = len(w.mult)
    return {"distinctions": len(V), "knots": len(T), "euler count": len(V) - E + len(T),
            "closed distinctions by count of knots": dict(sorted(closed.items())),
            "selvage distinctions by count of knots": dict(sorted(selvage.items())),
            "other distinctions (split or branching)": other,
            "pairs by count of knots": dict(sorted(collections.Counter(w.mult.values()).items()))}


def read(T, seed, probe=False):
    """three- and four-step shortcuts of a base: per pair, its first short bond"""
    r = Reader(T, seed=seed)
    out, t0 = {}, time.time()
    for d in (3, 4):
        pairs = r.pairs_at(d)
        if probe:
            pairs = pairs[:30]
        short = []
        for x, y in pairs:
            F = r.shortcut(x, y, d)
            if F is not None:
                short.append({"x": r.V[x], "y": r.V[y], "bond": r.names(F)})
        out[str(d)] = {"pairs": len(pairs), "shortcuts": short}
    return {"by steps": out, "SAT calls": r.sat_calls, "seconds": round(time.time() - t0, 1)}


def plain_short(T, pairs, d):
    """gate: shortcuts at d by plain enumeration (every pattern by SAT, every proper subset by SAT, no pool)"""
    V = sorted({x for t in T for x in t})
    idx = {x: i + 1 for i, x in enumerate(V)}
    s = Minisat22()
    for t in T:
        a, b, c = (idx[x] for x in t)
        s.add_clause([a, b, c])
        s.add_clause([-a, -b, -c])

    def allowed(F):
        return [p for p in itertools.product((0, 1), repeat=len(F))
                if s.solve(assumptions=[idx[x] if v else -idx[x] for x, v in zip(F, p)])]

    def bond(F):
        r = allowed(F)
        if not r or len(r) == 2 ** len(F):
            return False
        return all(len({q[:j] + q[j + 1:] for q in r}) == 2 ** (len(F) - 1) for j in range(len(F)))
    out = set()
    for x, y in pairs:
        others = [z for z in V if z not in (x, y)]
        if any(bond((x, y) + e) for k in range(1, d) for e in itertools.combinations(others, k)):
            out.add((x, y))
    return out


HANDBUILT = {
    "a cycle of seven with three knots at its edge (the smoke run's patch)": [
        (3, 4, 5), (4, 5, 8), (4, 8, 12), (5, 8, 10), (8, 10, 13), (8, 12, 18), (8, 13, 14), (8, 14, 18), (12, 18, 25),
        (13, 14, 15)],
    "the short-cause referee's seven knots (a cycle of five, no shortcut)": [
        (0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 1, 5), (1, 2, 6), (1, 6, 7)],
    "a cycle of five with knots on two of its pairs that share no member": [
        (0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 1, 5), (1, 2, 6), (4, 5, 9)],
    "the reviewer's fifteen knots (a cycle of four with every co-knotted distinction closed)": [
        (0, 1, 2), (0, 1, 4), (0, 2, 3), (0, 3, 4), (1, 2, 5), (1, 4, 8), (1, 5, 6), (1, 6, 8), (2, 3, 15), (3, 4, 8),
        (3, 8, 18), (3, 15, 18), (6, 8, 10), (8, 10, 24), (8, 18, 24)],
    "a cycle of eight with four knots at its edge": [
        (0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6), (0, 6, 7), (0, 7, 8), (0, 1, 8), (1, 2, 9), (3, 4, 10),
        (5, 6, 11), (7, 8, 12)],
}
HANDBUILT_GATE = {}


def truth_shortcuts(T, d):
    """the pairs d steps apart in a bond of at most d + 1 members, by listing every allowed state"""
    V = sorted({x for t in T for x in t})
    idx = {v: i for i, v in enumerate(V)}
    states = [b for b in range(1 << len(V))
              if all(0 < sum((b >> idx[v]) & 1 for v in t) < 3 for t in T)]

    def proj(S):
        return {tuple((b >> idx[v]) & 1 for v in S) for b in states}

    def bond(S):
        p = proj(S)
        return 0 < len(p) < 2 ** len(S) and all(len(proj(tuple(z for z in S if z != w))) == 2 ** (len(S) - 1) for w in S)
    r = Reader(T, seed=0, pool=5)
    out = set()
    for x, y in r.pairs_at(d):
        a, b = r.V[x], r.V[y]
        others = [v for v in V if v not in (a, b)]
        if any(bond((a, b) + e) for k in range(1, d) for e in itertools.combinations(others, k)):
            out.add((a, b))
    return out


def handbuilt_gate():
    """gate (vi): this reader against a truth table on small hand-built patterns, at three and four steps"""
    out = {}
    for name, T in HANDBUILT.items():
        res = {}
        for d in (3, 4):
            r = Reader(T, seed=1)
            mine = {(r.V[x], r.V[y]) for x, y in r.pairs_at(d) if r.shortcut(x, y, d) is not None}
            res[d] = (sorted(mine), sorted(truth_shortcuts(T, d)))
        out[name] = {"three-step shortcuts (reader, truth table)": res[3], "four-step shortcuts (reader, truth table)": res[4],
                     "faithful": gc.faithful(_world(T), "NAE"), "equal": all(a == b for a, b in res.values())}
    return out


def _world(T):
    w = gc.World()
    w.knots = set(tuple(sorted(t)) for t in T)
    w.mult = collections.Counter(e for t in w.knots for e in itertools.combinations(t, 2))
    w.V = max(v for t in T for v in t) + 1
    return w


def archive_runs():
    d = json.load(open(CENSUS))
    return {(r["rule"], r["bias"], r["seed"]): r for r in d["runs"] if r["law"] in ("NAE", "nae")}


SC_DIR = ROOT / "research" / "SHORT-CAUSE-20261128-001"


def independent_three(T, seed):
    """the short-cause study's reader (its own code): the three-step shortcut pairs of a base"""
    sys.path.insert(0, str(SC_DIR))
    import shortcause as sc
    base = sc.Base(T, seed=seed)
    pairs = [(x, y) for x, y in itertools.combinations(base.V, 2) if base.dist[x].get(y) == 3]
    return {tuple(sorted((x, y))) for x, y in pairs if base.short_bond(x, y, 3) is not None}, len(pairs)


def independent_four(T, seed, pairs):
    """the short-cause study's reader on chosen four-step pairs: whether each has a bond of five or fewer"""
    sys.path.insert(0, str(SC_DIR))
    import shortcause as sc
    base = sc.Base(T, seed=seed)
    return {tuple(p): base.short_bond(p[0], p[1], 4) is not None for p in pairs}


def core_reading(T, F, seed):
    """the first excluded pattern of bond F (names), its core by deletion in the knots' order (the short-cause study's
    code), and what the core uses: two or more of its knots at a distinction at a cycle of fewer than six, of more than
    six, or on the selvage with six or more knots"""
    sys.path.insert(0, str(SC_DIR))
    import shortcause as sc
    base = sc.Base(T, seed=seed)
    F = tuple(F)
    bond = base.is_bond(F)
    vals = base.excluded(F)[0]
    K, minimal = base.core(F, vals, 0)
    holds_ = sc.BaseHolds(base.T)
    used = set(holds_.used(K))
    at = collections.Counter(z for t in K for z in t)
    cycles_used = []
    for z, m in at.items():
        if m < 2:
            continue
        lab = holds_.labels[z]
        if "cycle over six" in lab:
            used.add("uses a cycle over six")
        if "path of six or more" in lab:
            used.add("uses a selvage path of six or more")
        if lab & {"cycle under six", "cycle over six"}:
            cycles_used.append(sum(1 for t in base.T if z in t))
    some_patch = sc.is_weave_patch(K) or sc.is_weave_patch(
        [t for t in base.T if all(x in {z for u in K for z in u} for x in t)])
    return {"bond": list(F), "is a bond (short-cause reader)": bond, "excluded": list(vals), "core": [list(t) for t in K],
            "minimal": minimal, "used": sorted(used), "counts of the cycles other than six it uses": sorted(cycles_used),
            "core or its full set is a weave patch": some_patch}


def task(args):
    rule, bias, seed, probe = args
    t0 = time.time()
    kept = grow_kept(rule, bias, seed, ruler=True)
    kept["seconds"] = round(time.time() - t0, 1)
    kept["holds"] = holds(kept["T"])
    t1 = time.time()
    free = grow_kept(rule, bias, seed, ruler=False)
    free["seconds"] = round(time.time() - t1, 1)
    free["holds"] = holds(free["T"])
    arch = archive_runs().get((rule, bias, seed))
    out = {"rule": rule, "bias": bias, "seed": seed, "kept ruler": kept, "free growth": free,
           "free growth equals the archive": None if arch is None else
           sorted(map(tuple, free["T"])) == sorted(tuple(sorted(t)) for t in arch["T"])}
    gates = {}
    for name, g in (("kept ruler", kept), ("free growth", free)):
        if g["knots"] <= 4:
            out[f"{name} read"] = None
            continue
        rd = read(g["T"], seed=seed + 1, probe=probe)
        out[f"{name} read"] = rd
        mine3 = {tuple(sorted((q["x"], q["y"]))) for q in rd["by steps"]["3"]["shortcuts"]}
        theirs3, n3 = independent_three(g["T"], seed=seed + 2)
        gates[f"{name}: three-step shortcuts equal the short-cause reader's"] = (mine3 == theirs3) if not probe else None
        four = rd["by steps"]["4"]["shortcuts"]
        r = Reader(g["T"], seed=seed + 3, pool=50)
        allp = [(r.V[x], r.V[y]) for x, y in r.pairs_at(4)]
        shortp = [(q["x"], q["y"]) for q in four]
        rng = random.Random(seed + 4)
        sample = rng.sample(shortp, min(2, len(shortp))) + rng.sample(
            [q for q in allp if q not in set(shortp)], min(2, len(allp) - len(shortp)))
        ind = independent_four(g["T"], seed=seed + 5, pairs=sample)
        gates[f"{name}: four-step verdicts equal the short-cause reader's on {len(sample)} pairs"] = all(
            ind[tuple(q)] == (tuple(q) in set(map(tuple, shortp))) for q in sample)
    gates["kept ruler faithful at its end"] = kept["faithful at end"]
    out["refusal cores"] = [dict(core_reading(e["candidate"], e["shortcut"], seed=seed + 6), knots=e["knots"],
                                 knot=e["knot"], **{"would close": e["would close"]}) for e in kept["ruler refusals"]]
    for name in ("kept ruler", "free growth"):
        rd = out[f"{name} read"]
        out[f"{name} four-step cores"] = [] if rd is None else [
            dict(core_reading(out[name]["T"], q["bond"], seed=seed + 7), x=q["x"], y=q["y"])
            for q in rd["by steps"]["4"]["shortcuts"]]
    out["gates"] = gates
    out["seconds"] = round(time.time() - t0, 1)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--biases", default="0.6,0.9")
    ap.add_argument("--rules", default="disc")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    lo, hi = (int(v) for v in a.seeds.split("-"))
    jobs = [(rule, float(b), seed, a.probe) for rule in a.rules.split(",") for b in a.biases.split(",")
            for seed in range(lo, hi + 1)]
    t0 = time.time()
    from multiprocessing import Pool
    results = []
    with Pool(a.workers) as pool:
        for res in pool.imap_unordered(task, jobs):
            k, f = res["kept ruler"], res["free growth"]
            print(f"{res['rule']} b={res['bias']} seed={res['seed']}: kept {k['knots']} knots "
                  f"(ruler refusals {k['rejected by the ruler']}, closed {k['holds']['closed distinctions by count of knots']}); "
                  f"free {f['knots']} (closed {f['holds']['closed distinctions by count of knots']}); "
                  f"4-step kept {len(res['kept ruler read']['by steps']['4']['shortcuts']) if res['kept ruler read'] else '-'}, "
                  f"free {len(res['free growth read']['by steps']['4']['shortcuts']) if res['free growth read'] else '-'}; "
                  f"gates {all(v for v in res['gates'].values() if v is not None)}; {res['seconds']}s", flush=True)
            results.append(res)
    results.sort(key=lambda r: (r["rule"], r["bias"], r["seed"]))
    HANDBUILT_GATE.update(handbuilt_gate())
    secs = round(time.time() - t0, 1)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    print(f"done in {secs}s (wall), peak {peak} MiB in the parent", flush=True)
    if a.probe:
        return
    out = Path(a.out)
    with gzip.open(out / "results.json.gz", "wt") as fh:
        json.dump(results, fh)
    g, s = summarise(results)
    s["wall seconds"] = secs
    (out / "gates.json").write_text(json.dumps(g, indent=1) + "\n")
    s["gate (vi) patterns"] = HANDBUILT_GATE
    (out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")


def short_cycles(T):
    """each closed distinction at a cycle of fewer than six: its count of knots, and how many of its co-knotted
    distinctions are on the selvage"""
    w = gc.World()
    w.knots = set(tuple(t) for t in T)
    w.mult = collections.Counter(e for t in w.knots for e in itertools.combinations(t, 2))
    V = sorted({x for t in T for x in t})
    closed = {v for v in V if w.link_components(v)[2]}
    adj = collections.defaultdict(set)
    for t in w.knots:
        for x, y in itertools.combinations(t, 2):
            adj[x].add(y)
            adj[y].add(x)
    out = []
    for v in sorted(closed):
        k = sum(1 for t in w.knots if v in t)
        if k < 6:
            out.append({"distinction": v, "knots": k, "co-knotted": len(adj[v]),
                        "co-knotted on the selvage": sum(1 for u in adj[v] if u not in closed)})
    return out


def summarise(results):
    g, s = {}, {}
    grown = [r for r in results if r["kept ruler"]["knots"] > 4]
    arch = [r for r in results if r["free growth equals the archive"] is not None]
    g["(i) with the ruler off, the growth reproduces the free-growth study's archived bases knot for knot (seeds 0-9)"] = (
        bool(arch) and all(r["free growth equals the archive"] for r in arch))
    g["(ii) three-step shortcuts equal the short-cause study's reader's on every base read"] = all(
        v for r in results for k, v in r["gates"].items() if k.endswith("three-step shortcuts equal the short-cause reader's"))
    g["(iii) four-step verdicts equal the short-cause study's reader's on the sampled pairs"] = all(
        v for r in results for k, v in r["gates"].items() if "four-step verdicts" in k)
    g["(iv) every kept-ruler base is faithful at its end and has no three-step shortcut"] = all(
        r["kept ruler"]["faithful at end"] and (r["kept ruler read"] is None or not r["kept ruler read"]["by steps"]["3"]["shortcuts"])
        for r in results)
    cores = [c for r in results for c in r["refusal cores"] + r["kept ruler four-step cores"] + r["free growth four-step cores"]]
    g["(v) every core read is a bond's (short-cause reader), excludes its pattern, is minimal, and neither it nor its full set is a weave patch"] = all(
        c["is a bond (short-cause reader)"] and c["minimal"] and not c["core or its full set is a weave patch"] for c in cores)
    g["(vi) on the hand-built patterns, this reader's three- and four-step shortcuts equal a truth table's"] = all(
        v["equal"] for v in HANDBUILT_GATE.values()) if HANDBUILT_GATE else None
    g["all gates"] = all(v for v in g.values() if v is not None) and None not in g.values()
    ref = [(r, c) for r in results for c in r["refusal cores"]]
    miss1 = [(r, c) for r, c in ref if "uses a cycle under six" not in c["used"]]
    s["P1"] = {"holds": (not miss1) if ref else "not scored", "refusals": len(ref),
               "refusal cores not using a cycle of fewer than six": len(miss1),
               "first": [{"bias": r["bias"], "seed": r["seed"], "knot": c["knot"], "used": c["used"]} for r, c in miss1[:5]]}

    def short_or_odd(c):
        ks = c["counts of the cycles other than six it uses"]
        return any(k < 6 or k % 2 for k in ks)
    four = [(r, name, c) for r in results for name in ("kept ruler", "free growth") for c in r[f"{name} four-step cores"]]
    miss2 = [(r, name, c) for r, name, c in four if not short_or_odd(c)]
    seen = {(0.9, 9), (0.6, 2)}                                # free-growth bases read at four steps before the freeze
    four_wo = [(r, name, c) for r, name, c in four if not (name == "free growth" and (r["bias"], r["seed"]) in seen)]
    s["P2"] = {"holds": (not miss2) if four else "not scored", "four-step shortcut cores": len(four),
               "of them on kept-ruler bases": sum(1 for r, name, c in four if name == "kept ruler"),
               "not using a cycle of fewer than six or of an odd count": len(miss2),
               "without the two free-growth bases read at four steps before the freeze: cores, misses": [
                   len(four_wo), sum(1 for q in four_wo if not short_or_odd(q[2]))],
               "using an odd count above six and none below six, kept ruler / free growth": [
                   sum(1 for r, name, c in four if name == n and not any(k < 6 for k in c["counts of the cycles other than six it uses"])
                       and any(k % 2 for k in c["counts of the cycles other than six it uses"])) for n in ("kept ruler", "free growth")],
               "counts of the cycles other than six used, kept ruler / free growth": [
                   dict(sorted(collections.Counter(k for r, name, c in four if name == n
                                                   for k in c["counts of the cycles other than six it uses"]).items()))
                   for n in ("kept ruler", "free growth")],
               "first": [{"bias": r["bias"], "seed": r["seed"], "base": name, "bond": c["bond"], "used": c["used"],
                          "counts": c["counts of the cycles other than six it uses"]} for r, name, c in miss2[:5]]}
    kept_closed, free_closed = collections.Counter(), collections.Counter()
    for r in grown:
        kept_closed.update({int(k): v for k, v in r["kept ruler"]["holds"]["closed distinctions by count of knots"].items()})
        free_closed.update({int(k): v for k, v in r["free growth"]["holds"]["closed distinctions by count of knots"].items()})
    shorts_k = [(r, c) for r in grown for c in short_cycles(r["kept ruler"]["T"])]
    shorts_f = [(r, c) for r in grown for c in short_cycles(r["free growth"]["T"])]
    s["P3 (measured): what the ruler keeps"] = {
        "closed distinctions by count of knots, kept ruler / free growth (one vote per closed distinction, pooled)": [
            dict(sorted(kept_closed.items())), dict(sorted(free_closed.items()))],
        "share at six, kept ruler / free growth": [
            round(kept_closed[6] / sum(kept_closed.values()), 3) if kept_closed else None,
            round(free_closed[6] / sum(free_closed.values()), 3) if free_closed else None],
        "distinctions at a cycle of fewer than six, kept ruler / free growth": [len(shorts_k), len(shorts_f)],
        "of them with every co-knotted distinction closed, kept ruler / free growth": [
            sum(1 for r, c in shorts_k if c["co-knotted on the selvage"] == 0),
            sum(1 for r, c in shorts_f if c["co-knotted on the selvage"] == 0)],
        "co-knotted distinctions on the selvage over all co-knotted, kept ruler / free growth": [
            [sum(c["co-knotted on the selvage"] for r, c in shorts_k), sum(c["co-knotted"] for r, c in shorts_k)],
            [sum(c["co-knotted on the selvage"] for r, c in shorts_f), sum(c["co-knotted"] for r, c in shorts_f)]],
        "unused distinction labels at the end, kept ruler / free growth": [
            sum(r["kept ruler"]["unused distinction labels"] for r in grown),
            sum(r["free growth"]["unused distinction labels"] for r in grown)]}
    table = {}
    for bias in sorted({r["bias"] for r in results}):
        rr = [r for r in results if r["bias"] == bias]
        gg = [r for r in rr if r["kept ruler"]["knots"] > 4]

        def tot(f):
            return sum(f(r) for r in gg)

        def cnt(key, name):
            c = collections.Counter()
            for r in gg:
                c.update({int(k): v for k, v in r[name][key].items()})
            return dict(sorted(c.items()))
        refusals = [c for r in gg for c in r["refusal cores"]]
        table[str(bias)] = {
            "growths; grown past four knots": [len(rr), len(gg)],
            "kept ruler: stalled before 80 knots": sum(r["kept ruler"]["stalled"] for r in gg),
            "free growth: stalled before 80 knots": sum(r["free growth"]["stalled"] for r in gg),
            "kept ruler: distinctions, mean": round(tot(lambda r: r["kept ruler"]["holds"]["distinctions"]) / max(1, len(gg)), 1),
            "free growth: distinctions, mean": round(tot(lambda r: r["free growth"]["holds"]["distinctions"]) / max(1, len(gg)), 1),
            "ruler refusals": len(refusals),
            "ruler refusals that would close a distinction, by count": cnt("closings refused by the ruler by count", "kept ruler"),
            "closings kept, kept ruler / free growth": [cnt("closings kept by count", "kept ruler"),
                                                       cnt("closings kept by count", "free growth")],
            "closed distinctions at the end, kept ruler / free growth": [
                cnt_end(gg, "kept ruler"), cnt_end(gg, "free growth")],
            "distinctions at a cycle of fewer than six, kept ruler / free growth": [
                tot(lambda r: len(short_cycles(r["kept ruler"]["T"]))), tot(lambda r: len(short_cycles(r["free growth"]["T"])))],
            "three-step shortcuts, kept ruler / free growth": [
                tot(lambda r: len(r["kept ruler read"]["by steps"]["3"]["shortcuts"]) if r["kept ruler read"] else 0),
                tot(lambda r: len(r["free growth read"]["by steps"]["3"]["shortcuts"]) if r["free growth read"] else 0)],
            "four-step shortcuts / four-step pairs, kept ruler": [
                tot(lambda r: len(r["kept ruler read"]["by steps"]["4"]["shortcuts"]) if r["kept ruler read"] else 0),
                tot(lambda r: r["kept ruler read"]["by steps"]["4"]["pairs"] if r["kept ruler read"] else 0)],
            "four-step shortcuts / four-step pairs, free growth": [
                tot(lambda r: len(r["free growth read"]["by steps"]["4"]["shortcuts"]) if r["free growth read"] else 0),
                tot(lambda r: r["free growth read"]["by steps"]["4"]["pairs"] if r["free growth read"] else 0)],
            "kept-ruler bases with four-step shortcuts; of them with a cycle of fewer than six": [
                sum(1 for r in gg if r["kept ruler read"] and r["kept ruler read"]["by steps"]["4"]["shortcuts"]),
                sum(1 for r in gg if r["kept ruler read"] and r["kept ruler read"]["by steps"]["4"]["shortcuts"]
                    and short_cycles(r["kept ruler"]["T"]))],
            "kept-ruler bases with no cycle of fewer than six; of them with four-step shortcuts": [
                sum(1 for r in gg if not short_cycles(r["kept ruler"]["T"])),
                sum(1 for r in gg if not short_cycles(r["kept ruler"]["T"]) and r["kept ruler read"]
                    and r["kept ruler read"]["by steps"]["4"]["shortcuts"])],
            "four-step cores using a cycle over six / a selvage path of six or more": [
                sum(1 for r in gg for name in ("kept ruler", "free growth") for c in r[f"{name} four-step cores"]
                    if "uses a cycle over six" in c["used"]),
                sum(1 for r in gg for name in ("kept ruler", "free growth") for c in r[f"{name} four-step cores"]
                    if "uses a selvage path of six or more" in c["used"])]}
    s["P4 (measured): by closing bias, kept ruler against free growth"] = table
    return g, s


def cnt_end(gg, name):
    c = collections.Counter()
    for r in gg:
        c.update({int(k): v for k, v in r[name]["holds"]["closed distinctions by count of knots"].items()})
    return dict(sorted(c.items()))


if __name__ == "__main__":
    main()
