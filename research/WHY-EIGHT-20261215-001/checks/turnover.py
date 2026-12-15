"""Exact anonymous payment probabilities, with live ages used only to test E."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from math import comb, log2
import json
import sys
from time import perf_counter


def norm(items):
    return tuple(sorted(items))


def act(part, i, j):
    # Two distinct groups of equal size must still be treated separately.
    residual, released = [], []
    for k, (old,g) in enumerate(part):
        spent = int(k==i) + int(k==j)
        r = g - spent
        if spent and r == 2:
            released.append(((old,2),))
        elif r:
            residual.append((old,r))
    residual.append((0,6))
    return norm(residual), released


def kernel(state):
    total = sum(g for p in state for old, g in p)
    for p, freq in Counter(state).items():
        s = sum(g for _, g in p)
        base = Q(2 * freq, total * (s - 1))
        others = list(state)
        others.remove(p)
        for i, j in combinations_with_replacement(range(len(p)), 2):
            x, y = p[i], p[j]
            weight = comb(x[1], 2) if i == j else x[1] * y[1]
            if not weight:
                continue
            main, split = act(p, i, j)
            yield (norm(others + [main] + split), x[0]+y[0],
                   sum(g for _, g in main), weight * base)


def diagnostic(state):
    # Integrate the first payment, then count all 15 fresh-fresh pairs.
    total = sum(g for p in state for _, g in p)
    terms = list(kernel(state))
    assert sum(p for _, _, _, p in terms) == 1
    return sum(p * Q(30, (total+4)*(s-1)) for _, _, s, p in terms)


def evolve(opening, gap):
    start = (norm((1,g) for g in opening),)
    dist = {start: Q(1)}
    sizes = []
    for j in range(gap):
        after = defaultdict(Q)
        for state, mass in dist.items():
            old = sum(g * a for p in state for a, g in p)
            weight = Q(0)
            for new, paid, s, p in kernel(state):
                weight += p
                if old - paid <= 2*(gap-1-j):
                    after[new] += mass * p
            assert weight == 1
        sizes.append(len(after))
        dist = after
    assert all(not a for state in dist for part in state for a, g in part)
    pe = sum(dist.values(), Q())
    joint = sum(p*diagnostic(state) for state, p in dist.items())
    return pe, joint, sizes


def entropy(p):
    return -sum(float(q)*log2(float(q)) for q in (p, 1-p) if q)


def compare(gap):
    x, y = (4,6,6), (5,5,6)
    a, b = Q(5,11), Q(6,11)
    pa, ja, ca = evolve(x,gap)
    pb, jb, cb = evolve(y,gap)
    assert pa and pb and ja*pb != jb*pa
    share = a*pa/(a*pa+b*pb)
    mixed = (a*ja+b*jb)/(a*pa+b*pb)
    info = entropy(mixed)-float(share)*entropy(ja/pa)-float(1-share)*entropy(jb/pb)
    return dict(m=2+gap, states=[ca,cb], p_E=[str(pa),str(pb)],
                p_A_given_E=str(share), p_D_given_E=[str(ja/pa),str(jb/pb)],
                difference=str(ja/pa-jb/pb), bits_approx=info)


if __name__ == '__main__':
    start = perf_counter()
    seed = (((0,8),),)
    dist = {seed: Q(1)}
    for _ in range(2):
        after = defaultdict(Q)
        for state, mass in dist.items():
            for new, _, _, p in kernel(state):
                after[new] += mass*p
        dist = after
    assert dist == {(((0,4),(0,6),(0,6)),):Q(5,11),
                    (((0,5),(0,5),(0,6)),):Q(6,11)}
    # A cross of triples makes two pairs. A double in a triple leaves one.
    t = (((0,3),(0,3)),)
    assert {s for _,_,s,p in kernel(t)} == {6,10}
    checks = [compare(int(g)) for g in sys.argv[1:]]
    print(json.dumps(checks, indent=2))
    print('seconds', perf_counter()-start, file=sys.stderr)
