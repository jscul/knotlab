"""selfcover.py: a law each knot applies to itself, laying its own cover, under the registered gate with one-distinction
births.  SELF-COVER-20261202-001.

The law (base form).  A recipe R is a pattern on three groups of three slots that contains the slot-0 law (0, 3, 6)
(P6, the built tower's stock-take pattern, by default).  Each distinction x carries a group (inherited: the founder's
three distinctions are groups 0, 1, 2 in its place order, and a successor has its owner's group) and owns two successors
x1, x2, named when first used; x itself is its own slot 0.  One round: for every knot present at the round's start, in
birth order, with its places read by group as (a, b, c), lay, for each law (s_A, s_B, s_C) of R other than (0, 3, 6),
the knot (a_(s_A), b_(s_B - 3), c_(s_C - 6)), where x_0 = x.  The knot itself is R's slot-0 law.  Every laid knot is a
birth: it must share a held distinction (the one-distinction proposal, ONE-HELD's A342), its new distinctions named
next, and the registered gate (KNOTS-ALONE's `read_law_sat`) must read the new stage faithfully.

Variants (each removes or changes one ingredient; the base keeps all):
  order    knots of a round, and the laws of each cover, taken in a seeded random order (in every variant a law whose
           birth is not yet legal waits and is tried again after the others; the waits are counted)
  match    successors not owned in one order: each knot draws, for each of its places, its own order of the two
           successors (x1, x2 swapped or not), so two knots sharing x may use x's successors differently
  roles    groups not inherited: each knot after the founder reads its places in a seeded random order of roles, so the
           recipe's group positions fall on distinctions of other groups
  nodepth  no generation stamp: a distinction owns the same two successors at every round
  shared   no groups: a knot's odd place (C in P6) is read as the place outside the one pair it shares with another knot
  rotate   the odd group turns each round (C, then A, then B)
  oddswap  only the odd place's two new members may be swapped, knot by knot
  removals combine with '/', as shared/order (with SKIP set, a refused birth is dropped and the round goes on instead of the rule stopping)
  recipe   another R: T7 (connected by shared pairs), P6-3 (P6 less one law; binds nothing), F5 (the five-law strict
           class), N7 (a seven-law pattern on all nine slots binding nothing)

For each round: births, legality, the gate's verdict on every prefix (the registered gate up to 100 distinctions,
TAKE-UP's exact reader above, on every CHECK-th prefix and the last), the first refusal if any, and whether the stage
equals R substituted into itself r times (R^r, TAKE-UP's `controls.stage`) under the record's naming (a distinction's
group and its digits: x's digits followed by 0, x_s's followed by s).  Readings use the record's blocks: a distinction
and its two successors, layer by layer, up to the founder's three; crossings at layer k are the knots present k rounds
before the last, read on that layer.
Usage: selfcover.py VARIANT[+skip] ROUNDS [SEED] [CHECK] [RECIPE]"""
import sys, json, itertools, random, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001')); sys.path.insert(0, str(ROOT / 'research/ONE-HELD-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import controls, onedist
sys.argv = _argv

SKIP = False
RECIPES = {'P6': onedist.PATTERNS['P6'], 'T7': controls.PATTERNS['T7'], 'P6-3': onedist.PATTERNS['P6-3'],
           'F5': [(0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)], 'N7': controls.PATTERNS['N7'],
           # P6 with a spare law, and the four laws meeting once each with a fifth (the advisor's controls)
           'P6+': onedist.PATTERNS['P6'] + [(0, 4, 6)],
           'Q4': [(0, 3, 6), (1, 3, 7), (1, 4, 6), (0, 4, 7), (2, 5, 8)]}


