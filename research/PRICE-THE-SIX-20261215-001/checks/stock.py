"""Independent integer upper bounds for the two ordinary openings."""
from fractions import Fraction
from functools import lru_cache
import sys


SCALE = 10_000_000
SIZES = (3, 4, 5, 6)


def up(n, d):
    return (n + d - 1) // d


def count_bound(depth):
    @lru_cache(None)
    def bill(counts, steps):
        a = sum(r * c for r, c in zip(SIZES, counts))
        ng = sum(counts)
        w = a - 2 * ng
        if w >= 38:
            excess = w - 20
            return up(15 * SCALE * 4**excess, 2 * 5**excess)
        cap = (15 * SCALE // 2) if ng == 1 else (45 * SCALE // 8)
        if ng != counts[1]:
            cap = min(cap, 5 * SCALE // 2)
        if steps == 0:
            return cap

        full = 0
        sparse = 0
        for i, ci in enumerate(counts):
            if ci == 0:
                continue
            r = SIZES[i]
            remove = list(counts)
            remove[i] -= 1
            if ng == 1:
                full += r * (r - 1) * (a + 4) * SCALE
                sparse += r * (r - 1) * SCALE
            else:
                full += ci * r * (r - 1) * bill(tuple(remove), steps - 1)

            # An ordered payer of size r with an outside partner.
            shortened = remove.copy()
            if i > 0:
                shortened[i - 1] += 1
            cross = shortened.copy()
            cross[3] += 1
            sparse += 2 * ci * r * bill(tuple(cross), steps - 1)

            # Choose two ordered payers in different old groups.
            for j, nj in enumerate(remove):
                if nj == 0:
                    continue
                cross = shortened.copy()
                cross[j] -= 1
                if j > 0:
                    cross[j - 1] += 1
                cross[3] += 1
                full += ci * r * nj * SIZES[j] * bill(tuple(cross), steps - 1)
        return min(cap, max(up(full, (a - 1) * (a + 2)),
                            up(sparse, 2 * a + 2)))

    for start in ((0, 1, 0, 2), (0, 0, 2, 1)):
        value = bill(start, depth)
        print(depth, start, value, '/', SCALE)
    print(bill.cache_info())


if __name__ == "__main__":
    # A double while w >= 20 has probability at most 5/29 per tracked touch.
    assert Fraction(5, 29) * Fraction(5, 4)**4 + Fraction(24, 29) * Fraction(4, 5)**2 < 1
    count_bound(int(sys.argv[1]))
