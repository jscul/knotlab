"""Direct named-word check of the sharp sixteen-name example in near.md."""
from itertools import combinations
from functools import reduce
from operator import xor


def main():
    n = 16
    full = (1 << (1 << n)) - 1
    high = [(full // ((1 << (1 << i)) + 1)) << (1 << i) for i in range(n)]
    low = [full ^ h for h in high]

    # Three mixed-fives and one free letter have required total 1+3 = 0.
    table = full ^ reduce(xor, high)
    predicted = set()
    for start in (0, 5, 10):
        a, b, *tail = range(start, start + 5)
        parity = reduce(xor, (high[i] for i in tail))
        table &= (high[a] ^ high[b]) | (high[b] ^ parity)
        predicted.update((x, y) for x in (a, b) for y in tail)

    def flip(words, i):
        shift = 1 << i
        return ((words & high[i]) >> shift) | ((words & low[i]) << shift)

    qualifying = set()
    for a, b in combinations(range(n), 2):
        both = table & flip(flip(table, a), b)
        assert both
        # With both old orientations available, flipping a is the receipt parity probe.
        parts = [[a, 6]]
        for old in range(n):
            if old in (a, b):
                continue
            for group in parts:
                if both & flip(flip(both, old), group[0]):
                    group[1] += 1
                    break
            else:
                parts.append([old, 1])
        if [p[1] for p in parts] == [8, 12]:
            qualifying.add((a, b))
    assert qualifying == predicted
    print(f'missing_words={table.bit_count()} inputs=120 receipt8_other12={len(qualifying)}')


if __name__ == '__main__':
    main()
