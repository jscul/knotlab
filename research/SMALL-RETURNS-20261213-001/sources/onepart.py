"""Follow named omission sections when an eight holds the receipt and one part remains."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations, combinations_with_replacement, islice
from math import comb
import sys

from count import external
from refine import after as conditional_fresh
from signatures import all_shapes, fingerprint, layout, mask_pair, missing, project, restrict


def flip(word, index, width):
    high, low = mask_pair(width)
    step = 1 << index
    return ((word & low[index]) << step) | ((word & high[index]) >> step)


def flip_pair(word, first, second, width):
    return flip(flip(word, first, width), second, width)


def sections(word, indices, width):
    result = [word]
    for index in sorted(indices, reverse=True):
        result = [restrict(table, index, value, width)
                  for table in result for value in (0, 1)]
        width -= 1
    return result


def pair_types(groups):
    for left, right in combinations_with_replacement(range(len(groups)), 2):
        if left == right and len(groups[left]) < 2:
            continue
        same = left == right
        count = comb(len(groups[left]), 2) if same else len(groups[left]) * len(groups[right])
        yield groups[left][0], groups[right][int(same)], count


def blocks(retained, groups, first, second, width):
    # First is a probe for any one of the fresh six. No fresh name is an old witness.
    parts = [[first, 6, []]]
    for group in groups:
        remaining = [i for i in group if i != first and i != second]
        if not remaining:
            continue
        probe = remaining[0]
        for part in parts:
            if retained & flip_pair(retained, probe, part[0], width):
                part[1] += len(remaining)
                part[2].extend(remaining)
                break
        else:
            parts.append([probe, len(remaining), remaining])
    return parts


def compact_groups(groups, remaining):
    index = {old: new for new, old in enumerate(sorted(remaining))}
    nonempty = [tuple(index[i] for i in group if i in index) for group in groups]
    return tuple(group for group in nonempty if group)


def signatures_at_cut(width, limit=None):
    cuts = set()
    for shape in islice(all_shapes(width), limit):
        sizes, _, _ = layout(shape)
        table = missing(shape, range(width))
        groups = []
        offset = 0
        for size in sizes:
            if size:
                groups.append(tuple(range(offset, offset+size)))
            offset += size
        for a, b, _ in pair_types(groups):
            retained = table & flip_pair(table, a, b, width)
            parts = blocks(retained, groups, a, b, width)
            if len(parts) != 2 or parts[0][1] != 8 or parts[1][1] != width-4:
                continue
            exterior = {a, b, *parts[0][2]}
            assert len(exterior) == 4
            actual = project(retained, exterior, width)
            candidates = sorted(set(sections(table, exterior, width)),
                                key=int.bit_count, reverse=True)
            additional = []
            for candidate in candidates:
                if candidate & ~actual and all(candidate & ~old for old in additional):
                    additional.append(candidate)
            local = compact_groups(groups, set(range(width))-exterior)
            cuts.add((actual, tuple(sorted(additional)), local))
    return cuts


@cache
def six_words(old_width):
    stride = 1 << old_width
    return tuple(sum(1 << (word*stride) for word in range(1, 63)
                     if word.bit_count() % 2 == parity) for parity in (0, 1))


def expand_component(word, keep, proxy, width, contains_fresh):
    if not contains_fresh:
        return project(word, set(range(width))-keep, width)
    # The first input is fixed to zero, so the retained second input equals 1+p(F).
    bare = {x-int(x > proxy) for x in keep if x != proxy}
    drop = set(range(width-1)) - bare
    when_zero = project(restrict(word, proxy, 0, width), drop, width-1)
    when_one = project(restrict(word, proxy, 1, width), drop, width-1)
    even, odd = six_words(len(bare))
    return when_zero*odd + when_one*even


def has_restored_watch(parts, scopes, width):
    for one, other in combinations(parts, 2):
        for i in one[2]:
            for j in other[2]:
                if any(scope & flip_pair(scope, i, j, width) for scope in scopes):
                    return True
    return False


@cache
def within(actual, extra_sections, groups, width, depth, extra_services=0):
    if not extra_sections:
        return F(0)
    total = F(0)
    for a, b, frequency in pair_types(groups):
        retained = actual & flip_pair(actual, a, b, width)
        parts = blocks(retained, groups, a, b, width)
        sectors = [s & flip_pair(s, a, b, width) for s in extra_sections]
        price = int(has_restored_watch(parts, sectors, width))
        # Every retained section is invariant under flipping a,b together.
        baseline = restrict(retained, a, 0, width)
        alternatives = tuple(restrict(s, a, 0, width) for s in sectors if s)
        union = 0
        for sector in alternatives:
            union |= sector
        if not union & ~baseline:
            total += frequency*price
            continue
        for part_number, (_, size, names) in enumerate(parts):
            has_fresh = part_number == 0
            proxy = b-int(b > a)
            keep = {i-int(i > a) for i in names}
            if has_fresh:
                keep.add(proxy)
            drop = set(range(width-1)) - keep
            actual_projection = project(baseline, drop, width-1)
            if not project(union, drop, width-1) & ~actual_projection:
                continue
            if has_fresh:
                support = project(retained, set(range(width))-set(names), width)
                marker = fingerprint(support, len(names))
                bill = conditional_fresh(size, 8, depth-1, marker)
            else:
                bill = external(size, 8, depth-1)
            if extra_services and size >= 6:
                local = compact_groups(groups, names)
                if has_fresh:
                    local += (tuple(range(len(names), size)),)
                marker_position = sorted(keep).index(proxy) if has_fresh else 0
                coordinates = set(range(len(keep)))
                local_actual = expand_component(actual_projection, coordinates, marker_position,
                                                len(keep), has_fresh)
                windows = set()
                for sector in alternatives:
                    for section in set(sections(sector, drop, width-1)):
                        if section and section & ~actual_projection:
                            windows.add(expand_component(section, coordinates, marker_position,
                                                         len(keep), has_fresh))
                more = extra_services-1 if size <= 14 else 0
                bill = min(bill, within(local_actual, tuple(sorted(windows)), local, size,
                                        depth, more))
            price += bill
        total += frequency*price
    return F(width, (width+8)*comb(width, 2)) * total


def ceiling(row, width, depth):
    actual, sectors, groups = row
    if width in (10, 12):
        return within(actual, sectors, groups, width-4, depth, 2)
    price = within(actual, sectors, groups, width-4, depth)
    if price < F(19, 20):
        return price
    price = min(price, within(actual, sectors, groups, width-4, depth, 1))
    if price < F(99, 100):
        return price
    return min(price, within(actual, sectors, groups, width-4, depth, 2))


if __name__ == '__main__':
    original = int(sys.argv[1])
    depth = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    cuts = signatures_at_cut(original, limit)
    bound = max(ceiling(row, original, depth) for row in cuts)
    print('source, cuts, bound rounded up to millionths:',
          original, len(cuts), -((-10**6 * bound) // 1))
    expected = {10: (33, 564950), 12: (134, 704020), 14: (720, 993889)}
    if original in expected and limit is None and depth == 5:
        count, millionths = expected[original]
        assert len(cuts) == count and bound <= F(millionths, 10**6)
