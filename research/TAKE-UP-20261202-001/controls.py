"""controls.py: what the taking-up rule does with first layers that should give no tower, and with one that gives a
trivial one.  TAKE-UP-20261202-001.

Patterns on three groups of three slots (group g holds 3g, 3g+1, 3g+2; each law one slot per group):
  T7        the pair rule's grown first layer (PAIR-TOWER `tower.T7`);
  T7-i      T7 without its law i, i = 0..6 (every law of T7 is needed at the top, so none of these binds it);
  K27       all 27 laws with one slot per group (the complete pattern: every allowed triple across the groups a law);
  N7        a seven-law pattern holding all nine slots whose top is not bound (T7 less law 0, 3 or 6 leaves a slot unheld).
Each is substituted into itself as the tower is (`stage`), to heights 1 to 3.  For each stage: faithful (exact reader;
the registered gate too up to 100 distinctions), connected by shared pairs, laws forced by the others, the top's
words, laws needed at the top, crossing triples bound; and growth from one knot along the breadth-first pair order,
under the taking-up rule (births, laws taken up, the most at one birth) and under the refusing rule (the first
refusal, and the backward peel of PAIR-TOWER's peelorder, which decides whether some order of births passes).
Usage: controls.py NAME H"""
import sys, json, random, itertools, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import tower, order2
sys.argv = _argv

T7 = list(tower.T7)
PATTERNS = {'T7': T7, 'K27': [(a, b, c) for a in range(3) for b in range(3, 6) for c in range(6, 9)]}
for i in range(7):
    PATTERNS['T7-%d' % i] = [l for k, l in enumerate(T7) if k != i]
# a seven-law pattern holding all nine slots, connected by shared pairs, faithful, whose top is not bound: the first in
# lexicographic order of the 21,897 such patterns (out/nine_slot_patterns.json; 1,728 others bind the top)
PATTERNS['N7'] = [(0, 3, 6), (0, 3, 7), (0, 3, 8), (0, 4, 6), (0, 5, 6), (1, 3, 6), (2, 3, 6)]


def stage(T, h):
    side = 3 ** h
    laws = []
    for word in itertools.product(range(len(T)), repeat=h):
        law = []
        for g in range(3):
            idx = 0
            for li in word:
                idx = 3 * idx + (T[li][g] - 3 * g)
            law.append(g * side + idx)
        laws.append(tuple(law))
    return laws, 3 * side


def readings(T, laws, h, n):
    """block majorities layer by layer (blocks: all but the last slot agree); the top's words; laws needed at the top;
    crossing triples bound at each middle layer (one reading from each group along a word of T's laws)"""
    nxt = [n + 1]
    clauses = []
    def new():
        nxt[0] += 1; return nxt[0] - 1
    def maj(a, b, c):
        o = new()
        for x, y in itertools.combinations((a, b, c), 2):
            clauses.append([-x, -y, o]); clauses.append([x, y, -o])
        return o
    level = [x + 1 for x in range(n)]; layers = [level]
    while len(level) > 3:
        level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
        layers.append(level)
    sel = [new() for _ in laws]
    for s_, l in zip(sel, laws):
        clauses.append([-s_] + [x + 1 for x in l]); clauses.append([-s_] + [-(x + 1) for x in l])
    top = layers[-1]
    res = {}
    with Solver(name='g4', bootstrap_with=clauses) as s:
        res['top words'] = sum(1 for w in itertools.product((0, 1), repeat=3)
                               if s.solve(assumptions=sel + [t if b else -t for t, b in zip(top, w)]))
        res['top bound'] = not (s.solve(assumptions=sel + [-t for t in top]) or s.solve(assumptions=sel + list(top)))
        need = 0
        for i in range(len(laws)):
            act = sel[:i] + sel[i + 1:]
            need += bool(s.solve(assumptions=act + [-t for t in top]) or s.solve(assumptions=act + list(top)))
        res['laws needed at the top'] = need if res['top bound'] else None     # only defined when the top is bound
        per = []
        for li in range(1, len(layers) - 1):
            L = layers[li]; side = len(L) // 3; depth = h - li; bound = 0
            for word in itertools.product(range(len(T)), repeat=depth):
                trip = []
                for g in range(3):
                    idx = 0
                    for wj in word:
                        idx = 3 * idx + (T[wj][g] - 3 * g)
                    trip.append(L[g * side + idx])
                bound += not (s.solve(assumptions=sel + [-x for x in trip]) or s.solve(assumptions=sel + list(trip)))
            per.append({'layer': li, 'crossing triples': len(T) ** depth, 'bound': bound})
        res['middle layers'] = per
    return res


def forced_by_others(laws):
    G = order2.Gate(laws)
    return sum(G.implied([i for i in range(len(laws)) if i != t], t) for t in range(len(laws)))


def grow_take(laws):
    """taking-up rule along the breadth-first pair order from law 0 (fast gate; exact when the stage is faithful)"""
    G = order2.Gate(laws); sets = [set(l) for l in laws]
    order, connected = tower.pair_order(laws)
    held = {order[0]}; dist = set(laws[order[0]]); births = 0; taken = 0; most = 0
    for j in order[1:]:
        if j in held:
            continue
        held.add(j); dist |= sets[j]; births += 1
        P = sorted(held)
        f = [t for t in range(len(laws)) if t not in held and sets[t] <= dist and G.implied(P, t)]
        held.update(f); taken += len(f); most = max(most, len(f))
    return {'births': births, 'laws taken up': taken, 'most at one birth': most, 'whole stage': len(held) == len(laws)}


