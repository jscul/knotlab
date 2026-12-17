"""The 24-name state (1,2),(3,4),(5,6),(7,9): crossing rank-two divisions with no block of four rules.
Lists every rank-two division beyond single names (as unions of whole rule groups), its rank exactly, and the
pairings on one name from each of the four groups {8}, rule 1, rule 4, rules 2+3."""
import itertools, json
import numpy as np
from rlib import replay, living, bitmap, law_net, law
from divs import full_table, bareiss_rank
from divs_sym import fast_dedupe
pairs = [(1, 2), (3, 4), (5, 6), (7, 9)]
h = replay(pairs); names = living(h); n = len(names); bm = bitmap(h, names)
net = law_net(pairs, h)
print('blocks', [(B['rules'], [net.links[e][2] for e in B['links']]) for B in net.blocks])
print('exposed', net.exposed)
print('incidences (rule, block, m)', net.inc)
groups = {v: [names.index(x) for x in net.exposed[v]] for v in range(net.R)}
full = (1 << n) - 1
out = []
for r in range(1, net.R):
    for G in itertools.combinations(range(net.R), r):
        D = sum(1 << k for v in G for k in groups[v])
        if D >> (n - 1) & 1:
            continue
        rk = bareiss_rank(fast_dedupe(full_table(bm, n, D)), 5)
        out.append((G, rk))
print('unions of whole rule groups (side without the last name) and their rank:')
for G, rk in out:
    print('   rules', G, 'rank', rk)
