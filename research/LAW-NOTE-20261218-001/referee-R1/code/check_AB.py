import numpy as np, time, itertools, sys
sys.path.insert(0, '.')
from tensor_law import State, run
W0 = frozenset({0, 1, 3, 5, 7, 8})
A = [(1, 2), (3, 4), (5, 6), (7, 9), (8, 15)]
B = [(1, 2), (3, 4), (5, 6), (7, 15), (8, 9)]
rules = [frozenset(k for k in range(9) if s >> k & 1) for s in range(1, 511)]
knots = [W for W in rules if all(k in W or k+1 in W for k in range(8))]
print('rules', len(rules), 'knot rules', len(knots))
t0 = time.time()
sep = []; counts = {}
for W in knots:
    sa = run(W, A); ca, ma = sa.canon(), sa.missing_count(); del sa
    sb = run(W, B); cb, mb = sb.canon(), sb.missing_count(); del sb
    counts[tuple(sorted(W))] = (ma, mb)
    if ca != cb: sep.append(tuple(sorted(W)))
print('separating rules', sep, f'{time.time()-t0:.0f}s')
for W in [W0] + [frozenset(s) for s in sep]:
    print(sorted(W), counts[tuple(sorted(W))])

def a1_check(W):
    s = run(W, A)
    T5names = s.names
    s.birth(10, 11)
    rest = s.rest
    G = s.G
    def may_meet(x, y):
        ax, ay = rest.index(x), rest.index(y)
        for g in G:
            miss = ~g
            fl = np.flip(np.flip(miss, ax), ay)
            if np.any(miss & fl): return True
        return False
    # swap knots 4 and 5's names (27..32 <-> 33..38) in the post-birth table: G_w over rest names, fresh untouched
    perm = [rest.index(x + 6 if 27 <= x <= 32 else x - 6 if 33 <= x <= 38 else x) for x in rest]
    fixed = all(np.array_equal(np.transpose(g, perm), g) for g in G)
    return fixed, may_meet(12, 27), may_meet(12, 33)
for W in [W0, frozenset({0,2,4,6,7}), frozenset({1,2,4,6,8}), frozenset({0,1,3,5,7})]:
    print('A+(10,11)', sorted(W), 'swap-fixed, (12,27), (12,33):', a1_check(W), flush=True)
