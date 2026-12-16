"""Independent referee: the payment law on decision diagrams (missing set as a function).
Definitional payment: allowed' = exists payers [ allowed(old) and incoming(payers, fresh) ]."""
from fractions import Fraction as Fr
from itertools import combinations
from bdd import BDD

class Law:
    def __init__(self, q, kind='main'):
        self.q = q
        self.kind = kind
        self.B = BDD()

    def from_words(self, names, words):
        """names: sorted labels; words: iterable of strings over names (char k = names[k])
        or ints with bit k = names[k]. Returns the missing-set function."""
        B = self.B
        f = 0
        for w in words:
            if isinstance(w, str):
                bits = [int(c) for c in w]
            else:
                bits = [(w >> k) & 1 for k in range(len(names))]
            m = 1
            for v, x in sorted(zip(names, bits), reverse=True):
                m = B.mk(v, 0, m) if x else B.mk(v, m, 0)
            f = B.OR(f, m)
        return f

    def incoming(self, a, b, F):
        B = self.B
        allv = [a, b] + list(F)
        odd = B.parity(allv, 1)
        if self.kind == 'main':
            return B.OR(odd, B.OR(B.constant(allv, 0), B.constant(allv, 1)))
        if self.kind == 'pure_odd':
            return odd
        if self.kind == 'enlarged':
            return B.OR(odd, B.OR(B.constant(F, 0), B.constant(F, 1)))
        raise ValueError(self.kind)

    def pay(self, f, a, b, F):
        B = self.B
        allowed = B.NOT(f)
        j = B.AND(allowed, self.incoming(a, b, F))
        return B.NOT(B.exists(j, [a, b]))

    def pay_formula(self, f, a, b, F):
        """Identity (1), for comparison only."""
        B = self.B
        r = lambda x, y: B.restrict(B.restrict(f, a, x), b, y)
        ev = B.AND(r(0, 0), r(1, 1))
        od = B.AND(r(0, 1), r(1, 0))
        mixed = B.NOT(B.OR(B.constant(F, 0), B.constant(F, 1)))
        py1 = B.parity(F, 1)
        return B.AND(mixed, B.OR(B.AND(py1, ev), B.AND(B.NOT(py1), od)))

    def legal(self, f, a, b):
        B = self.B
        r = lambda x, y: B.restrict(B.restrict(f, a, x), b, y)
        return B.OR(B.AND(r(0, 0), r(1, 1)), B.AND(r(0, 1), r(1, 0))) != 0

    def k2(self, f, names):
        B = self.B
        return all(B.AND(B.restrict(f, v, 0), B.restrict(f, v, 1)) == 0 for v in names)

    def menu(self, f, names):
        return [(a, b) for a, b in combinations(names, 2) if self.legal(f, a, b)]

class Run:
    """A named history from a start; fresh labels numbered consecutively."""
    def __init__(self, law, names, f, next_label=None):
        self.law = law
        self.names = list(names)
        self.f = f
        self.next = next_label if next_label is not None else max(names) + 1

    def copy(self):
        r = Run(self.law, self.names, self.f, self.next)
        return r

    def step(self, a, b, check=False):
        q = self.law.q
        F = list(range(self.next, self.next + q))
        nf = self.law.pay(self.f, a, b, F)
        if check:
            assert self.law.k2(nf, [x for x in self.names if x not in (a, b)] + F)
        self.names = [x for x in self.names if x not in (a, b)] + F
        self.next += q
        self.f = nf
        return nf != 0

    def menu(self):
        return self.law.menu(self.f, self.names)

    def price(self, a, b, menu=None):
        """Uniform eligible first name, then uniform legal partner."""
        if menu is None:
            menu = self.menu()
        deg = {}
        for x, y in menu:
            deg[x] = deg.get(x, 0) + 1
            deg[y] = deg.get(y, 0) + 1
        e = len(deg)
        key = (min(a, b), max(a, b))
        if key not in set((min(x, y), max(x, y)) for x, y in menu):
            return Fr(0), e, deg, len(menu)
        return (Fr(1, deg[a]) + Fr(1, deg[b])) / e, e, deg, len(menu)
