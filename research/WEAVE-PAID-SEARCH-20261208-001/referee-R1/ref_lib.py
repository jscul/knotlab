"""Referee R1's own code for WEAVE-PAID-SEARCH-20261208-001. Nothing here imports the study's modules.

- load_base: the stored weight-one A454 sample, cut where its roster first holds `names` names (read from the .json.gz).
- Menu: the A454 menu written from the statement of A454 (docs/ASSUMPTIONS.md), restricted to a window of originals.
- windows: six consecutive selvage names, listed in the same walk order as the study so stretch indices can be compared.
- author_key: a re-implementation of the study's merging key (to reproduce its per-kept-stage counts).
- true_key: a canonical form of a stage up to renaming new names (colour refinement, then every tie order), used to
  count distinct stages and to check that no stage is lost.
- Table: not-all-equal states over (window originals, new names), rows indexed by pattern * 2^k + new assignment,
  with the base checked per pattern by a different SAT solver (glucose4) from the study's (cadical195).
- conds: conditions A, B, C', E' and D derived directly from search.grade_candidate (see report.md, claim 1).
"""
import gzip
import json
from itertools import combinations, permutations, product
from pathlib import Path

import numpy as np
from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
SAMPLES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'


def load_base(seed, names=60):
    data = json.loads(gzip.decompress((SAMPLES / f'seed_{seed:02d}.json.gz').read_bytes()))
    knots = [tuple(sorted(k)) for k in data['knots']]
    for i, k in enumerate(knots):
        if k[2] >= names:
            return knots[:i]
    raise ValueError('short sample')


def pairs_of(k):
    a, b, c = k
    return ((a, b), (a, c), (b, c))


class Menu:
    """A454 offers at a stage = base + upper, restricted to knots whose old names lie in window or are new (>= n)."""

    def __init__(self, base, n, window):
        self.n = n
        self.window = set(window)
        self.base_set = set(base)
        mult, inc, nb = {}, {}, {}
        for k in base:
            for v in k:
                inc[v] = inc.get(v, 0) + 1
            for u, v in pairs_of(k):
                mult[(u, v)] = mult.get((u, v), 0) + 1
                nb.setdefault(u, set()).add(v)
                nb.setdefault(v, set()).add(u)
        self.bmult, self.binc, self.bnb = mult, inc, nb

    def state(self, upper):
        mult = dict(self.bmult)
        inc = dict(self.binc)
        nb = {v: set(s) for v, s in self.bnb.items()}
        for k in upper:
            for v in k:
                inc[v] = inc.get(v, 0) + 1
            for u, v in pairs_of(k):
                mult[(u, v)] = mult.get((u, v), 0) + 1
                nb.setdefault(u, set()).add(v)
                nb.setdefault(v, set()).add(u)
        return mult, inc, nb

    def offers(self, upper):
        mult, inc, nb = self.state(upper)
        written = self.base_set | set(upper)
        new = self.n + sum(1 for _ in self._born(upper))
        ok = lambda v: v in self.window or v >= self.n
        out = set()
        singly = {}
        for (u, v), m in mult.items():
            if m == 1:
                singly.setdefault(u, set()).add(v)
                singly.setdefault(v, set()).add(u)
                if ok(u) and ok(v):
                    out.add((u, v, new))
        odd3 = lambda v: inc.get(v, 0) >= 3 and inc[v] % 2 == 1
        for x, s in singly.items():
            if not ok(x) or len(s) != 2:
                continue
            u, v = sorted(s)
            if not (ok(u) and ok(v)):
                continue
            k = tuple(sorted((u, x, v)))
            if k in written or not odd3(x):
                continue
            m = mult.get((u, v), 0)
            if m == 0:
                if (nb.get(u, set()) & nb.get(v, set())) - {x}:
                    continue
                out.add(k)
            elif m == 1:
                if singly.get(u) == {x, v} and singly.get(v) == {x, u} and odd3(u) and odd3(v):
                    out.add(k)
        return out

    def _born(self, upper):
        names = set()
        for k in upper:
            for v in k:
                if v >= self.n:
                    names.add(v)
        return names


