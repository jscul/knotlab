"""Snapshot of research/RUNNING-CLOSINGS-20261207-001/reader/closings.py as frozen by direction 1 (sha256 2d8e3bb848009654d9eee9559a08d157643f20f263c5ca16873d6590ddbaf024,
frozen 2026-12-07 22:05 UTC); copied unchanged below this paragraph so these results stay reproducible.

Read credited closings off any upper tape on any base stage.

A *support* of a literal (name = bit) is a set of measured original literals that forces it by
one-step forcing along recorded derivations, with the lower knots and upper knots it used and its
depth. Derivations are of three kinds only: original from originals through lower knots (bounded),
a fresh name through its birth knot, and the free name of a credited closing through that closing.

A write W = N(a,b,c) on an old third is a *credited closing* of depth d when two of its names p, q
have supports that agree on one bit s, use disjoint upper knots, and together measure a set S of
originals such that, with f the third name:
  1. the word (S, f = s) is allowed before W and absent after it (lost);
  2. every proper projection of the word is allowed after W (prime);
  3. for depth d, each side has 2^(d-1) lower knots whose omission alone returns the word, 2^d in all
     (a candidate with too few is credited at the largest depth its causes support);
  4. the free name f is upper-born (it becomes the closing's output).
d = 1 + the smaller depth of the two supports (both parts must have depth d-1). The panel S + f must
also be full before the write and lose exactly the word and its complement after it. The closing is a *re-closing* when p and q already
shared a knot before W, and *new* otherwise. Matched true/fresh comparisons are not run here.

Usage: Census(base_knots, V) with names 0..V-1 as originals and any base stage on them; then
write(knot, fresh) per accepted birth in order (fresh names arrive as V, V+1, ...), and
probe(knot) to classify a proposed old write without keeping it. Each write returns the closing
record for an old third ('credited', 'depth', 'free', 'operands', 'held_before', 'axes', 'word',
'causes', 'width'), or None for a fresh birth.
"""
from collections import Counter, defaultdict
from pysat.solvers import Solver

SEL = 20_000           # selector variables sit above every name


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class Sup:
    __slots__ = ('S', 'low', 'up', 'depth')

    def __init__(self, S, low, up, depth):
        self.S, self.low, self.up, self.depth = S, low, up, depth


def merge(a, b, kmax):
    S = a.S | b.S
    if len(S) > kmax:
        return None
    seen = {}
    for o, bit in S:
        if seen.setdefault(o, bit) != bit:
            return None
    return S


