"""takeup.py: the taking-up rule's gate, beside the refusing rule's.  TAKE-UP-20261202-001.

Both rules read a stage of knots under the not-all-equal law (no knot's three distinctions all equal), every other
distinction quantified away.  The refusing rule (GROW-COUNT-20261111-001's rule 'free', gate = KNOTS-ALONE's
`read_law_sat`) keeps a birth only if the new stage has an allowed state, no frozen distinction, no tied pair, and
three-place bonds exactly its knots.  The taking-up rule reads the same things and splits the extra three-place bonds
by shape.  States are closed under exchanging 0 and 1 everywhere, so on a triple whose pairs are all free the missing
words are one of {000,111}, {001,110}, {010,101}, {100,011} or none (any two of these would tie a pair).  An extra bond
missing {000,111} is a not-all-equal relation the stage forces on three held distinctions: the knot for it arises
(it is "taken up").  An extra bond of another shape (a relation with one distinction exchanged, which no knot of this
law can hold), a tie, a frozen distinction or no allowed state refuses the birth, as under the refusing rule.

Taking up never changes the allowed states: a taken-up triple already excludes 000 and 111 on every allowed state.
Hence the set of forced triples does not depend on the order in which they are taken up, and taking them up one at a
time or all at once ends at the same stage (`profile` reads them all at once).

`profile` is exact: candidate words are read off sampled states (each with its complement), and every word not seen
is decided by a SAT call.  `registered` is the registered gate, for cross-checks.
"""
import sys, itertools, random, hashlib
from pathlib import Path
import numpy as np
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
LIB = ROOT / 'experiments/KNOTS-ALONE-20261111-001A/KNOTS-ALONE-20261111-001A-E001_knots_alone_census'
LIB_SHA = 'aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de'
sys.path.insert(0, str(LIB))
import knots_alone as ka

NAE_MISSING = (0, 7)                       # words 000 and 111 as 3-bit codes (bit i = value of the i-th distinction)


def lib_ok():
    return hashlib.sha256((LIB / 'knots_alone.py').read_bytes()).hexdigest() == LIB_SHA


def clauses(knots):
    cl = []
    for t in knots:
        a, b, c = (x + 1 for x in t)
        cl.append([a, b, c]); cl.append([-a, -b, -c])
    return cl


def registered(V, knots):
    """the refusing rule's registered gate (KNOTS-ALONE's read_law_sat, not-all-equal)"""
    return bool(ka.read_law_sat(V, sorted(tuple(sorted(t)) for t in knots), ka.LAWS['NAE']).get('faithful'))


