"""Exact two-draw probabilities from one part of ordinary mixed groups."""
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb


def separating_crosses(size, triples):
    """Number of crosses touching at least one of the triples."""
    return 3 * triples * (2 * size - 3 * triples - 3) // 2


def after_first(size, triples, k, l=None):
    """E1 and three second-draw scores. Last score spends a first-fresh payer."""
    total = size + 4
    if l is not None:
        released = (k == 3) + (l == 3)
        principal = total - 2 * released
        next_triples = triples - released + (k == 4) + (l == 4)
        count = separating_crosses(principal, next_triples)
        chance = Fraction(2 * count, total * (principal - 1))
        using = Fraction(36 * next_triples, total * (principal - 1))
        return bool(released), chance, chance, using
    if k == 3:
        principal = total - 6
        count = separating_crosses(principal, triples - 1)
        return False, Fraction(2 * count, total * (principal - 1)), Fraction(0), Fraction(0)
    count = separating_crosses(total, triples)
    if k == 4:
        count += 8 * (size - 4 - 3 * triples) + 12
    chance = Fraction(count, comb(total, 2))
    fresh_pairs = 6 * (size - 4) + 12 if k == 4 else 18 * triples
    return False, chance, chance, Fraction(fresh_pairs, comb(total, 2))


def pair_classes(groups):
    sizes = Counter(map(len, groups))
    for k, nk in sorted(sizes.items()):
        yield nk * comb(k, 2), k, None
    for k, l in combinations_with_replacement(sorted(sizes), 2):
        groups_chosen = comb(sizes[k], 2) if k == l else sizes[k] * sizes[l]
        if groups_chosen:
            yield groups_chosen * k * l, k, l


def exact_chances(groups):
    n = sum(map(len, groups))
    t = sum(len(g) == 3 for g in groups)
    sums = Counter()
    total = 0
    for weight, k, l in pair_classes(groups):
        e1, future, fresh, using = after_first(n, t, k, l)
        total += weight
        sums["E1"] += weight * e1
        sums["E2"] += weight * future
        sums["E1_and_E2"] += weight * e1 * future
        sums["fresh_old_E2"] += weight * fresh
        sums["spends_fresh_E2"] += weight * using
    assert total == comb(n, 2)
    assert sums["E1"] == separating_crosses(n, t)
    return {name: Fraction(value, total) for name, value in sums.items()}


def prepare_steps():
    """Shortest cross-only preparation of five triples and three of each larger size."""
    start = (6, 6)
    target = (3,)*5 + (4,)*3 + (5,)*3 + (6,)*3
    todo = deque([start])
    paths = {start: ()}
    while todo:
        state = todo.popleft()
        if state == target:
            return paths[state]
        if len(state) >= len(target):
            continue
        for k, l in sorted(set(combinations((s for s in state if s > 3), 2))):
            new = list(state)
            new.remove(k)
            new.remove(l)
            new = tuple(sorted(new + [k-1, l-1, 6]))
            if new not in paths:
                paths[new] = paths[state] + ((k, l),)
                todo.append(new)
    raise AssertionError("stock not reached")


class Stock:
    def __init__(self):
        self.tape = [(1, 2)]
        self.groups = [tuple(range(3, 9)), tuple(range(9, 15))]

    def cross(self, g, h):
        assert g != h and min(len(g), len(h)) >= 4
        self.tape.append((g[0], h[0]))
        fresh = tuple(range(3 + 6 * len(self.tape), 9 + 6 * len(self.tape)))
        self.groups.remove(g)
        self.groups.remove(h)
        self.groups.extend((g[1:], h[1:], fresh))
        return g[1:], h[1:], fresh


def prepare(bits):
    stock = Stock()
    for k, l in prepare_steps():
        g = next(g for g in stock.groups if len(g) == k)
        h = next(h for h in stock.groups if h != g and len(h) == l)
        stock.cross(g, h)
    groups = {s: [g for g in stock.groups if len(g) == s] for s in range(3, 7)}
    proposals = []
    for i, bit in enumerate(bits):
        g, h, f = (groups[s][i] for s in (4, 5, 6))
        stock.cross(f, g if bit else h)
        proposals.append((g[1], h[1], f[1]))
    # Paying the first two marked original fours is compared with using
    # the same first one and a name in a common, surviving five.
    common = (proposals[0][0], proposals[1][0])
    rival = (common[0], proposals[1][2])
    return stock, common, rival


def report():
    rows = {}
    for bits in product((0, 1), repeat=3):
        stock, common, rival = prepare(bits)
        n = 8 + 4 * len(stock.tape)
        sizes = Counter(map(len, stock.groups))
        assert sum(s * count for s, count in sizes.items()) == n
        data = exact_chances(stock.groups)
        for title, pair in (("common", common), ("rival", rival)):
            xs = [next(g for g in stock.groups if name in g) for name in pair]
            assert xs[0] != xs[1]
            e, q, f, using = after_first(n, sizes[3], *map(len, xs))
            data.update({title+"_E1": Fraction(e), title+"_E2": q, title+"_fresh": f, title+"_spends_fresh": using})
        data["rival_gap"] = data["common_E2"] - data["rival_E2"]
        rows["".join(map(str, bits))] = {
            "tape": stock.tape, "groups": stock.groups, "size_counts": dict(sorted(sizes.items())),
            "eligible_names": n, "eligible_pairs": comb(n, 2),
            "common": common, "rival": rival, "values": data,
        }
    metrics = list(rows["000"]["values"])
    cube = {key: sum((-1)**(3 - word.count("1")) * row["values"][key]
                     for word, row in rows.items()) for key in metrics}
    return {"rows": rows, "third_mixed_difference": cube}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, default=str))