def grow_refuse(laws, seeds=20):
    """refusing rule: the first refusal along the breadth-first order; then PAIR-TOWER's backward peel (a law the rest
    does not imply, sharing a pair, the rest staying connected), over seeds; an order exists if some peel empties"""
    G = order2.Gate(laws); sets = [set(l) for l in laws]
    order, connected = tower.pair_order(laws)
    first = None
    for k in range(2, len(order) + 1):
        P = order[:k]; Ps = set(P); D = set().union(*(sets[i] for i in P))
        if any(G.implied(P, t) for t in range(len(laws)) if t not in Ps and sets[t] <= D):
            first = k; break
    adj = {i: {j for j in range(len(laws)) if j != i and len(sets[i] & sets[j]) == 2} for i in range(len(laws))}
    def conn(idx):
        idx = set(idx); st = next(iter(idx)); seen = {st}; stack = [st]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v in idx and v not in seen:
                    seen.add(v); stack.append(v)
        return seen == idx
    best = None
    for seed in range(seeds):
        rng = random.Random(seed); P = list(range(len(laws)))
        while len(P) > 1:
            done = False
            for t in rng.sample(P, len(P)):
                rest = [i for i in P if i != t]
                if not (adj[t] & set(rest)):
                    continue
                D = set().union(*(sets[i] for i in rest))
                if sets[t] <= D and G.implied(rest, t):
                    continue
                if not conn(rest):
                    continue
                P = rest; done = True; break
            if not done:
                break
        best = len(P) if best is None else min(best, len(P))
        if len(P) == 1:
            break
    return {'first refusal on the breadth-first order (knots)': first, 'peel seeds': seed + 1,
            'an order found by the peel': best == 1, 'least left by a peel': best}


if __name__ == '__main__':
    name, h = sys.argv[1], int(sys.argv[2])
    t0 = time.time()
    T = PATTERNS[name]
    laws, n = stage(T, h)
    r = tk.Reader(n, laws).read()
    out = {'pattern': name, 'height': h, 'laws': len(laws), 'distinctions': n, 'faithful (exact reader)': r['faithful'],
           'pair-connected': tower.pair_order(laws)[1]}
    if n <= 100:
        out['faithful (registered gate)'] = tk.registered(n, laws)
    out['laws forced by the others'] = forced_by_others(laws)
    out.update(readings(T, laws, h, n))
    if r['faithful'] and out['pair-connected']:
        out['taking-up rule'] = grow_take(laws)
        out['refusing rule'] = grow_refuse(laws)
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out), flush=True)
    json.dump(out, open(HERE / f'out/control_{name}_h{h}.json', 'w'), indent=1)


def grow_exact(laws, rule, cap_seconds=600):
    """growth from law 0 under a rule with the exact gate of takeup.py (no fast gate): repeatedly birth the lowest
    candidate law of the stage that shares a pair with some knot (born or implied) and that the rule keeps; implied
    knots are kept only if they are laws of the stage (they always are when the stage is faithful, Lemma 3).
    Also reports the founder's component under shared pairs among the stage's laws, the most a laid set can reach
    without implied knots bridging."""
    t0 = time.time()
    sets = [set(l) for l in laws]
    pairs_of = [set(itertools.combinations(sorted(l), 2)) for l in laws]
    index = {tuple(sorted(l)): i for i, l in enumerate(laws)}
    name = {}
    def nm(l):
        for x in sorted(l, key=lambda x: (x not in name, x)):
            name.setdefault(x, len(name))
        return tuple(sorted(name[x] for x in l))
    knots = [nm(laws[0])]; held = {0}; pairs = set(pairs_of[0]); births = 0; implied = 0; outside = 0; refused = set()
    while time.time() - t0 < cap_seconds:
        cands = [j for j in range(len(laws)) if j not in held and j not in refused and pairs_of[j] & pairs]
        if not cands:
            break
        j = cands[0]
        saved = dict(name)
        t = nm(laws[j])
        kept, up, why = tk.gate(rule, len(name), knots, t)
        if not kept:
            name.clear(); name.update(saved); refused.add(j); continue
        inv = {v: k for k, v in name.items()}
        births += 1; knots.append(t); held.add(j); pairs |= pairs_of[j]
        for u in up:
            i = index.get(tuple(sorted(inv[x] for x in u)))
            knots.append(tuple(u)); implied += 1
            if i is None:
                outside += 1
            else:
                held.add(i); pairs |= pairs_of[i]
        refused.clear() if rule != 'refuse' else None
    comp = {0}; stack = [0]
    while stack:
        u = stack.pop()
        for v in range(len(laws)):
            if v not in comp and pairs_of[u] & pairs_of[v]:
                comp.add(v); stack.append(v)
    return {'rule': rule, 'births': births, 'implied knots': implied, 'implied knots outside the stage': outside,
            'laws held at the end': len(held), 'laws of the stage': len(laws), "founder's pair component": len(comp),
            'seconds': round(time.time() - t0, 1)}
