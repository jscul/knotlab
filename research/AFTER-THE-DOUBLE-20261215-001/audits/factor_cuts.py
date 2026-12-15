"""List the parity-separated cuts of the fourteen-name prepayment relation."""

from itertools import product


def target_words():
    for first, second, center in product(range(1, 63), range(1, 63), range(4)):
        p_first = first.bit_count() % 2
        p_second = second.bit_count() % 2
        if p_first and p_second:
            continue
        if (p_first + p_second + center.bit_count()) % 2 == 0:
            yield first | (second << 6) | (center << 12)


def mask_of_size(count):
    return (1 << count) - 1


def factors_at_each_parity(words, mask):
    left = [set(), set()]
    right = [set(), set()]
    for word in words:
        one = word & mask
        sector = one.bit_count() % 2
        left[sector].add(one)
        right[sector].add(word ^ one)
    # The observed words are contained in this disjoint union of products.
    return len(words) == sum(len(x) * len(y) for x, y in zip(left, right))


if __name__ == "__main__":
    words = list(target_words())
    passing = []
    for a, b, t in product(range(7), range(7), range(3)):
        if not 2 <= a + b + t <= 12:
            continue
        mask = mask_of_size(a) | (mask_of_size(b) << 6) | (mask_of_size(t) << 12)
        if factors_at_each_parity(words, mask):
            passing.append((a, b, t))
    assert len(words) == 5640
    assert passing == [
        (0, 0, 2), (0, 6, 0), (0, 6, 2),
        (6, 0, 0), (6, 0, 2), (6, 6, 0),
    ]
    print(len(words), "words;", len(passing), "nontrivial ordered cuts", passing)
