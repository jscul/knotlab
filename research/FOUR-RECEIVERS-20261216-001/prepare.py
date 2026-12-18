"""Shared builder for ticket A of FOUR-RECEIVERS-20261216-001 (the first test on four intact issues).

The law is the exact missing-word update already used by the program's earlier studies
(COMBINE-AGAIN-20261215-001/words.py): a state is a table of MISSING words on the living
names, held as a reduced decision diagram in descending name order. This module adds:

* a planner that writes the whole schedule of a history from the history index alone,
  allocating chronological names (birth k >= 1 issues 9+6(k-1) .. 9+6(k-1)+5), before any
  table is computed, so that no choice can depend on an answer;
* an executor that replays a schedule from a given state and records, at every payment,
  the population, the part sizes, the degrees, the named price under the frozen draw
  (uniform eligible first name, then uniform legal partner), the origin multiplicity and
  the local price inside a designated family;
* exact readers of a table: the restriction on whole groups by weights (with a check that
  the rest of the table is one common factor), the projection onto group parities, the
  set of missing words on a few named names, and one explicit missing word.

Every probability is an exact fraction.
"""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[0]
sys.path.insert(0, str(ROOT / 'COMBINE-AGAIN-20261215-001'))
sys.path.insert(0, str(ROOT / 'FAMILY-RESTRICTION-20261215-001'))
sys.path.insert(0, str(ROOT / 'ISSUE-SIZE-20261216-001'))
import words as law  # noqa: E402  the exact two-filling update
from parts import parts as menu_parts  # noqa: E402  complete-menu partition from the table
from release import update as ordinary_update  # noqa: E402  ordinary rule with links

sys.setrecursionlimit(50000)


def first_name(k):
    """First name issued at birth k (k >= 1); birth 0 is the seed 1..8."""
    return 9 + 6 * (k - 1)


def birth(x):
    return law.issue(x)


# ---------------------------------------------------------------------------
# Planning: schedules are written before any table exists.
# ---------------------------------------------------------------------------
class Plan:
    """Allocate chronological names for a fixed list of payments."""

    def __init__(self, next_birth=1):
        self.k = next_birth
        self.steps = []

    def pay(self, x, y, label, trial=False):
        names = tuple(range(first_name(self.k), first_name(self.k) + 6))
        self.steps.append(dict(pair=(x, y), label=label, trial=trial, birth=self.k, names=names))
        self.k += 1
        return names

    # The five-payment odd test of design.md: double X twice to give Y, Z, double Y to
    # give Q, pay the fifth of X with the next Y, then the first Z with the first Q.
    def five(self, X, label):
        y = self.pay(X[0], X[1], label + ':double-1')
        z = self.pay(X[2], X[3], label + ':double-2')
        q = self.pay(y[0], y[1], label + ':double-Y')
        self.pay(X[4], y[2], label + ':fifth-with-Y')
        last = self.pay(z[0], q[0], label + ':Z-with-Q', trial=True)
        return dict(Y=y, Z=z, Q=q, last=last, residue=self.five_residue(X, y, z, q, last))

    @staticmethod
    def five_residue(X, y, z, q, last):
        spent = {X[0], X[1], X[2], X[3], X[4], y[0], y[1], y[2], z[0], q[0]}
        born = set(X) | set(y) | set(z) | set(q) | set(range(q[-1] + 1, last[-1] + 1))
        return sorted(born - spent)

    # The four-payment odd test (the reader): double X twice, then spend its fifth with
    # the first of the first new issue and its sixth with the first of the second.
    def reader(self, X, label):
        a = self.pay(X[0], X[1], label + ':double-1')
        b = self.pay(X[2], X[3], label + ':double-2')
        c = self.pay(X[4], a[0], label + ':fifth-with-first')
        d = self.pay(X[5], b[0], label + ':sixth-with-second', trial=True)
        return dict(A=a, B=b, C=c, D=d)


def opening(plan):
    """Double the seed, cross the remainder with the first new six four times, test W."""
    Y = plan.pay(1, 2, 'seed double')
    W, V, S, T = (plan.pay(3 + i, Y[i], 'cross %s' % 'WVST'[i]) for i in range(4))
    test = plan.five(W, 'odd test W')
    return dict(Y=Y, W=W, V=V, S=S, T=T, Wtest=test)


