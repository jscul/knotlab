"""Referee R1: an independent re-implementation of the closing reader's bookkeeping, written for this referee from the
snapshot's documented rules (no module of the author's or of direction 1 is imported).

It keeps, per literal (name, bit), up to `cap` supports (sets of measured original literals, with the lower knots,
upper knots and depth they used), derived only along: originals from originals through lower knots (at most
`kmax_original` originals), a fresh name through its birth knot, and the free name of a credited closing through
that closing. Every decision is a SAT/UNSAT answer, so the solver used does not matter.

Options for the referee's variants (defaults reproduce the reader):
  live_only   keep a support only if its measured word has a state on the current stage (checked at creation)
"""
from collections import Counter

from pysat.solvers import Solver

OFF = 50_000


def L(v, b):
    return (v + 1) if b else -(v + 1)


class Part:
    __slots__ = ('S', 'low', 'up', 'depth', 'born')

    def __init__(self, S, low, up, depth):
        self.S, self.low, self.up, self.depth = S, low, up, depth
        self.born = None


def join(x, y, limit):
    S = x.S | y.S
    if len(S) > limit:
        return None
    names = {}
    for o, b in S:
        if names.setdefault(o, b) != b:
            return None
    return S


class Reader:
    def __init__(self, lower, V, kmax=13, kmax_original=4, cap=12, live_only=False):
        self.V, self.kmax, self.kmo, self.cap, self.live_only = V, kmax, kmax_original, cap, live_only
        self.lower = [tuple(sorted(k)) for k in lower]
        self.parts = {}
        self.n = V
        self.births = 0
        self.held = set()
        self.upper = []
        self.slv = Solver(name='g4')
        self.lowsel = []
        for i, k in enumerate(self.lower):
            self._addsel(k, OFF + i)
            self.lowsel.append(OFF + i)
            self._hold(k)
        self.pending = None
        self.dead_kept = 0
        for o in range(V):
            for b in (0, 1):
                self.keep((o, b), Part(frozenset({(o, b)}), frozenset(), frozenset(), 0))
        self._close_originals()

    def bucket(self, key):
        return self.parts.setdefault(key, {})

    def _addsel(self, k, g):
        a, b, c = k
        self.slv.add_clause([a + 1, b + 1, c + 1, -g])
        self.slv.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])

    def _hold(self, k):
        a, b, c = k
        self.held |= {frozenset((a, b)), frozenset((a, c)), frozenset((b, c))}

    def sat(self, lits, omit=None, with_new=True):
        ass = [(-g if (omit is not None and g == OFF + omit) else g) for g in self.lowsel]
        if self.pending is not None:
            ass.append(self.pending if with_new else -self.pending)
        return self.slv.solve(assumptions=ass + list(lits))

    def keep(self, key, part):
        part.born = self.births
        b = self.bucket(key)
        old = b.get(part.S)
        if old is not None:
            if (part.depth, -len(part.up)) <= (old.depth, -len(old.up)):
                return False
        elif len(b) >= self.cap:
            rank = lambda x: (x.depth, -len(x.S), -len(x.up))
            worst = None
            for x in b.values():
                if worst is None or rank(x) < rank(worst):
                    worst = x
            if rank(part) <= rank(worst):
                return False
            if self.live_only and not self.sat([L(o, bb) for o, bb in sorted(part.S)], with_new=False):
                return False
            del b[worst.S]
            b[part.S] = part
            return True
        if old is None and self.live_only and not self.sat([L(o, bb) for o, bb in sorted(part.S)], with_new=False):
            return False
        b[part.S] = part
        return True

    def _close_originals(self):
        again = True
        while again:
            again = False
            for i, k in enumerate(self.lower):
                for t in range(3):
                    x = k[t]
                    y, z = [k[j] for j in range(3) if j != t]
                    for s in (0, 1):
                        for py in list(self.bucket((y, s)).values()):
                            for pz in list(self.bucket((z, s)).values()):
                                S = join(py, pz, self.kmo)
                                if S is None or (x, 0) in S or (x, 1) in S:
                                    continue
                                if self.keep((x, 1 - s), Part(S, py.low | pz.low | {i}, frozenset(), 0)):
                                    again = True

    def _through(self, x, bit, p, q, kid, bonus=0):
        for pp in list(self.bucket((p, 1 - bit)).values()):
            for pq in list(self.bucket((q, 1 - bit)).values()):
                S = join(pp, pq, self.kmax)
                if S is None:
                    continue
                self.keep((x, bit), Part(S, pp.low | pq.low, pp.up | pq.up | {kid},
                                         max(pp.depth, pq.depth, bonus)))

    def candidates(self, knot, min_depth=0):
        out = []
        for f in range(3):
            fn = knot[f]
            p, q = [knot[i] for i in range(3) if i != f]
            for s in (0, 1):
                for pp in self.bucket((p, s)).values():
                    for pq in self.bucket((q, s)).values():
                        if pp.up & pq.up or pp.low & pq.low or pp.S <= pq.S or pq.S <= pp.S:
                            continue
                        S = join(pp, pq, self.kmax)
                        if S is None or fn < self.V:
                            continue
                        if min(pp.depth, pq.depth) < min_depth:
                            continue
                        out.append((1 + min(pp.depth, pq.depth), len(S), f, s, pp, pq, S))
        return out

    def table_ok(self, word):
        names = [abs(x) - 1 for x in word]
        for m in range(1 << len(names)):
            w = [L(v, (m >> i) & 1) for i, v in enumerate(names)]
            if not self.sat(w, with_new=False):
                return False
            lost = w == list(word) or w == [-x for x in word]
            if self.sat(w) == lost:
                return False
        return True

    def judge(self, knot):
        cands = self.candidates(knot)
        cands.sort(key=lambda c: (-c[0], c[1]))
        fails = Counter()
        best = None
        tried = 0
        for nd, _, f, s, pp, pq, S in cands:
            if best is not None and nd <= best['depth']:
                break
            tried += 1
            fn = knot[f]
            p, q = [knot[i] for i in range(3) if i != f]
            word = [L(o, b) for o, b in sorted(S)] + [L(fn, s)]
            if not self.sat(word, with_new=False) or self.sat(word):
                fails['not_lost'] += 1
                continue
            if not all(self.sat(word[:i] + word[i + 1:]) for i in range(len(word))):
                fails['not_prime'] += 1
                continue
            if not self.table_ok(word):
                fails['table'] += 1
                continue
            cp = {k for k in pp.low if self.sat(word, omit=k)}
            cq = {k for k in pq.low if self.sat(word, omit=k)}
            d = nd
            while d >= 1 and not (len(cp) >= 2 ** (d - 1) and len(cq) >= 2 ** (d - 1) and len(cp | cq) >= 2 ** d):
                d -= 1
            if d < 1:
                fails['causes'] += 1
                continue
            if best is None or d > best['depth']:
                best = {'credited': True, 'depth': d, 'nominal_depth': nd, 'free': fn, 'operands': (p, q),
                        'held_before': frozenset((p, q)) in self.held, 'word': word, 'causes': sorted(cp | cq)}
        res = best or {'credited': False, 'depth': 0}
        res.update(candidates=len(cands), tried=tried, fails=dict(fails))
        return res

    def write(self, knot, fresh, before=None):
        """Record one birth. `before(self, knot)` is called for an old write with the write pending (not in force)."""
        self.births += 1
        knot = tuple(sorted(knot))
        a, b, c = knot
        kid = len(self.lower) + self.births
        out = None
        if fresh:
            assert c == self.n
            self.n += 1
            self.slv.add_clause([a + 1, b + 1, c + 1])
            self.slv.add_clause([-(a + 1), -(b + 1), -(c + 1)])
            for bit in (0, 1):
                self._through(c, bit, a, b, kid)
        else:
            g = 2 * OFF + self.births
            self._addsel(knot, g)
            self.pending = g
            if before is not None:
                before(self, knot)
            out = self.judge(knot)
            self.slv.add_clause([g])
            self.pending = None
            if out['credited']:
                p, q = out['operands']
                for bit in (0, 1):
                    self._through(out['free'], bit, p, q, kid, bonus=out['depth'])
        self._hold(knot)
        self.upper.append(knot)
        return out
