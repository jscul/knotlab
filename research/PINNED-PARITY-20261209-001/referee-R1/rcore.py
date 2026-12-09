"""Referee R1's own core for PINNED-PARITY-20261209-001: stage loader, solver, exact forced space under a pin, and a
canonical analysis of that space. Written independently of pinned.py (nothing is imported from the authors' modules).

The forced space V under a pin is the set of vectors c with c.x constant over every allowed state x that meets the pin.
It is computed as the annihilator of the span D of differences x ^ x0 of pinned states. D is seeded with states drawn
under random assumptions (10 names, stop after 25 draws in a row add no rank), and then made exact: every vector of the
current annihilator basis that is not yet proved constant is checked by SAT with a parity constraint (fresh Glucose4
solver per check, chained Tseitin parity), until every annihilator basis vector is proved constant. Then V = annihilator.
"""
from itertools import combinations, product
import gzip
import json
import random
from pathlib import Path

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]

HIST = {
    **{f'A_s{s}': f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in (0, 2, 6, 8, 9, 10, 15, 16)},
    **{f'W_s{s}': f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10)},
}


def knot_list(h):
    d = json.loads(gzip.decompress((ROOT / HIST[h]).read_bytes()))
    return [tuple(k) for k in d['start']] + [tuple(k) for k in d['accepted']]


def prefix_at(kn, read):
    """The knots before the first knot holding a name >= read (the instrument's 'stage at name read')."""
    for i, k in enumerate(kn):
        if max(k) >= read:
            return kn[:i]
    raise ValueError('read point not reached')


def clauses(knots):
    out = []
    for k in knots:
        out.append([v + 1 for v in k])
        out.append([-(v + 1) for v in k])
    return out


class Stage:
    def __init__(self, knots):
        self.knots = list(knots)
        self.names = sorted({v for k in knots for v in k})
        self.pos = {v: i for i, v in enumerate(self.names)}
        self.n = len(self.names)
        self.cls = clauses(knots)
        self.top = max(self.names) + 1
        self.s = Glucose4(bootstrap_with=self.cls)

    def close(self):
        self.s.delete()

    def word_ok(self, word):
        """word: dict name -> 0/1."""
        return self.s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in word.items()])

    def state(self, assumptions):
        if not self.s.solve(assumptions=assumptions):
            return None
        m = self.s.get_model()
        vals = {}
        for l in m:
            vals[abs(l) - 1] = 1 if l > 0 else 0
        x = 0
        for v in self.names:
            if vals.get(v, 0):
                x |= 1 << self.pos[v]
        return x

    def parity_state(self, assumptions, names, value):
        """A state under assumptions with xor over names equal to value, or None. Fresh solver, own encoding."""
        cls = list(self.cls)
        top = self.top
        acc = names[0] + 1
        for v in names[1:]:
            top += 1
            z = top
            u = v + 1
            # z <-> acc xor u
            cls += [[-z, acc, u], [-z, -acc, -u], [z, -acc, u], [z, acc, -u]]
            acc = z
        cls.append([acc] if value else [-acc])
        with Glucose4(bootstrap_with=cls) as s:
            if not s.solve(assumptions=assumptions):
                return None
            m = s.get_model()
        vals = {abs(l) - 1: (1 if l > 0 else 0) for l in m}
        x = 0
        for v in self.names:
            if vals.get(v, 0):
                x |= 1 << self.pos[v]
        return x


# ---------- GF(2) helpers, fully reduced (canonical) ----------

class RREF:
    """Row-reduced echelon basis: pivot -> row; every pivot column appears only in its own row."""
    def __init__(self):
        self.rows = {}

    def reduce(self, v):
        for p, r in self.rows.items():
            if v >> p & 1:
                v ^= r
        return v

    def add(self, v):
        v = self.reduce(v)
        if not v:
            return False
        p = v.bit_length() - 1
        for q in list(self.rows):
            if self.rows[q] >> p & 1:
                self.rows[q] ^= v
        self.rows[p] = v
        return True

    def __len__(self):
        return len(self.rows)


def annihilator(D, n):
    """Basis of {c : c.d = 0 for every d in D}, D an RREF over n bits."""
    out = []
    piv = D.rows
    for f in range(n):
        if f in piv:
            continue
        c = 1 << f
        for p, r in piv.items():
            if r >> f & 1:
                c |= 1 << p
        out.append(c)
    return out


def dot(a, b):
    return bin(a & b).count('1') & 1


def forced_space(st, pin, rng, stats=None):
    """pin: list of (name, value). Returns (list of basis vectors of V, x0)."""
    ass = [(v + 1) if b else -(v + 1) for v, b in pin]
    x0 = st.state(ass)
    assert x0 is not None, 'pin has no state'
    D = RREF()
    stall = 0
    while stall < 25 and len(D) < st.n:
        extra = [(v + 1) if rng.random() < 0.5 else -(v + 1) for v in rng.sample(st.names, min(10, st.n))]
        x = st.state(ass + extra)
        if x is None:
            continue
        stall = 0 if D.add(x ^ x0) else stall + 1
    proven = RREF()
    checks = 0
    while True:
        C = annihilator(D, st.n)
        todo = [c for c in C if proven.reduce(c)]
        if not todo:
            break
        c = todo[0]
        names = [st.names[i] for i in range(st.n) if c >> i & 1]
        checks += 1
        x = st.parity_state(ass, names, 1 - dot(c, x0))
        if x is None:
            proven.add(c)
        else:
            D.add(x ^ x0)
    if stats is not None:
        stats['checks'] = stats.get('checks', 0) + checks
    return annihilator(D, st.n), x0


