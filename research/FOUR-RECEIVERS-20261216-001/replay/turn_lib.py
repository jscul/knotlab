"""Shared tools for the independent check of the turnover test (ticket B, B544).

Written from the law as the records state it; imports none of the authors'
modules, none of the earlier thread's files and never entrance_check.py.

Three representations, each written here from the definition of a payment:

1. Literal tables (class Lit).  A table is a boolean array over all
   2^n words of an ordered list of names (missing = True).  A payment of a, b
   issuing q fresh names y: (s, y) is missing afterwards exactly when y is
   mixed and (s, p) was missing for both payer fillings p of parity
   1 + parity(y).  Legal exactly when some word is missing afterwards.

2. The requirement moved backwards (function backward_missing).  Unrolling
   the update over payments 1..n from a base table H0:
       w missing  <=>  for every f in {0,1}^n, with the payer letters of
       payment k set to a_k = f_k, b_k = f_k + 1 + parity(Y_k) (going from
       the last payment to the first), every issued word Y_k is mixed and the
       base word is missing in H0.
   This evaluates single words exactly, with no table of the final state.

3. The system of rules from the original eight (class SatNet).  A word on
   the living names is allowed exactly when it extends to every name ever
   issued so that the seed's word is allowed (odd, or weight 0 or 8) and each
   payment's 2 + q names carry an odd or constant word.  Missing exactly when
   no extension exists (a CNF query to a satisfiability solver).

All probabilities are Fractions.
"""
from fractions import Fraction
import itertools
import numpy as np

# ---------------------------------------------------------------- literal

def popcount_parity(n):
    """parity of every integer in range(2**n) as uint8 array"""
    x = np.arange(1 << n, dtype=np.int64)
    p = np.zeros(1 << n, dtype=np.uint8)
    while n > 0:
        p ^= (x & 1).astype(np.uint8)
        x >>= 1
        n -= 1
    return p


def mixed_masks(q):
    w = np.arange(1 << q)
    par = popcount_parity(q).astype(bool)
    const = (w == 0) | (w == (1 << q) - 1)
    Me = (~par) & (~const)
    Mo = par & (~const)
    return Me, Mo


class Lit:
    """Literal table over an ordered list of names; axis k <-> names[k]
    (names[0] is the most significant bit of the flat index)."""

    def __init__(self, names, T):
        self.names = list(names)
        self.T = np.asarray(T, dtype=bool).reshape(-1)
        assert self.T.size == 1 << len(self.names)

    @staticmethod
    def from_predicate(names, pred):
        """pred(bits) with bits an (2^n, n) uint8 array (column k = names[k])"""
        n = len(names)
        idx = np.arange(1 << n, dtype=np.int64)
        bits = ((idx[:, None] >> (n - 1 - np.arange(n))[None, :]) & 1).astype(np.uint8)
        return Lit(names, pred(bits))

    def copy(self):
        return Lit(self.names, self.T.copy())

    def nd(self):
        return self.T.reshape((2,) * len(self.names))

    def _payers_last(self, a, b):
        ia, ib = self.names.index(a), self.names.index(b)
        n = len(self.names)
        A = np.moveaxis(self.nd(), [ia, ib], [n - 2, n - 1])
        rest = [x for x in self.names if x not in (a, b)]
        return rest, A.reshape(-1, 2, 2)

    def pay_tables(self, a, b):
        rest, A = self._payers_last(a, b)
        G_even_y = A[:, 0, 1] & A[:, 1, 0]   # y even: payers of parity 1
        G_odd_y = A[:, 0, 0] & A[:, 1, 1]    # y odd: payers of parity 0
        return rest, G_even_y, G_odd_y

    def legal(self, a, b):
        _, Ge, Go = self.pay_tables(a, b)
        return bool(Ge.any() or Go.any())

    def pay(self, a, b, fresh):
        q = len(fresh)
        rest, Ge, Go = self.pay_tables(a, b)
        Me, Mo = mixed_masks(q)
        new = np.outer(Ge, Me) | np.outer(Go, Mo)
        return Lit(rest + list(fresh), new.reshape(-1))

    def count(self):
        return int(self.T.sum())

    def erasures_ok(self):
        """no two missing words differ at exactly one name"""
        n = len(self.names)
        X = self.nd()
        for k in range(n):
            Xk = np.moveaxis(X, k, -1)
            if (Xk[..., 0] & Xk[..., 1]).any():
                return False
        return True

    def legal_by_pairs(self, a, b):
        """criterion: two missing words differ exactly on {a, b}"""
        rest, A = self._payers_last(a, b)
        return bool(((A[:, 0, 0] & A[:, 1, 1]) | (A[:, 0, 1] & A[:, 1, 0])).any())

    def menu(self):
        legal = {}
        for a, b in itertools.combinations(self.names, 2):
            legal[(a, b)] = self.legal(a, b)
        return legal

    def components(self, legal=None):
        legal = self.menu() if legal is None else legal
        return components(self.names, legal)

    def group_parity_lists(self, groups):
        """set of parity tuples over the given groups (lists of names) among
        missing words"""
        n = len(self.names)
        idx = np.flatnonzero(self.T)
        out = set()
        if idx.size == 0:
            return out
        cols = []
        for g in groups:
            par = np.zeros(idx.size, dtype=np.uint8)
            for nm in g:
                k = self.names.index(nm)
                par ^= ((idx >> (n - 1 - k)) & 1).astype(np.uint8)
            cols.append(par)
        M = np.stack(cols, axis=1)
        for row in np.unique(M, axis=0):
            out.add(tuple(int(v) for v in row))
        return out

    def project(self, keep):
        """table on `keep` names: keep-word allowed by projection? We need the
        set of keep-words that occur in some missing word."""
        n = len(self.names)
        X = self.nd()
        drop = tuple(k for k, nm in enumerate(self.names) if nm not in keep)
        P = X.any(axis=drop) if drop else X
        kept = [nm for nm in self.names if nm in keep]
        L = Lit(kept, P.reshape(-1))
        return L.reorder(keep)

    def reorder(self, names):
        assert sorted(names) == sorted(self.names)
        perm = [self.names.index(nm) for nm in names]
        X = np.transpose(self.nd(), perm)
        return Lit(names, X.reshape(-1))