def selvage_windows(base, k=6):
    """Paths of k names along pairs held once, deduplicated by name set, in the study's walk order."""
    mult = {}
    names = set()
    for kn in base:
        names.update(kn)
        for p in pairs_of(kn):
            mult[p] = mult.get(p, 0) + 1
    singly = {v: set() for v in names}
    for (u, v), m in mult.items():
        if m == 1:
            singly[u].add(v)
            singly[v].add(u)
    seen, out = set(), []

    def walk(path):
        if len(path) == k:
            key = frozenset(path)
            if key not in seen:
                seen.add(key)
                out.append(tuple(path))
            return
        for nxt in sorted(singly[path[-1]]):
            if nxt not in path:
                walk(path + [nxt])
    for x in range(max(names) + 1):
        if singly.get(x):
            walk([x])
    return out


def births_and_closes(seq, n):
    born, closes, birth_knot = [], [], {}
    for k in seq:
        z = k[2]
        if z >= n and z not in birth_knot:
            birth_knot[z] = k
            born.append(z)
        else:
            closes.append(k)
    return born, closes, birth_knot


def author_key(seq, n):
    """The study's merging key, re-implemented from its docstring: each new name keyed by its birth pair's keys
    (base names key themselves), renumbered in key order with ties kept in name order."""
    born = {}
    for k in seq:
        z = max(k)
        if z >= n and z not in born:
            born[z] = tuple(v for v in k if v != z)
    memo = {}

    def key(v):
        if v < n:
            return (0, v)
        if v not in memo:
            a, b = born[v]
            memo[v] = (1,) + tuple(sorted((key(a), key(b))))
        return memo[v]
    order = sorted(born, key=lambda v: (key(v), v))
    ren = {v: n + i for i, v in enumerate(order)}
    return frozenset(tuple(sorted(ren.get(v, v) for v in k)) for k in seq), ren


def true_key(knots, n, limit=5040):
    """Canonical form of a set of knots up to renaming names >= n (names < n fixed)."""
    knots = [tuple(k) for k in knots]
    new = sorted({v for k in knots for v in k if v >= n})
    if not new:
        return tuple(sorted(knots))
    col = {v: 0 for v in new}
    inc = {v: [] for v in new}
    for k in knots:
        for v in k:
            if v >= n:
                inc[v].append(k)

    def c(v):
        return ('o', v) if v < n else ('n', col[v])
    for _ in range(len(new) + 1):
        sig = {v: (col[v], tuple(sorted(tuple(sorted(c(w) for w in k if w != v)) for k in inc[v]))) for v in new}
        ranks = {s: i for i, s in enumerate(sorted(set(sig.values())))}
        newcol = {v: ranks[sig[v]] for v in new}
        if len(set(newcol.values())) == len(set(col.values())):
            col = newcol
            break
        col = newcol
    groups = {}
    for v in new:
        groups.setdefault(col[v], []).append(v)
    classes = [groups[cc] for cc in sorted(groups)]
    total = 1
    for g in classes:
        for i in range(2, len(g) + 1):
            total *= i
    if total > limit:
        raise RuntimeError(f'too many ties: {total}')
    best = None
    for perms in product(*[list(permutations(g)) for g in classes]):
        order = [v for p in perms for v in p]
        ren = {v: n + i for i, v in enumerate(order)}
        form = tuple(sorted(tuple(sorted(ren.get(v, v) for v in k)) for k in knots))
        if best is None or form < best:
            best = form
    return best


def allowed_patterns(base, window, solver='glucose4'):
    """allowed[m] for pattern m (bit i = value of window[i]): does the base allow it? (not-all-equal CNF)"""
    out = np.zeros(1 << len(window), dtype=bool)
    with Solver(name=solver) as s:
        for a, b, c in base:
            s.add_clause([a + 1, b + 1, c + 1])
            s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        for m in range(1 << len(window)):
            out[m] = s.solve(assumptions=[(v + 1) if (m >> i) & 1 else -(v + 1) for i, v in enumerate(window)])
    return out


