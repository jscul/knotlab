"""Exact conditional relabeling probabilities and abstract clear-size thresholds."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from math import comb, prod


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def mask(values):
    result = 0
    for value in values:
        result |= 1 << value
    return result


def names(value):
    while value:
        bit = value & -value
        yield bit.bit_length()-1
        value ^= bit


def no_hit(available, measured, hidden):
    return Fraction(choose(available-measured, hidden), choose(available, hidden))


@lru_cache(maxsize=131072)
def tail_polynomial(missing):
    """Inclusion-exclusion coefficient by size of union of missing tails."""
    minimal = []
    for tail in sorted(set(missing), key=lambda bitset: (bitset.bit_count(), bitset)):
        if not any(smaller & tail == smaller for smaller in minimal):
            minimal.append(tail)
    if minimal and minimal[0] == 0:
        return ()
    terms = {0: 1}
    for tail in minimal:
        for union, sign in tuple(terms.items()):
            key = union | tail
            terms[key] = terms.get(key, 0) - sign
    by_size = Counter()
    for union, value in terms.items():
        by_size[union.bit_count()] += value
    return tuple(sorted((size, sign) for size,sign in by_size.items() if sign))


def no_tail(available, sampled, tails):
    total = choose(available, sampled)
    return Fraction(sum(sign * choose(available-size, sampled-size) for size,sign in tails), total)


@lru_cache(maxsize=32768)
def uniform_clear(total, measured, old_laws):
    if old_laws > total:
        return None
    if old_laws > total-measured:
        return 0.0
    return prod(1-measured/(total-i) for i in range(old_laws))


PREDICTORS = ('hidden_anywhere', 'cross_exclusive', 'cross_including_shared', 'nominated_direct',
              'all_knots_direct_uniform', 'all_knots_direct_conditioned')


@lru_cache(maxsize=131072)
def probability(width, knots, shape, model):
    e1,e2,s,h1,h2,shared,inside,t1,t2,minimum = shape
    union = e1+e2-s
    if width < minimum or width < union:
        return None
    if model == 'cross_exclusive':
        return float(no_hit(width-e1,e2-s,h1)*no_hit(width-e2,e1-s,h2))
    if model == 'cross_including_shared':
        return 0.0 if shared else probability(width,knots,shape,'cross_exclusive')
    if model == 'nominated_direct':
        return float(no_tail(width-e1,e2-s,t1)*no_tail(width-e2,e1-s,t2))
    if model == 'hidden_anywhere':
        # Generic unconditioned analog with the actual distinct outside-role counts.
        return float(no_hit(width,union,h1)*no_hit(width,union,h2))
    total, target = choose(width,3), choose(union,3)
    if model == 'all_knots_direct_conditioned':
        if inside:
            return 0.0
        own = choose(e1,3)+choose(e2,3)-choose(s,3)
        total -= own
        target -= own
    return uniform_clear(total,target,knots)


def basic(width, measured=20, hidden=16, *, replacement=False):
    if width < measured or (not replacement and width < hidden):
        return None
    return (1-measured/width)**hidden if replacement else float(no_hit(width,measured,hidden))


def first_clear_size(probability_at, target, smallest, limit=10**12):
    """Compare a monotone hypothetical probability to one absolute target."""
    def cleared(n):
        value = probability_at(n)
        return value is not None and value >= target
    if cleared(smallest):
        return smallest
    low, high = smallest, min(limit,2*smallest)
    while high < limit and not cleared(high):
        low, high = high, min(limit,2*high)
    if not cleared(high):
        return None
    while high-low > 1:
        mid = (high+low)//2
        if cleared(mid):
            high = mid
        else:
            low = mid
    return high


def calibrate():
    # The left part measures {0,1}; the right part's measured slot 0 remains the sole common original.
    n, left_e = 7, {0,1}
    left_h, left_t = {2,3}, ({2,4},{2,5})
    right_labels = tuple(range(1,n))
    good_x = good_d = trials = 0
    for encoding in permutations(right_labels):
        encode = dict(zip(right_labels, encoding, strict=True))
        right_e = {0,encode[1],encode[2]}
        if len(right_e&left_e)!=1:
            continue
        right_h = {encode[3],encode[4]}
        right_t = ({encode[3],encode[5]},{encode[3]})
        trials += 1
        good_x += not (left_h & right_e) and not (right_h & left_e)
        good_d += not any(t<=right_e for t in left_t) and not any(t<=left_e for t in right_t)
    x = no_hit(5,2,2)*no_hit(4,1,2)
    d = no_tail(5,2,tail_polynomial(tuple(map(mask,left_t))))*no_tail(4,1,tail_polynomial((mask((3,5)),mask((3,)))))
    if (Fraction(good_x,trials),Fraction(good_d,trials)) != (x,d):
        raise ValueError('Conditional relabeling formula disagrees with complete small enumeration')
    for replacement in (True,False):
        for p in (0.01,0.1,0.5):
            at = lambda n: basic(n,replacement=replacement)
            threshold = first_clear_size(at,p,20)
            if not at(threshold) >= p > at(threshold-1):
                raise ValueError('Incorrect discrete simple threshold')
    return {'relabelings':trials,'collision_clear':str(x),'nominated_direct_clear':str(d)}
