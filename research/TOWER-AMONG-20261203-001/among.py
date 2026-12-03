"""among.py: the built strict tower among sampled neighbour knots, and two towers that share a group.
TOWER-AMONG-20261203-001 (the coordinator's go-ahead of 3 December 2026, the advisor's direction 2 of the programme
stock-take; A347's untested clause).

Words are the glossary's; a law is a knot read under not-all-equal (no knot's three distinctions all equal).

The tower.  P6 is TWO-STACK's six-law stock-take pattern on three groups of three slots (group g holds 3g..3g+2):
(A_i, B_i, C_i) and (A_i, B_i, C_(i+1)).  P6^h is P6 substituted into itself h times (TAKE-UP's `controls.stage`):
6^h laws on 3 * 3^h distinctions, group g holding g*3^h .. (g+1)*3^h - 1; blocks are the distinctions agreeing in all
but the last base-3 digit, read by majorities layer by layer up to one reading per group (the top).  P6^(h+1) is six
copies of P6^h, one under each law of P6 (the laws whose first letter is that law), the copy under (a, b, c) on the
blocks a, b, c of 3^h distinctions; copies share whole blocks as their P6 laws share slots.  So the copy under
(0, 3, 6), the first 6^h laws of P6^(h+1), is P6^h with the same distinction numbers in group 0 and shifted ones in
groups 1 and 2 (`embed`).

The gate is the registered one (KNOTS-ALONE's `read_law_sat`, not-all-equal): a stage is kept only if it has an allowed
state, no frozen distinction, no tied pair, and its three-place bonds are exactly its knots.  `faithful` reads it with
TAKE-UP's exact reader (`takeup.Reader`, cross-checked against the registered reader in that study and here on a
sample); when the final stage S of a growth is faithful, a prefix P of it is faithful exactly when no knot of S outside
P with all three distinctions held by P is implied by P (PAIR-TOWER's `order2` lemma), which `FastGate` tests.

Proposals (A342).  A birth is a knot on one distinction some knot holds, its other two distinctions old or the next new
ones (one held distinction), or, the registered rule, on a pair some knot holds, its third old or new (a held pair).
Weightings for sampled neighbours: W_one(b) picks a held distinction uniformly and draws the other two places, each old
with chance b (uniformly among the distinctions held before the birth) or the next new one; W_pair(b) picks a pair held
by some knot uniformly (among the distinct held pairs) and draws the third the same way.  A proposal repeating a
distinction or an existing knot is drawn again; a proposal the gate refuses is not made, and sampling goes on.
"""
import sys, itertools, random
from pathlib import Path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001')); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import controls
sys.argv = _argv

P6 = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]


def stage(h, T=P6):
    """P^h: (laws, number of distinctions)"""
    return controls.stage(T, h)


def embed(h, T=P6, first=0):
    """the map from P^h's distinctions to those of the copy under law `first` in P^(h+1)"""
    side, up = 3 ** h, 3 ** (h + 1)
    return {g * side + i: g * up + (T[first][g] - 3 * g) * side + i for g in range(3) for i in range(side)}


def copies(h, T=P6):
    """P^(h+1)'s laws split by first letter: copy c is laws c*len(T)^h .. (c+1)*len(T)^h - 1"""
    laws, n = stage(h + 1, T)
    m = len(T) ** h
    return laws, n, [list(range(c * m, (c + 1) * m)) for c in range(len(T))]


# ---------------------------------------------------------------------------------------------------------- the gate

def compact(knots):
    names = sorted({x for t in knots for x in t})
    m = {x: i for i, x in enumerate(names)}
    return len(names), [tuple(sorted(m[x] for x in t)) for t in knots]


def faithful(knots, registered=False):
    V, T = compact(knots)
    if registered:
        return tk.registered(V, T)
    return bool(tk.Reader(V, T).read()['faithful'])


def why_refused(knots):
    V, T = compact(knots)
    r = tk.Reader(V, T).read()
    if not r['allowed']:
        return 'no allowed state'
    if r['frozen']:
        return 'frozen distinction'
    if r['ties']:
        return 'tied pair'
    if not r['native']:
        return 'a knot pair not free'
    if r['forced']:
        return 'implied not-all-equal relation unheld'
    if r['twisted']:
        return 'bond of another shape'
    return 'kept'


