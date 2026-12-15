"""Independent exact check of the matching formula using labelled opening names."""

import argparse
import json
from fractions import Fraction
from itertools import permutations
from math import comb, factorial
from pathlib import Path


def matchings(names):
    if not names:
        yield ()
        return
    first, *rest = names
    for i, mate in enumerate(rest):
        for tail in matchings(rest[:i] + rest[i + 1:]):
            yield ((first, mate),) + tail


def triple_payments(matching, triples):
    events = []
    for triple in triples:
        touched = [i for i, pair in enumerate(matching) if triple.intersection(pair)]
        if len(touched) != 2:
            return None
        internal = next(i for i in touched if triple.issuperset(matching[i]))
        external = next(i for i in touched if i != internal)
        events.append((internal, external))
    return events


def event_factor(size, groups):
    triples = [set(range(3 * j, 3 * j + 3)) for j in range(groups)]
    total = Fraction()
    for matching in matchings(range(size)):
        events = triple_payments(matching, triples)
        if events is None:
            continue
        for order in permutations(range(len(matching))):
            consumed = set()
            weight = Fraction(1)
            for t, payment in enumerate(order):
                pinned = sum(internal in consumed for internal, _ in events)
                waiting = {internal for internal, external in events
                           if internal not in consumed and external in consumed}
                ordinary = size + 4 * t - 6 * pinned - 2 * len(waiting)
                degree = 1 if payment in waiting else ordinary - 1
                weight *= Fraction(2, degree)
                consumed.add(payment)
            total += weight
    return total / factorial(size // 2)


def prices(size, groups):
    free = size - 3 * groups
    immediate = Fraction(2, size - 1) * (
        Fraction(3 * groups, 5) + Fraction(9 * comb(groups, 2), size - 1)
        + Fraction(3 * groups * free, size + 1) + Fraction(comb(free, 2), size + 3)
    )
    remaining = size // 2 - groups
    terminal = Fraction(2 * groups, 3) + Fraction(6 * remaining, 6 * remaining + 3)
    return immediate, event_factor(size, groups), terminal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true', help='one six-name, one-triple check')
    args = parser.parse_args()
    direct = json.loads(Path(__file__).with_name('results.json').read_text())['factors']
    specs = [(6, 1, ('one_triple6_even',))]
    if not args.pilot:
        specs += [(6, 0, ('free6_odd',))]
        for groups, name in enumerate(('free', 'one_triple', 'two_triples')):
            specs.append((8, groups, (name + '8_even', name + '8_odd')))
    for size, groups, names in specs:
        expected = prices(size, groups)
        for name in names:
            fields = ('immediate_score', 'interleaving_factor', 'mean_terminal_score')
            assert expected == tuple(Fraction(direct[name][key]) for key in fields), name
        print(size, groups, *(str(value) for value in expected))

    # Deliberately retain the initial family's entire size as the competing part.
    # A forced two-name payment in the exact rule then has a falsely low price.
    if not args.pilot:
        uniform_degrees = (7, 11, 15, 19)
        wrong = Fraction(3 * 15)  # three internal pair choices, then 15 matchings of six names
        for degree in uniform_degrees:
            wrong *= Fraction(2, degree)
        assert wrong != Fraction(direct['one_triple8_even']['interleaving_factor'])
        print('flattened one-triple competitor control:', wrong)


if __name__ == '__main__':
    main()
