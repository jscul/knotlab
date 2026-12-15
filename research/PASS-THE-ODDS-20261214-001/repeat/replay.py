"""Grow an even mixed six and replay successive choices from literal knots."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import product
import json
from math import prod
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "SECOND-KIND-20261214-001/referee-R1"))
from literal_fibers import Decisions, Knot, Stage, seed


OPENING = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))
START = tuple(range(39, 45))
OPTIONS = ("cross", "U_double", "V_double")


def six(i):
    return tuple(range(i, i + 6))


def apply(diagram, stage, pair, fresh):
    """Conjoin the physical relation and forget the paid names, with explicit issued slots."""
    paid = tuple(sorted(pair))
    assert len(set(paid)) == 2 and set(paid) <= set(stage.live)
    assert len(set(fresh)) == 6 and {n for knot in stage.knots for n in knot.issued}.isdisjoint(fresh)
    knot = Knot(paid, fresh)
    updated = diagram.forget(diagram.conjoin(stage.allowed, diagram.knot(knot.names)), paid)
    live = tuple(n for n in stage.live if n not in paid) + fresh
    return Stage(stage.knots + (knot,), live, updated)


def truth(diagram, names, accepted_counts):
    names = tuple(sorted(names))

    @cache
    def build(i, ones):
        if i == len(names):
            return int(ones in accepted_counts)
        return diagram.node(names[i], build(i + 1, ones), build(i + 1, ones + 1))

    return build(0, 0)


def offers(diagram, stage, pair):
    return (set(pair) <= set(stage.live)
            and diagram.shares_word_after_flip(diagram.negate(stage.allowed), pair))


def degree(diagram, stage, payer):
    """Test one representative of each physical issue among the other live names."""
    assert payer in stage.live
    available = set(stage.live) - {payer}
    groups = [tuple(n for n in knot.issued if n in available) for knot in stage.knots]
    assert sum(map(len, groups)) == len(available)
    return sum(len(group) for group in groups if group and offers(diagram, stage, (payer, group[0])))


def reading(diagram, stage, names):
    missing = diagram.negate(stage.allowed)
    outside = set(stage.live) - set(names)
    local = diagram.forget(missing, outside)
    external = diagram.forget(missing, names)
    parities = tuple(p for p in (0, 1)
                     if diagram.conjoin(local, truth(diagram, names, tuple(range(p, 7, 2)))))
    mixed = truth(diagram, names, range(1, 6))
    assert not diagram.conjoin(local, diagram.negate(mixed))
    independent = diagram.conjoin(local, external) == missing
    return {"parities": parities, "words": diagram.word_count(local, tuple(sorted(names))),
            "product_with_exterior": independent}


def pay(diagram, stage, pair, fresh, family=None):
    assert offers(diagram, stage, pair), pair
    a, b = pair
    deg_a, deg_b = degree(diagram, stage, a), degree(diagram, stage, b)
    assert deg_a == deg_b and deg_a > 0, (pair, deg_a, deg_b)
    eligible = len(stage.live)
    weight = (Fraction(1, deg_a) + Fraction(1, deg_b)) / eligible
    if family is not None:
        assert set(pair) <= family <= set(stage.live)
        family_weight = weight * Fraction(eligible, len(family))
    else:
        family_weight = None
    after = apply(diagram, stage, pair, fresh)
    assert after.allowed not in (0, 1)
    record = {"pair": pair, "issued": fresh, "eligible": eligible, "menu_size": deg_a + 1,
              "named_full_price": weight, "family_size": len(family) if family is not None else None,
              "named_family_service_price": family_weight}
    return after, record


def opening(diagram):
    stage = seed(diagram)
    prices = []
    for j, pair in enumerate(OPENING):
        stage, payment = pay(diagram, stage, pair, six(9 + 6 * j))
        prices.append(payment)
    assert reading(diagram, stage, START) == {"parities": (0,), "words": 30, "product_with_exterior": True}
    return stage, prices


def instruction(index):
    S = six(39 + 24 * index)
    U, V, Z, X = (six(S[0] + 6 * i) for i in range(1, 5))
    T = S[4:]
    pairs = {"cross": (U[0], V[0]), "U_double": U[:2], "V_double": V[:2]}
    return S, U, V, Z, X, T, pairs, (T[0], U[2])


def play_cycle(diagram, stage, family, index, choice):
    S, U, V, Z, X, T, pairs, watch = instruction(index)
    charges = []

    def move(pair, fresh):
        nonlocal stage, family
        stage, receipt = pay(diagram, stage, pair, fresh, family)
        family = family.difference(pair).union(fresh)
        charges.append(receipt)

    before = reading(diagram, stage, S)
    move(S[:2], U)
    move(S[2:4], V)
    offered_before = offers(diagram, stage, watch)
    assert offered_before
    if choice != "omit":
        move(pairs[choice], Z)
    offered_after = offers(diagram, stage, watch)
    assert set(watch) <= set(stage.live)
    assert offered_after == (choice != "cross" or 1 in before["parities"])
    move(T, X)
    assert set(S).isdisjoint(stage.live)
    after = reading(diagram, stage, X)
    expected_parities = (0,) if choice == "cross" and before["parities"] == (0,) else (0, 1)
    assert after["parities"] == expected_parities
    if expected_parities == (0,):
        assert after["words"] == 30 and after["product_with_exterior"]
    else:
        assert after["words"] == 62 and not after["product_with_exterior"]
    return stage, family, {"cycle": index + 1, "choice": choice, "input": S, "output": X,
                           "watch": watch, "watch_before": offered_before, "watch_after": offered_after,
                           "input_reading": before, "output_reading": after, "payments": charges,
                           "named_full_price": prod(step["named_full_price"] for step in charges),
                           "named_family_service_price": prod(step["named_family_service_price"]
                                                               for step in charges)}


def replay(options):
    diagram = Decisions()
    stage, seed_prices = opening(diagram)
    family = set(START)
    records = []
    for index, choice in enumerate(options):
        stage, family, record = play_cycle(diagram, stage, family, index, choice)
        records.append(record)
    return records, seed_prices, len(diagram.nodes)


def even_recipe_prices(n):
    sizes = (6, 10, 14, 2)
    return tuple(Fraction(2, (n + 4 * i) * (size - 1)) for i, size in enumerate(sizes))


def check_prices(cycle):
    """Cross-check direct menu prices against the formula for an independent even input."""
    records = cycle["payments"]
    full_start, family_start = records[0]["eligible"], records[0]["family_size"]
    if cycle["choice"] == "cross":
        for size, key in ((full_start, "named_full_price"), (family_start, "named_family_service_price")):
            assert tuple(r[key] for r in records) == even_recipe_prices(size)
        return {"full_role_event": prod(even_recipe_prices(full_start)) * 3240,
                "family_service_role_event": prod(even_recipe_prices(family_start)) * 3240}
    assert cycle["choice"] in ("U_double", "V_double")
    assert records[-1]["menu_size"] == 18
    assert records[-1]["named_full_price"] == Fraction(2, 17 * (full_start + 12))
    assert records[-1]["named_family_service_price"] == Fraction(2, 17 * (family_start + 12))
    return None


def census(length, pilot=False):
    options = [("cross",) * length] if pilot else list(product(OPTIONS, repeat=length))
    opening_prices = None
    histories = []
    nodes = 0
    for choices in options:
        records, charges, used_nodes = replay(choices)
        assert opening_prices is None or opening_prices == charges
        opening_prices = charges
        nodes = max(nodes, used_nodes)
        for i, record in enumerate(records):
            assert (not record["watch_after"]) == all(c == "cross" for c in choices[:i + 1])
            if all(c == "cross" for c in choices[:i]):
                price = check_prices(record)
                if price:
                    record["recipe_prices"] = price
        histories.append({"choices": choices, "cycles": records,
                          "named_full_price_from_E6": prod(r["named_full_price"] for r in records),
                          "named_family_service_price_from_E6": prod(r["named_family_service_price"] for r in records)})
    omitted = []
    no_omission = None
    if not pilot:
        no_omission, _, used_nodes = replay(("cross",) * (length + 1))
        nodes = max(nodes, used_nodes)
        assert all(not record["watch_after"] for record in no_omission)
        for i in range(length):
            choices = ("cross",) * i + ("omit",) + ("cross",) * (length - i)
            records, _, used_nodes = replay(choices)
            nodes = max(nodes, used_nodes)
            assert all(r["watch_after"] for r in records[i:])
            assert all(not r["watch_after"] for r in records[:i])
            omitted.append({"omitted_cycle": i + 1, "later_watches_restored": length - i,
                            "cycles": records, "named_full_price_from_E6":
                                prod(record["named_full_price"] for record in records)})
    return {"seed_opening": opening_prices, "named_seed_opening_price":
                prod(row["named_full_price"] for row in opening_prices),
            "histories": histories, "all_cross_omission_control": no_omission,
            "omissions": omitted, "maximum_diagram_nodes": nodes, "pilot": pilot}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cycles", type=int, default=3)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    data = census(args.cycles, args.pilot)
    print(len(data["histories"]), "histories,", len(data["omissions"]), "omissions,",
          data["maximum_diagram_nodes"], "peak nodes,", f"{perf_counter() - start:.3f} s")
    if args.output:
        args.output.write_text(json.dumps(data, default=str, separators=(",", ":")) + "\n")
