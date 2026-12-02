"""forward.py: grow inside the 343-law height-3 tower stage and see which layers the grown stage keeps.
LEAN-THIRD-20261202-001.

Why forward.  Removing laws from the 343 cannot break a self-forcing set one law at a time: the laws left in the set
still force the removed one, so the smaller stage would force a relation it does not hold, and the gate refuses it.
(A first attempt, third2.py, tested the gate only against the kept laws and was caught by the registered gate on
sampled prefixes; its outputs are kept as that record and not used.)  So grow instead, as the rule does: from a founder
law, add laws of the 343 that share a pair with a placed law, each only if the stage stays faithful.  With the whole
343-law stage S faithful, a sub-collection P of S is faithful exactly when P forces no law of S outside P on
distinctions P holds (PAIR-TOWER's order2.py and its referee), so that is the gate here; sampled prefixes are rechecked
with the registered read_law_sat.  The candidates are tried in a seeded random order, or preferring laws whose lower
words complete a cover ('cover' key); growth stops when no candidate passes.
The grown stage is then read: all 81 distinctions held?  every one of the 49 first and 7 second crossing triples bound,
and the top (layered reading)?  every reading in a bound crossing triple (joint reading)?  laws needed at the top?
Usage: forward.py KEY SEED   KEY in random, cover"""
import sys, json, random, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import tower, order2, third


def grow(key, seed, laws, G):
    rng = random.Random(seed)
    words = list(itertools.product(range(7), repeat=3))
    n = len(laws)
    founder = rng.randrange(n)
    P = [founder]; Ps = {founder}
    pairs = set(itertools.combinations(sorted(laws[founder]), 2))
    D = set(laws[founder])
    pair_of = [set(itertools.combinations(sorted(l), 2)) for l in laws]
    rank = {i: rng.random() for i in range(n)}
    refused = set()
    while True:
        cands = [j for j in range(n) if j not in Ps and pair_of[j] & pairs]
        if key == 'cover':
            have = {}
            for i in P:
                have[words[i][:2]] = have.get(words[i][:2], 0) + 1
            cands.sort(key=lambda j: (-have.get(words[j][:2], 0), rank[j]))
        else:
            cands.sort(key=lambda j: rank[j])
        added = False
        for j in cands:
            P2 = P + [j]; D2 = D | set(laws[j])
            absent = [t for t in range(n) if t not in Ps and t != j and set(laws[t]) <= D2]
            if G.ok(P2, absent):
                P = P2; Ps.add(j); D = D2; pairs |= pair_of[j]; added = True
                break
        if not added:
            return P


if __name__ == '__main__':
    key, seed = sys.argv[1], int(sys.argv[2])
    laws, n = tower.stage(3)
    G = order2.Gate(laws)
    R = third.Reader(laws, 3)
    t0 = time.time()
    P = grow(key, seed, laws, G)
    D = {x for i in P for x in laws[i]}
    res = {'key': key, 'seed': seed, 'laws grown': len(P), 'distinctions held': len(D), 'seconds': round(time.time() - t0, 1)}
    res['top bound'] = R.bound(P, R.top)
    first = [t for li, t in R.cross if li == 1]; second = [t for li, t in R.cross if li == 2]
    res['first crossings bound'] = sum(R.bound(P, t) for t in first)
    res['second crossings bound'] = sum(R.bound(P, t) for t in second)
    res['joint reading'] = len(D) == 81 and R.ok(P, 'joint')
    res['layered reading'] = len(D) == 81 and R.ok(P, 'crossings')
    if res['top bound']:
        res['laws needed at the top'] = sum(not R.bound([j for j in P if j != i], R.top) for i in P)
    ks = sorted(set(list(range(1, len(P) + 1, max(1, len(P) // 12))) + [len(P)]))
    res['registered gate on sampled prefixes'] = '%d of %d' % (sum(order2.registered([laws[i] for i in P[:k]]) for k in ks), len(ks))
    seq, _ = tower.relabel(laws, P)
    res['illegal steps'] = len(tower.legal_steps(seq))
    print(json.dumps(res), flush=True)
    json.dump({**res, 'order': P}, open(HERE / ('out/forward_%s_%d.json' % (key, seed)), 'w'))
