"""Check the local two-completion steps in the rooted-branch induction."""

from argparse import ArgumentParser
from itertools import product


def words(length):
    return product((0, 1), repeat=length)


def admits(kind, boundary, odd_children, retained_even=()):
    row = (boundary, *odd_children, *retained_even)
    if sum(row) % 2:
        return False
    if kind == "P":
        return True
    mask = (len(odd_children) % 2, *((1,) * len(odd_children)), *((0,) * len(retained_even)))
    return any(row) and row != mask


def double(kind, boundary, tail, issue_parity):
    # In reverse, the required old pair sum is one plus the issue parity.
    return all(
        admits(kind, boundary, (first, first ^ 1 ^ issue_parity, *tail))
        for first in (0, 1)
    )


def check(kind, count):
    if kind == "C" and count <= 1:
        for boundary, held, *children in words(2 + count):
            expected = held == 1 and boundary == 1 ^ sum(children)
            assert admits(kind, boundary, children, (held,)) == expected
        return
    if count < 2:
        for boundary, *children in words(1 + count):
            assert admits(kind, boundary, children) == (boundary == sum(children))
        return
    if kind == "C" and count == 2:
        for boundary, first, second in words(3):
            assert admits(kind, boundary, (first, second)) == (boundary == 1 and first != second)
        return
    for boundary in (0, 1):
        # The first ordinary payment cannot itself extinguish this sector.
        if any(admits(kind, boundary, w) for w in words(count)):
            assert any(double(kind, boundary, w, d) for w in words(count - 2) for d in (0, 1))
        for tail in words(count - 2):
            if kind == "C" and count == 3:
                assert not double(kind, boundary, tail, 1)
                assert double(kind, boundary, tail, 0) == (boundary != tail[0])
            else:
                assert double(kind, boundary, tail, 1) == admits(kind, boundary, tail)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--maximum", type=int, default=8)
    maximum = parser.parse_args().maximum
    for k in range(maximum + 1):
        for name in ("P", "C"):
            check(name, k)
    print(f"Rooted parity and restrictive tables passed for 0 through {maximum} changing children.")
