"""shortcause.py: what makes grown weaves read short at three steps (SHORT-CAUSE-20261128-001; README.md, frozen
gates G (i)-(iv) and predictions P1, P2).

On the bases grown under not-all-equal by the free-growth study (GROW-COUNT-20261111-001A: three rules, three closing
biases, ten seeds; the 67 bases of more than four knots), every pair of distinctions two or three steps apart is read
for a shortcut: a bond (K1-K3 on the not-all-equal states) holding both with at most steps + 1 distinctions. For each
shortcut one excluded pattern of its first bond is fixed (at the disc rule, of every bond of four through the pair), a
minimal set of knots that already excludes it (a core) is found by deletion in two orders, and what the core uses of the
base's departures from the endless six-regular weave is read: two or more of its knots at a distinction at a cycle of
fewer than six; its knots in two groups of a split distinction; three of its knots on one pair; its pairs holding a
triple with no knot; a cycle of its pairs that is an unfilled cycle of the base. A null of non-shortcut three-step
pairs is read the same way.
    shortcause.py [--out DIR] [--probe] [--bases FILE]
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

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CENSUS = ROOT / "artifacts" / "GROW-COUNT-20261111-001A" / "GROW-COUNT-20261111-001A-E001_count_from_growth" / "census.json"
POOL = 400                     # sampled states kept per base (a witness of freedom only; constraints are proved by SAT)


class Base:
    """a base of three-place not-all-equal knots"""

    def __init__(self, knots, seed=0):
        self.T = [tuple(sorted(t)) for t in knots]
        self.V = sorted({x for t in self.T for x in t})
        self.idx = {x: i + 1 for i, x in enumerate(self.V)}
        self.solver = Minisat22()
        for t in self.T:
            a, b, c = (self.idx[x] for x in t)
            self.solver.add_clause([a, b, c])
            self.solver.add_clause([-a, -b, -c])
        self.adj = collections.defaultdict(set)
        self.pair_knots = collections.Counter()
        for t in self.T:
            for x, y in itertools.combinations(t, 2):
                self.adj[x].add(y)
                self.adj[y].add(x)
                self.pair_knots[frozenset((x, y))] += 1
        self.dist = {}
        for s in self.V:
            seen, fr, k = {s: 0}, [s], 0
            while fr:
                k += 1
                nx = []
                for x in fr:
                    for y in self.adj[x]:
                        if y not in seen:
                            seen[y] = k
                            nx.append(y)
                fr = nx
            self.dist[s] = seen
        self.rng = random.Random(seed)
        self.ones = {x: 0 for x in self.V}
        self.zeros = {x: 0 for x in self.V}
        self.npool = 0
        self.sat_calls = 0
        self._fill_pool()

    def _add_state(self, model):
        bit = 1 << self.npool
        self.npool += 1
        pos = {abs(l): l > 0 for l in model}
        for x in self.V:
            if pos[self.idx[x]]:
                self.ones[x] |= bit
            else:
                self.zeros[x] |= bit

    def _fill_pool(self):
        if not self.solver.solve():
            raise ValueError("a base with no state")
        tries = 0
        while self.npool < POOL and tries < 4 * POOL:
            tries += 1
            k = self.rng.randint(1, max(1, len(self.V) // 3))
            ass = [self.idx[x] if self.rng.random() < 0.5 else -self.idx[x] for x in self.rng.sample(self.V, k)]
            if self.solver.solve(assumptions=ass):
                self._add_state(self.solver.get_model())

    def extends(self, assign):
        """an allowed state with these values exists (exact, SAT); a found state joins the pool"""
        self.sat_calls += 1
        ok = self.solver.solve(assumptions=[self.idx[x] if v else -self.idx[x] for x, v in assign.items()])
        if ok:
            self._add_state(self.solver.get_model())
        return ok

    def seen(self, F, vals):
        m = -1
        for x, v in zip(F, vals):
            m &= self.ones[x] if v else self.zeros[x]
            if not m:
                return False
        return True

    def full(self, F):
        """every pattern on F extends"""
        for vals in itertools.product((0, 1), repeat=len(F)):
            if not self.seen(F, vals) and not self.extends(dict(zip(F, vals))):
                return False
        return True

    def excluded(self, F):
        return [vals for vals in itertools.product((0, 1), repeat=len(F))
                if not self.seen(F, vals) and not self.extends(dict(zip(F, vals)))]

    def is_bond(self, F):
        """K1-K3: some pattern excluded, every pattern of every smaller set allowed, some state (the base has one)"""
        if self.full(F):
            return False
        return all(self.full(tuple(z for z in F if z != w)) for w in F)

    def short_bond(self, x, y, d):
        """the first bond (by size, then candidate order) holding x and y with at most d + 1 distinctions, or None"""
        others = [z for z in self.V if z not in (x, y)]
        for k in range(1, d):
            for extra in itertools.combinations(others, k):
                F = (x, y) + extra
                if self.is_bond(F):
                    return F
        return None

    def core(self, F, vals, order):
        """a minimal set of knots that with these values on F has no state (deletion in the given order of knots)"""
        def unsat(K):
            with Minisat22() as s:
                for t in K:
                    a, b, c = (self.idx[x] for x in t)
                    s.add_clause([a, b, c])
                    s.add_clause([-a, -b, -c])
                return not s.solve(assumptions=[self.idx[x] if v else -self.idx[x] for x, v in zip(F, vals)])
        K = list(self.T)
        assert unsat(K)
        for t in (K[::-1] if order else list(K)):
            trial = [u for u in K if u != t]
            if unsat(trial):
                K = trial
        return sorted(K), unsat(K) and all(not unsat([u for u in K if u != t]) for t in K)


def patch_test(K):
    """whether a set of knots is a patch of the endless six-regular weave, and its departures from one"""
    Vk = sorted({x for t in K for x in t})
    mult = collections.Counter()
    for t in K:
        for x, y in itertools.combinations(t, 2):
            mult[frozenset((x, y))] += 1
    edges = list(mult)
    defects = set()
    if any(c >= 3 for c in mult.values()):
        defects.add("pair in three knots")
    inside, under, over, split = [], [], [], []
    for z in Vk:
        link = collections.defaultdict(set)
        for t in K:
            if z in t:
                a, b = [w for w in t if w != z]
                link[a].add(b)
                link[b].add(a)
        if any(len(n) > 2 for n in link.values()):
            continue                                        # a pair in three knots at z, counted above
        comps, seen = 0, set()
        for a in link:
            if a in seen:
                continue
            comps += 1
            st = [a]
            seen.add(a)
            while st:
                q = st.pop()
                for w in link[q] - seen:
                    seen.add(w)
                    st.append(w)
        if comps > 1:
            split.append(z)
            continue
        if all(len(n) == 2 for n in link.values()):          # one cycle: z is inside the core
            inside.append(z)
            n = len(link)
            if n < 6:
                under.append((z, n))
            elif n > 6:
                over.append((z, n))
    if split:
        defects.add("split")
    if under:
        defects.add("cycle under six")
    if over:
        defects.add("cycle over six")
    chi = len(Vk) - len(edges) + len(K)
    bedges = [tuple(e) for e, c in mult.items() if c == 1]
    badj = collections.defaultdict(set)
    for a, b in bedges:
        badj[a].add(b)
        badj[b].add(a)
    bcomp, seen = 0, set()
    for a in badj:
        if a in seen:
            continue
        bcomp += 1
        st = [a]
        seen.add(a)
        while st:
            q = st.pop()
            for w in badj[q] - seen:
                seen.add(w)
                st.append(w)
    grouped = "pair in three knots" not in defects and "split" not in defects
    patch = grouped and chi == 1 and bcomp == 1
    if grouped and not patch:
        defects.add("Euler count or selvage not one")
    kset = set(K)
    adjk = collections.defaultdict(set)
    for e in edges:
        a, b = tuple(e)
        adjk[a].add(b)
        adjk[b].add(a)
    if any(tuple(sorted((a, b, c))) not in kset for a in Vk for b in adjk[a] if b > a
           for c in adjk[a] & adjk[b] if c > b):
        defects.add("triple with no knot")
    develops = None
    if patch and not defects:
        develops = develops_into_weave(K)
        if not develops:
            defects.add("does not develop into the weave")
    return {"distinctions": len(Vk), "knot count": len(K), "euler count": chi, "selvage parts": bcomp, "patch": patch,
            "cycles under six": under, "cycles over six": over, "split": split, "defects": sorted(defects),
            "develops into the weave": develops}


def develops_into_weave(K):
    """place a patch with every distinction off the selvage in six knots into the endless six-regular weave, knot by
    knot across shared pairs (the literature's triangular lattice, in axial coordinates), and check that no two
    distinctions land on one point"""
    pos = {}
    t0 = K[0]
    pos[t0[0]], pos[t0[1]], pos[t0[2]] = (0, 0), (1, 0), (0, 1)
    placed, queue = {t0}, [t0]
    by_edge = collections.defaultdict(list)
    for t in K:
        for e in itertools.combinations(t, 2):
            by_edge[frozenset(e)].append(t)
    while queue:
        t = queue.pop()
        for e in itertools.combinations(t, 2):
            r = [w for w in t if w not in e][0]
            for u in by_edge[frozenset(e)]:
                if u in placed:
                    continue
                c = [w for w in u if w not in e][0]
                p = (pos[e[0]][0] + pos[e[1]][0] - pos[r][0], pos[e[0]][1] + pos[e[1]][1] - pos[r][1])
                if c in pos and pos[c] != p:
                    return False
                pos[c] = p
                placed.add(u)
                queue.append(u)
    return len(set(pos.values())) == len(pos)


class BaseHolds:
    """what the base holds: the knots at each distinction in groups joined through shared pairs (each a cycle or a
    path); pairs in three or more knots; triples of pairwise co-knotted distinctions with no knot; the span of the
    knots' cycles"""

    def __init__(self, T):
        self.T = T
        self.pk = collections.defaultdict(list)
        for t in T:
            for x, y in itertools.combinations(t, 2):
                self.pk[frozenset((x, y))].append(t)
        self.group_of, self.labels = {}, collections.defaultdict(set)
        at = collections.defaultdict(list)
        for t in T:
            for z in t:
                at[z].append(t)
        for z, ks in at.items():
            link = collections.defaultdict(set)
            for t in ks:
                a, b = [w for w in t if w != z]
                link[a].add(b)
                link[b].add(a)
            if any(len(link[a]) > 2 for a in link):
                self.labels[z].add("pair in three knots")
            groups, seen = [], set()
            for a in link:
                if a in seen:
                    continue
                part, st = {a}, [a]
                seen.add(a)
                while st:
                    q = st.pop()
                    for w in link[q] - seen:
                        seen.add(w)
                        part.add(w)
                        st.append(w)
                groups.append(part)
            for n_, part in enumerate(groups):
                for t in ks:
                    if [w for w in t if w != z][0] in part:
                        self.group_of[(z, t)] = n_
            if len(groups) > 1:
                self.labels[z].add("split")
            elif "pair in three knots" not in self.labels[z]:
                knots_here = len(ks)
                if all(len(link[a]) == 2 for a in link):
                    self.labels[z].add("cycle under six" if knots_here < 6 else
                                       ("cycle of six" if knots_here == 6 else "cycle over six"))
                else:
                    self.labels[z].add("path of six or more" if knots_here >= 6 else "path")
            for n_, part in enumerate(groups):
                fk = [t for t in ks if self.group_of[(z, t)] == n_]
                closed = all(len(link[a]) == 2 for a in part)
                if len(groups) > 1 and closed and len(fk) < 6:
                    self.labels[z].add("cycle under six")      # a group of a split distinction (several labels)
        kset = set(T)
        adj = collections.defaultdict(set)
        for e in self.pk:
            a, b = tuple(e)
            adj[a].add(b)
            adj[b].add(a)
        self.triples = [(a, b, c) for a in adj for b in adj[a] if b > a for c in adj[a] & adj[b]
                        if c > b and (a, b, c) not in kset]
        self.pid = {e: i for i, e in enumerate(sorted(self.pk, key=lambda e: tuple(sorted(e))))}
        rows = []
        for t in T:
            v = 0
            for e in itertools.combinations(t, 2):
                v ^= 1 << self.pid[frozenset(e)]
            rows.append(v)
        self.span = {}
        for r in rows:                                    # reduced basis of the knots' cycles (over GF(2))
            for p_, pr in self.span.items():
                if r >> p_ & 1:
                    r ^= pr
            if r:
                p_ = r.bit_length() - 1
                for q in list(self.span):
                    if self.span[q] >> p_ & 1:
                        self.span[q] ^= r
                self.span[p_] = r

    def filled(self, v):
        for p_, pr in self.span.items():
            if v >> p_ & 1:
                v ^= pr
        return v == 0

    def present(self, S):
        """the labels of the distinctions in S, and whether three of them form a triple with no knot"""
        out = set()
        for z in S:
            out |= self.labels[z]
        if any(set(tr) <= set(S) for tr in self.triples):
            out.add("triple with no knot")
        return sorted(out)

    def used(self, K):
        """the departures a set of knots uses: two or more of its knots at one cycle of fewer than six; its knots in two
        groups of a split distinction; three of its knots on one pair; its pairs holding all three pairs of a triple
        with no knot; a cycle of its pairs that no knots of the base fill"""
        out = set()
        at = collections.defaultdict(list)
        for t in K:
            for z in t:
                at[z].append(t)
        for z, ks in at.items():
            if "cycle under six" in self.labels[z] and "split" not in self.labels[z] and len(ks) >= 2:
                out.add("uses a cycle under six")
            if "split" in self.labels[z]:
                groups = {self.group_of[(z, t)] for t in ks}
                if len(groups) >= 2:
                    out.add("uses a split distinction")
                for f in groups:
                    fk = [t for t in ks if self.group_of[(z, t)] == f]
                    full = [t for t in self.T if z in t and self.group_of.get((z, t)) == f]
                    if len(fk) >= 2 and len(full) < 6 and "cycle under six" in self.labels[z]:
                        out.add("uses a cycle under six")
        cp = collections.Counter()
        for t in K:
            for e in itertools.combinations(t, 2):
                cp[frozenset(e)] += 1
        if any(c >= 3 for c in cp.values()):
            out.add("uses a pair in three knots")
        if any(all(frozenset(e) in cp for e in itertools.combinations(tr, 2)) for tr in self.triples):
            out.add("uses a triple with no knot")
        edges = list(cp)
        parent = {}

        def find(a):
            while parent.get(a, a) != a:
                a = parent[a]
            return a
        tree = collections.defaultdict(list)
        chords = []
        for e in edges:
            a, b = tuple(e)
            ra, rb = find(a), find(b)
            if ra == rb:
                chords.append((a, b))
            else:
                parent[ra] = rb
                tree[a].append(b)
                tree[b].append(a)
        for a, b in chords:                              # each chord's cycle through the spanning forest
            prev, st = {a: None}, [a]
            while st:
                q = st.pop()
                for w in tree[q]:
                    if w not in prev:
                        prev[w] = q
                        st.append(w)
            v, q = 1 << self.pid[frozenset((a, b))], b
            while prev[q] is not None:
                v ^= 1 << self.pid[frozenset((q, prev[q]))]
                q = prev[q]
            if not self.filled(v):
                out.add("goes around an unfilled cycle")
                break
        return sorted(out)


def is_weave_patch(R):
    """the glossary's patch (Euler count 1, one selvage cycle, the knots at each distinction one cycle or one path)
    whose every distinction off the selvage is in six knots and which develops into the endless six-regular weave
    with no two distinctions on one point: the weave-heights proof's disc"""
    g = patch_test(R)
    return g["patch"] and not g["defects"]


def some_patch_between(T, K, cap=12):
    """Theorem 7's test on every set of knots between the core and the base's knots on the core's distinctions;
    returns (some set between is a patch of the endless weave, sets tested, skipped for a gap above the cap)"""
    Vk = {x for t in K for x in t}
    full = [t for t in T if all(x in Vk for x in t)]
    gap = [t for t in full if t not in set(K)]
    if len(gap) > cap:
        return is_weave_patch(full), 1, True
    n = 0
    for r in range(len(gap) + 1):
        for extra in itertools.combinations(gap, r):
            n += 1
            if is_weave_patch(list(K) + list(extra)):
                return True, n, False
    return False, n, False


def read_base(run, probe, null_pairs=30):
    base = Base(run["T"], seed=run["seed"])
    holds = BaseHolds(base.T)
    rows, counts, nulls = [], collections.Counter(), []
    t0 = time.time()
    rng = random.Random(1000 + run["seed"])
    for d in (2, 3):
        pairs = [(x, y) for x, y in itertools.combinations(base.V, 2) if base.dist[x].get(y) == d]
        if probe:
            pairs = pairs[:40]
        counts[f"pairs at {d}"] = len(pairs)
        not_short = []
        for x, y in pairs:
            F = base.short_bond(x, y, d)
            if F is None:
                if d == 3:
                    not_short.append((x, y))
                continue
            counts[f"shortcuts at {d}"] += 1
            bonds = [F]
            if run["rule"] == "disc" and d == 3:           # every four-member bond of the pair (P1's scope)
                others = [z for z in base.V if z not in (x, y)]
                bonds = [(x, y) + e for e in itertools.combinations(others, 2) if base.is_bond((x, y) + e)]
            entry = {"rule": run["rule"], "bias": run["bias"], "seed": run["seed"], "steps": d, "x": x, "y": y,
                     "bonds": []}
            for B in bonds:
                vals = base.excluded(B)[0]
                cores = []
                for order in (0, 1):
                    K, minimal = base.core(B, vals, order)
                    Vk = sorted({z for t in K for z in t})
                    patch, tested, skipped = some_patch_between(base.T, K)
                    cores.append({"knots": K, "minimal": minimal, "present": holds.present(Vk),
                                  "used": holds.used(K), "some set between is a patch of the endless weave": patch,
                                  "sets tested": tested, "gap above the cap": skipped})
                entry["bonds"].append({"bond": list(B), "excluded": list(vals), "cores": cores})
            rows.append(entry)
        if d == 3 and not_short:
            sample = rng.sample(not_short, min(null_pairs, len(not_short)))
            for x, y in sample:
                near = sorted({z for z in base.V if z not in (x, y) and
                               (base.dist[x].get(z, 99) <= 2 or base.dist[y].get(z, 99) <= 2)})
                B = next(((x, y) + e for e in itertools.combinations(near, 3) if base.is_bond((x, y) + e)), None)
                if B is None:
                    continue
                vals = base.excluded(B)[0]
                K, minimal = base.core(B, vals, 0)
                Vk = sorted({z for t in K for z in t})
                patch, tested, skipped = some_patch_between(base.T, K)
                nulls.append({"rule": run["rule"], "seed": run["seed"], "bias": run["bias"], "x": x, "y": y,
                              "bond": list(B), "present": holds.present(Vk), "used": holds.used(K),
                              "some set between is a patch of the endless weave": patch})
    return {"rule": run["rule"], "bias": run["bias"], "seed": run["seed"], "distinctions": len(base.V),
            "knots": len(base.T), "counts": dict(counts), "SAT calls": base.sat_calls,
            "seconds": round(time.time() - t0, 1)}, rows, nulls


def naive_short(run, d, limit=None):
    """gate: the short pairs at d by plain enumeration of every pattern by SAT, no pool"""
    T = [tuple(t) for t in run["T"]]
    V = sorted({x for t in T for x in t})
    idx = {x: i + 1 for i, x in enumerate(V)}
    s = Minisat22()
    for t in T:
        a, b, c = (idx[x] for x in t)
        s.add_clause([a, b, c])
        s.add_clause([-a, -b, -c])

    def rows(F):
        return [v for v in itertools.product((0, 1), repeat=len(F))
                if s.solve(assumptions=[idx[x] if w else -idx[x] for x, w in zip(F, v)])]

    def bond(F):
        r = rows(F)
        if not r or len(r) == 2 ** len(F):
            return False
        return all(len({q[:j] + q[j + 1:] for q in r}) == 2 ** (len(F) - 1) for j in range(len(F)))
    base = Base(T)
    out = set()
    pairs = [(x, y) for x, y in itertools.combinations(V, 2) if base.dist[x].get(y) == d][:limit]
    for x, y in pairs:
        others = [z for z in V if z not in (x, y)]
        if any(bond((x, y) + e) for k in range(1, d) for e in itertools.combinations(others, k)):
            out.add((x, y))
    return out, pairs


def seen_disc(runs):
    """the archived disc base read before the freeze (the smallest by the census's count, among those of 20 knots or more)"""
    cand = [r for r in runs if r["rule"] == "disc" and r["knots"] >= 20]
    r = min(cand, key=lambda r: (r["V"], -r["knots"])) if cand else None
    return None if r is None else (r["bias"], r["seed"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--bases", default=str(CENSUS))
    a = ap.parse_args()
    t0 = time.time()
    data = json.load(open(a.bases))
    runs = [r for r in (data["runs"] if isinstance(data, dict) else data) if r["law"] in ("NAE", "nae")]
    kept = [r for r in runs if r["knots"] > 4]                # the closed four-knot patterns hold no pair 2 or 3 apart
    bases, rows, nulls = [], [], []
    for run in kept:
        b, rr, nn = read_base(run, a.probe)
        bases.append(b)
        rows.extend(rr)
        nulls.extend(nn)
        print(f"{run['rule']} b={run['bias']} seed={run['seed']}: V={b['distinctions']}, "
              f"{ {k: v for k, v in b['counts'].items()} }, {b['seconds']}s", flush=True)
    naive = {}
    for rule in ("free", "open", "disc"):
        cand = [r for r in kept if r["rule"] == rule and r["knots"] >= 20]
        if not cand:
            continue
        run = min(cand, key=lambda r: (len({x for t in r["T"] for x in t}), -r["knots"]))
        for d in (2, 3):
            got, pairs = naive_short(run, d, limit=40 if a.probe else None)
            mine = {(r["x"], r["y"]) for r in rows if r["rule"] == rule and r["bias"] == run["bias"]
                    and r["seed"] == run["seed"] and r["steps"] == d}
            if a.probe:
                mine = {q for q in mine if q in set(pairs)}
            naive[f"{rule} b={run['bias']} seed={run['seed']} d={d}"] = {
                "pairs": len(pairs), "plain enumeration's shortcuts": len(got), "pooled reader's": len(mine),
                "agree": got == mine}
    secs = round(time.time() - t0, 1)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    g, s = summarise(bases, rows, nulls, naive, runs)
    s["seconds"], s["peak MiB"] = secs, peak
    if a.probe:
        print(json.dumps(g, indent=1))
        print(f"probe done in {secs}s, peak {peak} MiB; nothing written", flush=True)
        return
    out = Path(a.out)
    (out / "gates.json").write_text(json.dumps(g, indent=1) + "\n")
    (out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    with gzip.open(out / "rows.jsonl.gz", "wt") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    with gzip.open(out / "null.jsonl.gz", "wt") as fh:
        for r in nulls:
            fh.write(json.dumps(r) + "\n")
    json.dump(bases, open(out / "bases.json", "w"), indent=1)
    print(f"done in {secs}s, peak {peak} MiB", flush=True)


def summarise(bases, rows, nulls, naive, runs):
    g, s = {}, {}
    cores = [(r, b, c) for r in rows for b in r["bonds"] for c in b["cores"]]
    g["(i) on the smallest base of each rule, the pooled reader's shortcuts at two and three steps equal plain enumeration's"] = (
        len(naive) == 6 and all(v["agree"] for v in naive.values()))
    g["(ii) every core excludes its pattern and is minimal"] = all(c["minimal"] for r, b, c in cores)
    g["(iii) no set of knots between a shortcut's core and the base's knots on its distinctions is a patch of the endless weave (Theorem 7)"] = all(
        not c["some set between is a patch of the endless weave"] for r, b, c in cores)
    g["(iv) no shortcut two steps apart (every base is faithful: a three-member bond is a knot)"] = not any(
        r["steps"] == 2 for r in rows)
    g["all gates"] = all(g.values())
    s["gate (i)"] = naive
    s["gate (iii) cores whose gap exceeded the cap (one set tested)"] = sum(c["gap above the cap"] for r, b, c in cores)
    s["gate (iii) positive control: null cores with a set between that is a patch of the endless weave"] = [
        sum(n["some set between is a patch of the endless weave"] for n in nulls), len(nulls)]
    seen = seen_disc(runs)
    disc = [(r, b, c) for r, b, c in cores if r["rule"] == "disc" and r["steps"] == 3]
    miss = [(r, b, c) for r, b, c in disc if "uses a cycle under six" not in c["used"]]
    miss_wo = [(r, b, c) for r, b, c in miss if (r["bias"], r["seed"]) != seen]
    s["P1"] = {"holds": bool(disc) and not miss, "disc-rule shortcut pairs": sum(1 for r in rows if r["rule"] == "disc"
                                                                                and r["steps"] == 3),
               "their bonds": sum(len(r["bonds"]) for r in rows if r["rule"] == "disc" and r["steps"] == 3),
               "cores (two per bond)": len(disc), "cores not using a cycle under six": len(miss),
               "the same without the base seen before the freeze": len(miss_wo),
               "first": [{"bias": r["bias"], "seed": r["seed"], "x": r["x"], "y": r["y"], "bond": b["bond"],
                          "used": c["used"], "present": c["present"]} for r, b, c in miss[:8]]}
    table = {}
    for rule in ("free", "open", "disc"):
        rr = [r for r in rows if r["rule"] == rule and r["steps"] == 3]
        first = [r["bonds"][0]["cores"][0] for r in rr]
        nn = [n for n in nulls if n["rule"] == rule]
        uses = ("uses a cycle under six", "uses a split distinction", "uses a pair in three knots",
                "uses a triple with no knot", "goes around an unfilled cycle")
        table[rule] = {
            "bases": sum(1 for b in bases if b["rule"] == rule),
            "pairs at 3": sum(b["counts"].get("pairs at 3", 0) for b in bases if b["rule"] == rule),
            "shortcuts at 3": len(rr),
            "shortcut cores (first bond, first order) / null cores using each": {
                u: [sum(u in c["used"] for c in first), sum(u in n["used"] for n in nn)] for u in uses},
            "using any of them: shortcut / null": [sum(bool(c["used"]) for c in first), sum(bool(n["used"]) for n in nn)],
            "counts (shortcut cores, null cores)": [len(first), len(nn)],
            "present among the core's distinctions: shortcut / null": {
                lab: [sum(lab in c["present"] for c in first), sum(lab in n["present"] for n in nn)]
                for lab in ("cycle under six", "cycle over six", "path", "path of six or more", "split",
                            "pair in three knots", "triple with no knot")},
            "core knots": dict(sorted(collections.Counter(len(c["knots"]) for c in first).items())),
            "the two orders' cores use the same departures": sum(r["bonds"][0]["cores"][0]["used"] ==
                                                               r["bonds"][0]["cores"][1]["used"] for r in rr)}
    s["P2"] = table
    return g, s


if __name__ == "__main__":
    main()