def components(names, legal):
    parent = {x: x for x in names}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for (a, b), v in legal.items():
        if v:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
    comp = {}
    for x in names:
        comp.setdefault(find(x), []).append(x)
    return sorted((sorted(c) for c in comp.values()), key=lambda c: c[0])


def six_table(names, sign):
    """literal intact six: missing = the mixed words of parity `sign`"""
    def pred(bits):
        s = bits.sum(axis=1)
        return (s % 2 == sign) & (s > 0) & (s < bits.shape[1])
    return Lit.from_predicate(names, pred)


def seed_table():
    """the original eight: missing = even words with two, four or six ones"""
    def pred(bits):
        s = bits.sum(axis=1)
        return (s % 2 == 0) & (s > 0) & (s < 8)
    return Lit.from_predicate(list(range(1, 9)), pred)


# ----------------------------------------------------------- backward

def backward_missing(words, final_names, payments, base_names, base_pred,
                     chunk_f=None):
    """Exact test of missing words by the requirement moved backwards.

    words: uint8 array (m, len(final_names)).
    payments: list of (a, b, Y) in the order paid, Y the list of issued names.
    base_pred: function on a dict name -> uint8 array (m, F) returning a
    bool array (m, F): the base word is missing.
    Returns bool array (m,)."""
    n = len(payments)
    m = words.shape[0]
    F = 1 << n
    f = ((np.arange(F)[None, :] >> np.arange(n)[:, None]) & 1).astype(np.uint8)  # (n, F)
    letters = {}
    for k, nm in enumerate(final_names):
        letters[nm] = np.broadcast_to(words[:, k:k + 1], (m, F))
    ok = np.ones((m, F), dtype=bool)
    for k in range(n - 1, -1, -1):
        a, b, Y = payments[k]
        ys = [letters[y] for y in Y]
        par = np.zeros((m, F), dtype=np.uint8)
        allz = np.ones((m, F), dtype=bool)
        allo = np.ones((m, F), dtype=bool)
        for y in ys:
            par ^= y
            allz &= (y == 0)
            allo &= (y == 1)
        ok &= ~(allz | allo)
        fa = np.broadcast_to(f[k][None, :], (m, F))
        letters[a] = fa
        letters[b] = fa ^ 1 ^ par
        for y in Y:
            del letters[y]
    base = {nm: letters[nm] for nm in base_names}
    ok &= base_pred(base)
    return ok.all(axis=1)


# ---------------------------------------------------------------- SAT

class SatNet:
    """The system of rules from the original eight, as a CNF query to a satisfiability solver."""

    def __init__(self, pairs, q=6, seed_size=8, solver="cadical153"):
        from pysat.solvers import Solver
        self.q = q
        self.pairs = list(pairs)
        self.S = Solver(name=solver)
        nxt = seed_size + 1
        self.fresh = []
        self.forbid_even_nonconstant(list(range(1, seed_size + 1)), seed=True)
        for (a, b) in self.pairs:
            Y = list(range(nxt, nxt + q))
            nxt += q
            self.fresh.append(Y)
            self.forbid_even_nonconstant([a, b] + Y)
        self.nvars = nxt - 1

    def forbid_even_nonconstant(self, vs, seed=False):
        n = len(vs)
        for w in itertools.product((0, 1), repeat=n):
            s = sum(w)
            if s % 2 == 0 and 0 < s < n:
                # clause: not (vs == w)
                self.S.add_clause([(-v if bit else v) for v, bit in zip(vs, w)])

    def missing(self, word):
        """word: dict living name -> 0/1.  True iff no extension exists."""
        assum = [(n if bit else -n) for n, bit in word.items()]
        return not self.S.solve(assumptions=assum)


# ------------------------------------------------------------- helpers

def price(e, da, db):
    return Fraction(1, e) * (Fraction(1, da) + Fraction(1, db))


def fr(x):
    return str(Fraction(x))