class World:
    def __init__(self, recipe, variant, seed):
        assert (0, 3, 6) in recipe
        # the cover's laws in breadth-first order by shared distinctions from the slot-0 law, so that each laid law
        # meets the knot or a law laid before it (computed from the recipe, not chosen)
        rest = [l for l in recipe if l != (0, 3, 6)]; order = [(0, 3, 6)]
        while rest:
            nxt_l = next((l for l in rest if any(set(l) & set(m) for m in order)), None)
            if nxt_l is None:
                order += rest; break
            order.append(nxt_l); rest.remove(nxt_l)
        self.R = order[1:]
        self.variant = variant
        self.vset = set(variant.split('/'))      # removals can be combined, as 'shared/order'
        self.rng = random.Random(seed)
        self.group = {0: 0, 1: 1, 2: 2}
        self.digits = {0: (), 1: (), 2: ()}
        self.parent = {0: None, 1: None, 2: None}
        self.succ = {}
        self.knots = [(0, 1, 2)]; self.kset = {(0, 1, 2)}
        self.V = 3
        self.round = 0
        self.held = set([0, 1, 2])
        self.births = []           # (round, knot, legal, shares a pair)
        self.layer_knots = {0: [(0, 1, 2)]}

    def successor(self, x, s):
        if s == 0:
            return x
        key = (x, s, self.round)          # each round gives every distinction two new successors
        if 'nodepth' in self.vset:
            key = (x, s)                   # no generation stamp: a distinction's successors are the same every round
        if key not in self.succ:
            y = self.V; self.V += 1
            self.succ[key] = y
            d = self.digits[x] + (0,) * (self.round - 1 - len(self.digits[x]))
            self.group[y] = self.group[x]; self.digits[y] = d + (s,); self.parent[y] = x
        return self.succ[key]

    def places(self, k):
        """the knot's distinctions as (a, b, c) by role"""
        if 'roles' in self.vset and k != (0, 1, 2):
            perm = self.rng.sample(range(3), 3)
            return tuple(k[i] for i in perm)
        if 'shared' in self.vset and k != (0, 1, 2):
            # no groups: the odd place (C in P6) is the place outside the one pair this knot shares with another knot
            shared = [p for p in itertools.combinations(k, 2) if any(set(p) <= set(o) for o in self.knots if o != k)]
            if len(shared) == 1:
                x, y = shared[0]; z = [w for w in k if w not in shared[0]][0]
                return (x, y, z)
            # no single shared pair (as in F5, whose laws share no pair): the rule cannot read the odd place
            raise RuntimeError('shared: knot %s shares %d pairs' % (k, len(shared)))
        if 'rotate' in self.vset:
            # the odd group turns by one each round: C at round 1, A at round 2, B at round 3, ...
            odd = (2 + (self.round - 1)) % 3
            others = [g for g in range(3) if g != odd]
            byg = {self.group[x]: x for x in k}
            return (byg[others[0]], byg[others[1]], byg[odd])
        by = sorted(k, key=lambda x: self.group[x])
        return tuple(by)

    def run_round(self):
        self.round += 1
        start = list(self.knots)
        if 'order' in self.vset:
            self.rng.shuffle(start)
        new_births = []
        for k in start:
            a, b, c = self.places(k)
            swap = {}
            if 'match' in self.vset:
                swap = {x: self.rng.random() < 0.5 for x in (a, b, c)}
            if 'oddswap' in self.vset:
                swap = {c: self.rng.random() < 0.5}     # only the odd place's two new members swapped, knot by knot
            laws = list(self.R)
            if 'order' in self.vset:
                self.rng.shuffle(laws)
            for (sa, sb, sc) in laws:
                slots = [sa, sb - 3, sc - 6]
                ys = []
                for x, s in zip((a, b, c), slots):
                    if swap.get(x) and s in (1, 2):
                        s = 3 - s
                    ys.append((x, s))
                # successors created in place order, so new names come in a fixed order
                t = tuple(sorted(self.successor(x, s) for x, s in ys))
                new_births.append(t)
        return new_births


def legal_one(held, V_before, t, nxt):
    new = sorted(x for x in t if x >= V_before)
    return bool(set(t) & held) and new == list(range(V_before, V_before + len(new)))


def grow(recipe_name, variant, rounds, seed, check):
    W = World(RECIPES[recipe_name], variant, seed)
    rows = []
    t0 = time.time()
    for r in range(1, rounds + 1):
        V0 = W.V
        births = W.run_round()           # names created; now replay the births one at a time
        # rename by first appearance along the births so new distinctions come in order
        row = {'round': r, 'births': 0, 'already knots': 0, 'illegal (one held distinction)': 0,
               'births sharing a pair': 0, 'prefixes read': 0, 'prefixes faithful': 0, 'first refusal': None}
        held = set(x for k in W.knots for x in k)
        order_names = {}
        for x in sorted(held):
            order_names[x] = x
        nxt = max(held) + 1
        stage = list(W.knots)
        # a law whose birth is not yet legal (it meets no held distinction) waits and is tried again after the others
        queue = list(births); waited = 0; stalls = 0
        ordered = []
        while queue:
            progress = False; later = []
            for t in queue:
                if t in W.kset or t in ordered:
                    continue
                if set(t) & (held | set(x for k in ordered for x in k)):
                    ordered.append(t); progress = True
                else:
                    later.append(t); waited += 1
            queue = later
            if not progress:
                stalls = len(queue); break
        row['births that waited'] = waited; row['births never legal'] = stalls
        births = ordered
        for i, t in enumerate(births):
            if t in W.kset:
                row['already knots'] += 1
                continue
            new = [x for x in t if x not in held]
            # names by first appearance: map new distinctions to the next names
            for x in sorted(new):
                order_names[x] = nxt; nxt += 1
            legal = bool(set(t) & held)
            row['illegal (one held distinction)'] += not legal
            row['births sharing a pair'] += any(any(set(p) <= set(k) for k in stage) for p in itertools.combinations(t, 2))
            stage.append(t); W.kset.add(t); held |= set(t)
            row['births'] += 1
            if row['births'] % check == 0 or i == len(births) - 1:
                T = [tuple(sorted(order_names[x] for x in k)) for k in stage]
                V = max(max(k) for k in T) + 1
                ok = tk.registered(V, T) if V <= 100 else bool(tk.Reader(V, T).read()['faithful'])
                row['prefixes read'] += 1; row['prefixes faithful'] += ok
                if not ok and row['first refusal'] is None:
                    row['first refusal'] = row['births']
                if not ok:
                    if SKIP:                     # the gate refuses this birth: drop it and go on
                        stage.pop(); W.kset.discard(t); row['births'] -= 1; row['refused and skipped'] = row.get('refused and skipped', 0) + 1
                        continue
                    break                        # the gate refuses this birth: the rule stops here
        # the last prefix always read
        T = [tuple(sorted(order_names[x] for x in k)) for k in stage]
        V = max(max(k) for k in T) + 1
        final_ok = tk.registered(V, T) if V <= 100 else bool(tk.Reader(V, T).read()['faithful'])
        row['round stage faithful'] = final_ok
        W.knots = stage
        W.layer_knots[r] = list(stage)
        row['knots'] = len(stage); row['distinctions'] = len(held)
        row['equals R^r under the record'] = equals_power(W, recipe_name, r)
        row['seconds'] = round(time.time() - t0, 1)
        rows.append(row)
        print(json.dumps(row), flush=True)
        if not final_ok:
            break
    return W, rows


