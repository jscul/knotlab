"""Enumerate five-knot starts by first exhausting relabellings of the shared distinctions."""

from collections import Counter
from itertools import combinations, permutations, product
from operator import itemgetter


PAIRS = tuple(combinations(range(5), 2))
ORDERS = tuple(permutations(range(5)))
PAIR_ORDER = tuple(
    itemgetter(*(PAIRS.index(tuple(sorted((order[a], order[b])))) for a, b in PAIRS))
    for order in ORDERS
)
LOOSE_ORDER = tuple(itemgetter(*order) for order in ORDERS)
UNDO_ORDER = tuple(itemgetter(*(order.index(i) for i in range(5))) for order in ORDERS)


def connected(mult):
    # All five must be reachable from knot 0 through nonzero shared multiplicities.
    reached = {0}
    for _ in range(4):
        for (a, b), count in zip(PAIRS, mult):
            if count and (a in reached or b in reached):
                reached.update((a, b))
    return len(reached) == 5


class Population:
    def __init__(self):
        self.representatives = {}
        self.relabs = {}
        for mult in product(range(3), repeat=10):
            if mult in self.relabs:
                continue
            fixes = []
            for i, transform in enumerate(PAIR_ORDER):
                image = transform(mult)
                self.relabs.setdefault(image, (mult, i))
                if image == mult:
                    fixes.append(i)
            if connected(mult):
                self.representatives[mult] = fixes
        assert len(self.relabs) == 3 ** 10

    def key(self, start):
        n, meetings, loose = start
        assert n == 5 and len(loose) == n
        labelled = [0] * len(PAIRS)
        for a, b, count in meetings:
            place = PAIRS.index(tuple(sorted((a, b))))
            assert not labelled[place] and count in (1, 2)
            labelled[place] = count
        mult, transform = self.relabs[tuple(labelled)]
        restored = UNDO_ORDER[transform](loose)
        return mult, min(LOOSE_ORDER[i](restored) for i in self.representatives[mult])

    def starts(self, sizes):
        """Yield a representative and its number of distinct labellings of the five knots."""
        for mult, fixes in self.representatives.items():
            shared = sum(mult)
            if shared > max(sizes):
                continue
            places = [0] * 5
            for (a, b), count in zip(PAIRS, mult):
                places[a] += count
                places[b] += count
            options = [range(max(0, 3 - p), 3) for p in places]
            seen = set()
            for loose in product(*options):
                if shared + sum(loose) not in sizes or loose in seen:
                    continue
                equivalents = {LOOSE_ORDER[i](loose) for i in fixes}
                seen.update(equivalents)
                assert loose == min(equivalents)
                yield (mult, loose), len(ORDERS) // len(fixes) * len(equivalents)


def holdings(key):
    mult, loose = key
    next_name = 0
    knots = [[] for _ in range(5)]
    for (a, b), count in zip(PAIRS, mult):
        names = range(next_name, next_name + count)
        knots[a].extend(names)
        knots[b].extend(names)
        next_name += count
    for knot, count in zip(knots, loose):
        knot.extend(range(next_name, next_name + count))
        next_name += count
    return tuple(tuple(knot) for knot in knots)


def description(key):
    mult, loose = key
    return [5, [[a, b, count] for (a, b), count in zip(PAIRS, mult) if count], list(loose)]


if __name__ == "__main__":
    from time import perf_counter
    t = perf_counter()
    population = Population()
    totals, labelled = Counter(), Counter()
    for key, ways in population.starts({12, 13, 14}):
        size = sum(map(sum, key))
        totals[size] += 1
        labelled[size] += ways
    print("Starts up to relabelling", sorted(totals.items()))
    print("Starts with labelled knots", sorted(labelled.items()))
    print("Seconds", round(perf_counter() - t, 2))
