"""Referee R1's own readers for TWO-PINS-20261209-001 (written independently of the study's scripts).

- brute(knots): every allowed state of a small stage (numpy over all 2^n assignments of its names).
- faithful_brute(knots): every unwritten three-name set allows 8 words, every written one exactly its 6.
- words_small / words_sat: the allowed words of a name list, from the brute states or by SAT (Glucose4, one call per word).
- attachable(order, y, z): conditions (i)-(iii) of PARITY-ATTACH attach.py's docstring, checked on a given order.
- find_order(knots, y, z): a depth-first search for one attachable order (own code, same definition).
- ForcedSpace: the exact space of exclusive-ors constant on every allowed state under clause pins, as a basis of the
  differences of states (its orthogonal complement is the forced space); proved by SAT with a parity side condition
  (Minisat22, a Tseitin chain), so the signature of each name over the difference basis decides membership exactly.
"""
from itertools import combinations, product
import numpy as np
from pysat.solvers import Solver


# ---------- small stages, brute force ----------

def brute(knots):
    names = sorted({v for k in knots for v in k})
    ix = {v: i for i, v in enumerate(names)}
    n = len(names)
    idx = np.arange(1 << n, dtype=np.int64)
    X = ((idx[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    ok = np.ones(len(X), dtype=bool)
    for a, b, c in knots:
        A, B, C = X[:, ix[a]], X[:, ix[b]], X[:, ix[c]]
        ok &= ~((A == B) & (B == C))
    return names, ix, X[ok]


def faithful_brute(knots):
    names, ix, sol = brute(knots)
    if len(sol) == 0:
        return False
    held = {tuple(sorted(k)) for k in knots}
    s = sol.astype(np.int16)
    for t in combinations(names, 3):
        code = s[:, ix[t[0]]] * 4 + s[:, ix[t[1]]] * 2 + s[:, ix[t[2]]]
        have = np.bincount(code, minlength=8) > 0
        want = np.ones(8, bool)
        if t in held:
            want[0] = want[7] = False
        if not np.array_equal(have, want):
            return False
    return True


def words_from(sol, ix, S):
    if not len(sol):
        return set()
    cols = sol[:, [ix[v] for v in S]]
    return {''.join(map(str, r)) for r in np.unique(cols, axis=0)}


def full_words(S):
    return {''.join(map(str, w)) for w in product((0, 1), repeat=len(S))}


# ---------- SAT reader on large stages ----------

def lit(v, b):
    return (v + 1) if b else -(v + 1)


def pin_cl(p, q, s):
    # p ^ q = s
    if s == 0:
        return [[lit(p, 1), lit(q, 0)], [lit(p, 0), lit(q, 1)]]
    return [[lit(p, 1), lit(q, 1)], [lit(p, 0), lit(q, 0)]]


class Reader:
    def __init__(self, knots, name='glucose4'):
        self.s = Solver(name=name)
        for k in knots:
            self.s.add_clause([v + 1 for v in k]); self.s.add_clause([-(v + 1) for v in k])
        self.cache = {}

    def words(self, S):
        key = tuple(S)
        if key not in self.cache:
            self.cache[key] = {''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
                               if self.s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])}
        return self.cache[key]

    def implied(self, S):
        """(number of allowed words on S, every part with one name fewer free)."""
        w = self.words(S)
        parts = [len(self.words([u for u in S if u != x])) for x in S]
        return len(w), all(p == 2 ** (len(S) - 1) for p in parts), parts

    def close(self):
        self.s.delete()


# ---------- attachability (PARITY-ATTACH definition) ----------

def _routed(prefix, pair, third, present):
    nb = {}
    for k in prefix:
        for v in k:
            nb.setdefault(v, set()).update(u for u in k if u != v)
    frontier = [v for v in pair if v in present]
    seen = set(frontier)
    while frontier:
        v = frontier.pop()
        for w in nb.get(v, ()):
            if w == third:
                return True
            if w in present and w not in seen:
                seen.add(w); frontier.append(w)
    return False


def incidence(knots, y, z):
    have = {tuple(sorted(k)) for k in knots}
    names = {v for k in knots for v in k} - {y, z}
    for i, j in combinations(sorted(names), 2):
        if tuple(sorted((i, j, y))) in have and tuple(sorted((i, j, z))) in have:
            return False
    return True


def attachable(order, y, z, faithful):
    """Check (i)-(iii) on a given order; faithful is a whole-stage gate. Returns (ok, reason)."""
    order = [tuple(sorted(k)) for k in order]
    if not incidence(order, y, z):
        return False, 'incidence'
    present = {y, z}
    held = {frozenset((y, z))}
    for j, k in enumerate(order):
        new = [v for v in k if v not in present]
        if len(new) > 1:
            return False, f'write {j}: {len(new)} fresh'
        pays = [p for p in combinations(k, 2) if frozenset(p) in held and not set(p) & set(new)]
        if not pays:
            return False, f'write {j}: pays no held pair'
        if not new:
            if not any(_routed(order[:j], p, [v for v in k if v not in p][0], present) for p in pays):
                return False, f'write {j}: old third not routed'
        if not faithful(order[:j + 1]):
            return False, f'write {j}: prefix not faithful'
        present |= set(k)
        held |= {frozenset(p) for p in combinations(k, 2)}
    return True, 'ok'


def find_order(knots, y, z, faithful):
    knots = [tuple(sorted(k)) for k in knots]
    if not incidence(knots, y, z):
        return None
    dead = set(); memo = {}

    def fa(pref):
        key = frozenset(pref)
        if key not in memo:
            memo[key] = faithful(list(pref))
        return memo[key]

    def go(prefix, present, held, rest):
        if not rest:
            return list(prefix)
        key = frozenset(prefix)
        if key in dead:
            return None
        for k in sorted(rest):
            new = [v for v in k if v not in present]
            if len(new) > 1:
                continue
            pays = [p for p in combinations(k, 2) if frozenset(p) in held and not set(p) & set(new)]
            if not pays:
                continue
            if not new and not any(_routed(prefix, p, [v for v in k if v not in p][0], present) for p in pays):
                continue
            if not fa(prefix + (k,)):
                continue
            r = go(prefix + (k,), present | set(k), held | {frozenset(p) for p in combinations(k, 2)}, rest - {k})
            if r:
                return r
        dead.add(key)
        return None

    return go((), frozenset((y, z)), frozenset({frozenset((y, z))}), frozenset(knots))


# ---------- GF(2) helpers (vectors as Python ints over name indices) ----------

def reduce(v, basis):
    while v:
        p = v.bit_length() - 1
        if p in basis:
            v ^= basis[p]
        else:
            return v
    return 0


def insert(v, basis):
    v = reduce(v, basis)
    if v:
        basis[v.bit_length() - 1] = v
        return True
    return False


def orth_complement(rows, n):
    """Basis of {v : v . r = 0 for every r in rows} over n bits (reduced row echelon)."""
    piv = {}   # pivot bit -> row, fully reduced
    for r in rows:
        for p, b in piv.items():
            if r >> p & 1:
                r ^= b
        if r:
            p = r.bit_length() - 1
            for q in list(piv):
                if piv[q] >> p & 1:
                    piv[q] ^= r
            piv[p] = r
    out = []
    for f in range(n):
        if f in piv:
            continue
        v = 1 << f
        for p, r in piv.items():
            if r >> f & 1:
                v |= 1 << p
        out.append(v)
    return out


class ForcedSpace:
    """Exact forced exclusive-or space of a stage under clause pins (each pin (p, q, s): p ^ q = s)."""

    def __init__(self, knots, pins, rng, solver='minisat22'):
        self.names = sorted({v for k in knots for v in k})
        self.ix = {v: i for i, v in enumerate(self.names)}
        self.n = len(self.names)
        s = Solver(name=solver)
        for k in knots:
            s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
        for p in pins:
            for c in pin_cl(*p):
                s.add_clause(c)
        top = max(self.names) + 2
        assert s.solve(), 'pinned stage has no state'
        self.first = self._vec(s.get_model())
        D = {}
        stall = 0
        while stall < 30 and len(D) < self.n:
            ass = [lit(v, rng.random() < 0.5) for v in rng.sample(self.names, min(5, self.n))]
            if s.solve(assumptions=ass):
                stall = 0 if insert(self._vec(s.get_model()) ^ self.first, D) else stall + 1
            else:
                stall += 1
        proved = {}
        self.sat_checks = 0
        while True:
            comp = orth_complement(list(D.values()), self.n)
            todo = [v for v in comp if reduce(v, proved)]
            if not todo:
                break
            v = todo[0]
            T = [self.names[i] for i in range(self.n) if v >> i & 1]
            c = bin(v & self.first).count('1') & 1
            # a state whose parity over T is 1 - c?  Tseitin chain guarded by an activation literal
            act = top; top += 1
            prev = T[0] + 1
            for u in T[1:]:
                z = top; top += 1
                for cl in ([-z, prev, u + 1], [-z, -prev, -(u + 1)], [z, -prev, u + 1], [z, prev, -(u + 1)]):
                    s.add_clause(cl)
                prev = z
            s.add_clause([-act, prev] if c == 0 else [-act, -prev])
            self.sat_checks += 1
            if s.solve(assumptions=[act]):
                insert(self._vec(s.get_model()) ^ self.first, D)
            else:
                insert(v, proved)
            s.add_clause([-act])
        s.delete()
        self.D = D                                         # basis of differences: the forced space is its complement
        self.V = orth_complement(list(D.values()), self.n)  # basis of the forced space
        self.Vb = {}
        for v in self.V:
            insert(v, self.Vb)
        drows = list(D.values())
        # signature of each name: its bits over the difference basis; v forced iff the signatures over v cancel
        self.sig = {}
        for i, nm in enumerate(self.names):
            g = 0
            for j, d in enumerate(drows):
                if d >> i & 1:
                    g |= 1 << j
            self.sig[nm] = g

    def _vec(self, m):
        x = 0
        for v in self.names:
            if m[v] > 0:
                x |= 1 << self.ix[v]
        return x

    def vec(self, names):
        x = 0
        for v in names:
            x ^= 1 << self.ix[v]
        return x

    def forced(self, names):
        g = 0
        for v in names:
            g ^= self.sig[v]
        return g == 0

    def value(self, names):
        return bin(self.vec(names) & self.first).count('1') & 1

    @property
    def dim(self):
        return len(self.V)
