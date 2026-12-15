"""Existentially eliminate the actual shared bits of a complete labelled history."""
from functools import cache, lru_cache
from itertools import chain, permutations, product
from math import prod


def law_list():
    for width in (4, 6, 8, 10):
        masks = []
        for bits in range(1, 1 << (width + 1)):
            forbidden = tuple(i for i in range(width + 1) if bits & (1 << i))
            if bits & (bits << 1):
                continue
            if forbidden != tuple(width - i for i in reversed(forbidden)):
                continue
            masks.append(forbidden)
        for forbidden in sorted(masks):
            yield width, forbidden


def cohorts(width, path):
    available = [list(range(1, width + 1))]
    incidences = [0] * (len(path) + 1)
    for step, (a, b) in enumerate(path):
        assert a != b
        for position, name in enumerate((a, b)):
            old = 0 if name <= width else 1 + (name - width - 1) // (width - 2)
            available[old].remove(name)
            flag = 1 << (2 * step + position)
            incidences[old] |= flag
            incidences[step + 1] |= flag
        start = width + 1 + step * (width - 2)
        available.append(list(range(start, start + width - 2)))
    return [tuple(a) for a in available], incidences


def project(width, forbidden, path):
    """Allowed at every physical rule for the same assignment of the hidden letters."""
    groups, incidences = cohorts(width, path)
    hidden_count = 1 << (2 * len(path))
    kernels = []
    for group, incident in zip(groups, incidences):
        hidden_weights = [(bits & incident).bit_count() for bits in range(hidden_count)]
        kernel = []
        for exposed in range(len(group) + 1):
            mask = sum(1 << bits for bits, used in enumerate(hidden_weights)
                       if used + exposed not in forbidden)
            kernel.append(mask)
        kernels.append(kernel)
    tails = [prod(len(g) + 1 for g in groups[i:]) for i in range(len(groups) + 1)]

    @cache
    def visit(index, possible):
        if not possible:
            return b'\x01' * tails[index]
        if index == len(groups):
            return b'\x00'
        return b''.join(visit(index + 1, possible & mask) for mask in kernels[index])

    raw = visit(0, (1 << hidden_count) - 1)
    visit.cache_clear()
    return tuple(g for g in groups if g), raw


def strides(shape):
    return tuple(prod(n + 1 for n in shape[i + 1:]) for i in range(len(shape)))


def packed(raw):
    ascii_bits = raw.translate(bytes.maketrans(bytes([0, 1]), b'01'))
    return int(ascii_bits[::-1], 2)


@lru_cache(maxsize=8192)
def domain(shape, marked):
    """Set one bit per feasible weight tuple of all *unmarked* coordinates."""
    result = 1
    for n, h, stride in zip(shape, marked, strides(shape)):
        length = n - h + 1
        repeats = ((1 << (length * stride)) - 1) // ((1 << stride) - 1)
        result *= repeats
    return result


def partition(count, equivalent):
    blocks = []
    for item in range(count):
        for block in blocks:
            if equivalent(block[0], item):
                block.append(item)
                break
        else:
            blocks.append([item])
    return tuple(tuple(g) for g in blocks)


def orders(sizes):
    runs = [[i for i, n in enumerate(sizes) if n == size] for size in sorted(set(sizes))]
    for choice in product(*(permutations(run) for run in runs)):
        yield tuple(chain.from_iterable(choice))


@lru_cache(maxsize=24)
def source_indices(shape, blocks):
    """Use one preimage of every merged weight, by filling the old groups in order."""
    steps = strides(shape)
    dimensions = []
    for block in blocks:
        indices = [0]
        for i in block:
            base = indices[-1]
            indices.extend(base + j * steps[i] for j in range(1, shape[i] + 1))
        dimensions.append(indices)
    return tuple(map(sum, product(*dimensions)))


def canonical_relation(groups, raw):
    """Exact isomorphism class and a compatible list of actual living names."""
    shape = tuple(map(len, groups))
    table = packed(raw)
    steps = strides(shape)

    def interchangeable(i, j):
        marked = tuple(int(k in (i, j)) for k in range(len(shape)))
        changed = (table >> steps[i]) ^ (table >> steps[j])
        return not (changed & domain(shape, marked))

    blocks = partition(len(shape), interchangeable)
    sizes = tuple(sum(shape[i] for i in g) for g in blocks)
    best = best_groups = None
    for order in orders(sizes):
        arranged = tuple(blocks[i] for i in order)
        if arranged == tuple((i,) for i in range(len(shape))):
            data = raw
        else:
            data = bytes(map(raw.__getitem__, source_indices(shape, arranged)))
        if best is None or data < best:
            best = data
            best_groups = tuple(tuple(sorted(chain.from_iterable(groups[i] for i in block)))
                                for block in arranged)
    return (tuple(sorted(sizes)), best), best_groups


def named_pairs(groups):
    """One representative and multiplicity per disjoint set of named choices."""
    for i, a in enumerate(groups):
        if len(a) >= 2:
            yield (a[0], a[1]), len(a) * (len(a) - 1) // 2
        for b in groups[i + 1:]:
            yield (a[0], b[0]), len(a) * len(b)
