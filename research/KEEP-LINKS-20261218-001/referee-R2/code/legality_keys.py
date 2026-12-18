"""Is legality in the grown states a function of local block data?  For every pair of knots with living names (same
knot included), key = (living counts, block counts of each knot, whether they share a block, whether linked).
A key is 'mixed' when pairs with that key are legal in some states and illegal in others.  Replayed tapes 1-4."""
import sys, os, json, random
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow_r2 import Growth, blocks_of
for W, P in [((0, 2, 4, 6, 7), 100), ((0, 1, 3, 5, 7), 100), ((0, 1, 3, 5, 7, 8), 40)]:
    seen = defaultdict(lambda: [0, 0]); seen_nolink = defaultdict(lambda: [0, 0])
    for seed in (1, 2, 3, 4):
        rng = random.Random(seed)
        g = Growth(W)
        for k in range(1, P + 1):
            legal = g.legal_knot_pairs()
            if g.links:
                bl, cut, cnt = blocks_of(g.R, g.links)
            else:
                bl, cnt = [], {0: 0}
            linkset = {tuple(sorted(e)) for e in g.links}
            knots = sorted(a for a, L in g.living.items() if L)
            for i, a in enumerate(knots):
                for b in knots[i:]:
                    if a == b and len(g.living[a]) < 2:
                        continue
                    share = a == b or any(a in B and b in B for B in bl)
                    linked = (a, b) in linkset
                    ka, kb = (len(g.living[a]), cnt[a]), (len(g.living[b]), cnt[b])
                    base = (a == b,) + tuple(sorted([ka, kb])) + (share,)
                    lg = (a, b) in legal
                    seen[base + (linked,)][lg] += 1
                    seen_nolink[base][lg] += 1
            part = g.name_menu(legal)
            el = [z for z in g.names() if part[z]]
            x = rng.choice(el); y = rng.choice(part[x])
            newA, fresh, a, b = g.pay(x, y)
            g.commit(newA, fresh, x, y, a, b)
    mixed = {str(k): v for k, v in seen.items() if v[0] and v[1]}
    mixed_nl = {str(k): v for k, v in seen_nolink.items() if v[0] and v[1]}
    tot_ill = sum(v[0] for v in seen.values())
    print(json.dumps(dict(W=W, keys=len(seen), illegal_pairs=tot_ill, legal_pairs=sum(v[1] for v in seen.values()),
                          mixed_keys_with_linked=len(mixed), illegal_in_mixed_keys=sum(v[0] for v in mixed.values()),
                          mixed_keys_without_linked=len(mixed_nl),
                          illegal_in_mixed_keys_without_linked=sum(v[0] for v in mixed_nl.values()),
                          mixed_keys_sharing_a_block={k: v for k, v in mixed.items() if k.endswith("True, False)") or k.endswith("True, True)")})), flush=True)