def clauses(knots, sel=None):
    cl = []
    for i, t in enumerate(knots):
        s = [] if sel is None else [-sel[i]]
        cl.append(s + [x + 1 for x in t]); cl.append(s + [-(x + 1) for x in t])
    return cl


class FastGate:
    """exact for prefixes of a faithful final stage S (order2's lemma): P is faithful iff no knot of S outside P, with
    its three distinctions held by P, is implied by P"""

    def __init__(self, S):
        self.S = [tuple(t) for t in S]
        top = max(x for t in S for x in t) + 1
        self.sel = [top + 1 + i for i in range(len(S))]
        self.s = Solver(name='g4', bootstrap_with=clauses(self.S, self.sel))

    def implied(self, placed, t):
        return not self.s.solve(assumptions=[self.sel[i] for i in placed] + [-(x + 1) for x in self.S[t]])

    def ok(self, placed):
        P = set(placed); D = {x for i in placed for x in self.S[i]}
        return not any(self.implied(placed, t) for t in range(len(self.S)) if t not in P and set(self.S[t]) <= D)

    def forced_by_others(self, among):
        """members t of `among` implied by the rest of S"""
        allidx = list(range(len(self.S)))
        return [t for t in among if self.implied([i for i in allidx if i != t], t)]


# ----------------------------------------------------------------------------------------------------- the proposals

def propose(knots, b, weighting, rng, nxt):
    """one proposal under W_one(b) or W_pair(b); returns (knot, number of new distinctions) or None (a repeat)"""
    held = sorted({x for t in knots for x in t})
    if weighting == 'one':
        base = [rng.choice(held)]; draws = 2
    else:
        pairs = sorted({p for t in knots for p in itertools.combinations(sorted(t), 2)})
        base = list(rng.choice(pairs)); draws = 1
    new = 0
    for _ in range(draws):
        if rng.random() < b:
            base.append(rng.choice(held))
        else:
            base.append(nxt + new); new += 1
    if len(set(base)) < 3:
        return None
    return tuple(sorted(base)), new


def sample_batch(base, k, b, weighting, rng, nxt, max_tries=50, gate=faithful):
    """the other cadence: k proposals drawn one after another (each from the distinctions held by the base and the
    earlier proposals), the gate read once on the whole batch; a refused batch is drawn again whole"""
    refused = 0
    for _ in range(max_tries):
        knots = [tuple(t) for t in base]; have = set(knots); batch = []; n2 = nxt; tries = 0
        while len(batch) < k and tries < 60 * k:
            tries += 1
            p = propose(knots, b, weighting, rng, n2)
            if p is None or p[0] in have:
                continue
            knots.append(p[0]); have.add(p[0]); batch.append(p[0]); n2 += p[1]
        if gate(knots):
            return batch, {'batches refused by the gate': refused}
        refused += 1
    return [], {'batches refused by the gate': refused}


def sample_neighbours(base, k, b, weighting, rng, nxt, max_tries=None, gate=faithful, exclude=()):
    """k births sampled under the weighting around `base`, each kept only through the gate (read after every birth)"""
    knots = [tuple(t) for t in base]; have = set(knots)
    kept = []; refused = 0; repeats = 0; tries = 0
    max_tries = max_tries or 60 * k
    reasons = {}
    while len(kept) < k and tries < max_tries:
        tries += 1
        p = propose(knots, b, weighting, rng, nxt)
        if p is None or p[0] in have or p[0] in exclude:
            repeats += 1; continue
        t, new = p
        if gate(knots + [t]):
            knots.append(t); have.add(t); kept.append(t); nxt += new
        else:
            refused += 1
            w = why_refused(knots + [t]); reasons[w] = reasons.get(w, 0) + 1
    return kept, {'proposals refused by the gate': refused, 'repeats drawn again': repeats, 'tries': tries,
                  'refusal reasons': reasons}


# ------------------------------------------------------------------------------------------------------ the readings