EARLIER = {
    # history -> order of the six earlier payments, as indices into
    # [V double 1, V double 2, ST cross 1, ST cross 2, ST cross 3, ST cross 4]
    1: [0, 1, 2, 3, 4, 5],
    2: [2, 3, 0, 1, 4, 5],
    # Not registered: an extra order used only in control.py, with V's doubles last (EF).
    3: [2, 3, 4, 5, 0, 1],
    # Not registered: V's two doubles split between the first two pairs (reorder.py).
    4: [0, 2, 1, 3, 4, 5],
}


def preparation(history, free_sign=None, collect_order=(0, 1, 2, 3)):
    """Write the complete preparation of design.md for one history.

    free_sign: None, or ('skip'|'replace', pair_index, child_index) to leave one cross
    sign free (the pre-freeze challenge).  'skip' omits that child's odd test;
    'replace' spends the child with five payments that read nothing.
    collect_order: the order in which the four receiving pairs (V, AB, CD, EF) pay.
    """
    plan = Plan()
    o = opening(plan)
    V, S, T = o['V'], o['S'], o['T']
    six = [(V[0], V[1], 'V double 1'), (V[2], V[3], 'V double 2')]
    six += [(S[i], T[i], 'ST cross %d' % (i + 1)) for i in range(4)]
    births = [plan.pay(x, y, 'birth %s: %s' % ('ABCDEF'[j], lab))
              for j, (x, y, lab) in enumerate(six[i] for i in EARLIER[history])]
    pairs = [(V[4], V[5])]
    tests = []
    for i in range(3):
        a, b = births[2 * i], births[2 * i + 1]
        name = 'ABCDEF'[2 * i] + 'ABCDEF'[2 * i + 1]
        kids = [plan.pay(a[j], b[j], '%s cross %d' % (name, j + 1)) for j in range(3)]
        for j, z in enumerate(kids):
            lab = '%s cross %d' % (name, j + 1)
            if free_sign and free_sign[1] == i and free_sign[2] == j:
                if free_sign[0] == 'skip':
                    tests.append(dict(label=lab, kind='skipped', issue=z))
                    continue
                # Five payments on the child that read no sign: three doubles of its
                # pairs, a cross of the first two new issues, a double of the third.
                p1 = plan.pay(z[0], z[1], lab + ' free:double-1')
                p2 = plan.pay(z[2], z[3], lab + ' free:double-2')
                plan.pay(p1[0], p2[0], lab + ' free:cross')
                p3 = plan.pay(z[4], z[5], lab + ' free:double-3')
                plan.pay(p3[0], p3[1], lab + ' free:double-of-third')
                tests.append(dict(label=lab, kind='replaced', issue=z))
                continue
            tests.append(dict(label=lab, kind='five', issue=z, **plan.five(z, 'odd test ' + lab)))
        plan.pay(a[3], a[4], '%s double of %s' % (name, name[0]))
        plan.pay(b[3], b[4], '%s double of %s' % (name, name[1]))
        pairs.append((a[5], b[5]))
    before = len(plan.steps)
    receivers = {}
    for i in collect_order:
        receivers['UPQR'[i]] = plan.pay(*pairs[i], 'collect %s' % 'UPQR'[i])
    return dict(plan=plan, opening=o, births=births, payers=pairs, tests=tests,
                receivers=[receivers[k] for k in 'UPQR'], collect_at=before)


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------
def part_of(ps, x):
    return next(p for p in ps if x in p)


class Run:
    def __init__(self, h=None, next_birth=1, family=None):
        self.h = h if h is not None else law.seed()
        self.k = next_birth
        self.rows = []
        self.family = set(family) if family is not None else None
        self.states = [self.h]

    def step(self, s):
        x, y = s['pair']
        assert s['birth'] == self.k, (s, self.k)
        first = first_name(self.k)
        assert tuple(range(first, first + 6)) == s['names']
        adj, deg, e, offers = law.menu(self.h)
        living = law.labels(self.h)
        ps = menu_parts(self.h)
        c = len(part_of(ps, x))
        nxt, row = law.step(self.h, (x, y), first)
        row = dict(row)
        row.update(label=s['label'], trial=s['trial'], living=len(living),
                   sizes=sorted(len(p) for p in ps), part=c,
                   payer_births=[birth(x), birth(y)], birth=self.k if nxt else None,
                   paid=bool(nxt), complete=all(deg[i] == len(part_of(ps, i)) - 1 for i in living))
        assert row['eligible'] == len(living), 'some living name has no partner'
        if self.family is not None:
            assert {x, y} <= self.family
            nf = len(self.family)
            q = (Q(1, deg[x]) + Q(1, deg[y])) / nf if nxt else Q(0)
            row['family'] = nf
            row['local_named'] = str(q)
            row['local_origins'] = str(q * row['slots'])
        self.rows.append(row)
        if not nxt:
            assert s['trial'], ('a scheduled payment was refused', s)
            return False
        self.h = nxt
        self.k += 1
        if self.family is not None:
            self.family = (self.family - {x, y}) | set(s['names'])
        self.states.append(self.h)
        return True

    def run(self, steps):
        for s in steps:
            if not self.step(s):
                return False
        return True


