"""Replay the no-return prefixes from the knot and check their complete terminal parts."""

from argparse import ArgumentParser
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "CROSSED-RETURN-20261214-001/profiles"))
from passive import EVEN_ENTRY, starting


def check_odd_part(cut, groups, singleton=()):
    names = tuple(name for group in groups for name in group) + tuple(singleton)
    scope = frozenset(names)
    physical = cut.state.part_of(names[0])
    assert physical.names == scope
    part, = (p for p in cut.factors if frozenset(p.names) == scope)
    bits = {name: 1 << j for j, name in enumerate(names)}
    expected_groups = [sum(bits[name] for name in group) for group in groups]
    compiled = []
    for block in part.blocks:
        entries = []
        for variable in block.vars:
            if isinstance(variable, tuple):
                entries.append((sum(bits[name] for name in variable), True))
            else:
                entries.append((bits[variable], False))
        compiled.append((entries, block.words))
    for word in range(1 << len(names)):
        expected = word.bit_count() % 2 == 1 and all(
            (word & mask) not in (0, mask) for mask in expected_groups
        )
        actual = word.bit_count() % 2 == part.parity
        for entries, words in compiled:
            key = 0
            for j, (mask, mixed) in enumerate(entries):
                subword = word & mask
                if mixed and subword in (0, mask):
                    actual = False
                    break
                key |= (subword.bit_count() % 2) << j
            actual = actual and key in words
        assert actual == expected, (names, word)
    return 1 << len(names)


def replay(depth):
    cut, numbering, root = starting(EVEN_ENTRY)
    ages = dict.fromkeys(root, 0)
    issued = []
    local_count = 0
    word_count = 0

    def pay(x, y):
        nonlocal cut, local_count
        a, b = ages.pop(x, None), ages.pop(y, None)
        fresh = numbering.pay(x, y)
        cut = cut.pay(numbering.tape[-1])
        local_count += 1
        if a is not None and a == b:
            ages.update(dict.fromkeys(fresh, a + 1))
            issued.append(frozenset(fresh))
        for group in issued:
            if group <= ages.keys():
                assert cut.state.part_of(min(group)).names != group
        return fresh

    def check_ages(names, age):
        assert all(ages.get(name) == age for name in names)

    four, six = root[2:], pay(root[0], root[1])
    side_parts = []
    for level in range(depth):
        check_ages(four, level)
        check_ages(six, level + 1)
        word_count += check_odd_part(cut, (four, six))
        after_six = pay(six[0], six[1])
        after_four = pay(four[0], four[1])
        unmarked = pay(four[2], after_four[0])
        new_sides = [(four[3], after_four[1:], unmarked)]
        four, six = six[2:], after_six
        for one, five, ordinary in side_parts:
            check_ages((one,), level - 1)
            check_ages(five, level)
            check_ages(ordinary, None)
            word_count += check_odd_part(cut, (five, ordinary), (one,))
            private = pay(one, five[0])
            receipt = pay(five[1], five[2])
            fresh = pay(five[3], receipt[0])
            new_sides.append((five[4], receipt[1:], fresh))
            word_count += check_odd_part(cut, (ordinary, private))
        side_parts = new_sides
    assert local_count == 1 + 3 * comb(depth + 1, 2)
    word_count += check_odd_part(cut, (four, six))
    for one, five, ordinary in side_parts:
        word_count += check_odd_part(cut, (five, ordinary), (one,))
    assert all(sum(ages.get(n, depth) < depth for n in p.names) <= 1
               for p in cut.state.parts)
    assert all(not group <= ages.keys() or ages[min(group)] > depth for group in issued)
    print(f"depth {depth}: {local_count} family payments, {word_count} local words checked")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=2)
    args = parser.parse_args()
    if args.depth < 1:
        parser.error("depth must be positive")
    replay(args.depth)
