"""Independent checks of the first-target and finite unused-copy invoices."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import comb
from pathlib import Path
import runpy


@cache
def old_hit(a, b):
    if min(a, b) < 3:
        return F(1)
    colors = 'a' * a + 'b' * b + 'w' * 6
    internal = F(0)
    for x, y in combinations(colors, 2):
        if 'w' not in (x, y):
            internal += old_hit(a - (x == 'a') - (y == 'a'), b - (x == 'b') - (y == 'b'))
    exterior = a * old_hit(a - 1, b) + b * old_hit(a, b - 1)
    return max(internal / comb(len(colors), 2), exterior / len(colors))


def direct_bound():
    paths = Counter({(5, 5): 1})
    denominator = 1
    for size in (16, 20, 24):
        following = Counter()
        for (a, b), multiplicity in paths.items():
            safe = 'a' * a + 'b' * b + 'o' * (size - 6 - a - b)
            for x, y in combinations(safe, 2):
                following[a - (x == 'a') - (y == 'a'), b - (x == 'b') - (y == 'b')] += multiplicity
        paths = following
        denominator *= comb(size, 2)
    principal = sum(count * old_hit(*row) for row, count in paths.items()) / denominator

    @cache
    def race(stage, draws, stop):
        if draws == stop:
            return F(1)
        local_rate = 2 + 4 * draws
        outside_rate = (16, 20, 8)[stage]
        value = local_rate * race(stage, draws + 1, stop)
        if stage < 2:
            safe_share = (F(20, 120), F(46, 190))[stage]
            value += outside_rate * safe_share * race(stage + 1, draws, stop)
        return value / (local_rate + outside_rate)

    early = F(128, 455)
    small = early * race(0, 0, 4) + (1 - early) * race(0, 0, 5)
    print('gate, using positive clock races:', principal, small, principal + small)
    assert principal + small == F(22346422313, 283391685720)
    return principal + small


def check_reservations():
    literal = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'review' / 'check_thin.py'))
    lift = literal['lift']

    def menu(table, names):
        good = [i for i, bit in enumerate(table) if bit]
        parts = []
        unseen = set(range(len(names)))
        while unseen:
            first = min(unseen)
            connected = {first}
            for i in unseen - {first}:
                mask = (1 << first) + (1 << i)
                if any(table[w ^ mask] for w in good):
                    connected.add(i)
            parts.append([names[i] for i in sorted(connected)])
            unseen.difference_update(connected)
        return parts

    def project(table, names, kept):
        indices = [names.index(n) for n in kept]
        result = bytearray(1 << len(kept))
        for w, yes in enumerate(table):
            if yes:
                result[sum(((w >> i) & 1) << j for j, i in enumerate(indices))] = 1
        return result, kept

    seed = bytearray(0 < w < 63 and w.bit_count() % 2 == 0 for w in range(64))
    source = (seed, ['Q' + str(i) for i in range(6)])
    ten = lift(*source, 'Q0', 'Q1', 'A')
    standard = lift(*ten, 'Q2', 'Q3', 'B')
    bad = [lift(*ten, x, y, 'B') for x, y in [('Q2', 'A0'), ('A0', 'A1')]]
    assert all(len(menu(*state)) == 1 for state in [standard] + bad)
    counts = [sum(state[0]) for state in [standard] + bad]
    assert counts[0] not in counts[1:]
    print('14-name table counts, ready/cross/inner:', counts)
    for x, y, wanted in [('A0', 'B0', [2, 16]), ('Q4', 'A0', [6, 12]),
                         ('A0', 'A1', [18]), ('Q4', 'Q5', [18])]:
        state = lift(*standard, x, y, 'F')
        parts = sorted(menu(*state), key=len)
        assert list(map(len, parts)) == wanted
        print('14-name pair and resulting sizes:', x, y, wanted)
        if len(parts) == 1:
            continue
        small = project(*state, parts[0])[0]
        if wanted[0] == 2:
            assert list(small) == [0, 1, 1, 0]
        else:
            assert small == seed
        large = project(*state, parts[1])
        # Every pair is represented modulo permutations of each original list.
        representatives = {}
        for left, right in combinations(parts[1], 2):
            representatives.setdefault(tuple(sorted((left[0], right[0]))), (left, right))
        for left, right in representatives.values():
            following = lift(*large, left, right, 'N')
            assert list(map(len, menu(*following))) == [wanted[1] + 4]


SCALE = 10**18
SIZES = (2, 6, 10, 14, 12, 16, 16, 20, 18)


def ceil_div(x, y):
    return (x + y - 1) // y


def horizon(n, caps):
    gate_value = [0] * (n + 1)
    value = [0] * len(SIZES)
    unused, constant = SCALE, 0
    for t in range(n, 1, -1):
        pair, six, ten, bad, twelve, other16, issued16, twenty, eighteen = value
        gate_value[t] = constant + max(0, unused + pair + issued16)
        size = 18 + 4 * (t - 1)
        possible = (36 * (unused + pair + issued16) + 24 * (six + twelve)
                    + 31 * eighteen)
        # Round the common payment up FIRST, using it in both constant and
        # reserved corrections. Its net multiplier is unreserved mass / size.
        loose = max(0, ceil_div(possible, 91))
        at_touch = (six, ten, ceil_div(39 * bad, 45), 0, other16, 0, twenty, 0, 0)
        value = [old + ceil_div(r * (future - loose - old), size)
                 for r, old, future in zip(SIZES, value, at_touch)]
        constant += loose
        unused += ceil_div(-18 * unused, size)
    increments = []
    record = 0
    for j, worth in enumerate(gate_value):
        if worth > record:
            increments.append((F(worth - record, SCALE), F(35, (2*j + 3) * (2*j + 5))))
            record = worth
    return [sum((w * min(p, law) for w, law in increments), F(0)) for p in caps]


def scan(p):
    caps = (F(1, 10), p)
    largest = [(F(0), 0) for _ in caps]
    stopped = [False] * len(caps)
    for n in range(1, 500):
        for j, answer in enumerate(horizon(n, caps)):
            if stopped[j]:
                continue
            if answer < 1:
                largest[j] = max(largest[j], (answer, n))
            else:
                print('cap, largest successful (n, upward trillionths), first unpaid:',
                      caps[j], largest[j][1], ceil_div(10**12 * largest[j][0].numerator,
                                                       largest[j][0].denominator), n,
                      ceil_div(10**12 * answer.numerator, answer.denominator))
                stopped[j] = True
        if all(stopped):
            break
    assert all(stopped)


if __name__ == '__main__':
    check_reservations()
    scan(direct_bound())
