"""Independent referee: literal tables of missing words, and a comparison with
the factored representation of wlaw.py at small sizes.

The literal update uses the law as first stated (join the payers and the q
fresh names by the rule allowing every odd word and both constants, then
forget the payers, i.e. a word is allowed afterwards when some payer filling
extends it to an allowed word of both the old table and the rule).  It does
not use the derived 'both fillings of parity 1+parity(y)' formula; that
formula is checked against it.

Usage:  python -B referee_literal.py [--pilot] [--depth D] [--random R] [--seed S]
"""
import sys, json, time, random
from itertools import combinations
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw

Q6 = 6


def rule(q):
    """Allowed words of the joining rule on 2+q places: index p*2^q + y,
    payers first (p = 2*a + b), fresh names as y with bit k = fresh name k."""
    R = np.zeros((4, 1 << q), dtype=bool)
    for p in range(4):
        for y in range(1 << q):
            w = bin(p).count('1') + bin(y).count('1')
            R[p, y] = (w % 2 == 1) or w == 0 or w == q + 2
    return R


class Lit:
    """names: sorted list of living names; H: bool array of shape (2,)*n,
    axis k is names[k]."""

    def __init__(self, names, H):
        self.names = list(names)
        self.H = H

    @staticmethod
    def seed(n=8):
        idx = np.arange(1 << n)
        w = np.zeros(1 << n, dtype=np.int64)
        for k in range(n):
            w += (idx >> (n - 1 - k)) & 1
        H = ((w % 2 == 0) & (w >= 2) & (w <= n - 2)).reshape((2,) * n)
        return Lit(range(1, n + 1), H)

    def pay(self, i, j, new, q=Q6, R=None):
        if R is None:
            R = rule(q)
        a, b = self.names.index(i), self.names.index(j)
        A = ~self.H
        A = np.moveaxis(A, (a, b), (-2, -1))
        rest = A.shape[:-2]
        A = A.reshape(-1, 4)                       # p = 2*val(i) + val(j)
        allowed = np.zeros((A.shape[0], 1 << q), dtype=bool)
        for p in range(4):
            allowed |= np.outer(A[:, p], R[p])
        Hn = ~allowed
        # y index: bit (q-1-k) is fresh name k, so that axis order is names
        Ry = Hn.reshape(rest + (2,) * q)
        names = [x for x in self.names if x not in (i, j)] + list(new)
        # the fresh names must come last in sorted order
        assert names == sorted(names)
        out = Lit(names, Ry)
        return out if Ry.any() else None, out

    def legal_formula(self, i, j):
        a, b = self.names.index(i), self.names.index(j)
        A = np.moveaxis(self.H, (a, b), (-2, -1)).reshape(-1, 4)
        return bool((A[:, 0] & A[:, 3]).any() or (A[:, 1] & A[:, 2]).any())

    def legal_differ(self, i, j):
        """Two missing words differing exactly on names i and j."""
        a, b = self.names.index(i), self.names.index(j)
        H = self.H
        F = np.flip(np.flip(H, a), b)
        return bool((H & F).any())

    def erasure_ok(self):
        """No two missing words differ at exactly one name."""
        for k in range(len(self.names)):
            if (self.H & np.flip(self.H, k)).any():
                return False
        return True

    def menu(self):
        deg = {x: 0 for x in self.names}
        pairs = set()
        for i, j in combinations(self.names, 2):
            if self.legal_formula(i, j):
                pairs.add((i, j))
                deg[i] += 1
                deg[j] += 1
        return deg, pairs

    def project_count(self, keep):
        axes = tuple(k for k, x in enumerate(self.names) if x not in keep)
        return int(self.H.any(axis=axes).sum()) if axes else int(self.H.sum())


def expand(state, names):
    """Literal array of a factored state over the given name order."""
    n = len(names)
    idx = np.arange(1 << n, dtype=np.int64)
    bit = {x: ((idx >> (n - 1 - k)) & 1).astype(np.int8) for k, x in enumerate(names)}
    H = np.ones(1 << n, dtype=bool)
    for F in state.factors:
        code = np.zeros(1 << n, dtype=np.int64)
        for ci, (b, cn) in enumerate(F.cells):
            w = np.zeros(1 << n, dtype=np.int16)
            for x in cn:
                w += bit[x]
            m = len(cn)
            cls = np.where(w == 0, 0, np.where(w == m, 1, np.where(w % 2 == 0, 2, 3)))
            code = code * 4 + cls
        k = len(F.cells)
        table = np.zeros(4 ** k, dtype=bool)
        for t in F.T:
            c = 0
            for v in t:
                c = c * 4 + v
            table[c] = True
        H &= table[code]
    return H.reshape((2,) * n)


