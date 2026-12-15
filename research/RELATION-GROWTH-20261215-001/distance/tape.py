"""Price the two-payment diagnostic at the twelve rank-three representatives."""

from collections import Counter
from fractions import Fraction
from time import perf_counter
import argparse
import json

from openings import CROSS, FOUR_A, WITHIN, pair_classes, physical_projection


def shares_part(sizes, missing, i, j):
    """Offer one member of each group iff a missing word still misses after both flip."""
    assert i != j
    for w in missing:
        v = list(w)
        for u in (-1, 1):
            v[i] = w[i] + u
            if not 0 <= v[i] <= sizes[i]:
                continue
            for t in (-1, 1):
                v[j] = w[j] + t
                if 0 <= v[j] <= sizes[j] and tuple(v) in missing:
                    return True
    return False


def new_part(sizes, missing):
    fresh = len(sizes) - 1
    assert sizes[fresh] == 6 and all(0 < w[fresh] < 6 for w in missing)
    return 6 + sum(size for i, size in enumerate(sizes[:fresh])
                   if size and shares_part(sizes, missing, i, fresh))


def next_classes(schedule, groups):
    for i, j, mass in pair_classes(tuple(map(len, groups))):
        pair = groups[i][0], groups[j][int(i == j)]
        yield (i, j), mass, schedule + (pair,)


def prices(pilot=False):
    t = perf_counter()
    if pilot:
        _, sizes, h = physical_projection(FOUR_A)
        s = new_part(sizes, h)
        assert s == 24
        return {'part': s, 'seconds': perf_counter() - t}
    rows = {}
    gap_one = {}
    for name, second in [('within', WITHIN), ('cross', CROSS)]:
        groups, _, _ = physical_projection(second)
        snapshots = []
        averaged = Fraction(0)
        for paid, mult, third in next_classes(second, groups):
            old, sizes, h = physical_projection(third)
            assert new_part(sizes, h) == 20
            bins = Counter()
            for _, cost, fourth in next_classes(third, old):
                _, sizes4, h4 = physical_projection(fourth)
                bins[new_part(sizes4, h4)] += cost
            assert sum(bins.values()) == 190
            price = sum(Fraction(c, 190) * Fraction(30, 24*(s-1)) for s, c in bins.items())
            averaged += Fraction(mult, 120)*price
            snapshots.append({'third_paid_groups': paid, 'third_pairs': mult,
                              'fourth_pairs_by_new_part_size': dict(sorted(bins.items())),
                              'two_payment_probability_at_rank_three': str(price)})
        rows[name] = snapshots
        gap_one[name] = str(averaged)
    # A cross of the two surviving triples in A releases two pairs.
    _, sizes, h = physical_projection(FOUR_A + ((6, 12),))
    control = new_part(sizes, h)
    assert control == 24 and sum(sizes) == 28
    return {'rank_three': rows, 'one_payment_gap_from_rank_two': gap_one,
            'splitting_control': {'new_part': control, 'all_names': sum(sizes)},
            'seconds': perf_counter() - t}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    print(json.dumps(prices(parser.parse_args().pilot), indent=2))
