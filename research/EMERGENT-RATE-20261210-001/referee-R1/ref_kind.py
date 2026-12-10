"""Referee R1: the five-name kind's bits from its four-name parts, in support and in statistics (own code).
Support: 5 - log2|words| when every four-name projection is full. Statistics: the uniform weight on the 24 words
against the maximum-entropy weight with the same four-name marginals. On five binary names the weights with fixed
four-name marginals form the line p + t*chi (chi the five-name parity), so the maximum is found on that line."""
from itertools import product, combinations
from math import log2

def missing(cls, w):
    a, b, x, y, z = w
    p = x ^ y ^ z
    if cls == 'eq_same': return a == b and p != a
    if cls == 'eq_opp': return a == b and p == a
    if cls == 'neq': return a != b and p != a

def H(ps):
    return -sum(p * log2(p) for p in ps if p > 0)

for cls in ('eq_same', 'eq_opp', 'neq'):
    W = [w for w in product((0, 1), repeat=5) if not missing(cls, w)]
    full4 = all(len({tuple(w[i] for i in T) for w in W}) == 16 for T in combinations(range(5), 4))
    full3 = all(len({tuple(w[i] for i in T) for w in W}) == 8 for T in combinations(range(5), 3))
    miss = [w for w in product((0, 1), repeat=5) if missing(cls, w)]
    par = sorted(sum(w) % 2 for w in miss)
    # line p + t*chi, chi(w) = (-1)^{sum w}; feasible t range
    p = {w: (1 / 24 if w in W else 0.0) for w in product((0, 1), repeat=5)}
    chi = {w: (-1) ** sum(w) for w in p}
    lo = max([-p[w] / chi[w] for w in p if chi[w] > 0] + [-1])
    hi = min([p[w] / -chi[w] for w in p if chi[w] < 0] + [1])
    best = max((H([p[w] + t * chi[w] for w in p]), t) for t in [lo + (hi - lo) * i / 2000 for i in range(2001)]) if hi > lo else (H(p.values()), 0)
    print(cls, 'words', len(W), 'flip-closed', all(tuple(1 - c for c in w) in set(W) for w in W),
          'all 3-parts full', full3, 'all 4-parts full', full4,
          'support bits', round(5 - log2(len(W)), 6), 'missing-word parities', par,
          'feasible t range', (round(lo, 6), round(hi, 6)), 'statistical bits', round(best[0] - log2(24), 6))
# the not-all-equal three-name knot for comparison
W = [w for w in product((0, 1), repeat=3) if len(set(w)) > 1]
print('NAE triple support bits', round(3 - log2(6), 6), 'missing parities', sorted(sum(w) % 2 for w in [(0,0,0),(1,1,1)]))