def products(rows, kind):
    out = Q(1)
    for r in rows:
        out *= Q(r[kind])
    return out


# ---------------------------------------------------------------------------
# Readers of a table
# ---------------------------------------------------------------------------
def canonical(groups, weights):
    """Assignment giving weight w_i to group i: its first w_i names one, the rest zero."""
    marked = []
    for g, w in zip(groups, weights):
        for j, x in enumerate(sorted(g)):
            marked.append((x, int(j < w)))
    return tuple(sorted(marked, reverse=True))


def by_weights(h, groups, symmetry_samples=0, seed=0):
    """Restriction of the table to whole groups.

    Returns (rows, rests): rows maps each weight vector with a missing word to its
    remaining table on all other names; rests is the set of distinct remaining tables.
    The groups form a separate factor exactly when len(rests) == 1.  A table is
    symmetric inside each group when every assignment with the same weights gives the
    same remainder; symmetry_samples random assignments test that directly.
    """
    rows = {}
    for w in product(*(range(len(g) + 1) for g in groups)):
        t = law.fixes(h, canonical(groups, w))
        if t:
            rows[w] = t
    rng = random.Random(seed)
    for _ in range(symmetry_samples):
        marked = []
        w = []
        for g in groups:
            bits = [rng.randint(0, 1) for _ in g]
            w.append(sum(bits))
            marked += list(zip(g, bits))
        t = law.fixes(h, tuple(sorted(marked, reverse=True)))
        assert t == rows.get(tuple(w), 0), 'table not symmetric inside a group'
    return rows, set(rows.values())


def words_on(h, names):
    """Missing words on a few named names, with the set of their remainders."""
    names = sorted(names, reverse=True)
    out = {}
    for bits in product((0, 1), repeat=len(names)):
        t = law.fixes(h, tuple(zip(names, bits)))
        if t:
            out[tuple(b for _, b in sorted(zip(names, bits)))] = t
    return out, set(out.values())


def parity_projection(h, groups):
    """Set of parity vectors (one bit per group) over all missing words of h."""
    where = {}
    for gi, g in enumerate(groups):
        for x in g:
            where[x] = gi
    memo = {0: frozenset(), 1: frozenset([0])}
    order = []
    stack = [h]
    seen = set()
    while stack:
        n = stack.pop()
        if n in seen or n in memo:
            continue
        seen.add(n)
        order.append(n)
        i, a, b = law.nodes[n]
        stack.extend([a, b])
    for n in sorted(order, key=lambda m: law.nodes[m][0]):
        i, a, b = law.nodes[n]
        flip = (1 << where[i]) if i in where else 0
        memo[n] = memo[a] | frozenset(v ^ flip for v in memo[b])
    return {tuple((v >> j) & 1 for j in range(len(groups))) for v in memo[h]}


def one_word(h):
    """One missing word, preferring zero at each name from the top."""
    word = {}
    while h > 1:
        i, a, b = law.nodes[h]
        if a:
            word[i] = 0
            h = a
        else:
            word[i] = 1
            h = b
    return word


def sign(w):
    return ''.join(str(x % 2) for x in w)


def even_lists(k):
    return [''.join(map(str, s)) for s in product((0, 1), repeat=k) if sum(s) % 2 == 0]


def predicted_signs(pair_words, pairs):
    """Two-filling rule: a sign list s is allowed after the pairs pay exactly when every
    payer filling with a_i + b_i = 1 + s_i is a missing word before (at one exterior)."""
    names = sorted(sum(map(list, pairs), []))
    out = []
    for s in product((0, 1), repeat=len(pairs)):
        ok = True
        for fill in product(*([(0, 1), (1, 0)] if (1 + si) % 2 else [(0, 0), (1, 1)] for si in s)):
            word = dict()
            for (a, b), (fa, fb) in zip(pairs, fill):
                word[a], word[b] = fa, fb
            if tuple(word[n] for n in names) not in pair_words:
                ok = False
                break
        if ok:
            out.append(''.join(map(str, s)))
    return out
