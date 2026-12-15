"""Exact modular decoder on two small panels with repeated actual menu sizes."""

from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations
from math import comb, prod


def block(prime, width):
    denominator = prime if prime % 6 == 5 else 5 * prime
    groups = (denominator + 1) // 6
    signed = {0}
    choices = []
    for first in range(2, groups - 2):
        second = groups - 1 - first
        successes = comb(groups, 2) - first * second
        residue = successes % prime
        if residue in signed:
            continue
        choices.append((first, successes))
        signed = signed | {(x + residue) % prime for x in signed} | {(x - residue) % prime for x in signed}
        if len(choices) == width:
            break
    assert len(choices) == width
    return prime, denominator, groups, choices


def check(primes, width):
    blocks = [block(p, width) for p in primes]
    n = len(blocks) * width
    h = n // 2
    prefix_births = 13 * n - 2 * h + 3
    extra = sum(width * (3 + 7 * (groups - 3)) for _, _, groups, _ in blocks)
    names = 8 + 4 * (prefix_births + extra)
    denominator_product = prod(q for _, q, _, _ in blocks)
    weights = []
    decoders = []
    for p, q, _, choices in blocks:
        weights.extend(Fraction(72 * count, names * q) for _, count in choices)
        start = len(decoders) * width
        lookup = {}
        for subset_size in range(width + 1):
            for subset in combinations(range(width), subset_size):
                signature = sum(choices[i][1] for i in subset) % p
                assert signature not in lookup
                lookup[signature] = tuple(start + i for i in subset)
        inverse = pow(72 * (denominator_product // q), -1, p)
        decoders.append((p, inverse, lookup))
    probabilities = set()
    for mask in combinations(range(n), h):
        score = sum(weights[i] for i in mask)
        numerator = score * names * denominator_product
        assert numerator.denominator == 1
        recovered = tuple(i for p, inverse, lookup in decoders
                          for i in lookup[(numerator.numerator * inverse) % p])
        assert recovered == mask
        probabilities.add(score)
    assert len(probabilities) == comb(n, h)
    print(f'{n} inputs, {len(probabilities)} masks, {names} names, {extra} common preparations')
    if n == 4:
        print('two-block probabilities', *sorted(probabilities))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--larger", action="store_true")
    args = parser.parse_args()
    check((41, 47), 2)
    if args.larger:
        check((137, 149, 167, 173), 3)
