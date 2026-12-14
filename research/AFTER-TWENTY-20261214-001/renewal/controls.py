"""Check the stated parity slices and fixed watches. No history search."""

import argparse
from itertools import product


def words(length):
    return product(range(2), repeat=length)


def mixed(bits):
    return len(set(bits)) == 2


def offered(table, first, second):
    for word in table:
        flipped = list(word)
        flipped[first] ^= 1
        flipped[second] ^= 1
        if tuple(flipped) in table:
            return True
    return False


def arm_watch(doubles, j):
    # All deeper residual groups and the unspent terminal tail are mixed.
    # Their aggregate parity e can be either bit. Conditional on e the
    # same physical background works in every backward orientation.
    before = set()
    for d2, d3, d4, f1, f2, f_tail, e in words(7):
        f_parity = f1 ^ f2 ^ f_tail
        for d1 in range(2):
            t1 = 1 ^ f_parity ^ d1
            d = (d1, d2, d3, d4)
            if (sum(d) + t1 + e + doubles) % 2 != j:
                break
            if not j and not mixed(d):
                break
        else:
            before.add((d2, d3, d4, f1, f2, f_tail, e))

    after = set()
    for d3, d4, f2, f_tail, e, last_receipt in words(6):
        if all(
            (d2, d3, d4, 1 ^ last_receipt ^ d2, f2, f_tail, e) in before
            for d2 in range(2)
        ):
            after.add((d3, d4, f2, f_tail, e, last_receipt))
    assert before and after
    return offered(before, 1, 4), offered(after, 0, 2)


def older_watch(q):
    # r1 r2 r3 c3 c4 t j. The original four contributes 1+c3+c4+j
    # and the original singleton is the surviving triple's 1+t.
    before = {
        word
        for word in words(7)
        if (q or mixed(word[:3]))
        and (word[3] != word[4] or not word[6])
        and sum(word) % 2 == q
    }
    after = set()
    for r2, r3, c4, t, j, receipt in words(6):
        if all(
            (r1, r2, r3, 1 ^ receipt ^ r1, c4, t, j) in before
            for r1 in range(2)
        ):
            after.add((r2, r3, c4, t, j, receipt))
    assert before and after
    return offered(before, 1, 5), offered(after, 0, 3)


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    for doubles, j in ([(2, 0)] if args.pilot else product((2, 3), range(2))):
        result = arm_watch(doubles, j)
        assert result == (True, bool(j)), (doubles, j, result)
        print("arm", doubles, j, result)
    if not args.pilot:
        for q in range(2):
            result = older_watch(q)
            assert result == (True, bool(q)), (q, result)
            print("from 35", q, result)


if __name__ == "__main__":
    main()
