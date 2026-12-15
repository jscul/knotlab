"""Independent counts of source times and paid retirement shuffles in two arms."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb
import json


def preparation():
    initial = tuple((s, 0, ()) for s in (3, 4, 6, 6))
    stages = Counter({(initial, ()): 1})
    for rank in (1, 2, 3):
        following = Counter()
        for (groups, losses), ways in stages.items():
            for i, j in combinations(range(len(groups)), 2):
                chosen = groups[i], groups[j]
                detached = sum(a[0] == 3 for a in chosen)
                if len(losses) + detached > 1:
                    continue
                next_losses = losses + ((rank,) if detached else ())
                rest = [g for k, g in enumerate(groups) if k not in (i, j)]
                rest.extend((n - 1, born, earlier + ((rank,) if detached else ()))
                            for n, born, earlier in chosen if n > 3)
                rest.append((6, rank, ()))
                following[tuple(sorted(rest)), next_losses] += ways * chosen[0][0] * chosen[1][0]
        stages = following
    out = defaultdict(Counter)
    types = {(3, 4, 4, 6, 6, 6): "U", (3, 4, 5, 5, 6, 6): "V"}
    for (groups, ranks), ways in stages.items():
        form = types.get(tuple(g[0] for g in groups))
        if form is None or len(ranks) != 1 or groups[0][2] != ranks:
            continue
        primary = next(g for g in groups if g[1] == ranks[0])
        assert primary[0] >= 4
        out[form][ranks[0], 6 - primary[0]] += ways
    return out


def timing_price(a, b, length):
    states = {(0, 0, 0): Fraction(1)}
    for j in range(2 * length):
        following = defaultdict(Fraction)
        for (u, v, first), weight in states.items():
            n = 40 + 4 * j
            if length == 8:
                outside = 2 * ((u >= a) + (v >= b) + (u >= 7) + (v >= 7)) + 4 * ((u == 8) + (v == 8))
            else:
                outside = 2 * ((u >= a) + (v >= b))
            main = n - outside
            if u < length:
                flag = first or (1 if u + 1 == a else 0)
                following[u + 1, v, flag] += weight * Fraction(2, n * (1 if u == 7 else main - 1))
            if v < length:
                flag = first or (2 if v + 1 == b else 0)
                following[u, v + 1, flag] += weight * Fraction(2, n * (1 if v == 7 else main - 1))
        states = following
    return states[length, length, 1], states[length, length, 2]


def run():
    unintegrated = preparation()
    outcomes = {}
    for mode, length in (("no_retirement", 3), ("whole_primary_only", 8), ("all_h", 8)):
        choices = defaultdict(Counter)
        for form, rows in unintegrated.items():
            whole = 3 if form == "U" else 2
            role_factors = [whole - 1, comb(whole, 2) + 2 * whole * (whole - 1), 3 * whole * (whole - 1)]
            for (j, h), ways in rows.items():
                if mode == "whole_primary_only" and h != 0:
                    continue
                choices[form][j] += ways * (role_factors[h] if length == 8 else 1)
        probabilities = [Fraction(), Fraction()]
        for a, b in product(choices["U"], choices["V"]):
            for side, odds in enumerate(timing_price(a, b, length)):
                probabilities[side] += odds * choices["U"][a] * choices["V"][b]
        factor = (6**4 * 360)**2 if length == 8 else 1
        outcomes[mode] = {"slot_counts_by_primary_rank": dict(choices), "physical_probability_either_assignment": 2 * sum(probabilities) * factor,
                          "P_U_primary_earlier": probabilities[0] / sum(probabilities)}
    assert outcomes["whole_primary_only"]["P_U_primary_earlier"] == Fraction(1, 2)
    assert outcomes["all_h"]["P_U_primary_earlier"] == Fraction(2465995878897655013915, 4710770001351029846302)
    return {"raw_counts_by_rank_and_prior_issue_uses": {form: {str(k): v for k, v in rows.items()} for form, rows in unintegrated.items()},
            "integrated_results": outcomes}


if __name__ == "__main__":
    print(json.dumps(run(), default=str, separators=(",", ":")))
