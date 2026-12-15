"""Count all five different-group payments from four whole mixed sixes."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, prod


def enumerate_words(start_sixes=4, height=5):
    # A group carries its size and, at the sole allowed loss, its role.
    # The surviving payer is marked 1, the group issued there is marked 2.
    states = Counter({(tuple([(6, 0)] * start_sixes), 0): 1})
    for rank in range(1, height + 1):
        following = Counter()
        for (groups, previous_loss), count in states.items():
            for i, j in combinations(range(len(groups)), 2):
                left, right = groups[i], groups[j]
                loss_count = (left[0] == 3) + (right[0] == 3)
                if loss_count == 2 or (previous_loss and loss_count):
                    continue
                updated = [g for a, g in enumerate(groups) if a != i and a != j]
                for size, role in (left, right):
                    if size > 3:
                        updated.append((size - 1, 1 if loss_count else role))
                updated.append((6, 2 if loss_count else 0))
                key = tuple(sorted(updated)), rank if loss_count else previous_loss
                following[key] += count * left[0] * right[0]
        states = following
    return states


def score(states, require_intact_issue):
    result = Counter()
    for (groups, loss), count in states.items():
        triples = [role for size, role in groups if size == 3]
        if triples != [1] or not loss:
            continue
        if require_intact_issue and (6, 2) not in groups:
            continue
        key = tuple(sum(size == j for size, _ in groups) for j in (3, 4, 5, 6))
        result[key, loss] += count
    return result


def extra_doubles(m):
    """The only other possible schedule has three AB, one AY, one CC."""
    total = 0
    for double_at, single_at in permutations(range(4), 2):
        schedule = [('a', 'b')] * 5
        schedule[double_at] = ('c', 'c')
        schedule[single_at] = ('a', 'y')
        roles = 'abcy'
        first = [next(i for i, pair in enumerate(schedule) if role in pair) for role in roles]
        for issuers in product(*(range(m + j) for j in first)):
            if len(set(issuers)) != 4 or m + double_at not in issuers:
                continue
            ids = dict(zip(roles, issuers))
            sizes = [6] * m
            ways = 1
            for one, two in schedule:
                i, j = ids[one], ids[two]
                ways *= comb(sizes[i], 2) if i == j else sizes[i] * sizes[j]
                sizes[i] -= 1
                sizes[j] -= 1
                sizes.append(6)
            total += ways
    return total


def mass(count, loss, start_sixes=4, height=5):
    initial = 6 * start_sixes
    return count * prod(
        Fraction(2, (initial + 4 * j) * (initial + 4 * j - 2 * (j >= loss) - 1))
        for j in range(height)
    )


def earlier_probability(a, b, ca=5, cb=5):
    # At least a of the first a+b-1 rows must belong to the first family.
    m = a + b - 1
    return Fraction(sum(comb(ca, i) * comb(cb, m - i)
                        for i in range(a, min(ca, m) + 1) if m - i <= cb), comb(ca + cb, m))


def comparison(states, require_intact_issue, service_count=5, include_doubles=False):
    counts = score(states, require_intact_issue)
    forms = ((1, 1, 1, 5), (1, 0, 3, 4))
    if include_doubles:
        counts[forms[0], 5] += extra_doubles(4)
    assert {key for key, _ in counts} == set(forms)
    posterior = []
    for form in forms:
        weights = {loss: mass(counts[form, loss], loss) for loss in (4, 5)}
        total = sum(weights.values())
        posterior.append({r: w / total for r, w in weights.items()})
        print(form, 'counts', [counts[form, r] for r in (4, 5)],
              'mass', total, 'earlier local rank 4', posterior[-1][4])
    probability = sum(p * q * earlier_probability(a, b, service_count, service_count)
                      for a, p in posterior[0].items() for b, q in posterior[1].items())
    print('U parent earlier', probability, 'twice the excess over half', 2 * probability - 1)


def coefficients(intact, include_doubles):
    polynomials = {}
    for m in range(1, 8):
        counts = score(enumerate_words(m), intact)
        for label, (fours, fives) in [('U', (1, 1)), ('V', (0, 3))]:
            signature = 1, fours, fives, m + 3 - fours - fives
            for rank in (4, 5):
                count = counts[signature, rank]
                if label == 'U' and rank == 5 and include_doubles:
                    count += extra_doubles(m)
                terms = polynomials.setdefault((label, rank), [0])
                terms.append(count - sum(comb(m, j) * term for j, term in enumerate(terms)))
    for key, terms in polynomials.items():
        assert not any(terms[6:])
        print(key, terms[2:6])
    return polynomials


def bound_all_stocks(polynomials, intact):
    turns = 10 if intact else 5
    scale = 16 if intact else 4
    contrast = 2 * earlier_probability(4, 5, turns, turns) - 1

    def rational_parts(m):
        def count(form, rank):
            return sum(c * comb(m, j) for j, c in enumerate(polynomials[form, rank]))
        a, b = count('U', 4), count('U', 5)
        c, d = count('V', 4), count('V', 5)
        u, w = 6*m + 15, 6*m + 13
        top = contrast.numerator * u * w * (c*b - a*d)
        bottom = contrast.denominator * (u*a + w*b) * (u*c + w*d)
        return top, bottom

    def positive_differences(values, degree):
        for _ in range(degree + 1):
            assert values[0] > 0
            values = [y - x for x, y in zip(values, values[1:])]
        assert not any(values)

    # Multiples of the binomial coefficients with argument m-4 stay nonnegative.
    parts = [(m, *rational_parts(m)) for m in range(4, 18)]
    positive_differences([t for _, t, _ in parts], 10)
    positive_differences([b - m*scale*t for m, t, b in parts], 11)
    head = sum(Fraction(*rational_parts(m))**2 for m in range(4, 64))
    bound = (head + Fraction(1, scale**2 * 63)) * Fraction(3, 2) / (1-Fraction(1, (4*scale)**2))
    ceiling = Fraction(83, 100000) if intact else Fraction(14, 1000)
    assert bound < ceiling
    print('upper on pooled bits across all sizes and repetition counts', ceiling)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    if args.pilot:
        print('distinct states through three services', len(enumerate_words(height=3)))
    else:
        outcomes = enumerate_words()
        for require_intact in (False, True):
            print('intact issue required', require_intact)
            comparison(outcomes, require_intact)
        print('intact at five and all ten local services shuffled')
        comparison(outcomes, True, service_count=10)
        print('extra internal-double count', extra_doubles(4))
        comparison(outcomes, False, include_doubles=True)
        comparison(outcomes, True, service_count=10, include_doubles=True)
        for intact in (False, True):
            print('all five services; polynomial coefficients, intact', intact)
            bound_all_stocks(coefficients(intact, True), intact)
