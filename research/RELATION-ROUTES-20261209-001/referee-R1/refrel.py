"""Referee R1's own exact reader for RELATION-ROUTES-20261209-001 (does not import relations.py, analyze_rr.py, newborns.py
or pin_reader.py).

Method (independent of the study's sample-then-group reader): under a pin (a = 0, b = rel) the allowed states span an
affine set H = base + U over two values. U is built from SAT models and then certified exact: every vector of a basis of
U's annihilator is tested by SAT (a Tseitin chain for its exclusive-or) and must be unsatisfiable when negated. Once U is
exact, every linear fact under the pin is read from columns: a name is forced iff its column over a basis of U is zero, two
names are tied iff their columns are equal, and a triple of names has a forced parity iff the three columns sum to zero.
A set S = (a, b, x, y, z) is a kind iff its 32-word table equals {a^b != rel} U {a^b = rel and x^y^z = a^c} for one c.
"""
from itertools import product
from pathlib import Path
import random
import sys

from pysat.solvers import Solver

ROOT = Path('/home/jscul/p-vs-np-contact-first')


def regrow(law, seed, chance=0.9):
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        h = grow_walk.grow(seed, 650, chance, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        h = grow_chance.grow(seed, 650, chance)
    return h, [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]


def L(v, b):
    return (v + 1) if b else -(v + 1)


def popc(x):
    return bin(x).count('1')


class XBasis:
    """A basis over two values of ints, kept by leading bit."""

    def __init__(self):
        self.rows = {}

    def reduce(self, v):
        while v:
            h = v.bit_length() - 1
            if h in self.rows:
                v ^= self.rows[h]
            else:
                return v
        return 0

    def add(self, v):
        v = self.reduce(v)
        if v:
            self.rows[v.bit_length() - 1] = v
            return True
        return False

    def rref(self):
        """Fully reduced rows {pivot: row}."""
        piv = sorted(self.rows)
        R = dict(self.rows)
        for p in piv:          # ascending: eliminate p from every other row holding it
            for q in piv:
                if q != p and (R[q] >> p) & 1:
                    R[q] ^= R[p]
        return R


class Stage:
    def __init__(self, knots, solver='g4'):
        self.names = sorted({v for k in knots for v in k})
        self.n = len(self.names)
        assert self.names == list(range(self.n))
        self.knots = knots
        self.solver_name = solver
        self.s = Solver(name=solver)
        for k in knots:
            self.s.add_clause([v + 1 for v in k]); self.s.add_clause([-(v + 1) for v in k])
        self.top = self.n
        self.calls = 0

    def solve(self, ass):
        self.calls += 1
        return self.s.solve(assumptions=ass)

    def model(self):
        m = self.s.get_model()
        x = 0
        for v in range(self.n):
            if m[v] > 0:
                x |= 1 << v
        return x

    def xor_lit(self, support):
        """A fresh variable equal to the exclusive-or of the names in `support` (Tseitin chain)."""
        vs = [v + 1 for v in support]
        cur = vs[0]
        for w in vs[1:]:
            self.top += 1
            t = self.top
            # t = cur ^ w
            self.s.add_clause([-t, cur, w]); self.s.add_clause([-t, -cur, -w])
            self.s.add_clause([t, -cur, w]); self.s.add_clause([t, cur, -w])
            cur = t
        return cur

    def words(self, S):
        return frozenset(w for w in product((0, 1), repeat=len(S)) if self.solve([L(v, b) for v, b in zip(S, w)]))

    def close(self):
        self.s.delete()


def hull(st, a, b, rel, rng, nsamp=200):
    """Exact affine hull of the allowed states with a = 0, b = rel: (base, U basis) or None when not allowed."""
    pin = [L(a, 0), L(b, rel)]
    if not st.solve(pin):
        return None
    base = st.model()
    U = XBasis()
    names = st.names
    miss = 0
    for t in range(nsamp):
        k = rng.choice((4, 8, 16, 32))
        ass = pin + [L(v, rng.random() < 0.5) for v in rng.sample(names, min(k, len(names)))]
        if st.solve(ass):
            if not U.add(st.model() ^ base):
                miss += 1
                if miss > 40:
                    break
    full = (1 << st.n) - 1
    certified = 0
    while True:
        R = U.rref()
        piv = set(R)
        found = False
        for j in range(st.n):
            if j in piv:
                continue
            c = 1 << j
            for p, row in R.items():
                if (row >> j) & 1:
                    c |= 1 << p
            sup = [v for v in range(st.n) if (c >> v) & 1]
            if set(sup) <= {a, b}:
                continue
            val = popc(c & base) & 1
            x = st.xor_lit(sup) if len(sup) > 1 else sup[0] + 1
            if st.solve(pin + [x if val == 0 else -x]):      # a state breaking the candidate fact
                U.add(st.model() ^ base)
                found = True
                break
            certified += 1
        if not found:
            break
    return base, U, certified


def read_pin(st, a, b, rel, rng, kinds_needed=True):
    """Classes, forced names, forced triples of classes, and each forced triple's member kinds under one pin."""
    hres = hull(st, a, b, rel, rng)
    if hres is None:
        return None
    base, U, cert = hres
    rows = list(U.rows.values())
    col = {}
    for v in st.names:
        if v in (a, b):
            continue
        c = 0
        for i, r in enumerate(rows):
            if (r >> v) & 1:
                c |= 1 << i
        col[v] = c
    forced = sorted(v for v, c in col.items() if c == 0)
    cls = {}
    for v, c in col.items():
        if c:
            cls.setdefault(c, []).append(v)
    classes = sorted(sorted(m) for m in cls.values())
    ckey = [c for c in cls]
    byc = {c: i for i, c in enumerate(ckey)}
    trip = []
    for i in range(len(ckey)):
        for j in range(i + 1, len(ckey)):
            k = byc.get(ckey[i] ^ ckey[j])
            if k is not None and k > j:
                trip.append((i, j, k))
    rels = []
    for i, j, k in trip:
        C = [sorted(cls[ckey[q]]) for q in (i, j, k)]
        kinds = []
        if kinds_needed:
            for x, y, z in product(*C):
                if is_kind(st, a, b, rel, x, y, z):
                    kinds.append(tuple(sorted((a, b, x, y, z))))
        rels.append({'classes': sorted(C), 'kinds': sorted(kinds)})
    return {'dimU': len(rows), 'certified': cert, 'forced': forced, 'classes': classes, 'triples': rels,
            'base': base, 'rows': rows}


def is_kind(st, a, b, rel, x, y, z):
    """Exact: the 32 words of (a, b, x, y, z) are {a^b != rel} plus {a^b = rel, x^y^z = a^c} for one c."""
    # early exits: every word with a^b != rel must be allowed, and with a^b = rel exactly one parity class
    seen = {0: 0, 1: 0}
    for va, vx, vy in product((0, 1), repeat=3):
        vb = va ^ rel
        hit = []
        for vz in (0, 1):
            ok = st.solve([L(a, va), L(b, vb), L(x, vx), L(y, vy), L(z, vz)])
            hit.append(ok)
        if hit[0] == hit[1]:
            return False
        vz = 0 if hit[0] else 1
        c = (vx ^ vy ^ vz) ^ va
        seen[c] += 1
    if not (seen[0] == 8 or seen[1] == 8):
        return False
    for va, vx, vy, vz in product((0, 1), repeat=4):
        if not st.solve([L(a, va), L(b, va ^ rel ^ 1), L(x, vx), L(y, vy), L(z, vz)]):
            return False
    return True


def pin_of_words(S, ws):
    """The pin (u, v, rel) of a kind from its words; None if the words are no kind. Exact and unique check."""
    S = list(S)
    out = []
    for iu in range(5):
        for iv in range(iu + 1, 5):
            rest = [i for i in range(5) if i not in (iu, iv)]
            for rel in (0, 1):
                for c in (0, 1):
                    W = {w for w in product((0, 1), repeat=5)
                         if (w[iu] ^ w[iv]) != rel or (w[rest[0]] ^ w[rest[1]] ^ w[rest[2]]) == (w[iu] ^ c)}
                    if set(ws) == W:
                        out.append((S[iu], S[iv], rel))
    assert len(set(out)) <= 1, out
    return out[0] if out else None


class Prefix:
    """Solvers on prefixes of a history (start + first m births)."""

    def __init__(self, start, acc):
        self.start, self.acc = start, acc
        self.born = {}
        seen = {v for k in start for v in k}
        for i, k in enumerate(acc, 1):
            for v in k:
                if v not in seen:
                    self.born[v] = i; seen.add(v)
        self.cache = {}

    def present(self, m, v):
        return self.born.get(v, 0) <= m

    def solver(self, m):
        if m not in self.cache:
            if len(self.cache) > 4:
                k0 = next(iter(self.cache)); self.cache.pop(k0).delete()
            s = Solver(name='m22')
            for k in self.start + self.acc[:m]:
                s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
            self.cache[m] = s
        return self.cache[m]

    def parity_forced(self, m, a, b, rel, x, y, z):
        """Under a = 0, b = rel after m births: is x^y^z one value on every allowed state? (all names present)"""
        s = self.solver(m)
        vals = set()
        for vx, vy, vz in product((0, 1), repeat=3):
            if (vx ^ vy ^ vz) in vals:
                continue
            if s.solve(assumptions=[L(a, 0), L(b, rel), L(x, vx), L(y, vy), L(z, vz)]):
                vals.add(vx ^ vy ^ vz)
                if len(vals) == 2:
                    return False
        return len(vals) == 1

    def forced_at(self, m, pin, classes):
        a, b, rel = pin
        if not (self.present(m, a) and self.present(m, b)):
            return False
        cl = [[v for v in c if self.present(m, v)] for c in classes]
        return any(self.parity_forced(m, a, b, rel, x, y, z) for x, y, z in product(*cl))

    def first_forced(self, pin, classes, hi=650):
        lo = 0
        if self.forced_at(0, pin, classes):
            return 0
        if not self.forced_at(hi, pin, classes):
            return None
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.forced_at(mid, pin, classes):
                hi = mid
            else:
                lo = mid
        return hi
