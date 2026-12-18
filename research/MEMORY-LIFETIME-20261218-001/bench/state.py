"""DRAWN-CHOICE-20261218-001: the state at the choice, rebuilt from the seed.

Copied, not imported, from FOUR-RECEIVERS-20261216-001 (read-only; never entrance_check.py):
  * the law: bench/words.py is a byte-for-byte copy of COMBINE-AGAIN-20261215-001/words.py
    (sha256 d17e5805...3bde);
  * Plan, opening, EARLIER (history 1), preparation: from FOUR-RECEIVERS prepare.py
    (sha256 ec393b69...7617693), the free_sign and collect_order options dropped;
  * parts: from FAMILY-RESTRICTION-20261215-001/parts.py (sha256 6001280b...bac27);
  * parity_projection, one_word: from prepare.py; frontier, count_words: from turnover.py.
Nothing here writes a file.  Every probability is an exact fraction.
"""
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import words as law  # noqa: E402

sys.setrecursionlimit(50000)
ISSUES = 'UPQR'


def first_name(k):
    return 9 + 6 * (k - 1)


def birth(x):
    return law.issue(x)


class Plan:
    """Allocate chronological names for a fixed list of payments (written before any table)."""

    def __init__(self, next_birth=1):
        self.k = next_birth
        self.steps = []

    def pay(self, x, y, label, trial=False):
        names = tuple(range(first_name(self.k), first_name(self.k) + 6))
        self.steps.append(dict(pair=(x, y), label=label, trial=trial, birth=self.k, names=names))
        self.k += 1
        return names

    def five(self, X, label):
        y = self.pay(X[0], X[1], label + ':double-1')
        z = self.pay(X[2], X[3], label + ':double-2')
        q = self.pay(y[0], y[1], label + ':double-Y')
        self.pay(X[4], y[2], label + ':fifth-with-Y')
        self.pay(z[0], q[0], label + ':Z-with-Q', trial=True)

    def reader(self, X, label):
        """The four-payment reader: double X twice, then its fifth with the first of the
        first new issue, then (the trial) its sixth with the first of the second."""
        a = self.pay(X[0], X[1], label + ':double-1')
        b = self.pay(X[2], X[3], label + ':double-2')
        c = self.pay(X[4], a[0], label + ':fifth-with-first')
        d = self.pay(X[5], b[0], label + ':sixth-with-second', trial=True)
        return dict(A=a, B=b, C=c, D=d)

    def copy(self, X, label, within=False):
        """The four-payment copy: (x1,x2)->A, (x3,x4)->B, (a1,b1)->C [within: (a1,a2)->C],
        (x5,x6)->D.  D is the output; the companions are A less a1, B less b1, and C
        [within: A less a1,a2; all of B; C]."""
        A = self.pay(X[0], X[1], label + ' double 1')
        B = self.pay(X[2], X[3], label + ' double 2')
        C = self.pay(A[0], A[1] if within else B[0], label + (' within' if within else ' cross'))
        D = self.pay(X[4], X[5], label + ' output')
        comps = [list(A[2:]), list(B), list(C)] if within else [list(A[1:]), list(B[1:]), list(C)]
        return dict(A=list(A), B=list(B), C=list(C), D=list(D), comps=comps, groups=comps + [list(D)])


def opening(plan):
    Y = plan.pay(1, 2, 'seed double')
    W, V, S, T = (plan.pay(3 + i, Y[i], 'cross %s' % 'WVST'[i]) for i in range(4))
    plan.five(W, 'odd test W')
    return dict(Y=Y, W=W, V=V, S=S, T=T)


EARLIER = {1: [0, 1, 2, 3, 4, 5], 2: [2, 3, 0, 1, 4, 5]}


def preparation(history=1):
    plan = Plan()
    o = opening(plan)
    V, S, T = o['V'], o['S'], o['T']
    six = [(V[0], V[1], 'V double 1'), (V[2], V[3], 'V double 2')]
    six += [(S[i], T[i], 'ST cross %d' % (i + 1)) for i in range(4)]
    births = [plan.pay(x, y, 'birth %s: %s' % ('ABCDEF'[j], lab))
              for j, (x, y, lab) in enumerate(six[i] for i in EARLIER[history])]
    pairs = [(V[4], V[5])]
    for i in range(3):
        a, b = births[2 * i], births[2 * i + 1]
        name = 'ABCDEF'[2 * i] + 'ABCDEF'[2 * i + 1]
        kids = [plan.pay(a[j], b[j], '%s cross %d' % (name, j + 1)) for j in range(3)]
        for j, z in enumerate(kids):
            plan.five(z, 'odd test %s cross %d' % (name, j + 1))
        plan.pay(a[3], a[4], '%s double of %s' % (name, name[0]))
        plan.pay(b[3], b[4], '%s double of %s' % (name, name[1]))
        pairs.append((a[5], b[5]))
    receivers = [plan.pay(*pairs[i], 'collect %s' % 'UPQR'[i]) for i in range(4)]
    return dict(plan=plan, receivers=receivers)


