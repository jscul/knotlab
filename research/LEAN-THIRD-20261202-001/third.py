"""third.py: a three-layer stage under the pair rule with every eight-law set broken, and whether it can be grown.
LEAN-THIRD-20261202-001.

Start from the 343-law height-3 tower stage (PAIR-TOWER's tower.py), which is faithful under the registered gate and
reads three layers, but holds 48 eight-law sets in which any seven force the eighth (so no birth order passes).
[Discarded argument, kept as the record of the first attempt: "a sub-collection of a faithful stage is faithful on the
distinctions it holds, so removing laws keeps faithfulness" is false.  A sub-collection of the faithful 343-law stage is
faithful exactly when it forces no omitted law on distinctions it holds (referee R1); see third3.py.]  The question is
whether removals can break every eight-law set, keep all 81 distinctions held and keep the three layers, and leave a
stage the rule can grow.

Layers kept (on the states of the remaining laws), as asked:
  'crossings'  every one of the 49 first and 7 second crossing triples bound, and the top bound (the layered reading);
  'joint'      the top bound, and every block at each layer in some bound crossing triple (the joint reading).
Growth: the backward peel of PAIR-TOWER's peelorder.py (remove a law the rest do not force, keeping the rest connected by
shared pairs); if it empties the stage, the reverse is a legal order, checked forwards with the fast gate and, on sampled
prefixes, with the registered gate.  The strict reading (crossings alone bind the top and every law needed at the top)
is tested on the result.
Usage: third.py KEEP SEED"""
import sys, json, random, itertools, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
PT = ROOT / 'research/PAIR-TOWER-20261202-001'
sys.path.insert(0, str(PT))
import tower, order2, peelorder


def layered_vars(h):
    """clauses for the block majorities layer by layer; returns clauses, list of layers (SAT vars)"""
    n = 3 ** (h + 1)
    nxt = [n + 1]
    cl = []
    def new():
        nxt[0] += 1; return nxt[0] - 1
    def maj(a, b, c):
        o = new()
        for x, y in itertools.combinations((a, b, c), 2):
            cl.append([-x, -y, o]); cl.append([x, y, -o])
        return o
    level = [x + 1 for x in range(n)]
    layers = [level]
    while len(level) > 3:
        level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
        layers.append(level)
    return cl, layers, nxt


def crossing_triples(layers, h):
    """for each layer below the top, the crossing triples along words of T7 laws"""
    out = []
    for li in range(1, len(layers) - 1):
        L = layers[li]; side = len(L) // 3; depth = h - li
        for word in itertools.product(range(7), repeat=depth):
            trip = []
            for g in range(3):
                idx = 0
                for wj in word:
                    idx = 3 * idx + (tower.T7[wj][g] - 3 * g)
                trip.append(L[g * side + idx])
            out.append((li, tuple(trip)))
    return out


class Reader:
    def __init__(self, laws, h):
        self.laws = laws
        cl, self.layers, nxt = layered_vars(h)
        self.sel = [nxt[0] + 1 + i for i in range(len(laws))]
        for s_, l in zip(self.sel, laws):
            cl.append([-s_] + [x + 1 for x in l]); cl.append([-s_] + [-(x + 1) for x in l])
        self.s = Solver(name='g4', bootstrap_with=cl)
        self.cross = crossing_triples(self.layers, h)
        self.top = tuple(self.layers[-1])
        self.h = h

    def bound(self, keep, trip):
        act = [self.sel[i] for i in keep]
        return not self.s.solve(assumptions=act + [-t for t in trip]) and not self.s.solve(assumptions=act + list(trip))

    def ok(self, keep, mode):
        if not self.bound(keep, self.top):
            return False
        if mode == 'top':
            return True
        if isinstance(mode, frozenset):          # a given set of crossing triples, each kept bound
            return all(self.bound(keep, t) for t in mode)
        if mode == 'crossings':
            return all(self.bound(keep, t) for _, t in self.cross)
        # joint: every reading below the top lies in some bound crossing triple
        covered = set()
        for _, t in self.cross:
            if not (set(t) <= covered) and self.bound(keep, t):
                covered |= set(t)
        need = {x for L in self.layers[1:-1] for x in L}
        return need <= covered


def run(mode, seed):
    h = 3
    laws, n = tower.stage(h)
    eight = json.load(open(PT / 'out/h3_eight_sets.json'))['sets']
    R = Reader(laws, h)
    rng = random.Random(seed)
    keep = set(range(len(laws)))
    held = {}
    for i, l in enumerate(laws):
        for x in l:
            held[x] = held.get(x, 0) + 1
    t0 = time.time(); stuck = []
    for E in rng.sample(eight, len(eight)):
        if not all(i in keep for i in E):
            continue
        done = False
        for i in rng.sample(list(E), len(E)):
            if any(held[x] == 1 for x in laws[i]):
                continue
            trial = keep - {i}
            if R.ok(sorted(trial), mode):
                keep = trial
                for x in laws[i]:
                    held[x] -= 1
                done = True
                break
        if not done:
            stuck.append(E)
    res = {'mode': mode, 'seed': seed, 'laws kept': len(keep), 'eight-law sets left whole': len(stuck),
           'seconds for removals': round(time.time() - t0, 1)}
    if stuck:
        return res, None
    # growth: the backward peel on the kept laws
    sub = sorted(keep)
    G = order2.Gate(laws)
    adj = {i: {j for j in sub if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in sub}
    P = list(sub); removed = []
    while len(P) > 1:
        progress = False
        for t in rng.sample(P, len(P)):
            rest = [i for i in P if i != t]
            if not (adj[t] & set(rest)):
                continue
            D = {x for i in rest for x in laws[i]}
            if set(laws[t]) <= D and G.implied(rest, t):
                continue
            if not peelorder.connected(rest, adj):
                continue
            P = rest; removed.append(t); progress = True
            break
        if not progress:
            break
    res['peel left'] = len(P)
    if len(P) > 1:
        # the remaining core: every law forced by the rest of the core?
        core_closed = all(G.implied([i for i in P if i != t], t) for t in P)
        res['core: each law forced by the rest of the core'] = core_closed
        return res, {'kept': sub, 'core': P}
    order = P + removed[::-1]
    # forward check with the fast gate restricted to the kept stage (absent laws = kept laws not yet born)
    keepset = set(sub); bad = []
    for k in range(1, len(order) + 1):
        pre = order[:k]; Ps = set(pre); D = {x for i in pre for x in laws[i]}
        absent = [t for t in sub if t not in Ps and set(laws[t]) <= D]
        if not G.ok(pre, absent):
            bad.append(k)
    seq, _ = tower.relabel(laws, order)
    res.update({'grown order found': True, 'illegal steps': tower.legal_steps(seq), 'prefixes failing the fast gate': len(bad)})
    ks = sorted(set(list(range(1, len(order) + 1, 25)) + [len(order)]))
    res['registered gate on sampled prefixes'] = sum(order2.registered([laws[i] for i in order[:k]]) for k in ks)
    res['sampled prefixes'] = len(ks)
    res['laws needed at the top'] = sum(not R.bound(sorted(keepset - {i}), R.top) for i in sub)
    return res, {'kept': sub, 'order': order}


if __name__ == '__main__':
    mode, seed = sys.argv[1], int(sys.argv[2])
    res, data = run(mode, seed)
    print(json.dumps(res), flush=True)
    json.dump({**res, **(data or {})}, open(HERE / ('out/third_%s_%d.json' % (mode, seed)), 'w'))