def label(W, x, r):
    d = W.digits[x] + (0,) * (r - len(W.digits[x]))
    idx = 0
    for s in d:
        idx = 3 * idx + s
    return W.group[x] * 3 ** r + idx


def equals_power(W, recipe_name, r):
    laws, n = controls.stage(RECIPES[recipe_name], r)
    mine = {tuple(sorted(label(W, x, r) for x in k)) for k in W.knots}
    return mine == {tuple(sorted(l)) for l in laws}


def readings(W, r):
    """block majorities along the record (a distinction and its successors), layer by layer; the top; laws needed at
    the top; crossings at each layer = the knots present at the round that many back"""
    # level of a distinction: the round it was born in (0 for the founder's)
    born = {x: len(W.digits[x]) for x in W.digits}
    xs = sorted(W.digits)
    nxt = [len(xs) + 1]; cl = []
    var = {x: i + 1 for i, x in enumerate(xs)}
    def new():
        nxt[0] += 1; return nxt[0] - 1
    def maj(lits):
        o = new()
        for p, q in itertools.combinations(lits, 2):
            cl.append([-p, -q, o]); cl.append([p, q, -o])
        return o
    # reading of x at layer k (k = 0 raw): layer k reading of x = majority over its block {x, x1, x2} at layer k-1,
    # where the block exists only if x was present k rounds before the last
    read = {(x, 0): var[x] for x in xs}
    for k in range(1, r + 1):
        for x in xs:
            if born[x] <= r - k:
                kids = [x] + [W.succ[(x, s, r - k + 1)] for s in (1, 2) if (x, s, r - k + 1) in W.succ]
                if len(kids) != 3:
                    return None
                read[(x, k)] = maj([read[(y, k - 1)] for y in kids])
    top = [read[(x, r)] for x in (0, 1, 2)]
    sel = [new() for _ in W.knots]
    for s_, k in zip(sel, W.knots):
        cl.append([-s_] + [var[x] for x in k]); cl.append([-s_] + [-var[x] for x in k])
    out = {}
    with Solver(name='g4', bootstrap_with=cl) as s:
        bound = lambda lits, act: not (s.solve(assumptions=act + [-t for t in lits]) or s.solve(assumptions=act + list(lits)))
        out['top bound'] = bound(top, sel)
        # a deletion counts only when the intact top is bound (the referee's fix: a free top needs no law)
        out['laws needed at the top'] = (sum(not bound(top, sel[:i] + sel[i + 1:]) for i in range(len(sel)))
                                         if out['top bound'] else None)
        per = []
        for k in range(1, r):
            cross = [[read[(x, k)] for x in kn] for kn in W.layer_knots[r - k]]
            per.append({'layer': k, 'crossings': len(cross), 'bound': sum(bound(c, sel) for c in cross)})
        out['crossings'] = per
    out['strict'] = bool(out['top bound'] and out['laws needed at the top'] == len(W.knots)
                         and all(p['bound'] == p['crossings'] for p in out['crossings']))
    return out


if __name__ == '__main__':
    variant, rounds = sys.argv[1], int(sys.argv[2])
    if variant.endswith('+skip'):
        variant = variant[:-5]; SKIP = True
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    check = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    recipe = sys.argv[5] if len(sys.argv) > 5 else 'P6'
    W, rows = grow(recipe, variant, rounds, seed, check)
    rd = readings(W, len(rows)) if rows and rows[-1]['round stage faithful'] and len(rows) <= 3 else None
    out = {'variant': variant, 'recipe': recipe, 'seed': seed, 'rounds': rows, 'readings of the last round': rd}
    print(json.dumps({'readings of the last round': rd}), flush=True)
    json.dump({**out, 'knots': W.knots}, open(HERE / f'out/selfcover_{recipe}_{variant}_{seed}_r{rounds}.json', 'w'))
