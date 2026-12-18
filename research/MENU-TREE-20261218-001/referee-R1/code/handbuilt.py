"""A hand-built history whose contradiction needs a knot step: the seed ends spent in three even blocks, two of them
double links to knots that later force a one into them; the seed then receives two zeros and its table has no row."""
import sys, json
sys.path.insert(0, '.')
sys.path.insert(0, '../../bench')
from reflib import *
from menu_tree import propagation_rule, local_nonempty
kp = [(0, 0), (0, 0), (0, 0), (0, 0), (3, 4),
      (1, 1), (1, 6), (1, 7), (1, 8), (1, 9),
      (2, 2), (2, 11), (2, 12), (2, 13), (2, 14)]
for K in range(1, len(kp) + 1):
    lv, lk = knot_net(kp[:K]); T = Tree(lv, lk)
    ec = exact_count(T); cons, dom, info = gac(T); okr, rnd = rounds_to_decide(T)
    sp = propagation_rule(lv, [(u, w, None) for u, w in lk]); sl = local_nonempty(lv, [(u, w, None) for u, w in lk])
    print(K, kp[K - 1], 'sat', ec > 0, 'gac', cons, 'study prop', sp, 'study local', sl, 'rounds', rnd, 'relays', info['knot_relays'],
          'empty', info['empty_table'])
# the same history in the law, with the smallest living names of each knot
h = law.seed(); pairs = []
for K, (a, b) in enumerate(kp, 1):
    by = {}
    for x in sorted(law.labels(h)):
        by.setdefault(law.issue(x), []).append(x)
    x = by[a][0]; y = by[b][1] if a == b else by[b][0]
    adj = law.menu(h)[0]
    nxt = law.pay(h, x, y, first(K))
    print('law step', K, (x, y), 'menu legal', bool(adj[x] >> y & 1), 'pay nonempty', bool(nxt))
    if not nxt:
        break
    h = nxt; pairs.append((x, y))
# the simpler rules on the illegal 14th payment
sys.argv = ['x', '0', '0', '0']
from deep_search import one_step_rule
for K in (13, 14):
    lv, lk = knot_net(kp[:K]); T = Tree(lv, lk)
    print('step', K, 'advisor rules (3, 4):', advisor_rules(T), 'one-step rule (empty table or block all forced):', one_step_rule(T))
    for v in range(T.R):
        if T.living[v] <= 2:
            print('   knot', v, 'living', T.living[v], 'blocks (size, m):', [(len(T.blocks[T.inc[i][1]]), T.inc[i][2]) for i in T.kinc[v]],
                  'table rows', sorted(ktable(T.living[v], T.mask[v])))
# law count = sum-product count on every legal prefix
h = law.seed()
for K, (x, y) in enumerate(pairs, 1):
    h = law.pay(h, x, y, first(K))
    lv, lk = net(pairs[:K]); T = Tree(lv, lk)
    assert law_count(h) == exact_count(T)
print('law count equals the local-table count on all', len(pairs), 'legal prefixes')
