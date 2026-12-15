"""Independent exact enumeration of one factor at the earliest full replacement."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product
from math import comb
from time import perf_counter


def bit(table, row):
    return table >> row & 1


def table_for(size, triples, parity):
    table = 0
    for row in range(1 << size):
        if row.bit_count() % 2 == parity and all(
            0 < (row >> (3 * j) & 7) < 7 for j in range(triples)
        ):
            table |= 1 << row
    return table


@cache
def neighbors(roles, table):
    rows = [row for row in range(1 << len(roles)) if bit(table, row)]
    return tuple(
        tuple(
            i == j or any(bit(table, row ^ (1 << i) ^ (1 << j)) for row in rows)
            for j in range(len(roles))
        )
        for i in range(len(roles))
    )


def part_size(roles, adj, index):
    return sum(size for size, present in zip(roles, adj[index]) if present)


@cache
def slot_map(old_count, a, b):
    keep = [j for j in range(old_count) if j not in (a, b)]
    return tuple(
        sum(((v >> k) & 1) << j for k, j in enumerate(keep))
        for v in range(1 << len(keep))
    )


def consume_old(old_count, groups, table, a, b):
    """Direct two-completion operation. All old payers are single bit positions."""
    new_table = 0
    width = old_count - 2 + groups
    x, y = 1 << a, 1 << b
    for index, old in enumerate(slot_map(old_count, a, b)):
        for sums in range(1 << groups):
            pre = old | sums << old_count
            post = index | sums << (old_count - 2)
            if bit(table, pre | x) and bit(table, pre | y):
                new_table |= 1 << post
            if bit(table, pre) and bit(table, pre | x | y):
                new_table |= 1 << (post | 1 << width)
    return new_table


def issue_host(roles, table, first, second):
    """One measured payment. Keep the counts of ones in every surviving role."""
    remainder = [size - (i == first) - (i == second) for i, size in enumerate(roles)]
    allowed = {}
    for counts in product(*(range(r + 1) for r in remainder)):
        def filling(x, y):
            row = 0
            for i, size in enumerate(roles):
                total = counts[i] + (i == first) * x + (i == second) * y
                if size == 6 and total in (0, 6):
                    return 0
                row |= (total % 2) << i
            return bit(table, row)

        even_new = filling(1, 0) and filling(0, 1)
        odd_new = filling(0, 0) and filling(1, 1)
        allowed[counts] = even_new + 2 * odd_new
    assert any(allowed.values())
    size = 6
    for i, r in enumerate(remainder):
        for counts, mask in allowed.items():
            if mask and counts[i] < r:
                other = list(counts)
                other[i] += 1
                opposite = allowed[tuple(other)]
                if (mask & 1 and opposite & 2) or (mask & 2 and opposite & 1):
                    size += r
                    break
    return size


@cache
def next_two(roles, table):
    """Sum over actual first pairs of 1/[(old part-1)(new issue host-1)]."""
    adj = neighbors(roles, table)
    value = Q(0)
    for i, size in enumerate(roles):
        src = part_size(roles, adj, i)
        for j in range(i, len(roles)):
            count = comb(size, 2) if j == i else size * roles[j]
            if count and adj[i][j]:
                host = issue_host(roles, table, i, j)
                value += Q(count, (src - 1) * (host - 1))
    return value


@cache
def path_sum(old_count, groups, table):
    roles = (1,) * old_count + (6,) * groups
    if not old_count:
        return Q(1), next_two(roles, table)
    adj = neighbors(roles, table)
    mass, signal = Q(0), Q(0)
    for a, b in combinations(range(old_count), 2):
        if not adj[a][b]:
            continue
        child = consume_old(old_count, groups, table, a, b)
        assert child
        mult = Q(1, part_size(roles, adj, a) - 1)
        weight, total = path_sum(old_count - 2, groups + 1, child)
        mass += mult * weight
        signal += mult * total
    return mass, signal


def parity_product(groups, table):
    """Return the unordered component sizes and parities only after testing exact equality."""
    adj = neighbors((6,) * groups, table)
    components = {tuple(j for j, ok in enumerate(row) if ok) for row in adj}
    assert sum(map(len, components)) == groups
    masks = [sum(1 << j for j in component) for component in components]
    witness = next(row for row in range(1 << groups) if bit(table, row))
    checks = [(mask, (witness & mask).bit_count() % 2) for mask in masks]
    for row in range(1 << groups):
        assert bool(bit(table, row)) == all((row & mask).bit_count() % 2 == parity
                                            for mask, parity in checks)
    return tuple(sorted((mask.bit_count(), parity) for mask, parity in checks))


@cache
def terminal_types(old_count, groups, table):
    if not old_count:
        return frozenset([parity_product(groups, table)])
    adj = neighbors((1,) * old_count + (6,) * groups, table)
    result = set()
    for a, b in combinations(range(old_count), 2):
        if adj[a][b]:
            child = consume_old(old_count, groups, table, a, b)
            result.update(terminal_types(old_count - 2, groups + 1, child))
    return frozenset(result)


def record(size, triples, parity):
    t = perf_counter()
    table = table_for(size, triples, parity)
    early = next_two((1,) * size, table)
    mass, signal = path_sum(size, 0, table)
    return early, mass, signal / mass, perf_counter() - t


def main():
    parser = ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--next-size", action="store_true", help="also check the even-size formula at ten")
    args = parser.parse_args()
    cases = [(6, 0, 1), (6, 1, 0)]
    if not args.pilot:
        cases += [(8, 0, 1), (8, 1, 0), (8, 2, 1)]
    if args.next_size:
        cases += [(10, 0, 1), (10, 1, 0), (10, 2, 1)]
    at_ten = []
    for case in cases:
        immediate, mass, late, seconds = record(*case)
        size, triples, parity = case
        h = size // 2
        expected = tuple(sorted([(1, 0)] * triples + [(h - triples, parity ^ (h % 2))]))
        assert terminal_types(size, 0, table_for(*case)) == {expected}
        print(*case, immediate, mass, late, expected, round(seconds, 4), flush=True)
        if size == 10:
            at_ten.append((immediate, late))
    if at_ten:
        for column, expected_delta in enumerate([Q(8, 1287), Q(-4, 693)]):
            zero, one, two = [pair[column] for pair in at_ten]
            assert zero + two - 2 * one == expected_delta
    print('unique recursive states', path_sum.cache_info().currsize)
    print('unique two-payment evaluations', next_two.cache_info().currsize)


if __name__ == "__main__":
    main()