def parts(h):
    g, d, n, count = law.menu(h)
    groups = {frozenset([i, *law.positions(row)]) for i, row in g.items()}
    assert all(s == {j, *law.positions(g[j])} for s in groups for j in s)
    assert sum(map(len, groups)) == len(g) == n
    return sorted(groups, key=min)


def part_of(ps, x):
    return next(p for p in ps if x in p)


def parity_projection(h, groups):
    """Set of parity vectors (one bit per group) over all missing words of h."""
    where = {}
    for gi, g in enumerate(groups):
        for x in g:
            assert x not in where
            where[x] = gi
    memo = {0: frozenset(), 1: frozenset([0])}
    order, stack, seen = [], [h], set()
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


def frontier(h, top):
    """Nodes first reached below the names in `top`.  One non-zero node: `top` is a separate
    factor sitting above every other living name."""
    seen, out, stack = set(), set(), [h]
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        if n > 1 and law.nodes[n][0] in top:
            stack.extend(law.nodes[n][1:])
        else:
            out.add(n)
    return out - {0}


def count_words(h):
    memo = {0: 0, 1: 1}
    order, stack = [], [h]
    while stack:
        n = stack.pop()
        if n in memo or n in order:
            continue
        order.append(n)
        stack.extend(law.nodes[n][1:])
    for n in sorted(set(order), key=lambda m: law.nodes[m][0]):
        _, a, b = law.nodes[n]
        memo[n] = memo[a] + memo[b]
    return memo[h]


def assign(names_bits):
    return tuple(sorted(names_bits, reverse=True))


def legal_by_words(h, x, y):
    return law.witness(h, x, y) is not None


def execute(h, k, steps, check_witness=True):
    """Replay a written schedule with every competitor counted.  A refusal ends it."""
    rows, states = [], [h]
    for st in steps:
        x, y = st['pair']
        first = first_name(k)
        assert st['names'][0] == first and st['birth'] == k
        adj, deg, e, offers = law.menu(h)
        living = law.labels(h)
        assert e == len(living), 'some living name has no partner'
        assert x in adj and y in adj, ('a payer is not living', st)
        nxt, row = law.step(h, (x, y), first)
        offered = bool(adj[x] >> y & 1)
        assert offered == bool(nxt)
        if check_witness:
            assert offered == legal_by_words(h, x, y)
        row = dict(row)
        row.update(label=st['label'], living=len(living), paid=bool(nxt),
                   payer_births=[birth(x), birth(y)])
        rows.append(row)
        if not nxt:
            return dict(ok=False, rows=rows, states=states, h=h, k=k,
                        refused=dict(at=len(rows), pair=[x, y], degrees=[deg[x], deg[y]], label=st['label']))
        h = nxt
        k += 1
        states.append(h)
    return dict(ok=True, rows=rows, states=states, h=h, k=k, refused=None)


def product_of(rows, key='named'):
    v = Q(1)
    for r in rows:
        v *= Q(r[key])
    return v


def state_at_the_choice(history=1, within=False):
    """The cut (80 payments), then the frozen transfer (16 payments) in the order U, P, Q, R
    (within=True: the same transfer made with the within copy, a scaffold test).
    Returns the state, the next birth, the sixteen groups and the receivers."""
    d = preparation(history)
    h, k = law.seed(), 1
    cut = execute(h, k, d['plan'].steps, check_witness=False)
    assert cut['ok']
    rec = dict(zip(ISSUES, d['receivers']))
    plan = Plan(next_birth=cut['k'])
    copies = {X: plan.copy(rec[X], 'copy of %s:' % X, within=within) for X in ISSUES}
    tr = execute(cut['h'], cut['k'], plan.steps)
    assert tr['ok']
    return dict(h=tr['h'], k=tr['k'], copies=copies, receivers=rec, cut=cut, transfer=tr,
                cut_named=product_of(cut['rows']), cut_origins=product_of(cut['rows'], 'origins'),
                transfer_named=product_of(tr['rows']))
