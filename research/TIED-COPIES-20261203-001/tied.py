"""tied.py: towers whose copies are tied at each height.  TIED-COPIES-20261203-001.

A stage is a set of knots (three distinctions each, read under not-all-equal) on the distinctions of a tower of height
h: distinction g * 3^h + idx, idx written in base three with h digits, one per layer; a block is three distinctions
agreeing in all but the last digit.  The readings are block majorities, layer by layer, up to the top (one reading per
group).  The crossings of a stage are given with it: at each layer j (1 <= j < h) a list of triples of layer-j readings
(for the plain tower R^h, the knots of R^j).

Readings of a stage:
- top bound: no allowed state has the three top readings all equal;
- every knot needed: removing any one knot unbinds the top;
- crossings bound: every listed crossing's three readings are never all equal;
- strict: all three;
- need set of a bound fact (a crossing or the top): the knots whose removal alone unbinds it;
- the work graph: knots joined when they lie in one need set of a crossing (the top left out); its components are the
  groups that do their work apart (the work reading of "stands apart", a second choice beside A348's one-way reading).
"""
import sys, itertools
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import controls
sys.argv = _argv

P6 = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]
PATTERNS = {'P6': P6,
            'S6': [(0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)],
            'F5': [(0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)],
            'C7': [(0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)]}


def word_triple(T, word, h):
    """the distinctions (at a layer of height h, side 3^h) of the word of T's laws"""
    side = 3 ** h; out = []
    for g in range(3):
        idx = 0
        for li in word:
            idx = 3 * idx + (T[li][g] - 3 * g)
        out.append(g * side + idx)
    return tuple(out)


def plain_crossings(T, h):
    """crossings of R^h: at layer j the knots of R^j"""
    return {j: [word_triple(T, w, j) for w in itertools.product(range(len(T)), repeat=j)] for j in range(1, h)}


class Tower:
    """the readings of one stage of height h; knots on 3 * 3^h distinctions"""

    def __init__(self, knots, h, crossings):
        self.knots = [tuple(sorted(k)) for k in knots]; self.h = h; self.n = 3 * 3 ** h
        self.crossings = crossings
        cl = []; nxt = [self.n + 1]
        def new():
            nxt[0] += 1; return nxt[0] - 1
        def maj(a, b, c):
            o = new()
            for x, y in itertools.combinations((a, b, c), 2):
                cl.append([-x, -y, o]); cl.append([x, y, -o])
            return o
        level = [x + 1 for x in range(self.n)]; self.layers = {h: level}
        j = h
        while len(level) > 3:
            level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
            j -= 1; self.layers[j] = level          # layers[j]: readings at layer j (side 3^j per group)
        self.top = self.layers[0]
        self.sel = [new() for _ in self.knots]
        for s_, k in zip(self.sel, self.knots):
            cl.append([-s_] + [x + 1 for x in k]); cl.append([-s_] + [-(x + 1) for x in k])
        self.s = Solver(name='g4', bootstrap_with=cl)

    def lits(self, j, triple):
        return [self.layers[j][x] for x in triple]

    def bound(self, lits, act):
        return not (self.s.solve(assumptions=act + [-t for t in lits]) or self.s.solve(assumptions=act + list(lits)))

    def facts(self):
        """every bound-fact to read: ('top', lits) and ('crossing', j, triple, lits)"""
        out = [(('top',), self.top)]
        for j, trips in sorted(self.crossings.items()):
            for t in trips:
                out.append((('crossing', j, t), self.lits(j, t)))
        return out

    def read(self, need_sets=False):
        res = {'knots': len(self.knots)}
        res['top bound'] = self.bound(self.top, self.sel)
        needed = [not self.bound(self.top, self.sel[:i] + self.sel[i + 1:]) for i in range(len(self.knots))] \
            if res['top bound'] else None
        res['knots needed at the top'] = sum(needed) if needed else None
        cr = {}
        for j, trips in sorted(self.crossings.items()):
            cr[j] = {'crossings': len(trips), 'bound': sum(self.bound(self.lits(j, t), self.sel) for t in trips)}
        res['crossings'] = cr
        res['strict'] = bool(res['top bound'] and res['knots needed at the top'] == len(self.knots)
                             and all(c['bound'] == c['crossings'] for c in cr.values()))
        if need_sets:
            res['need sets'] = self.need_sets()
        return res

    def need_sets(self, layers=None):
        """for every bound crossing: the knots whose removal alone unbinds it"""
        out = []
        for key, lits in self.facts():
            if key[0] == 'top' or (layers is not None and key[1] not in layers):
                continue
            if not self.bound(lits, self.sel):
                out.append((key, None)); continue
            N = [i for i in range(len(self.knots)) if not self.bound(lits, self.sel[:i] + self.sel[i + 1:])]
            out.append((key, N))
        return out


def components(nk, sets):
    """components of the graph on nk knots joining the members of each set"""
    par = list(range(nk))
    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for S in sets:
        if S:
            for b in S[1:]:
                ra, rb = f(S[0]), f(b)
                if ra != rb:
                    par[ra] = rb
    comp = {}
    for i in range(nk):
        comp.setdefault(f(i), []).append(i)
    return sorted(comp.values(), key=lambda c: (-len(c), c))


def faithful(knots, n):
    """the registered gate on the stage (distinctions renamed to those held)"""
    held = sorted({x for k in knots for x in k}); nm = {x: i for i, x in enumerate(held)}
    T = [tuple(sorted(nm[x] for x in k)) for k in knots]
    return tk.registered(len(held), T) if len(held) <= 100 else bool(tk.Reader(len(held), T).read()['faithful'])
