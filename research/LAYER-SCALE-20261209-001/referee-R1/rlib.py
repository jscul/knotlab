"""Referee R1 library for LAYER-SCALE-20261209-001: own forced spaces, own reader, own kind grading.

Written without importing the study's modules. Only the frozen growers are imported (to regrow histories), and stored
rows and histories are read as data.

Forced space (affine hull of a stage's states under pins), own method:
- a not-all-equal knot (u, v, w) is the two clauses (u or v or w) and (not u or not v or not w); a pin (p, q, s) says
  p xor q = s;
- states are sampled with Glucose 4 under random assumptions and their differences reduced to a basis D;
- the complement of D (every parity constant on the sample) is then proved in one SAT call per round: an exclusive-or
  chain for each complement vector and one clause asking that at least one of them take the other value; if that is
  unsatisfiable every complement vector is forced, otherwise the model's difference joins D and the round repeats.
A name's signature is its column over D, so a set of names is forced exactly when its signatures cancel.
"""
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import random
import sys

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def knot_clauses(knots):
    out = []
    for k in knots:
        out.append([v + 1 for v in k])
        out.append([-(v + 1) for v in k])
    return out


def pin_clauses(p, q, s):
    # p xor q = s
    if s == 0:
        return [[-(p + 1), q + 1], [p + 1, -(q + 1)]]
    return [[p + 1, q + 1], [-(p + 1), -(q + 1)]]


# ---------- GF(2) helpers on python ints ----------

def red(v, piv):
    """Reduce v by a pivot dict {pivot_bit: row} kept in echelon form on the highest bit."""
    while v:
        h = v.bit_length() - 1
        r = piv.get(h)
        if r is None:
            return v
        v ^= r
    return 0


def add(v, piv):
    v = red(v, piv)
    if v:
        piv[v.bit_length() - 1] = v
        return True
    return False


def annihilator(rows, n):
    """Basis of {c : c . d = 0 for every d in rows}, over n coordinates (fully reduced elimination, own code)."""
    R = []
    for r in rows:
        for (p, b) in R:
            if r >> p & 1:
                r ^= b
        if r:
            p = (r & -r).bit_length() - 1     # pivot on the lowest set bit
            R = [(q, (b ^ r) if (b >> p & 1) else b) for (q, b) in R]
            R.append((p, r))
    pivots = {p for p, _ in R}
    out = []
    for f in range(n):
        if f in pivots:
            continue
        c = 1 << f
        for p, b in R:
            if b >> f & 1:
                c |= 1 << p
        out.append(c)
    return out


class Forced:
    """Exact forced space of a stage under pins."""

    def __init__(self, knots, pins, rng, names=None):
        self.names = names if names is not None else sorted({v for k in knots for v in k})
        self.ix = {v: i for i, v in enumerate(self.names)}
        n = self.n = len(self.names)
        s = Glucose4(bootstrap_with=knot_clauses(knots))
        for p in pins:
            for c in pin_clauses(*p):
                s.add_clause(c)
        top = max(self.names) + 2
        if not s.solve():
            self.empty = True
            s.delete()
            return
        self.empty = False
        x0 = self._v(s.get_model())
        self.x0 = x0
        D = {}
        stall = 0
        while stall < 25 and len(D) < n:
            k = min(8, n)
            ok = s.solve(assumptions=[lit(v, rng.random() < 0.5) for v in rng.sample(self.names, k)])
            if ok and add(self._v(s.get_model()) ^ x0, D):
                stall = 0
            else:
                stall += 1
        rounds = 0
        while True:
            rounds += 1
            C = annihilator(list(D.values()), n)
            if not C:
                break
            act = top; top += 1
            viol = []
            for c in C:
                vs = [self.names[i] + 1 for i in range(n) if c >> i & 1]
                want = bin(c & x0).count('1') & 1
                acc = vs[0]
                for u in vs[1:]:
                    z = top; top += 1
                    # z <-> acc xor u
                    s.add_clause([-z, acc, u]); s.add_clause([-z, -acc, -u])
                    s.add_clause([z, -acc, u]); s.add_clause([z, acc, -u])
                    acc = z
                viol.append(-acc if want == 1 else acc)     # literal true when the parity takes the other value
            s.add_clause([-act] + viol)
            if s.solve(assumptions=[act]):
                add(self._v(s.get_model()) ^ x0, D)
                s.add_clause([-act])
            else:
                s.add_clause([-act])
                break
        s.delete()
        self.rounds = rounds
        self.D = list(D.values())
        self.F = annihilator(self.D, n)          # basis of the forced (homogeneous) parities
        self.sig = {}
        for i, nm in enumerate(self.names):
            g = 0
            for j, d in enumerate(self.D):
                if d >> i & 1:
                    g |= 1 << j
            self.sig[nm] = g

    def _v(self, m):
        x = 0
        for v in self.names:
            if m[v] > 0:
                x |= 1 << self.ix[v]
        return x

    def vec(self, S):
        x = 0
        for v in S:
            x ^= 1 << self.ix[v]
        return x

    def forced(self, S):
        g = 0
        for v in S:
            g ^= self.sig[v]
        return g == 0

    def value(self, S):
        return bin(self.vec(S) & self.x0).count('1') & 1

    def rank_of(self, S):
        piv = {}
        for v in S:
            add(self.sig[v], piv)
        return len(piv)

    def forced_piv(self):
        piv = {}
        for c in self.F:
            add(c, piv)
        return piv


class Reader:
    """Words of a set of names on the unpinned stage (Glucose 4, assumptions)."""

    def __init__(self, knots):
        self.s = Glucose4(bootstrap_with=knot_clauses(knots))
        self.cache = {}

    def words(self, S):
        S = tuple(S)
        if S not in self.cache:
            self.cache[S] = frozenset(w for w in product((0, 1), repeat=len(S))
                                      if self.s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)]))
        return self.cache[S]

    def close(self):
        self.s.delete()


def kind_of(S, W):
    """S: five names (tuple), W: its allowed words. Return (pair, sign, t) when the missing words are exactly
    {w : w_p xor w_q = s and w_p xor w_x xor w_y xor w_z = t} for a pair (p, q) of S and the other three x, y, z
    (the five-name kind, any of its three signed classes); else None."""
    if len(W) != 24:
        return None
    miss = set(product((0, 1), repeat=5)) - set(W)
    for i, j in combinations(range(5), 2):
        rest = [k for k in range(5) if k not in (i, j)]
        for s in (0, 1):
            for t in (0, 1):
                for pv in (i, j):       # p^x^y^z with p either pinned name (same under the pin)
                    want = {w for w in product((0, 1), repeat=5)
                            if (w[i] ^ w[j]) == s and (w[pv] ^ w[rest[0]] ^ w[rest[1]] ^ w[rest[2]]) == t}
                    if want == miss:
                        return ((S[i], S[j]), s, t)
    return None


# ---------- histories ----------

def rate_rows(law):
    rows = {}
    for f in (ROOT / 'research/KIND-RATE-20261209-001/out').glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    return rows


def regrow(law, seed, births):
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        h = grow_walk.grow(seed, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        h = grow_chance.grow(seed, 650, 0.9)
    st = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    return st + acc[:births]


STORED = {f'A_s{s}': f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in range(17)}
STORED.update({f'W_s{s}': f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz'
               for s in range(17)})


def stored_stage(name, read):
    h = json.loads(gzip.decompress((ROOT / STORED[name]).read_bytes()))
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    cut = next(i for i, k in enumerate(kn) if max(k) >= read)
    return kn[:cut]
