"""Independent truth-set counts and projection of both preparations."""

import argparse
from functools import lru_cache
from itertools import combinations, product
import json
from math import comb, gcd, prod
from time import perf_counter


def physical(arity, history):
    """Use one bit for each complete hidden assignment of the original copies."""
    born = [list(range(1, arity + 1))]
    clauses = [born[0][:]]
    hidden = []
    serial = arity + 1
    for x, y in history:
        assert x != y and x not in hidden and y not in hidden
        assert max(x, y) < serial
        issue = list(range(serial, serial + 6))
        serial += 6
        clauses.append([x, y] + issue)
        hidden.extend((x, y))
        born.append(issue)
    visible = [[v for v in group if v not in hidden] for group in born]
    shapes = [len(g) for g in visible]
    assignments = 1 << len(hidden)
    all_u = (1 << assignments) - 1
    tests = []
    for clause, size in zip(clauses, shapes):
        mask = sum(1 << i for i, v in enumerate(hidden) if v in clause)
        counts = [(u & mask).bit_count() for u in range(assignments)]
        width = len(clause)
        ok = []
        for value in range(size + 1):
            packed = bytearray((assignments + 7) // 8)
            for index, count in enumerate(counts):
                w = value + count
                if w % 2 or w in (0, width):
                    packed[index // 8] |= 1 << (index % 8)
            ok.append(int.from_bytes(packed, 'little'))
        tests.append(ok)
    missing = set()
    for weights in product(*(range(n + 1) for n in shapes)):
        joint = all_u
        for test, w in zip(tests, weights):
            joint &= test[w]
            if not joint:
                missing.add(weights)
                break
    return shapes, missing


def indexed(shapes, missing):
    """Expand group weights to named words and perform the actual XOR translations."""
    n = sum(shapes)
    size = 1 << n
    all_words = (1 << size) - 1
    masks = []
    index = 0
    for length in shapes:
        masks.append(((1 << length) - 1) << index)
        index += length
    packed = bytearray((size + 7) // 8)
    for w in range(size):
        row = tuple((w & g).bit_count() for g in masks)
        if row in missing:
            packed[w // 8] |= 1 << (w % 8)
    h = int.from_bytes(packed, 'little')
    lower_blocks = [all_words // ((1 << (1 << i)) + 1) for i in range(n)]

    @lru_cache(maxsize=None)
    def translated(move):
        if not move:
            return h
        bit = move & -move
        base = translated(move ^ bit)
        stride = bit
        low = lower_blocks[bit.bit_length() - 1]
        return ((base & low) << stride) | ((base >> stride) & low)

    shifts = {(1 << i) | (1 << j) for i, j in combinations(range(n), 2)}
    supported = {p: h & translated(p) for p in shifts}
    supported = {p: words for p, words in supported.items() if words}
    counts = [0, 0]
    for p, q in combinations(supported, 2):
        if supported[p] & supported[q] & ~translated(p ^ q):
            counts[int(bool(p & q))] += 1
    result = dict(width=n, missing=h.bit_count(), S=len(supported),
                  overlaps=counts[1], disjoint=counts[0], total=sum(counts))
    translated.cache_clear()
    return result


def individual_witnesses(shapes, missing):
    """Search one named word at a time, without shifting packed truth tables."""
    n = sum(shapes)
    end = 0
    ranges = []
    for width in shapes:
        ranges.append((end, width))
        end += width
    flags = bytearray(1 << n)
    words = []
    for word in range(1 << n):
        groups = tuple(((word >> start) % (1 << width)).bit_count() for start, width in ranges)
        if groups in missing:
            flags[word] = True
            words.append(word)
    pairs = [(1 << i) | (1 << j) for i, j in combinations(range(n), 2)]
    counts = [0, 0]
    for index, p in enumerate(pairs):
        bases = [x for x in words if flags[x ^ p]]
        for q in pairs[index + 1:]:
            if any(flags[x ^ q] and not flags[x ^ (p ^ q)] for x in bases):
                counts[int(bool(p & q))] += 1
    return counts[1], counts[0]


def local():
    first = [(1, 2)]
    results = []
    for p in [(3, 4), (3, 7), (7, 8)]:
        shape, h = physical(6, first + [p])
        data = indexed(shape, h)
        assert data["S"] == comb(data["width"], 2)
        counters = individual_witnesses(shape, h)
        assert counters == (data["overlaps"], data["disjoint"])
        data["individual_witness_counts"] = counters
        results.append(dict(second=p, **data))
    values = sorted(d["total"] for d in results)
    a, b, c = values
    assert a < b < c
    divisor = gcd(c - b, b - a)
    return dict(templates=results, counts=[(c - b) // divisor, (c - a) // divisor,
                                           (b - a) // divisor])


def prepare(size):
    if size == 8:
        base = [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8), (13, 14)]
    else:
        base = [(1, 2), (3, 7), (4, 8), (9, 13), (10, 14), (5, 6), (11, 12)]
    rows = []
    for step in range(8):
        shapes, missing = physical(size, base[:step])
        group_choices = prod(s + 1 for s in shapes)
        expected_count = 0
        for row in product(*(range(s + 1) for s in shapes)):
            expected = all(w not in (0, s) for w, s in zip(row, shapes) if s)
            expected &= sum(row) % 2 == step % 2
            expected &= all(w % 2 == 0 for w in row[6:])
            assert (row in missing) == expected
            expected_count += int(expected)
        assert expected_count
        rows.append(dict(step=step, groups=shapes, possible_rows=group_choices,
                         missing_rows=expected_count))
    return dict(seed=size, path=base, prefixes=rows)


def remainder(sizes):
    """Count which local groups can lose mixing only on the joint move."""
    labels = [g for g, length in enumerate(sizes) for _ in range(length)]
    masks = [sum(1 << i for i, g in enumerate(labels) if g == k) for k in range(len(sizes))]
    pairs = [(1 << i) | (1 << j) for i, j in combinations(range(len(labels)), 2)]
    kinds = [0, 0]
    for p, q in combinations(pairs, 2):
        if any(all((move & g) not in (0, g) for move in (p,q,p^q)) for g in masks):
            kinds[int(bool(p & q))] += 1
    return dict(sizes=sizes, overlaps=kinds[1], disjoint=kinds[0], total=sum(kinds))


def balanced(results):
    seed_rem, made_rem = (remainder(s) for s in [(6, 6, 6, 6), (4, 6, 6, 6)])
    a, b, c = sorted(results['templates'], key=lambda row: row['total'])
    low, n, high = results['counts']
    splits = n - 2
    first, other = {}, {}
    for kind in ('overlaps', 'disjoint', 'total'):
        common = seed_rem[kind] + splits * made_rem[kind]
        first[kind] = common + n * b[kind]
        other[kind] = common + low * a[kind] + high * c[kind]
    assert first['total'] == other['total'] and first['overlaps'] != other['overlaps']
    return dict(split_count=splits, stage=7 + 7*splits + 2*n, names=24 + 22*splits + 14*n,
                supported=comb(24,2)+splits*comb(22,2)+n*comb(14,2),
                remainders=[seed_rem,made_rem], middle=first, low_and_high=other)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    cli = argparse.ArgumentParser()
    cli.add_argument('--pilot', action='store_true')
    args = cli.parse_args()
    start = perf_counter()
    if args.pilot:
        sh, h = physical(6, [(1, 2)])
        answer = dict(t=1, result=indexed(sh, h))
        before = perf_counter()
        answer['individual_witnesses'] = individual_witnesses(sh, h)
        answer['individual_seconds'] = perf_counter() - before
        sample = perf_counter()
        sh, h = physical(8, [(1, 2), (3, 9), (4, 10), (5, 11)])
        answer.update(t4=dict(shape=sh, missing=len(h)), seconds_t1=sample-start,
                      seconds_t4=perf_counter()-sample)
    else:
        results = local()
        answer = dict(local=results, preparatory=[prepare(8), prepare(6)],
                      balanced=balanced(results))
    answer['seconds'] = perf_counter() - start
    print(json.dumps(answer, indent=2))
