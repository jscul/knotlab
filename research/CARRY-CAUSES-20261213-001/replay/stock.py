"""Direct truth-table checks of the fresh fourteen-name loss type."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product


@cache
def full(width):
    return (1 << (1 << width)) - 1


@cache
def zeros(width, slot):
    run = 1 << slot
    mask = (1 << run) - 1
    step = 2 * run
    for _ in range(width - slot - 1):
        mask |= mask << step
        step *= 2
    return mask


def mixed(width, slots):
    all_zero = all_one = full(width)
    for slot in slots:
        zero = zeros(width, slot)
        all_zero &= zero
        all_one &= full(width) ^ zero
    return full(width) ^ (all_zero | all_one)


def parity(width, slots, odd):
    result = 0
    for slot in slots:
        result ^= full(width) ^ zeros(width, slot)
    return result if odd else full(width) ^ result


def physical_table(width, mixed_groups, parity_groups):
    table = full(width)
    for group in mixed_groups:
        table &= mixed(width, group)
    for slots, odd in parity_groups:
        table &= parity(width, slots, odd)
    return table


def words(width, table):
    for i, byte in enumerate(table.to_bytes((1 << width) // 8, "little")):
        while byte:
            bit = byte & -byte
            yield 8*i + bit.bit_length() - 1
            byte ^= bit


def delete_slot(word, slot):
    below = (1 << slot) - 1
    return (word & below) | ((word >> 1) & ~below)


def birth(width, table, paid):
    """Keep a word missing when all four old input assignments fail."""
    first, second = sorted(paid)
    block_size = (1 << (width-2)) // 8
    cofactors = [bytearray(block_size) for _ in range(4)]
    for word in words(width, table):
        key = ((word >> first) & 1) | (((word >> second) & 1) << 1)
        smaller = delete_slot(delete_slot(word, second), first)
        cofactors[key][smaller//8] |= 1 << (smaller % 8)
    old = [int.from_bytes(block, "little") for block in cofactors]
    output = bytearray()
    for receipt in range(64):
        block = full(width-2)
        for inputs in range(4):
            if receipt.bit_count() + inputs.bit_count() not in (2, 4, 6):
                block &= old[inputs]
        output.extend(block.to_bytes(block_size, "little"))
    result = int.from_bytes(output, "little")
    old_phase = [odd for odd in (0, 1) if table & parity(width, range(width), odd)]
    assert len(old_phase) == 1 and result and not result & 1
    assert not result & parity(width+4, range(width+4), old_phase[0])
    return result


def flip(width, table, slot):
    lower = table & zeros(width, slot)
    upper = table ^ lower
    shift = 1 << slot
    return (lower << shift) | (upper >> shift)


def menu(width, table):
    first = [flip(width, table, slot) for slot in range(width)]
    return {pair for pair in combinations(range(width), 2)
            if table & flip(width, first[pair[0]], pair[1])}


def whole_parts(width, table):
    offers = menu(width, table)
    neighbors = [{i} for i in range(width)]
    for a, b in offers:
        neighbors[a].add(b)
        neighbors[b].add(a)
    unseen, parts = set(range(width)), []
    while unseen:
        todo = {min(unseen)}
        part = set()
        while todo:
            part.update(todo)
            todo = set.union(*(neighbors[i] for i in todo)) - part
        parts.append(tuple(sorted(part)))
        unseen.difference_update(part)
    assert offers == {pair for part in parts for pair in combinations(part, 2)}
    return sorted(parts, key=len)


def generator(width, first, second):
    result = list(range(width))
    for a, b in zip(first, second, strict=True):
        result[a], result[b] = b, a
    return tuple(result)


def generators(width, groups, exchanges=()):
    result = [generator(width, (a,), (b,)) for g in groups for a, b in zip(g, g[1:])]
    return result + [generator(width, a, b) for a, b in exchanges]


def rearrange(width, table, permutation):
    moves = [(a, b) for a, b in enumerate(permutation) if a != b]
    still = sum(1 << a for a, _ in moves)
    output = bytearray((1 << width) // 8)
    for word in words(width, table):
        shifted = (word & ~still) | sum(((word >> a) & 1) << b for a, b in moves)
        output[shifted//8] |= 1 << (shifted % 8)
    return int.from_bytes(output, "little")


def pair_orbits(width, table, groups, exchanges=()):
    actions = generators(width, groups, exchanges)
    assert all(rearrange(width, table, g) == table for g in actions)
    pending = set(combinations(range(width), 2))
    orbits = []
    while pending:
        first = min(pending)
        orbit, queue = {first}, [first]
        while queue:
            a, b = queue.pop()
            for g in actions:
                pair = tuple(sorted((g[a], g[b])))
                if pair not in orbit:
                    orbit.add(pair)
                    queue.append(pair)
        assert orbit <= pending
        pending.difference_update(orbit)
        orbits.append((first, orbit))
    return orbits


def mandatory_sixes(width, table):
    assert width >= 6
    # Both constant rows of each six-name projection are checked directly.
    return [slots for slots in combinations(range(width), 6)
            if not table & (full(width) ^ mixed(width, slots))]


def main_type():
    old_pair, a, b = tuple(range(2)), tuple(range(2, 8)), tuple(range(8, 14))
    table = physical_table(14, (a, b), ((range(14), 0),))
    table &= full(14) ^ (parity(14, a, 1) & parity(14, b, 1))
    return table, old_pair, a, b


def reindex(width, paid, group):
    survivors = {i: j for j, i in enumerate(slot for slot in range(width) if slot not in paid)}
    return tuple(survivors[i] for i in group if i not in paid)


def classify_fourteen(pilot):
    table, r, a, b = main_type()
    assert table.bit_count() == 5640 and mandatory_sixes(14, table) == [a, b]
    assert whole_parts(14, table) == [tuple(range(14))]
    orbits = pair_orbits(14, table, (r, a, b), ((a, b),))
    cases = ((a[0], b[0]),) if pilot else tuple(paid for paid, _ in orbits)
    fresh = tuple(range(12, 18))
    outputs = Counter()
    representatives = {}
    for paid, names in orbits:
        if paid not in cases:
            continue
        new = birth(14, table, paid)
        parts = whole_parts(18, new)
        sizes = tuple(map(len, parts))
        outputs[sizes] += len(names)
        if not pilot:
            assert all(tuple(map(len, whole_parts(18, birth(14, table, other)))) == sizes
                       for other in names - {paid})
        if paid == (a[0], b[0]):
            assert names == set(product(a, b)) and parts[0] == r
            expected = physical_table(18, (reindex(14, paid, a), reindex(14, paid, b), fresh),
                                      ((parts[0], 1), (parts[1], 0)))
            assert new == expected
            representatives["X sixteen"] = 16, (tuple(range(5)), tuple(range(5, 10)), tuple(range(10, 16))), 0
            assert physical_table(16, representatives["X sixteen"][1], ((range(16), 0),)).bit_count() == 27900
        elif paid == (r[0], a[0]):
            assert parts[0] == reindex(14, paid, b)
            expected = physical_table(18, (reindex(14, paid, a), parts[0], fresh), ((parts[0], 0), (parts[1], 1)))
            assert new == expected
            representatives["failure twelve"] = 12, ((0,), tuple(range(1, 6)), tuple(range(6, 12))), 1
            assert physical_table(12, representatives["failure twelve"][1][1:], ((range(12), 1),)).bit_count() == 1860
        print(f"{len(names)} fourteen-name payments equivalent to {paid} give parts {sizes}.")
    assert outputs == ({(2, 16): 36} if pilot else {(2, 16): 36, (6, 12): 24, (18,): 31})
    return representatives


def first_after_split(representatives, pilot):
    for label, (width, groups, phase) in representatives.items():
        table = physical_table(width, [g for g in groups if len(g) > 1], ((range(width), phase),))
        swaps = ((groups[0], groups[1]),) if label == "X sixteen" else ()
        assert whole_parts(width, table) == [tuple(range(width))]
        orbits = pair_orbits(width, table, groups, swaps)
        tested = orbits[:1] if pilot else orbits
        payments = [tested[0][0]] if pilot else sorted(set().union(*(orbit for _, orbit in tested)))
        for paid in payments:
            new = birth(width, table, paid)
            assert whole_parts(width+4, new) == [tuple(range(width+4))]
        print(f"{label.capitalize()} gives one whole {width+4} for {len(payments)} first payments tested directly.")


def two_services_from_six():
    all_six = tuple(range(6))
    six = physical_table(6, (all_six,), ((all_six, 0),))
    (initial, all_first), = pair_orbits(6, six, (all_six,))
    assert len(all_first) == 15 and whole_parts(6, six) == [all_six]
    ten = birth(6, six, initial)
    assert all(birth(6, six, paid) == ten for paid in all_first)
    old, issued = tuple(range(4)), tuple(range(4, 10))
    assert whole_parts(10, ten) == [tuple(range(10))]
    assert ten == physical_table(10, (old, issued), ((range(10), 1),))
    table, _, a, b = main_type()
    matches = 0
    for paid, orbit in pair_orbits(10, ten, (old, issued)):
        fourteen = birth(10, ten, paid)
        assert whole_parts(14, fourteen) == [tuple(range(14))]
        obligate = mandatory_sixes(14, fourteen)
        match = (fourteen == table)
        for other in orbit - {paid}:
            output = birth(10, ten, other)
            assert whole_parts(14, output) == [tuple(range(14))]
            assert (output == table) == match
        if match:
            assert obligate == [a, b] and orbit == set(combinations(old, 2))
            matches += len(orbit)
        else:
            assert len(obligate) > 2
        print(f"{len(orbit)} ten-name payments equivalent to {paid} give {len(obligate)} mandatory mixed sixes. X type = {match}.")
    assert matches == 6
    print(f"All 15 first payments give ten. Each has {matches}/45 next payments to X type, a share of {Fraction(matches, 45)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    options = parser.parse_args()
    first_after_split(classify_fourteen(options.pilot), options.pilot)
    if not options.pilot:
        two_services_from_six()
