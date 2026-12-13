"""Check the finite parity slices used in the first-departure proof."""

import argparse
from itertools import combinations


def root_rows(m, entrance):
    left = range(m // 2)
    right = range(m // 2, m)
    private_bit = 1 << m
    singleton = {1 << place for place in range(m)}
    if entrance == 0:
        return singleton | {private_bit}
    return {0} | {
        (1 << i) | (1 << j) for i in left for j in right
    } | {private_bit | item for item in singleton}


def covers(rows, *changes):
    shifts = {0}
    for change in changes:
        shifts |= {item ^ change for item in shifts}
    return any(all(word ^ shift in rows for shift in shifts) for word in rows)


def check_root(m):
    actual = root_rows(m, 0)
    odd = root_rows(m, 1)
    half = m // 2
    f_count = 0
    no_shortcut = 0
    shortcut = 0
    # m-1 is the distinguished terminal. The others are the regular tens.
    for i, j in combinations(range(m - 1), 2):
        f = (1 << i) | (1 << j)
        same_half = (i < half) == (j < half)
        if same_half:
            opposite = range(half, m) if i < half else range(half)
            a, b = list(opposite)[:2]
            watch = (1 << a) | (1 << b)
        else:
            watch = (1 << i) | (1 << m)
        assert covers(actual, watch)
        assert not covers(actual, watch, f)
        assert covers(odd, watch, f)
        after = {word for word in actual if word ^ f in actual}
        omitted = {word for word in odd if word ^ f in odd}
        for k in range(m - 1):
            if k == i or k == j:
                continue
            test = 1 << k
            assert not any(word & test for word in after)
            permits_odd = any(word & test for word in omitted)
            expected = same_half and (k < half) != (i < half)
            assert permits_odd == expected
            if permits_odd:
                shortcut += 1
            else:
                no_shortcut += 1
        f_count += 1
    print(f"{m} terminals: {f_count} middle crosses by group, "
          f"{no_shortcut} outgoing choices without a direct link, "
          f"{shortcut} with one")


def check_leaf():
    # Old slots in order Q5,Q6,A1..A6,B1..B6, after the second double.
    f = (1 << 2) | (1 << 8)
    watch = 1 | (1 << 3)
    for entrance in (0, 1):
        rows = set()
        for word in range(1 << 14):
            a = (word >> 2) & 63
            b = (word >> 8) & 63
            if a in (0, 63) or b in (0, 63):
                continue
            if word.bit_count() % 2 != entrance:
                continue
            if entrance == 0 and a.bit_count() % 2 and b.bit_count() % 2:
                continue
            rows.add(word)
        assert covers(rows, watch)
        assert covers(rows, f)
        assert covers(rows, watch, f) == bool(entrance)
        print(f"physical leaf entrance {entrance}: "
              f"watched flip after payment {bool(entrance)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sizes", type=int, nargs="*", default=[8, 16])
    args = parser.parse_args()
    for size in args.sizes:
        if size < 6 or size % 2:
            parser.error("use an even size of at least six")
        check_root(size)
    check_leaf()
