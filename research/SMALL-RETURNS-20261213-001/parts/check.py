"""Small finite controls on the previously published normalized cover."""
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import prod
from pathlib import Path
import sys

bound = Path(__file__).resolve().parents[2] / 'OLD-MEETS-NEW-20261212-001' / 'bound'
sys.path.insert(0, str(bound))
from normalized import C, P, all_shapes, expand


def supplier_prices():
    values = [Fraction(1)] * 3
    for r in range(3, 9):
        values.append(max(
            ((2 * r - 2 * doubles) * values[r - 1] + doubles * values[r - 2])
            / (2 * r + 8 - doubles)
            for doubles in (0, 2 * (r // 2))))
    return values


def invalid_four(sizes, kinds, neighbors):
    """Count exactly the words on a branch conditional on its one shared bit."""
    @lru_cache(None)
    def message(v, parent):
        sides = [(1, 1, 1)] * sizes[v]
        sides.extend(message(w, v) for w in neighbors[v] if w != parent)
        change = sum(side[2] for side in sides) % 2
        parity = int(kinds[v] == P) * ((len(neighbors[v]) - 1) % 2)
        tally = [0, 0]
        for bits in product((0, 1), repeat=len(sides)):
            bit = (sum(bits) + parity) % 2
            if kinds[v] == C and (
                (not bit and not any(bits))
                or (bit == change and all(x == s[2] for x, s in zip(bits, sides)))
            ):
                continue
            tally[bit] += prod(s[x] for x, s in zip(bits, sides))
        return *tally, change

    for v, links in enumerate(neighbors):
        if kinds[v] == C and sizes[v] == 0 and len(links) == 4:
            messages = [message(w, v) for w in links]
            if all(m[2] == 0 for m in messages) and sum(a == b for a, b, _ in messages) >= 3:
                return True
    return False


def ordinary_masses(n):
    output = []
    for counts in product(range(n // 3 + 1), repeat=4):
        groups = [r for r, count in zip(range(3, 7), counts) for _ in range(count)]
        direct = n - sum(groups)
        if direct < 0:
            continue
        total = 2**direct * prod(2**r - 2 for r in groups)
        difference = int(not direct) * prod(-2 if r % 2 == 0 else 0 for r in groups)
        output.append((total + (-1)**(1 + len(groups)) * difference) // 2)
    return output


def summarize(n, values):
    total = ruled_out = below_one = zero_max = 0
    most = Fraction()
    for shape in all_shapes(n):
        sizes, kinds, neighbors = expand(shape)
        restrictive = [size for size, kind in zip(sizes, kinds) if kind == C]
        total += 1
        if invalid_four(sizes, kinds, neighbors):
            ruled_out += 1
            continue
        zero_max = max(zero_max, restrictive.count(0))
        price = Fraction(n, 28) + sum(values[r] for r in restrictive)
        below_one += price < 1
        most = max(most, price)
    masses = ordinary_masses(n)
    guarded = 2**(n - 9) * (4 * 30 + 2 * 32)
    assert guarded not in masses
    print(f'n={n} ordinary={len(masses)} guarded_words={guarded} cover={total} '
          f'excluded_four={ruled_out} remaining={total-ruled_out} '
          f'zero_max={zero_max} price_below_one={below_one} price_max={most}')


if __name__ == '__main__':
    for size in (10, 12):
        summarize(size, supplier_prices())