class PoolSolver:
    """A faster route to the same exact V: states of the unpinned stage are drawn once per history (a pool), and the
    pool states meeting a pin (after the global flip when needed) seed D; the exact phase is unchanged, with parity checks
    on one solver per history guarded by activation literals (the solver is rebuilt every `renew` checks)."""
    def __init__(self, st, rng, pool_size=3000, renew=400):
        self.st = st
        self.renew = renew
        self.pool = []
        full = (1 << st.n) - 1
        while len(self.pool) < pool_size:
            extra = [(v + 1) if rng.random() < 0.5 else -(v + 1) for v in rng.sample(st.names, min(12, st.n))]
            x = st.state(extra)
            if x is not None:
                self.pool.append(x)
        self.full = full
        self._new()

    def _new(self):
        self.s = Glucose4(bootstrap_with=self.st.cls)
        self.top = self.st.top
        self.used = 0

    def parity_state(self, ass, names, value):
        if self.used >= self.renew:
            self.s.delete(); self._new()
        self.used += 1
        self.top += 1
        act = self.top
        acc = names[0] + 1
        for v in names[1:]:
            self.top += 1
            z = self.top
            u = v + 1
            for cl in ([-z, acc, u], [-z, -acc, -u], [z, -acc, u], [z, acc, -u]):
                self.s.add_clause(cl)
            acc = z
        self.s.add_clause([-act, acc] if value else [-act, -acc])
        ok = self.s.solve(assumptions=ass + [act])
        m = self.s.get_model() if ok else None
        self.s.add_clause([-act])
        if m is None:
            return None
        vals = {abs(l) - 1: (1 if l > 0 else 0) for l in m}
        x = 0
        for v in self.st.names:
            if vals.get(v, 0):
                x |= 1 << self.st.pos[v]
        return x

    def forced_space(self, pin, stats=None):
        st = self.st
        ass = [(v + 1) if b else -(v + 1) for v, b in pin]
        (a, va), (b, vb) = pin
        ia, ib = st.pos[a], st.pos[b]
        x0 = st.state(ass)
        assert x0 is not None, 'pin has no state'
        D = RREF()
        stall = 0
        for x in self.pool:
            if (x >> ia & 1) != va:
                x ^= self.full
            if (x >> ib & 1) != vb:
                continue
            stall = 0 if D.add(x ^ x0) else stall + 1
            if stall >= 30:
                break
        proven = RREF()
        checks = 0
        while True:
            C = annihilator(D, st.n)
            todo = [c for c in C if proven.reduce(c)]
            if not todo:
                break
            c = todo[0]
            names = [st.names[i] for i in range(st.n) if c >> i & 1]
            checks += 1
            x = self.parity_state(ass, names, 1 - dot(c, x0))
            if x is None:
                proven.add(c)
            else:
                D.add(x ^ x0)
        if stats is not None:
            stats['checks'] = stats.get('checks', 0) + checks
        return annihilator(D, st.n), x0

    def close(self):
        self.s.delete()


def analyse(Vb, n, width_cap=22):
    """Canonical: forced names, tie classes, dim W (by rank), extra, quotient width distribution and least width."""
    V = RREF()
    for v in Vb:
        V.add(v)
    reps = [V.reduce(1 << i) for i in range(n)]
    forced = [i for i in range(n) if reps[i] == 0]
    classes = {}
    for i in range(n):
        if reps[i]:
            classes.setdefault(reps[i], []).append(i)
    W = RREF()
    for i in forced:
        W.add(1 << i)
    for members in classes.values():
        for j in members[1:]:
            W.add((1 << members[0]) | (1 << j))
    dimW_formula = len(forced) + sum(len(m) - 1 for m in classes.values())
    assert len(W) == dimW_formula
    # every vector of W must lie in V
    assert all(V.reduce(w) == 0 for w in W.rows.values())
    cid = {}
    for g, members in enumerate(classes.values()):
        for i in members:
            cid[i] = g
    Q = RREF()
    for v in V.rows.values():
        q = 0
        for i in range(n):
            if v >> i & 1 and i in cid:
                q ^= 1 << cid[i]
        Q.add(q)
    extra = len(V) - len(W)
    assert len(Q) == extra, (len(Q), extra)
    widths = {}
    least_vectors = []
    if extra and extra <= width_cap:
        qb = list(Q.rows.values())
        cur = 0
        for k in range(1, 1 << extra):
            # Gray code step
            j = (k & -k).bit_length() - 1
            cur ^= qb[j]
            w = bin(cur).count('1')
            widths[w] = widths.get(w, 0) + 1
        lw = min(widths)
        cur = 0
        for k in range(1, 1 << extra):
            j = (k & -k).bit_length() - 1
            cur ^= qb[j]
            if bin(cur).count('1') == lw:
                least_vectors.append(cur)
    glist = list(classes.values())
    return {'dimV': len(V), 'dimW': len(W), 'extra': extra, 'forced': forced, 'classes': glist,
            'tied_groups': sum(1 for m in glist if len(m) > 1), 'widths': widths,
            'least_width': min(widths) if widths else None, 'least_vectors': least_vectors, 'V': V}


def thirds_of(knots):
    t = {}
    for k in knots:
        for a, b in combinations(k, 2):
            c = [v for v in k if v != a and v != b][0]
            t.setdefault((min(a, b), max(a, b)), set()).add(c)
    return t
