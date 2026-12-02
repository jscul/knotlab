"""order2.py: a legal, faithful birth order for the height-H tower stage, with an exact fast form of the gate.
PAIR-TOWER-20261202-001.

The fast gate.  Let S be the whole stage, faithful under the registered gate (checked).  For a sub-collection P of S:
  - every allowed state of S restricted to P's distinctions is allowed by P, so P has no frozen distinction and no tie
    (S has none) and every pair of P's distinctions is free;
  - a triple t of P's distinctions that is no law of S takes all eight words already under S, so under P too;
  - a law t of S absent from P takes the six unequal words under P, and 000 (hence 111, by complement) exactly when P
    does not imply t.
So P is faithful exactly when no law of S outside P, with all three distinctions in P, is implied by P.  `fast_gate`
tests that with assumptions on one SAT instance; `check` compares it with the registered `read_law_sat` on prefixes.

The search: depth-first over birth orders from law 0, each birth a law sharing a pair with a placed law (the pair
rule), candidates tried in a stated order (a seed), keeping only prefixes that pass the fast gate; a step budget caps it.
Usage: order2.py H SEED [BUDGET]"""
import sys, json, random, itertools, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tower, knots_alone as ka
sys.setrecursionlimit(100000)


class Gate:
    def __init__(self, laws):
        self.laws = laws
        self.sel = [1000 + i for i in range(len(laws))]
        cl = []
        for s_, l in zip(self.sel, laws):
            cl.append([-s_] + [x + 1 for x in l]); cl.append([-s_] + [-(x + 1) for x in l])
        self.s = Solver(name='g4', bootstrap_with=cl)
        self.calls = 0

    def implied(self, placed, t):
        """does the set `placed` (indices) imply law t (exclude 000 on t's places)?"""
        self.calls += 1
        return not self.s.solve(assumptions=[self.sel[i] for i in placed] + [-(x + 1) for x in self.laws[t]])

    def ok(self, placed, absent_inside):
        return not any(self.implied(placed, t) for t in absent_inside)


def registered(laws_sub):
    names = {}
    for l in laws_sub:
        for x in l:
            names.setdefault(x, len(names))
    T = sorted(tuple(sorted(names[x] for x in l)) for l in laws_sub)
    return bool(ka.read_law_sat(len(names), T, ka.LAWS['NAE']).get('faithful'))


def search(h, seed, budget):
    laws, n = tower.stage(h)
    G = Gate(laws)
    rng = random.Random(seed)
    rank = {i: rng.random() for i in range(len(laws))}
    pairs_of = [set(itertools.combinations(sorted(l), 2)) for l in laws]
    placed = [0]; placed_set = {0}
    pairs = set(pairs_of[0]); dist = set(laws[0])
    steps = [0]; best = [1]
    def absent_inside(dist_):
        return [t for t in range(len(laws)) if t not in placed_set and set(laws[t]) <= dist_]
    def rec():
        steps[0] += 1
        if steps[0] > budget:
            return False
        best[0] = max(best[0], len(placed))
        if len(placed) == len(laws):
            return True
        cands = sorted((j for j in range(len(laws)) if j not in placed_set and pairs_of[j] & pairs), key=lambda j: rank[j])
        for j in cands:
            d2 = dist | set(laws[j])
            placed.append(j); placed_set.add(j)
            if G.ok(placed, absent_inside(d2)):
                saved = (set(pairs), set(dist))
                pairs.update(pairs_of[j]); dist.update(laws[j])
                if rec():
                    return True
                pairs.clear(); pairs.update(saved[0]); dist.clear(); dist.update(saved[1])
            placed.pop(); placed_set.discard(j)
            if steps[0] > budget:
                return False
        return False
    t0 = time.time()
    found = rec()
    return {'height': h, 'seed': seed, 'found': found, 'placed at best': best[0], 'of': len(laws), 'search steps': steps[0],
            'gate SAT calls': G.calls, 'seconds': round(time.time() - t0, 1), 'order': list(placed) if found else None}


def check(h, order, every):
    """the registered gate on prefixes of the order (every `every`-th and the last), as a cross-check of the fast gate"""
    laws, n = tower.stage(h)
    ks = sorted(set(list(range(1, len(order) + 1, every)) + [len(order)]))
    return {k: registered([laws[i] for i in order[:k]]) for k in ks}


if __name__ == '__main__':
    h, seed = int(sys.argv[1]), int(sys.argv[2])
    budget = int(sys.argv[3]) if len(sys.argv) > 3 else 200000
    laws, n = tower.stage(h)
    out = {'whole stage faithful (registered)': registered(laws)}
    res = search(h, seed, budget)
    out.update({k: v for k, v in res.items() if k != 'order'})
    if res['found']:
        seq, _ = tower.relabel(laws, res['order'])
        out['illegal steps'] = tower.legal_steps(seq)
        out['registered gate on prefixes (cross-check)'] = check(h, res['order'], 1 if h <= 2 else 25)
    print(json.dumps(out), flush=True)
    json.dump({**out, 'order': res['order']}, open(HERE / ('out/order2_h%d_%d.json' % (h, seed)), 'w'))
