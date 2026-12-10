"""Stream template: does each product imply the next (one-colour states nested), and does any product imply t back?"""
import numpy as np
from itertools import combinations
from chain2 import build, all_states
X = [(0, 2, 5), (0, 5, 6), (1, 5, 7), (2, 4, 7), (3, 6, 7)]
L = 6; b = 4; n = b * L
K = build([], X, b, L); S = all_states(K, n)
S = S.astype(np.int64)
def mono(t):
    x = (S >> t[0]) & 1; y = (S >> t[1]) & 1; z = (S >> t[2]) & 1
    return (x == y) & (y == z)
t = (0, 2, 3)
prods = [(2 + 4 * i, 4 + 4 * i, 9 + 4 * i) for i in range(L - 2)]
mt = mono(t)
ms = [mono(p) for p in prods]
print('states', len(S), 'mono(t)', int(mt.sum()), 'mono(products)', [int(m.sum()) for m in ms])
print('p0 within t', bool((ms[0] <= mt).all()))
for i in range(len(prods) - 1):
    print(f'p{i+1} within p{i}', bool((ms[i + 1] <= ms[i]).all()), f'p{i} within p{i+1}', bool((ms[i] <= ms[i + 1]).all()))
print('t within p0', bool((mt <= ms[0]).all()))