class Readings:
    """block majorities over the tower's distinctions 0..n-1 (n = 3 * 3^h), layer by layer, with a selector for every
    knot of `knots` (tower laws and any others, on any distinctions)"""

    def __init__(self, n, knots):
        self.n = n; self.knots = [tuple(t) for t in knots]
        V = max(max(x for t in knots for x in t) + 1, n)
        nxt = [V + 1]; cl = []
        def new():
            nxt[0] += 1; return nxt[0] - 1
        def maj(a, b, c):
            o = new()
            for x, y in itertools.combinations((a, b, c), 2):
                cl.append([-x, -y, o]); cl.append([x, y, -o])
            return o
        level = [x + 1 for x in range(n)]; self.layers = [level]
        while len(level) > 3:
            level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
            self.layers.append(level)
        self.sel = [new() for _ in self.knots]
        cl += clauses(self.knots, self.sel)
        self.s = Solver(name='g4', bootstrap_with=cl)
        self.top = self.layers[-1]

    def act(self, idx):
        return [self.sel[i] for i in idx]

    def sat(self, idx, lits=()):
        return self.s.solve(assumptions=self.act(idx) + list(lits))

    def bound(self, idx, trip):
        return not (self.sat(idx, [-x for x in trip]) or self.sat(idx, list(trip)))

    def words(self, idx, vars_):
        return [w for w in itertools.product((0, 1), repeat=len(vars_))
                if self.sat(idx, [v if b else -v for v, b in zip(vars_, w)])]

    def needed(self, idx, among):
        """members of `among` whose removal from `idx` lets the top be all equal"""
        out = []
        for i in among:
            rest = [j for j in idx if j != i]
            if not self.bound(rest, self.top):
                out.append(i)
        return out

    def crossings(self, idx, h, T=P6):
        """bound crossing triples at each middle layer (one reading from each group along a word of T's laws)"""
        per = []
        for li in range(1, len(self.layers) - 1):
            L = self.layers[li]; side = len(L) // 3; depth = h - li; b = 0; tot = 0
            for word in itertools.product(range(len(T)), repeat=depth):
                trip = []
                for g in range(3):
                    ix = 0
                    for wj in word:
                        ix = 3 * ix + (T[wj][g] - 3 * g)
                    trip.append(L[g * side + ix])
                b += self.bound(idx, trip); tot += 1
            per.append((li, b, tot))
        return per


# ------------------------------------------------------------------------------- does one part restrict the other

def restricts(part, rest):
    """does `rest` restrict `part` (is there a state of `part` that no state of part + rest extends)?  Exact, by a
    counterexample-guided loop: a candidate state of `part` is checked against `rest` on the shared distinctions A; when
    it extends with the rest's own distinctions set to o, every state of `part` agreeing on A with some state compatible
    with o is excluded at once (each knot of `rest`, with o fixed, is violated only when its A-members all equal one
    value).  Returns (restricted, witness A-word or None, iterations)."""
    P = {x for t in part for x in t}; R = {x for t in rest for x in t}
    A = sorted(P & R); O = sorted(R - P)
    if not rest:
        return False, None, 0
    top = max(P | R) + 1
    cand = Solver(name='g4', bootstrap_with=clauses(part))
    chk = Solver(name='g4', bootstrap_with=clauses(rest))
    aux = [top + 1]
    it = 0
    while True:
        it += 1
        if not cand.solve():
            return False, None, it
        m = cand.get_model(); val = {x: m[x] > 0 for x in A}
        if not chk.solve(assumptions=[(x + 1) if val[x] else -(x + 1) for x in A]):
            return True, [int(val[x]) for x in A], it
        mm = chk.get_model(); o = {x: mm[x] > 0 for x in O}
        # exclude every A-word for which (A-word, o) satisfies all of `rest`: require some knot violated under o
        ors = []
        for t in rest:
            ov = {o[x] for x in t if x in o}
            if len(ov) == 2:
                continue                                   # satisfied by o alone, whatever A does
            amem = [x for x in t if x not in o]
            y = aux[0]; aux[0] += 1
            if ov:
                c = ov.pop()
                for x in amem:
                    cand.add_clause([-y, (x + 1) if c else -(x + 1)])
            else:                                          # all members in A: violated when all equal
                for x, z in zip(amem, amem[1:]):
                    cand.add_clause([-y, -(x + 1), z + 1]); cand.add_clause([-y, x + 1, -(z + 1)])
            ors.append(y)
        if not ors:
            return False, None, it                         # o satisfies every knot of `rest` whatever A does (an autarky)
        cand.add_clause(ors)
