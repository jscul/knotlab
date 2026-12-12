"""Exact finite counts in physical rows, independent of the deletion recurrence."""

from collections import Counter
from functools import lru_cache
from itertools import product
from math import prod


def allowed(weight, arity):
    return weight == 0 or weight == arity or weight % 2 == 1


@lru_cache(maxsize=24)
def local_count_table(remaining, fixed_ones, arity):
    return tuple(int(allowed(fixed_ones + mask.bit_count(), arity)) for mask in range(1 << remaining))


@lru_cache(maxsize=128)
def packed_names(scope, selected):
    """Compress each mask on scope to the same bits in the selected order."""
    bits = {name: 1 << at for at, name in enumerate(selected)}
    compressed = (0,)
    for name in scope:
        offset = bits.get(name, 0)
        compressed += tuple(word | offset for word in compressed)
    return compressed


def factors_product(factors, scope):
    if not factors:
        return (1,) * (1 << len(scope))
    terms = (map(values.__getitem__, packed_names(scope, names)) for names, values in factors)
    return tuple(map(prod, zip(*terms)))


def physical_counts(rows, observed=(), pins=()):
    """Return the complete-assignment count for each word on observed names."""
    observed = tuple(observed)
    pins = dict(pins)
    factors = []
    for row in rows:
        scope = tuple(name for name in row if name not in pins)
        fixed = sum(pins[name] for name in row if name in pins)
        factors.append((scope, local_count_table(len(scope), fixed, len(row))))
    names = set(name for scope, _ in factors for name in scope)
    assert set(observed) <= names
    hidden = names.difference(observed)
    while hidden:
        by_name = {}
        for factor in factors:
            for name in factor[0]:
                if name in hidden:
                    by_name.setdefault(name, []).append(factor)
        neighborhoods = {name: set(n for scope, _ in hits for n in scope) for name, hits in by_name.items()}
        name = min(hidden, key=lambda n: (len(neighborhoods[n]), n))
        scope = tuple(sorted(neighborhoods[name] - {name}))
        factors = [factor for factor in factors if name not in factor[0]]
        combined = factors_product(by_name[name], (*scope, name))
        half = 1 << len(scope)
        factors.append((scope, tuple(a + b for a, b in zip(combined[:half], combined[half:]))))
        hidden.remove(name)
    return factors_product(factors, observed)


def literal_assignment_counts(rows, observed):
    names = tuple(sorted(set(n for row in rows for n in row)))
    counts = [0] * (1 << len(observed))
    for word in product((0, 1), repeat=len(names)):
        values = dict(zip(names, word))
        if all(allowed(sum(values[n] for n in row), len(row)) for row in rows):
            counts[sum(values[n] << i for i, n in enumerate(observed))] += 1
    return tuple(counts)


def all_signed_counts(counts):
    """The integer Walsh transform. Coefficient zero is the normalizer."""
    signed = list(counts)
    width = 1
    while width < len(signed):
        for start in range(0, len(signed), 2 * width):
            for i in range(start, start + width):
                a, b = signed[i], signed[i + width]
                signed[i], signed[i + width] = a + b, a - b
        width *= 2
    return signed


def occurrences(rows):
    return Counter(n for row in rows for n in row)
