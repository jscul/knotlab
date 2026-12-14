"""Small exhaustive local checks for the two structural bounds in proof.md."""

from fractions import Fraction
from itertools import combinations, product


def can_flip(words, mask):
    return any(word ^ mask in words for word in words)


def pair_checks():
    tested = 0
    paid = 0
    for left, right in product((3, 4), repeat=2):
        for residual in range(3):
            names = left + right + residual
            first_group = (1 << left) - 1
            second_group = ((1 << right) - 1) << left
            all_names = tuple(range(names))
            pair_masks = tuple((1 << a) + (1 << b) for a, b in combinations(all_names, 2))
            for exterior in range(1, 1 << (1 << residual)):
                for parity in range(2):
                    table = {
                        word for word in range(1 << names)
                        if word.bit_count() % 2 == parity
                        and 0 < (word & first_group) < first_group
                        and 0 < (word & second_group) < second_group
                        and exterior >> (word >> (left + right)) & 1
                    }
                    if not all(can_flip(table, mask) for mask in pair_masks):
                        continue
                    tested += 1
                    for x, y in ((0, 1), (0, left)):
                        inputs = (1 << x) + (1 << y)
                        surviving = set(all_names) - {x, y}
                        outcomes = [set(), set()]
                        for word in table:
                            if word >> x & 1 or word ^ inputs not in table:
                                continue
                            fresh_parity = 1 ^ (word >> y & 1)
                            outcomes[fresh_parity].add(word & ~inputs)
                        released = []
                        if y == left:
                            if left == 3:
                                released.append(set(range(1, left)))
                            if right == 3:
                                released.append(set(range(left + 1, left + right)))
                        for a, b in combinations(surviving, 2):
                            actual = any(can_flip(t, (1 << a) + (1 << b)) for t in outcomes)
                            expected = not any((a in group) != (b in group) for group in released)
                            assert actual == expected, (left, right, residual, exterior, parity, x, y, a, b)
                        if y == left:
                            for a in surviving:
                                # A receipt name flips when a single old name toggles
                                # between the two receipt parity slices.
                                joins_receipt = any(word ^ (1 << a) in outcomes[1] for word in outcomes[0])
                                assert joins_receipt == all(a not in group for group in released)
                        paid += 1
    return tested, paid


def four_row_checks():
    cases = 0
    for arity in (5, 6):
        for parity in range(2):
            layer = {word for word in range(1 << arity) if word.bit_count() % 2 == parity}
            for places in combinations(range(arity), 3):
                trio = sum(1 << place for place in places)
                fibers = {word & ~trio for word in layer}
                assert len(fibers) == 1 << (arity - 3)
                for holes in combinations(layer, 2):
                    assert fibers - {word & ~trio for word in holes}
                    cases += 1
    even_four = {word for word in range(16) if word.bit_count() % 2 == 0}
    assert {word & 8 for word in even_four} == {0 & 8, 15 & 8}
    return cases


def intact_receipt_checks():
    predicates = 0
    offered = 0
    receipt = (1 << 6) - 1
    for outside_count in range(3):
        names = 6 + outside_count
        for allowed in range(1, 1 << (2 << outside_count)):
            table = set()
            for word in range(1 << names):
                word_on_receipt = word & receipt
                if word_on_receipt in (0, receipt):
                    continue
                local_state = 2 * (word >> 6) + word_on_receipt.bit_count() % 2
                if allowed >> local_state & 1:
                    table.add(word)
            # Even output means both old assignments on slots zero and one
            # must work, one 01 and the other 10.
            kept = {word & ~3 for word in table if word & 3 == 1 and word ^ 3 in table}
            assert kept
            for x, y in combinations(range(2, names), 2):
                mask = (1 << x) + (1 << y)
                if can_flip(table, mask):
                    assert can_flip(kept, mask)
                    offered += 1
            predicates += 1
    return predicates, offered


if __name__ == "__main__":
    print("Complete ordinary tables and local payments:", pair_checks())
    print("Five- and six-place tests with two holes:", four_row_checks())
    theta_exp = Fraction(17, 16)
    gap = 4 * (1 - theta_exp ** (-2)) - 6 * (theta_exp - 1)
    assert gap == Fraction(189, 2312)
    print("Exponential drift margin:", gap)
    print("Intact-receipt predicates and preserved offers:", intact_receipt_checks())
