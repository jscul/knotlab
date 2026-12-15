"""Early competing draws from an isolated mixed even six. No imported growth code."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import comb
import sys


def offsets(i, j, x, y, length):
    a = [0]*length
    a[i] += x
    a[j] += y
    return tuple(a)


def plus(a, b):
    return tuple(x+y for x, y in zip(a, b))


def shorten(a, b):
    return tuple(x-y for x, y in zip(a, b))


def choices(size, words):
    """One class per pair of issue IDs. Test both orientations in the old relation."""
    n = len(size)
    degree = [1]*n  # part size, including self
    classes = []
    for i, j in combinations_with_replacement(range(n), 2):
        count = comb(size[i], 2) if i == j else size[i]*size[j]
        if count == 0:
            continue
        z = offsets(i, j, 1, 1, n)
        neighbour = offsets(i, j, 1, 0, n)
        legal = False
        for row in words:
            for r, s in [(z, (0,)*n), (neighbour, shorten(z, neighbour))]:
                rem = shorten(row, r)
                if all(0 <= x <= y for x, y in zip(rem, shorten(size, z))) and plus(rem, s) in words:
                    legal = True
                    break
            if legal:
                break
        if legal:
            classes.append((i, j, count))
            degree[i] += size[j] - (i == j)
            if i != j:
                degree[j] += size[i]
    weight = F(0)
    for i, j, count in classes:
        assert degree[i] == degree[j] > 1
        p = F(2*count, sum(size)*(degree[i]-1))
        weight += p
        yield i, j, p
    assert weight == 1


def born(size, words, i, j):
    n = len(size)
    z = offsets(i, j, 1, 1, n)
    remaining = shorten(size, z)
    opts = [offsets(i, j, 1, 0, n), (0,)*n]
    new = set()
    for x in product(*(range(a+1) for a in remaining)):
        for parity, choice in enumerate(opts):
            if plus(x, choice) in words and plus(x, shorten(z, choice)) in words:
                for k in range(2-parity, 6, 2):
                    new.add(x+(k,))
    assert new
    return remaining+(6,), new


def count(limit):
    seen = Counter()
    payments = Counter()
    case = Counter()

    def walk(size, actual, other, tape=(), p=F(1)):
        n = len(tape)
        seen[n] += 1
        if n:
            # The first three services have no earlier detached six. For a fourth,
            # count all intact even issues, including any that already detached.
            for k, r in enumerate(size):
                if k and r == 6 and all(w[k] % 2 == 0 for w in actual):
                    assert {w[k] for w in actual} == {2, 4}
                    odd = any(w[k] % 2 for w in other)
                    payments[n, odd] += p
                    if n <= 3:
                        case[tape, k, odd] += p
        if n == limit:
            return
        for i, j, price in choices(size, actual):
            s, a = born(size, actual, i, j)
            _, b = born(size, other, i, j)
            walk(s, a, b, tape+((i, j),), p*price)
    walk((6,), {(2,), (4,)}, {(1,), (3,), (5,)})
    print("Number of ordered classes", sorted(seen.items()))
    print("Even isolated issues, by service and whether odd in the other replay")
    for item in sorted(payments):
        print(item, payments[item])
    print("Through service three")
    for key in sorted(case):
        print(key, case[key])


if __name__ == "__main__":
    count(int(sys.argv[1]))
