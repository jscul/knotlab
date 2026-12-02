"""relabel.py: the tower with each cover relabelled per upper law (the advisor's suggestion), at heights 2 and 3.
LEAN-THIRD-20261202-001.

In the substitution tower every cover through a block uses the block's members the same way, which lines up pairs of
distinctions in every group and makes the eight-law self-forcing sets.  Here a law is still a word (L1, ..., Lh) of T7
laws, but the member a cover uses in a block is relabelled by a permutation chosen per (parent word, group): at level k
the digit is perm[(L1..L_{k-1}), g](slot of L_k in group g).  Each cover is still a copy of T7 on its three blocks, so
every crossing triple is bound by its own cover and the top by T7; what changes is which members different covers
share.  Seeded random permutations; seed 0 is the plain tower.
For each stage: distinct laws, whole stage faithful (registered gate), laws forced by the rest, the largest self-forcing
subset (empty means no set of laws in which all but one force the last), growth (PAIR-TOWER's backward peel), the
bindings, and laws needed at the top (the strict reading asks all, with the crossings alone binding the top).
Usage: relabel.py H FIRST_SEED COUNT"""
import sys, json, random, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import tower, order2, third, peelorder

PERMS = list(itertools.permutations(range(3)))


def stage(h, seed):
    rng = random.Random(seed)
    perm = {}
    def p(prefix, g):
        if seed == 0 or not prefix:          # the top level is not relabelled (that is only a renaming of blocks)
            return PERMS[0]
        if (prefix, g) not in perm:
            perm[prefix, g] = rng.choice(PERMS)
        return perm[prefix, g]
    side = 3 ** h
    laws = []
    for word in itertools.product(range(7), repeat=h):
        law = []
        for g in range(3):
            idx = 0
            for k, li in enumerate(word):
                slot = tower.T7[li][g] - 3 * g
                idx = 3 * idx + p(word[:k], g)[slot]
            law.append(g * side + idx)
        laws.append(tuple(law))
    return laws, 3 * side


def largest_closed(G, S):
    S = list(S)
    changed = True
    while changed:
        changed = False
        for t in list(S):
            rest = [i for i in S if i != t]
            if not G.implied(rest, t):
                S = rest; changed = True
    return S


def assess(h, seed):
    laws, n = stage(h, seed)
    out = {'height': h, 'seed': seed, 'laws': len(laws), 'distinct laws': len(set(laws))}
    if len(set(laws)) < len(laws):
        return out
    out['whole stage faithful (registered)'] = order2.registered(laws)
    G = order2.Gate(laws)
    allk = list(range(len(laws)))
    out['laws forced by the rest'] = sum(G.implied([i for i in allk if i != t], t) for t in allk)
    C = largest_closed(G, allk)
    out['largest self-forcing subset'] = len(C)
    R = third.Reader(laws, h)
    out['top bound'] = R.bound(allk, R.top)
    out['crossings bound'] = '%d of %d' % (sum(R.bound(allk, t) for _, t in R.cross), len(R.cross))
    out['laws needed at the top'] = sum(not R.bound([i for i in allk if i != t], R.top) for t in allk)
    adj = {i: {j for j in allk if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in allk}
    out['connected by shared pairs'] = peelorder.connected(allk, adj)
    if out['whole stage faithful (registered)'] and not C and out['connected by shared pairs']:
        rng = random.Random(seed)
        P = list(allk); removed = []
        while len(P) > 1:
            prog = False
            for t in rng.sample(P, len(P)):
                rest = [i for i in P if i != t]
                if not (adj[t] & set(rest)) or not peelorder.connected(rest, adj):
                    continue
                D = {x for i in rest for x in laws[i]}
                if set(laws[t]) <= D and G.implied(rest, t):
                    continue
                P = rest; removed.append(t); prog = True
                break
            if not prog:
                break
        out['grown order found'] = len(P) == 1
        if len(P) == 1:
            order = P + removed[::-1]
            seq, _ = tower.relabel(laws, order)
            out['illegal steps'] = len(tower.legal_steps(seq))
            ks = sorted(set(list(range(1, len(order) + 1, max(1, len(order) // 15))) + [len(order)]))
            out['registered gate on sampled prefixes'] = '%d of %d' % (sum(order2.registered([laws[i] for i in order[:k]]) for k in ks), len(ks))
            out['order'] = order
    return out


if __name__ == '__main__':
    h, first, count = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    res = []
    for seed in range(first, first + count):
        t0 = time.time(); r = assess(h, seed); r['seconds'] = round(time.time() - t0, 1)
        res.append(r)
        print(json.dumps({k: v for k, v in r.items() if k != 'order'}), flush=True)
        json.dump(res, open(HERE / ('out/relabel_h%d_%d.json' % (h, first)), 'w'))
