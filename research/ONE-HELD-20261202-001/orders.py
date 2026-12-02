"""orders.py: other orders, and the chance of one order, for growing the built strict tower under one-distinction
proposals.  ONE-HELD-20261202-001.

  random  the proof says every order of the stage's laws in which each shares a distinction with an earlier one is
          legal under the registered gate.  Check it on seeded random such orders at heights 2 and 3 (the fast gate,
          exact on parts of a faithful stage, on every prefix; the registered gate on every tenth).
  weight  a lower bound on the chance of the breadth-first order under one named weighting W_one(b), the product of
          each birth's chance as the next proposal (refused proposals in between only raise the true chance's
          ceiling; this is a lower bound for this one order, as PAIR-TOWER's order_weight.py).  W_one(b): pick a held
          distinction uniformly, then two more distinctions one after the other, each with probability b an old one
          uniformly from the distinctions held before the birth, otherwise the next new one.  The same is computed for
          T7's 49-law stage under the registered pair proposal, W_pair(b) (a variant of PAIR-TOWER's that also biases the first draw), for comparison.
Usage: orders.py random SEEDS | orders.py weight"""
import sys, json, random, math, itertools
from pathlib import Path
from fractions import Fraction
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001')); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import onedist, controls, order2
import takeup as tk
sys.argv = _argv


def random_order(laws, rng):
    sets = [set(l) for l in laws]
    order = [0]; held = set(laws[0]); rest = set(range(1, len(laws)))
    while rest:
        cands = [j for j in rest if sets[j] & held]
        j = rng.choice(sorted(cands))
        order.append(j); held |= sets[j]; rest.discard(j)
    return order


def check(laws, order, every):
    G = order2.Gate(laws); sets = [set(l) for l in laws]
    seq = onedist.relabel(laws, order)
    bad = []
    for k in range(2, len(order) + 1):
        P = order[:k]; Ps = set(P); D = set().union(*(sets[i] for i in P))
        if any(G.implied(P, t) for t in range(len(laws)) if t not in Ps and sets[t] <= D):
            bad.append(k)
    reg = [tk.registered(max(max(t) for t in seq[:k]) + 1, seq[:k]) for k in range(1, len(order) + 1, every)]
    return {'prefixes refused by the fast gate': bad, 'registered checks': len(reg), 'faithful': sum(reg),
            'illegal births (one held distinction)': onedist.legal(seq, 1)}


def chance_one(seq, b):
    """log10 of the product, over births, of the chance that the next proposal is exactly this knot under W_one(b)"""
    total = 0.0
    V = 3
    for t in seq[1:]:
        held = set(range(V))
        p = 0.0
        for x in t:
            if x not in held:
                continue
            others = [y for y in t if y != x]
            for first, second in (others, others[::-1]):
                q = 1.0; nxt = V
                for y in (first, second):
                    if y < V:
                        q *= b / V
                    elif y == nxt:
                        q *= (1 - b); nxt += 1
                    else:
                        q = 0.0
                p += q / V
        total += math.log10(p)
        V = max(V, max(t) + 1)
    return total


def chance_pair(seq, b):
    """W_pair(b): a pair held by some knot uniformly, the third old (uniform over held) w.p. b, else the next new"""
    total = 0.0; V = 3
    pairs = set(itertools.combinations(seq[0], 2))
    for t in seq[1:]:
        p = 0.0
        for pr in itertools.combinations(t, 2):
            if pr in pairs:
                z = [y for y in t if y not in pr][0]
                p += (1 / len(pairs)) * ((b / V) if z < V else ((1 - b) if z == V else 0.0))
        total += math.log10(p) if p > 0 else float('-inf')
        V = max(V, max(t) + 1); pairs |= set(itertools.combinations(t, 2))
    return total


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'random':
        seeds = int(sys.argv[2]); out = {}
        for h in (2, 3):
            laws, n = controls.stage(onedist.PATTERNS['P6'], h)
            rows = []
            for s in range(seeds):
                o = random_order(laws, random.Random(20261202 + s))
                rows.append(check(laws, o, 1 if h == 2 else 10))
            out[f'height {h}'] = {'orders': seeds, 'orders with a refused prefix': sum(bool(r['prefixes refused by the fast gate']) for r in rows),
                                  'registered checks': sum(r['registered checks'] for r in rows),
                                  'of which faithful': sum(r['faithful'] for r in rows),
                                  'orders with an illegal birth': sum(bool(r['illegal births (one held distinction)']) for r in rows)}
        print(json.dumps(out, indent=1)); json.dump(out, open(HERE / 'out/orders_random.json', 'w'), indent=1)
    else:
        out = {}
        for h in (1, 2, 3):
            laws, n = controls.stage(onedist.PATTERNS['P6'], h)
            seq = onedist.relabel(laws, onedist.bfs_order(laws, 1))
            out[f'P6 height {h}, one held distinction, W_one(b), log10'] = {str(b): round(chance_one(seq, b), 2) for b in (0.3, 0.6, 0.9)}
        laws, n = controls.stage(onedist.PATTERNS['T7'], 2)
        seq = onedist.relabel(laws, onedist.bfs_order(laws, 2))
        out['T7 height 2, held pair, W_pair(b), log10 (this breadth-first order)'] = {str(b): round(chance_pair(seq, b), 2) for b in (0.3, 0.6, 0.9)}
        print(json.dumps(out, indent=1)); json.dump(out, open(HERE / 'out/orders_weight.json', 'w'), indent=1)