class Census:
    def __init__(self, base, V, kmax=13, kmax_original=4, cap=12):
        self.V, self.kmax, self.cap = V, kmax, cap
        self.base = [tuple(sorted(k)) for k in base]
        assert {v for k in self.base for v in k} <= set(range(V))
        self.sup = defaultdict(dict)        # (name, bit) -> {S: Sup}
        self.held = set()
        self.birth = 0
        self.n = V
        self.solver = Solver(name='g4')
        for i, (a, b, c) in enumerate(self.base):
            g = SEL + i
            self.solver.add_clause([a + 1, b + 1, c + 1, -g])
            self.solver.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
            self._hold((a, b, c))
        self.on = [SEL + i for i in range(len(self.base))]
        self.newsel = None
        self.upper = []
        self._original_supports(kmax_original)
        self.events = []

    def _hold(self, k):
        a, b, c = k
        self.held |= {frozenset((a, b)), frozenset((a, c)), frozenset((b, c))}

    def _keep(self, key, s):
        bucket = self.sup[key]
        prev = bucket.get(s.S)
        if prev is not None and (s.depth, -len(s.up)) <= (prev.depth, -len(prev.up)):
            return False
        if prev is None and len(bucket) >= self.cap:
            worst = min(bucket.values(), key=lambda x: (x.depth, -len(x.S), -len(x.up)))
            if (s.depth, -len(s.S), -len(s.up)) <= (worst.depth, -len(worst.S), -len(worst.up)):
                return False
            del bucket[worst.S]
        bucket[s.S] = s
        return True

    def _original_supports(self, kmax_original):
        """Originals forced from other originals through lower knots, to a bounded size."""
        for o in range(self.V):
            for b in (0, 1):
                self._keep((o, b), Sup(frozenset({(o, b)}), frozenset(), frozenset(), 0))
        changed = True
        while changed:
            changed = False
            for i, k in enumerate(self.base):
                for t in range(3):
                    x = k[t]
                    y, z = [k[j] for j in range(3) if j != t]
                    for s in (0, 1):
                        for sy in list(self.sup[(y, s)].values()):
                            for sz in list(self.sup[(z, s)].values()):
                                S = merge(sy, sz, kmax_original)
                                if S is None or (x, s) in S or (x, 1 - s) in S:
                                    continue
                                if self._keep((x, 1 - s), Sup(S, sy.low | sz.low | {i}, frozenset(), 0)):
                                    changed = True

    def _derive(self, x, bit, p, q, kid, depth_bonus=0):
        for sp in list(self.sup[(p, 1 - bit)].values()):
            for sq in list(self.sup[(q, 1 - bit)].values()):
                S = merge(sp, sq, self.kmax)
                if S is None:
                    continue
                self._keep((x, bit), Sup(S, sp.low | sq.low, sp.up | sq.up | {kid},
                                         max(sp.depth, sq.depth, depth_bonus)))

    def sat(self, lits, drop=None, new=True):
        assume = [-g if drop is not None and g == SEL + drop else g for g in self.on]
        if self.newsel is not None:
            assume.append(self.newsel if new else -self.newsel)
        return self.solver.solve(assumptions=assume + list(lits))

    def write(self, knot, fresh):
        """Record one accepted birth; return the closing record for an old third, else None."""
        self.birth += 1
        knot = tuple(sorted(knot))
        a, b, c = knot
        assert c < SEL - len(self.base) - 1
        kid = len(self.base) + self.birth
        out = None
        if fresh:
            z = max(knot)
            assert z == self.n, 'fresh names arrive in order'
            self.n += 1
            self.solver.add_clause([a + 1, b + 1, c + 1])
            self.solver.add_clause([-(a + 1), -(b + 1), -(c + 1)])
            p, q = [v for v in knot if v != z]
            for bit in (0, 1):
                self._derive(z, bit, p, q, kid)
        else:
            self.newsel = 2 * SEL + self.birth
            self.solver.add_clause([a + 1, b + 1, c + 1, -self.newsel])
            self.solver.add_clause([-(a + 1), -(b + 1), -(c + 1), -self.newsel])
            out = self.classify(knot)
            self.solver.add_clause([self.newsel])
            self.newsel = None
            if out['credited']:
                f = out['free']
                p, q = out['operands']
                for bit in (0, 1):
                    self._derive(f, bit, p, q, kid, depth_bonus=out['depth'])
            out['birth'] = self.birth
            self.events.append(out)
        self._hold(knot)
        self.upper.append(knot)
        return out

    def coverage(self):
        """Share of upper-born names with a support for some bit."""
        grown = range(self.V, self.n)
        have = sum(1 for v in grown if self.sup[(v, 0)] or self.sup[(v, 1)])
        return have, len(grown)

    def probe(self, knot):
        """Classify a proposed old write without keeping it: the stage is unchanged afterwards."""
        knot = tuple(sorted(knot))
        a, b, c = knot
        self.probes = getattr(self, 'probes', 0) + 1
        self.newsel = 3 * SEL + self.probes
        self.solver.add_clause([a + 1, b + 1, c + 1, -self.newsel])
        self.solver.add_clause([-(a + 1), -(b + 1), -(c + 1), -self.newsel])
        out = self.classify(knot)
        self.solver.add_clause([-self.newsel])
        self.newsel = None
        return out

    def exact_table(self, word, sat):
        """Every word on the panel is allowed before the write, and after it all but the word and its complement."""
        names = [abs(x) - 1 for x in word]
        target = tuple(x > 0 for x in word)
        comp = tuple(not t for t in target)
        for m in range(1 << len(names)):
            bits = tuple(bool(m >> i & 1) for i in range(len(names)))
            w = tuple(lit(v, b) for v, b in zip(names, bits))
            if not sat(w, new=False):
                return False
            if (bits == target or bits == comp) == bool(sat(w)):
                return False
        return True

    def classify(self, knot):
        cands = []
        for f in range(3):
            fname = knot[f]
            p, q = [knot[i] for i in range(3) if i != f]
            for s in (0, 1):
                for sp in self.sup[(p, s)].values():
                    for sq in self.sup[(q, s)].values():
                        if sp.up & sq.up or sp.low & sq.low or sp.S <= sq.S or sq.S <= sp.S:
                            continue   # two separate parts: no shared upper or lower knot, neither reading inside the other
                        S = merge(sp, sq, self.kmax)
                        if S is None or fname < self.V:
                            continue   # the free name must be upper-born: it is the new output
                        cands.append((-(1 + min(sp.depth, sq.depth)), len(S), f, s, sp, sq, S))
        cands.sort(key=lambda c: (c[0], c[1]))
        cache = {}

        def sat(word, drop=None, new=True):
            key = (word, drop, new)
            if key not in cache:
                cache[key] = self.sat(list(word), drop=drop, new=new)
            return cache[key]
        tried = 0
        fails = Counter()
        best = None
        for negd, _, f, s, sp, sq, S in cands:
            if best is not None and -negd <= best['depth']:
                break
            tried += 1
            fname = knot[f]
            p, q = [knot[i] for i in range(3) if i != f]
            word = tuple([lit(o, bb) for o, bb in sorted(S)] + [lit(fname, s)])
            if not sat(word, new=False) or sat(word):
                fails['not_lost'] += 1
                continue
            if not all(sat(word[:i] + word[i + 1:]) for i in range(len(word))):
                fails['not_prime'] += 1
                continue
            if not self.exact_table(word, sat):
                fails['table'] += 1
                continue
            cp = {k for k in sp.low if sat(word, drop=k)}
            cq = {k for k in sq.low if sat(word, drop=k)}
            # A depth-d join needs 2^d individually necessary lower knots, half on each side.
            d = -negd
            while d >= 1 and not (len(cp) >= 2 ** (d - 1) and len(cq) >= 2 ** (d - 1) and len(cp | cq) >= 2 ** d):
                d -= 1
            if d < 1:
                fails['causes'] += 1
                continue
            if best is None or d > best['depth']:
                best = {'credited': True, 'depth': d, 'nominal_depth': -negd, 'knot': knot, 'free': fname,
                        'operands': (p, q), 'held_before': frozenset((p, q)) in self.held,
                        'axes': [o for o, _ in sorted(S)] + [fname],
                        'word': ''.join(str(bb) for _, bb in sorted(S)) + str(s),
                        'causes': sorted(cp | cq), 'width': len(word)}
        if best is not None:
            best.update(tried=tried, candidates=len(cands), fails=dict(fails))
            return best
        return {'credited': False, 'knot': knot, 'tried': tried, 'candidates': len(cands), 'fails': dict(fails)}
