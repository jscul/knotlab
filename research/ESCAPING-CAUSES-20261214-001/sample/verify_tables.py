"""Verify the small holder-table step in the no-odd-issue invariant."""

from itertools import combinations


def main():
    tested = 0
    for width in range(1, 5):
        parity_class = tuple(row for row in range(1 << width) if row.bit_count() % 2 == 0)
        for extra_count in range(2):
            for extra in combinations(parity_class[1:], extra_count):
                available = set(parity_class).difference((0, *extra))
                if not available:
                    continue
                tested += 1
                for bit in (1 << i for i in range(width)):
                    values = {bool(row & bit) for row in available}
                    assert values != {False}
                    if values == {True}:
                        assert width <= 3
                        assert {row ^ bit for row in available} == {
                            row for row in range(1 << width) if not row & bit and row.bit_count() % 2 == 1
                        }
    print(f"{tested} nonempty even tables with at most two exclusions passed.")


if __name__ == "__main__":
    main()