def compare(state, lit, check_menu=True):
    """Return a dict of checks; raise on any disagreement."""
    assert sorted(state.living()) == lit.names
    E = expand(state, lit.names)
    assert np.array_equal(E, lit.H), 'table differs'
    assert lit.erasure_ok(), 'one-letter erasure fails'
    res = dict(n=len(lit.names), missing=int(lit.H.sum()))
    if check_menu:
        deg, pairs = lit.menu()
        sdeg = state.menu()[0]
        assert deg == sdeg, 'degrees differ'
        for i, j in combinations(lit.names, 2):
            assert ((i, j) in pairs) == state.legal(i, j)
        # literal components
        comps = state.components()
        # every menu component a complete menu?
        res['complete'] = state.complete_menus()
        # product over factors of the literal projections
        tot = 1
        for F in state.factors:
            tot *= lit.project_count(set(F.names()))
        assert tot == int(lit.H.sum()), 'not a product over factors'
        # product over menu components
        tot2 = 1
        for c in comps:
            tot2 *= lit.project_count(set(c))
        res['product_over_components'] = (tot2 == int(lit.H.sum()))
        # factors versus components
        fsets = sorted(sorted(F.names()) for F in state.factors)
        res['factors_are_components'] = (fsets == comps)
        res['components'] = [len(c) for c in comps]
        res['pairs'] = len(pairs)
    # interchangeability inside each cell (adjacent transpositions)
    for F in state.factors:
        for b, cn in F.cells:
            for u, v in zip(cn, cn[1:]):
                a1, a2 = lit.names.index(u), lit.names.index(v)
                assert np.array_equal(np.swapaxes(lit.H, a1, a2), lit.H), 'cell not interchangeable'
    return res


def rep_pairs(state):
    """One representative pair per (cell, cell) choice, across all factors."""
    cells = [(c[0], c[1]) for F in state.factors for c in F.cells]
    out = []
    for a in range(len(cells)):
        for b in range(a, len(cells)):
            na, nb = cells[a][1], cells[b][1]
            if a == b:
                if len(na) >= 2:
                    out.append((na[0], na[1]))
            else:
                out.append((min(na[0], nb[0]), max(na[0], nb[0])))
    return out


def run(depth, nrandom, seed, pilot):
    t0 = time.time()
    R = rule(Q6)
    stats = dict(states=0, refusals_agreed=0, payments=0, honest_vs_formula=0,
                 differ_vs_formula=0, incomplete=0, nonproduct_components=0,
                 factor_ne_component=0, max_names=0)
    examples = []

    def visit(state, lit, d, path):
        res = compare(state, lit, check_menu=(len(lit.names) <= 20))
        stats['states'] += 1
        stats['max_names'] = max(stats['max_names'], res['n'])
        if 'complete' in res and not res['complete']:
            stats['incomplete'] += 1
            examples.append(dict(kind='incomplete', path=path))
        if 'complete' in res and not res['product_over_components']:
            stats['nonproduct_components'] += 1
            examples.append(dict(kind='nonproduct', path=path))
        if 'complete' in res and not res['factors_are_components']:
            stats['factor_ne_component'] += 1
            if len(examples) < 50:
                examples.append(dict(kind='factor!=component', path=path,
                                     factors=sorted(len(F.names()) for F in state.factors),
                                     comps=res['components']))
        if d == depth:
            return
        for (i, j) in rep_pairs(state):
            new = list(range(state.nxt, state.nxt + Q6))
            ok, raw = lit.pay(i, j, new, R=R)
            # formula check and 'two missing words differ on the pair' check
            f = lit.legal_formula(i, j)
            g = lit.legal_differ(i, j)
            assert f == (ok is not None) == g
            stats['honest_vs_formula'] += 1
            stats['differ_vs_formula'] += 1
            s2 = state.pay(i, j)
            assert (s2 is None) == (ok is None), ('legality differs', path, (i, j))
            if s2 is None:
                stats['refusals_agreed'] += 1
                continue
            stats['payments'] += 1
            if res['n'] + 4 <= 24:
                visit(s2, ok, d + 1, path + [(i, j)])

    s, l = wlaw.State.seed(), Lit.seed()
    visit(s, l, 0, [])
    stats['exhaustive_seconds'] = round(time.time() - t0, 2)
    # random literal histories with arbitrary pairs (any two living names)
    rng = random.Random(seed)
    rstats = dict(histories=0, attempts=0, refusals=0, states=0)
    for h in range(nrandom):
        s, l = wlaw.State.seed(), Lit.seed()
        path = []
        while len(l.names) + 4 <= 24:
            i, j = sorted(rng.sample(l.names, 2))
            new = list(range(s.nxt, s.nxt + Q6))
            ok, raw = l.pay(i, j, new, R=R)
            s2 = s.pay(i, j)
            rstats['attempts'] += 1
            assert (s2 is None) == (ok is None)
            if s2 is None:
                rstats['refusals'] += 1
                if rstats['refusals'] > 40 * (h + 1):
                    break
                continue
            s, l = s2, ok
            path.append((i, j))
            compare(s, l, check_menu=(len(l.names) <= 20))
            rstats['states'] += 1
        rstats['histories'] += 1
    stats['random'] = rstats
    stats['seconds'] = round(time.time() - t0, 2)
    stats['examples'] = examples[:50]
    return stats


if __name__ == '__main__':
    a = sys.argv
    depth = int(a[a.index('--depth') + 1]) if '--depth' in a else 4
    nr = int(a[a.index('--random') + 1]) if '--random' in a else 20
    sd = int(a[a.index('--seed') + 1]) if '--seed' in a else 20261216
    if '--pilot' in a:
        depth, nr = 2, 2
    print(json.dumps(run(depth, nr, sd, '--pilot' in a), indent=1))