class Reader:
    """exact reading of one stage: frozen distinctions, tied pairs, and the missing words of every triple whose pairs
    are all free"""

    def __init__(self, V, knots, samples=256, seed=0):
        self.V = V; self.knots = [tuple(sorted(t)) for t in knots]
        self.s = Solver(name='g4', bootstrap_with=clauses(self.knots))
        self.allowed = self.s.solve()
        if not self.allowed:
            return
        rng = random.Random(seed)
        rows = []
        for _ in range(max(1, samples // 2)):
            self.s.set_phases([v + 1 if rng.random() < 0.5 else -(v + 1) for v in range(V)])
            self.s.solve()
            m = self.s.get_model()
            r = np.array([m[v] > 0 for v in range(V)], dtype=bool)
            rows.append(r); rows.append(~r)
        M = np.array(rows)                                   # samples x V
        self.bits = (np.packbits(~M, axis=0).T, np.packbits(M, axis=0).T)     # [value][v] -> packed sample mask
        self.calls = 0

    def sat(self, vars_, word):
        self.calls += 1
        return self.s.solve(assumptions=[(v + 1) if (word >> i) & 1 else -(v + 1) for i, v in enumerate(vars_)])

    def frozen(self):
        return [v for v in range(self.V) if not (self.bits[0][v].any() and self.bits[1][v].any())]

    def pair_missing(self):
        """{(u, v): missing 2-bit words} for every pair missing one (exact)"""
        out = {}
        V = self.V
        if V < 2:
            return out
        u, v = np.triu_indices(V, 1)
        for w in range(4):
            seen = (self.bits[w & 1][u] & self.bits[(w >> 1) & 1][v]).any(axis=1)
            for i in np.nonzero(~seen)[0]:
                p = (int(u[i]), int(v[i]))
                if not self.sat(p, w):
                    out.setdefault(p, []).append(w)
        return out

    def triple_missing(self, free_pair, chunk=400000):
        """{(a, b, c): missing 3-bit words} for every triple with all pairs free that misses some word (exact)"""
        V = self.V
        out = {}
        if V < 3:
            return out
        tri = np.array(list(itertools.combinations(range(V), 3)), dtype=np.int32)
        fp = free_pair
        keep = fp[tri[:, 0], tri[:, 1]] & fp[tri[:, 0], tri[:, 2]] & fp[tri[:, 1], tri[:, 2]]
        tri = tri[keep]
        for s0 in range(0, len(tri), chunk):
            T = tri[s0:s0 + chunk]
            for w in range(4):                               # words w and 7 - w are complements; check w only
                seen = (self.bits[w & 1][T[:, 0]] & self.bits[(w >> 1) & 1][T[:, 1]]
                        & self.bits[(w >> 2) & 1][T[:, 2]]).any(axis=1)
                for i in np.nonzero(~seen)[0]:
                    t = tuple(int(x) for x in T[i])
                    if not self.sat(t, w):
                        out.setdefault(t, []).extend([w, 7 - w])
        return {t: sorted(m) for t, m in out.items()}

    def read(self):
        if not self.allowed:
            return {'allowed': False}
        frozen = self.frozen()
        pm = self.pair_missing()
        ties = [p for p in pm if p[0] not in frozen and p[1] not in frozen]
        free = np.ones((self.V, self.V), dtype=bool)
        for (a, b) in pm:
            free[a, b] = free[b, a] = False
        tm = self.triple_missing(free)
        ks = set(self.knots)
        native = all(free[a, b] and free[a, c] and free[b, c] for a, b, c in ks)
        extra = {t: m for t, m in tm.items() if t not in ks}
        forced = sorted(t for t, m in extra.items() if tuple(m) == NAE_MISSING)
        twisted = sorted(t for t, m in extra.items() if tuple(m) != NAE_MISSING)
        bad_knots = sorted(t for t in ks if tuple(tm.get(t, ())) != NAE_MISSING)   # a knot missing other words
        return {'allowed': True, 'frozen': frozen, 'ties': ties, 'native': native, 'forced': forced,
                'twisted': twisted, 'knots off shape': bad_knots,
                'faithful': native and not frozen and not ties and not extra}


def gate(rule, V, knots, birth):
    """one birth under a rule.  Returns (kept, taken_up, reason).  rule: 'refuse' (the registered gate's verdict, read
    exactly), 'take' (take up every forced triple), 'take1' (take up at most one; a birth forcing two or more is
    refused)."""
    new = list(knots) + [tuple(sorted(birth))]
    r = Reader(V, new).read()
    if not r['allowed']:
        return False, [], 'no state'
    if r['frozen'] or r['ties'] or not r['native']:
        return False, [], 'frozen or tie'
    if r['twisted']:
        return False, [], 'bond of another shape'
    f = r['forced']
    if rule == 'refuse':
        return (not f), [], ('implied relation unheld' if f else 'kept')
    if rule == 'take1' and len(f) > 1:
        return False, [], 'two or more implied relations'
    return True, f, ('kept, implied knots laid' if f else 'kept')


def states_brute(V, knots):
    return set(ka.all_states(V, sorted(tuple(sorted(t)) for t in knots), ka.LAWS['NAE']).tolist())


def implied(V, knots, t):
    """does the stage exclude 000 (and so 111) on t?  (an independent solver: Minisat via pysat)"""
    with Solver(name='m22', bootstrap_with=clauses(knots)) as s:
        return not s.solve(assumptions=[-(x + 1) for x in t])
