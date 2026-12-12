"""Exact projections on all private words of symmetric binary physical knots."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement
from math import comb, prod


def available(rows):
    occurrences = Counter(name for row in rows for name in row)
    assert all(count <= 2 for count in occurrences.values())
    return tuple(sorted(name for name, count in occurrences.items() if count == 1))


def write(rows, pair):
    assert len(set(pair)) == 2 and set(pair) <= set(available(rows))
    start = max(name for row in rows for name in row) + 1
    return (*rows, (*pair, *range(start, start + len(rows[0]) - 2)))


def private_by_maker(rows):
    private = set(available(rows))
    return tuple(tuple(name for name in row if name in private) for row in rows)


@cache
def full(profile_count):
    return (1 << profile_count) - 1


def repeat(block, span, count):
    result, start = 0, 0
    while count:
        if count & 1:
            result |= block << start
            start += span
        count >>= 1
        if count:
            block |= block << span
            span *= 2
    return result


@cache
def digit_mask(axes, axis, accepted):
    stride = prod(axes[:axis])
    digit = (1 << stride) - 1
    basic = sum(digit << (position * stride) for position in accepted)
    return repeat(basic, stride * axes[axis], prod(axes[axis + 1:]))


@cache
def hidden_degrees(incidences):
    """Assignments with the same totals at every maker can share a witness calculation."""
    size = max(incidences, default=0).bit_length()
    return sorted({tuple((assignment & use).bit_count() for use in incidences)
                   for assignment in range(1 << size)})


@cache
def projection(rows, forbidden):
    """For each hidden choice, intersect literal weight clauses, then take their union."""
    private = private_by_maker(rows)
    sizes = tuple(map(len, private))
    axes = tuple(size + 1 for size in sizes)
    hidden_names = {name for row in rows for name in row} - set(available(rows))
    hidden_index = {name: index for index, name in enumerate(sorted(hidden_names))}
    incidences = tuple(sum(1 << hidden_index[name] for name in row if name in hidden_names) for row in rows)
    literal = [tuple(digit_mask(axes, i, tuple(weight for weight in range(axes[i]) if weight + external not in forbidden))
                     for external in range(use.bit_count() + 1)) for i, use in enumerate(incidences)]
    feasible = 0
    universal = full(prod(axes))
    for per_maker in hidden_degrees(incidences):
        mask = universal
        for table, chosen_weight in zip(literal, per_maker, strict=True):
            mask &= table[chosen_weight]
            if not mask:
                break
        feasible |= mask
        if feasible == universal:
            break
    return private, axes, feasible


def verdict(axes, feasible):
    missing = full(prod(axes)) ^ feasible
    # Raising one local count exactly one can be done by flipping an available zero at that maker.
    loss_on_erase = all(not (missing & (missing >> prod(axes[:i])) & digit_mask(axes, i, tuple(range(axis - 1))))
                        for i, axis in enumerate(axes) if axis > 1)
    return bool(missing), loss_on_erase, bool(feasible)


def menu(rows, forbidden):
    prior = private_by_maker(rows)
    offered = set()
    tests = []
    for left, right in combinations_with_replacement(range(len(rows)), 2):
        if left == right:
            if len(prior[left]) < 2:
                continue
            first = prior[left][:2]
            all_pairs = [tuple(sorted((x, y))) for pos, x in enumerate(prior[left]) for y in prior[left][pos + 1:]]
        else:
            if not prior[left] or not prior[right]:
                continue
            first = prior[left][0], prior[right][0]
            all_pairs = [tuple(sorted((x, y))) for x in prior[left] for y in prior[right]]
        next_rows = write(rows, first)
        _, axes, feasible = projection(next_rows, forbidden)
        status = verdict(axes, feasible)
        if all(status):
            offered.update(all_pairs)
        tests.append({"makers": (left, right), "representative": first, "multiplicity": len(all_pairs),
                      "K1_K2_K3": status, "offers": all(status)})
    return offered, tests


def missing_words(axes, feasible):
    missing = full(prod(axes)) ^ feasible
    total = 0
    for group, byte in enumerate(missing.to_bytes((prod(axes) + 7) // 8, "little")):
        while byte:
            least = byte & -byte
            index = 8 * group + least.bit_length() - 1
            weight = 1
            for axis in axes:
                index, digit = divmod(index, axis)
                weight *= comb(axis - 1, digit)
            total += weight
            byte ^= least
    return total


def projection_consistency(rows, forbidden):
    """Small independent full-word controls for the count-profile representation."""
    private, axes, feasible = projection(rows, forbidden)
    measured = available(rows)
    hidden = tuple(sorted({name for row in rows for name in row} - set(measured)))
    digits = {name: i for i, name in enumerate(measured)}
    lane = [tuple(digits[name] for name in source) for source in private]
    old_strides = [prod(axes[:i]) for i in range(len(rows))]
    hidden_lane = [[hidden.index(name) for name in row if name in hidden] for row in rows]
    visible_lane = [[digits[name] for name in row if name in measured] for row in rows]
    for word in range(1 << len(measured)):
        totals = [sum(word >> index & 1 for index in names) for names in visible_lane]
        exists = any(all(total + sum(hidden_word >> index & 1 for index in names) not in forbidden
                         for total, names in zip(totals, hidden_lane, strict=True))
                     for hidden_word in range(1 << len(hidden)))
        profile = sum(stride * sum(word >> index & 1 for index in names)
                      for stride, names in zip(old_strides, lane, strict=True))
        assert exists == bool(feasible >> profile & 1)
    return 1 << len(measured)
