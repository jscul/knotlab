"""What the one-sided menus refuse, on replayed tapes: for each state, the names with no partner (their knot's living
count and its number of blocks), and the illegal knot pairs among knots whose names do have partners."""
import sys, os, json
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow_r2 import Growth, blocks_of
import random
for W in [(0, 1, 3, 5, 7), (0, 2, 4, 6, 7), (0, 1, 3, 5, 7, 8)]:
    nop = Counter(); illegal_elig = 0; pairs_elig = 0; states = 0; min_living = Counter()
    for seed in (1, 2, 3, 4):
        rng = random.Random(seed)
        g = Growth(W)
        for k in range(1, 101 if W != (0, 1, 3, 5, 7, 8) else 41):
            legal = g.legal_knot_pairs()
            part = g.name_menu(legal)
            names = g.names()
            if g.links:
                bl, cut, cnt = blocks_of(g.R, g.links)
            else:
                cnt = {0: 0}
            for z in names:
                if not part[z]:
                    kz = g.issuer[z]
                    nop[(len(g.living[kz]), cnt[kz])] += 1
            # illegal pairs among names that have partners
            el = [z for z in names if part[z]]
            ek = sorted({g.issuer[z] for z in el})
            for i, a in enumerate(ek):
                for b in ek[i:]:
                    if a == b and len([z for z in g.living[a] if part[z]]) < 2:
                        continue
                    pairs_elig += 1
                    illegal_elig += (a, b) not in legal
            states += 1
            min_living[min(len(L) for L in g.living.values())] += 1
            elig = el
            x = rng.choice(elig); y = rng.choice(part[x])
            newA, fresh, a, b = g.pay(x, y)
            g.commit(newA, fresh, x, y, a, b)
    print(json.dumps(dict(W=W, states=states,
                          no_partner_names_by_knot_living_count_and_blocks={f'{l} living, {c} blocks': n for (l, c), n in sorted(nop.items())},
                          illegal_knot_pairs_among_knots_with_partners=f'{illegal_elig}/{pairs_elig}',
                          fewest_living_names_in_any_knot=dict(sorted(min_living.items())))), flush=True)
