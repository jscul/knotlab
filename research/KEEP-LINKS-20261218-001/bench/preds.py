"""Predictions 1, 2, 4 and 5."""
import sys, os, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scan import State, ALL_W, W0, is_knot_rule, law_state, canon_missing

knots = [W for W in ALL_W if is_knot_rule(W)]
seed = State([8], [])
p1 = sum(1 for W in knots if seed.legal(seed.missing(W))[0][0])
one = State([6, 6], [(0, 1), (0, 1)])
p2 = [W for W in knots if one.missing(W).any()]
def two_apart(W):
    M = [k for k in range(9) if k not in W]
    return any(b - a == 2 for a in M for b in M)
p2_rule = all(one.missing(W).any() == two_apart(W) for W in knots)
print(json.dumps(dict(knot_rules=len(knots), with_legal_pair_at_seed=p1, nonempty_after_one_payment=len(p2),
                      rule_two_apart_matches=p2_rule)))
d3 = law_state([(3, 6), (2, 12), (18, 4)]); d4 = law_state([(4, 2), (10, 11), (1, 16)])
print('draw 3 links', sorted(tuple(sorted(l)) for l in d3.links), 'living', d3.living)
print('draw 4 links', sorted(tuple(sorted(l)) for l in d4.links), 'living', d4.living)
# relabel draw 4 to links 01 01 02 02 13 23: find a knot permutation
target = sorted([(0, 1), (0, 1), (0, 2), (0, 2), (1, 3), (2, 3)])
for perm in itertools.permutations(range(4)):
    if sorted(tuple(sorted((perm[a], perm[b]))) for a, b in d4.links) == target:
        P = perm; break
D4 = sorted(tuple(d[P.index(i)] for i in range(4)) for d in d4.D)
print('draw 4 relabelled by', P, ': d0+d3 == d1+d2 always:', all(d[0] + d[3] == d[1] + d[2] for d in D4),
      '| contains (2,0,2,0):', (2, 0, 2, 0) in D4)
print('draw 3 contains (1,0,0,1):', (1, 0, 0, 1) in d3.D, '| contains (2,0,2,0):', (2, 0, 2, 0) in d3.D)
named = {'{1}': frozenset({1}), '{2}': frozenset({2}), '{4}': frozenset({4}), 'odd': frozenset({1, 3, 5, 7}),
         'even': frozenset({0, 2, 4, 6, 8}), 'W0': W0}
for k, W in named.items():
    a, b = canon_missing(d3, d3.missing(W)), canon_missing(d4, d4.missing(W))
    print('rule', k, 'separates draws 3 and 4:', a != b, '| missing words', d3.words_missing(d3.missing(W)), d4.words_missing(d4.missing(W)))
