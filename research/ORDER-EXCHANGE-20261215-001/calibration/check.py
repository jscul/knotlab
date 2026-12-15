"""Small literal checks of threshold calibration and a marked update."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, product


def join(missing, size, i, j):
    survive = [b for b in range(size) if b not in (i, j)]
    mixed = [tuple(v for v in range(1, 63) if v.bit_count() % 2 == parity)
             for parity in (0, 1)]
    result = set()
    for outside in range(1 << (size - 2)):
        base = sum(((outside >> pos) & 1) << b for pos, b in enumerate(survive))
        for six_parity, completions in enumerate(((1 << i, 1 << j), (0, (1 << i) | (1 << j)))):
            if all((base | fill) in missing for fill in completions):
                result.update(outside | (six << (size - 2)) for six in mixed[six_parity])
    return result


def measure(missing, size):
    allowed_counts, losses, offers = {}, {}, {}
    for pair in combinations(range(size), 2):
        i, j = pair
        mask = (1 << i) | (1 << j)
        unequal = [w for w in missing if ((w >> i) ^ (w >> j)) & 1]
        allowed_counts[pair] = (1 << (size - 1)) - len(unequal)
        losses[pair] = Fraction(sum((w ^ mask) not in missing for w in unequal), len(missing))
        offers[pair] = any((w ^ mask) in missing for w in missing)
    ordered = {d: n for n, d in enumerate(sorted(set(losses.values())))}
    return allowed_counts, {p: ordered[d] for p, d in losses.items()}, losses, offers


def key(i, j):
    return tuple(sorted((i, j)))


def recover(counts, ranks, n):
    if n == 8:
        z = 126
    else:
        usual = set()
        for i in range(n):
            row = Counter(counts[key(i, j)] for j in range(n) if i != j)
            usual.update(value for value, times in row.items() if times >= n - 6)
        assert len(usual) == 1
        z = (1 << n) - 2 * usual.pop()
    r = {p: 1 - 2 * Fraction((1 << (n - 1)) - value, z) for p, value in counts.items()}
    with_third = {p for p in r if r[p] and any(r[key(v, k)] for v in p for k in range(n) if k not in p)}
    representatives = [p for p in sorted(with_third) if ranks[p] == 0]
    sites = []
    for p in representatives:
        t = abs(r[p])
        if not any(set(p) & set(q) or r[key(p[0], q[0])] ** 2 == t * abs(r[q]) for q in sites):
            sites.append(p)
    calibrated = {0: Fraction(0)}
    for (i, j), corr in r.items():
        if not corr:
            continue
        h, m = Fraction(1), 0
        if (i, j) in with_third:
            for x, y in sites:
                t = abs(r[x, y])
                if x == i or y == j:
                    x, y = y, x
                if abs(r[key(i, x)] * r[key(y, j)]) == abs(corr) * t:
                    h *= 1 - t
                    m += 1
            d = (1 - h + (2 ** m - 1) * corr) / 2
        else:
            d = Fraction()
        assert calibrated.setdefault(ranks[i, j], d) == d
    return z, r, calibrated


def summarize(missing, size):
    counts, ranks, losses, offers = measure(missing, size)
    z, r, levels = recover(counts, ranks, size)
    assert z == len(missing)
    assert all(levels[rank] == losses[p] for p, rank in ranks.items() if rank in levels)
    assert all(ok == (losses[p] < Fraction(1, 2)) for p, ok in offers.items())
    remaining = set(range(size))
    blocks = []
    top = max(ranks.values())
    while remaining:
        block = [remaining.pop()]
        for i in block:
            neighbors = {j for j in remaining if ranks[key(i, j)] < top}
            remaining -= neighbors
            block.extend(neighbors)
        blocks.append(len(block))
    return dict(names=size, missing=z, actual_levels=list(map(str, sorted(set(losses.values())))),
                calibrated_by_correlation={rank: str(d) for rank, d in levels.items()},
                below_greatest_component_sizes=sorted(blocks), offered_pairs=sum(offers.values())), r, losses


def mixed_pair(sizes, a, b):
    """One pair in mixed groups a,b of a single odd-parity factor."""
    z = unequal = lost = 0
    for x, y in product((0, 1), repeat=2):
        by_parity = [[1, 0], [1, 0]]
        for group, size in enumerate(sizes):
            tested = []
            if group == a:
                tested.append((0, x))
            if group == b:
                tested.append((int(a == b), y))
            flip = sum(1 << position for position, _ in tested)
            local = [[0, 0], [0, 0]]
            for w in range(1, (1 << size) - 1):
                if all(((w >> position) & 1) == bit for position, bit in tested):
                    parity = w.bit_count() % 2
                    local[0][parity] += 1
                    if 0 < (w ^ flip) < (1 << size) - 1:
                        local[1][parity] += 1
            for test in (0, 1):
                even, odd = by_parity[test]
                e, o = local[test]
                by_parity[test] = [even * e + odd * o, even * o + odd * e]
        both, good = (ways[1] for ways in by_parity)
        z += both
        if x != y:
            unequal += both
            lost += both - good
    return z, 1 - 2 * Fraction(unequal, z), Fraction(lost, z)


def split_control():
    ten = [mixed_pair((4, 6), a, b) for a, b in ((0, 0), (1, 1), (0, 1))]
    big = [mixed_pair((6,) * 4, 0, b) for b in (0, 1)]
    assert ten == [(432, Fraction(-4, 27), 0), (432, Fraction(-1, 27), 0),
                   (432, 0, Fraction(1, 12))]
    assert big == [(7388160, Fraction(-931, 28860), 0), (7388160, 0, Fraction(977, 30784))]
    z = ten[0][0] ** 2 * big[0][0]
    trial = Fraction(1, 2) - Fraction(4, z)
    assert Fraction(1, 12) < trial < Fraction(1, 2)
    assert ((Fraction(1, 2) - trial) * z) % 4 == 0
    return dict(missing=z, part_sizes=[10, 10, 24],
                within_part_correlations=[str(t[1]) for t in ten[:2] + big[:1]],
                actual_levels=['0', str(big[1][2]), str(ten[2][2]), '1/2'],
                trial_greatest_passing_grid=str(trial))


def main(pilot):
    seed = {w for w in range(1, 255) if w.bit_count() % 2 == 0}
    results = {'seed': summarize(seed, 8)[0]}
    first = join(seed, 8, 0, 1)
    one, r, _ = summarize(first, 12)
    assert one['missing'] == 1920 and one['offered_pairs'] == 66
    assert one['below_greatest_component_sizes'] == [6, 6]
    cap = 1 << sum(s - 1 for s in one['below_greatest_component_sizes'])
    assert one['missing'] > cap
    assert r[0, 6] == 0
    results['first_birth'] = dict(one, two_part_parity_capacity=cap)
    if not pilot:
        second = join(first, 12, 0, 6)
        two, r, losses = summarize(second, 16)
        i, j = 0, 5  # one of the five survivors on either side of the second birth
        assert r[i, j] == Fraction(-1, 6975) and losses[i, j] == Fraction(448, 6975)
        z = len(second)
        u = (1 - r[i, j]) / 2
        opposite = z * (u - losses[i, j]) / 2
        equal = opposite + 4 * z * r[i, j] / 2
        after = join(second, 16, i, j)
        assert len(after) == 30 * opposite + 32 * equal
        fresh = 14  # the unspent old positions come before the six new positions
        fresh_fresh = sum(((w >> fresh) ^ (w >> (fresh + 1))) & 1 for w in after)
        fresh_old = sum((w ^ (w >> fresh)) & 1 for w in after)
        assert fresh_fresh == 16 * (opposite + equal)
        assert 2 * fresh_old == len(after)
        results['second_birth'] = dict(two, marked_r=str(r[i, j]), marked_d=str(losses[i, j]),
                                       opposite=int(opposite), equal=int(equal),
                                       next_missing=len(after), next_fresh_fresh_disagreements=fresh_fresh,
                                       next_fresh_old_disagreements=fresh_old)
        results['rank_nine_split'] = split_control()
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true', help='the seed and one join')
    main(parser.parse_args().pilot)
