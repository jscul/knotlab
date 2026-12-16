"""Independent referee: the ordinary rule with links (claim 4) and variants.

The ordinary rule is written from its definition in
research/ISSUE-SIZE-20261216-001/design.md ("Additional controls"), not from
the authors' code.  It keeps a partition of living names into parts and a
birth group for each issue; a payment is legal only inside a part and costs
2/[N(c-1)] with N the names in parts of more than one name; the six fresh
names join the payers' part; a shortened birth group is separated when it
reaches two; a double of an intact six in a part larger than six links its
four survivors R to the fresh six U, with the cancel/release instructions.

The actual law is followed with the factored representation of wlaw.py from
the two supplied separate sixes, E (mixed even words missing, one birth) and
O (all odd words missing, six singleton births), both of which are exactly
the parts found in the rebuilt 70-payment preparation (prep70.json).

Usage: python -B ordinary.py
"""
import sys, json
from fractions import Fraction as Q
from itertools import product
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw

PATH = [(3, 4), (5, 6), (7, 8), (9, 10), (11, 12), (13, 27), (14, 33),
        (15, 16), (17, 18), (19, 51), (20, 57)]


class Ordinary:
    def __init__(self, parts, birth, links=True, split_at_two=True):
        self.parts = [frozenset(p) for p in parts]
        self.birth = dict(birth)
        self.links = {}
        self.use_links = links
        self.split_at_two = split_at_two

    def group(self, w):
        live = set().union(*self.parts)
        return {x for x in live if self.birth[x] == w}

    def part_of(self, x):
        return next(p for p in self.parts if x in p)

    def split(self, s):
        s = frozenset(s)
        p = next(p for p in self.parts if s <= p)
        if p == s:
            return
        self.parts.remove(p)
        self.parts += [p - s, s]

    def price(self, i, j):
        a, b = self.part_of(i), self.part_of(j)
        if a != b:
            return Q(0)
        N = sum(len(p) for p in self.parts if len(p) > 1)
        return Q(2, N * (len(a) - 1))

    def pay(self, i, j, new, newbirth):
        p = self.price(i, j)
        if not p:
            return p
        a = self.part_of(i)
        before = len(a)
        self.parts.remove(a)
        self.parts.append((a - {i, j}) | set(new))
        for x in new:
            self.birth[x] = newbirth
        bi, bj = self.birth[i], self.birth[j]
        touched = {bi, bj}
        for R, U in list(self.links.items()):
            if U in (bi, bj) or (bi == bj == R):
                # a U name pays, or an internal R-R payment: cancel
                del self.links[R]
                touched.add(R)
            elif R in (bi, bj) and len(self.group(R)) == 1:
                # one R pays elsewhere leaving one: release U intact
                self.split(self.group(U))
                del self.links[R]
        if self.split_at_two:
            for w in touched:
                if w not in self.links and len(self.group(w)) == 2:
                    self.split(self.group(w))
        if (self.use_links and bi == bj and len(self.group(bi)) == 4 and before > 6):
            self.links[bi] = newbirth
        # remove any link across a split
        for R, U in list(self.links.items()):
            gR, gU = self.group(R), self.group(U)
            if gR and gU and self.part_of(next(iter(gR))) != self.part_of(next(iter(gU))):
                del self.links[R]
        return p

    def sizes(self):
        return sorted(len(p) for p in self.parts)


def actual(which):
    if which == 'E':
        F = wlaw.Factor([(1, tuple(range(3, 9)))], {(wlaw.M0,)})
        births = {1: dict(payers=None, origins=None, rank=0, names=tuple(range(3, 9)))}
    else:
        T = {t for t in product((0, 1), repeat=6) if sum(t) % 2 == 1}
        F = wlaw.Factor([(k + 1, (3 + k,)) for k in range(6)], T)
        births = {k + 1: dict(payers=None, origins=None, rank=0, names=(3 + k,)) for k in range(6)}
    return wlaw.State([F], births, 9)


def run_actual(which):
    s = actual(which)
    rows = []
    for k, (i, j) in enumerate(PATH):
        deg = s.menu()[0]
        fam = len(s.living())
        g = s.legal(i, j)
        pr = Q(1, fam) * (Q(1, deg[i]) + Q(1, deg[j])) if g else Q(0)
        rows.append(dict(pair=[i, j], sizes=sorted(len(c) for c in s.components()), local=str(pr)))
        if not g:
            break
        s = s.pay(i, j)
    return rows


def run_ordinary(which, **kw):
    if which == 'E':
        o = Ordinary([range(3, 9)], {x: 'old' for x in range(3, 9)}, **kw)
    else:
        o = Ordinary([range(3, 9)], {x: 'old%d' % x for x in range(3, 9)}, **kw)
    rows = []
    for k, (i, j) in enumerate(PATH):
        sz = o.sizes()
        new = list(range(9 + 6 * k, 15 + 6 * k))
        p = o.pay(i, j, new, 'b%d' % k)
        rows.append(dict(pair=[i, j], sizes=sz, local=str(p)))
        if not p:
            break
    return rows


def first_divergence(a, b):
    for k in range(min(len(a), len(b))):
        if a[k]['sizes'] != b[k]['sizes'] or a[k]['local'] != b[k]['local']:
            return k + 1
    return None


def main():
    out = {}
    act = {w: run_actual(w) for w in 'EO'}
    out['actual'] = act
    variants = {'links': dict(links=True, split_at_two=True),
                'no_links': dict(links=False, split_at_two=True),
                'no_split': dict(links=False, split_at_two=False)}
    for name, kw in variants.items():
        for w, lbl in (('E', 'sibling_six'), ('O', 'six_singletons')):
            r = run_ordinary(w, **kw)
            out['%s_%s' % (name, lbl)] = dict(rows=r, first_divergence_from_actual_on_same_input=first_divergence(r, act[w]),
                                               first_divergence_from_actual_E=first_divergence(r, act['E']),
                                               first_divergence_from_actual_O=first_divergence(r, act['O']))
    # where the actual law first differs between E and O
    out['actual_E_vs_O_first_difference'] = first_divergence(act['E'], act['O'])
    return out


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