class Table:
    """All assignments of window originals and new names; index = pattern * 2^k + newbits."""

    def __init__(self, window, new, allowed):
        self.T = len(window)
        self.k = len(new)
        self.col = {}
        for i, v in enumerate(window):
            self.col[v] = self.k + i          # pattern bits sit above the new-name bits
        for j, v in enumerate(new):
            self.col[v] = j
        self.N = 1 << (self.T + self.k)
        idx = np.arange(self.N, dtype=np.int64)
        self.val = {v: ((idx >> c) & 1).astype(bool) for v, c in self.col.items()}
        self.allowed = allowed
        self.cache = {}

    def nae(self, k):
        if k not in self.cache:
            a, b, c = (self.val[v] for v in k)
            self.cache[k] = ~((a == b) & (b == c))
        return self.cache[k]

    def states(self, knots):
        ok = np.ones(self.N, dtype=bool)
        for k in knots:
            ok &= self.nae(k)
        return ok.reshape(1 << self.T, 1 << self.k)     # [pattern, new assignment]

    def v(self, name):
        return self.val[name].reshape(1 << self.T, 1 << self.k)


def conds(tab, upper, t, want_d=False):
    """For each free name f of the close t: dict with A, B, C', E', (D). s = 0 throughout (reversal symmetry).
    upper = the knots written before t (all upper knots of the continuation)."""
    S = tab.states(upper)
    al = tab.allowed
    out = {}
    for f in t:
        p, q = [x for x in t if x != f]
        P, Q, F = tab.v(p), tab.v(q), tab.v(f)
        # A: some allowed pattern where, with f = 0, (p,q) take all four values before t
        A = al.copy()
        for a in (False, True):
            for b in (False, True):
                A &= (S & ~F & (P == a) & (Q == b)).any(axis=1)
        A = bool(A.any())
        # B: some allowed pattern where every state has p = q = 0 and f takes both values
        nonempty_f0 = (S & ~F).any(axis=1)
        nonempty_f1 = (S & F).any(axis=1)
        pq0 = ~(S & (P | Q)).any(axis=1)
        Bpat = al & pq0 & nonempty_f0 & nonempty_f1
        B = bool(Bpat.any())
        # C': per operand, some upper knot holding it whose omission (t written) leaves a state with f = 0
        #     at an allowed pattern where every before-state has p = q = 0 and some before-state has f = 0
        cpat = al & pq0 & nonempty_f0
        C = True
        for op in (p, q):
            hit = False
            if cpat.any():
                for k in upper:
                    if op in k:
                        rest = [x for x in upper if x != k] + [t]
                        if (cpat & (tab.states(rest) & ~F).any(axis=1)).any():
                            hit = True
                            break
            C = C and hit
        # E': some allowed pattern with every state q = 0 and a state p = 1, f = 0; and the same with p, q exchanged
        q0 = ~(S & Q).any(axis=1)
        p0 = ~(S & P).any(axis=1)
        E = bool((al & q0 & (S & P & ~F).any(axis=1)).any()) and bool((al & p0 & (S & Q & ~F).any(axis=1)).any())
        rec = {'A': A, 'B': B, 'C': C, 'E': E}
        if want_d:
            rec['D'] = cond_d(tab, upper, p, q, Bpat) if B else False
        out[f] = rec
    return out


def cond_d(tab, upper, p, q, Bpat):
    """D: at a pattern meeting B, a set U of upper knots forces p = 0 alone and the other upper knots force q = 0."""
    P, Q = tab.v(p), tab.v(q)
    n = len(upper)
    for r in range(0, n + 1):
        for U in combinations(range(n), r):
            inside = [upper[i] for i in U]
            rest = [upper[i] for i in range(n) if i not in U]
            fp = ~(tab.states(inside) & P).any(axis=1)
            fq = ~(tab.states(rest) & Q).any(axis=1)
            if (Bpat & fp & fq).any():
                return True
    return False
