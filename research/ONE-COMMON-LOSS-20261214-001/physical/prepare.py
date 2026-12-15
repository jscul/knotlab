"""Exact seed replays of matched permission parts at equal population."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
import gc
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path[:0] = [str(RESEARCH / "PASS-THE-ODDS-20261214-001/repeat"),
                str(RESEARCH / "KEPT-CHANGES-20261214-001/referee-R1")]
from replay import Decisions, OPENING, apply, degree, offers, seed, six, truth
from law import State
from short_tapes import Row as PhysicalRow, names_mask, physical_parts


@dataclass(frozen=True)
class Payment:
    tag: str
    pair: tuple
    issue: tuple


class Tape:
    def __init__(self, rows=()):
        self.rows = list(rows)

    def pay(self, tag, a, b):
        issued = six(9 + 6 * len(self.rows))
        self.rows.append(Payment(tag, (a, b), issued))
        return issued


def opening():
    tape = Tape()
    for i, pair in enumerate(OPENING, 1):
        even = tape.pay(f"seed_{i}", *pair)
    return tape, even


def ordinary_stock(tape, even, k):
    b = tape.pay("open_double", *even[:2])
    c = tape.pay("open_cross", even[2], b[0])
    stock = [tape.pay("release_first_pair", even[3], c[0])]
    stock.extend(tape.pay(f"shorten_B_C_{i}", b[i], c[i]) for i in (1, 2, 3))
    pairs = [even[4:], b[4:], c[4:]]
    for block in range((k - 4) // 2):
        a, b, *stock = stock
        stock.extend(tape.pay(f"ordinary_expand_{block + 1}_{i + 1}", a[i], b[i]) for i in range(4))
        pairs.extend((a[4:], b[4:]))
    assert len(stock) == k and len(pairs) == k - 1
    return stock, pairs


def pad_even(tape, even, stem):
    i = tape.pay(stem + "_outer_double", *even[:2])
    a = tape.pay(stem + "_first_inner_double", *i[:2])
    b = tape.pay(stem + "_second_inner_double", *i[2:4])
    c = tape.pay(stem + "_cross", i[4], a[0])
    return {"groups": (even[2:], a[1:], b, c), "singleton": i[5], "parity": 0,
            "guarded_groups": (even[2:], b)}


def expand_odd_stock(tape, issue, stem):
    a, b, c = triple_double(tape, issue, stem + "_triple")
    p = tape.pay(stem + "_filter_double_1", *a[:2])
    q = tape.pay(stem + "_filter_double_2", *a[2:4])
    m = tape.pay(stem + "_filter_cross_1", p[0], q[0])
    n = tape.pay(stem + "_filter_cross_2", a[4], p[1])
    pad = {"groups": (p[2:], q[1:], m, n), "singleton": a[5], "parity": 1}
    return (b, c), pad


def triple_double(tape, issue, stem):
    return tuple(tape.pay(f"{stem}_{i + 1}", *issue[2 * i:2 * i + 2]) for i in range(3))


def branch_a(k):
    tape, even = opening()
    stock, pairs = ordinary_stock(tape, even, k)
    redeems = [tape.pay(f"redeem_pair_{i + 1}", *pair) for i, pair in enumerate(pairs)]
    padding = [pad_even(tape, s, f"pad_{i + 1}") for i, s in enumerate(redeems[1:])]
    return tape, tuple(stock), redeems[0], padding


def branch_b(k):
    tape, even = opening()
    (keep, second), first_pad = expand_odd_stock(tape, even, "initial_even")
    stock = list(triple_double(tape, second, "start_one_odd"))
    padding = [first_pad]
    for i in range(k - 3):
        expand, *stock = stock
        new, pad = expand_odd_stock(tape, expand, f"expand_one_odd_{i + 1}")
        stock.extend(new)
        padding.append(pad)
    return tape, tuple(stock), keep, padding


def replay(tape, *, literal_prices=True):
    native = State.seed()
    diagram = Decisions()
    local = seed(diagram)
    physical = []
    ledger = []
    for row in tape.rows:
        p, q = row.pair
        paying = native.part_of(p)
        assert q in paying.names and offers(diagram, local, row.pair)
        if literal_prices:
            assert degree(diagram, local, p) == len(paying) - 1
        ledger.append((row.tag, row.pair, row.issue, len(local.live), len(paying),
                       Fraction(2, len(local.live) * (len(paying) - 1))))
        native.step(*row.pair, row.issue)
        physical.append(PhysicalRow(*row.pair, row.issue, names_mask(row.issue)))
        assert {pt.names for pt in native.parts} == physical_parts(physical)
        local = apply(diagram, local, row.pair, row.issue)
    return diagram, local, frozenset(p.names for p in native.parts), ledger


def each(diagram, constraints):
    result = 1
    for constraint in constraints:
        result = diagram.conjoin(result, constraint)
    return result


def mixed(diagram, group):
    return truth(diagram, group, range(1, len(group)))


def parity(diagram, names, p):
    return truth(diagram, names, range(p, len(names) + 1, 2))


def exact_factor(diagram, stage, part, requirement):
    table = diagram.negate(stage.allowed)
    projected = diagram.forget(table, set(stage.live).difference(part))
    assert projected == requirement
    assert diagram.conjoin(projected, diagram.forget(table, part)) == table
    return diagram.word_count(projected, tuple(sorted(part)))


def ordinary(diagram, groups, total):
    names = tuple(n for g in groups for n in g)
    return each(diagram, [parity(diagram, names, total), *(mixed(diagram, g) for g in groups)])


def exactly_one_odd(diagram, groups):
    terms = []
    for index in range(len(groups)):
        terms.append(each(diagram, [parity(diagram, group, i == index) for i, group in enumerate(groups)]))
    joined = diagram.negate(each(diagram, [diagram.negate(term) for term in terms]))
    return each(diagram, [joined, *(mixed(diagram, g) for g in groups)])


def issuer_groups(stage, part):
    groups = [tuple(sorted(n for n in k.issued if n in part)) for k in stage.knots]
    return tuple(sorted((g for g in groups if g), key=lambda g: (len(g), g)))


def verify_menu(diagram, stage, parts):
    """Check the complete literal offer list via physical issue symmetry."""
    issuer = issuer_groups(stage, stage.live)
    owners = {n: part for part in parts for n in part}
    assert len(owners) == len(stage.live)
    total = 0
    for group in issuer:
        assert set(group) <= owners[group[0]]
        if len(group) > 1:
            assert offers(diagram, stage, group[:2])
            total += comb(len(group), 2)
    for a, b in combinations(issuer, 2):
        expected = owners[a[0]] == owners[b[0]]
        assert offers(diagram, stage, (a[0], b[0])) == expected
        if expected:
            total += len(a) * len(b)
    assert total == sum(comb(len(part), 2) for part in parts)
    return {"physical_offer_count": total, "representative_issuer_pairs": comb(len(issuer), 2)}


def family_price(ledger):
    return prod(Fraction(2, (6 + 4 * i) * (row[4] - 1)) for i, row in enumerate(ledger[len(OPENING):]))


def branch_result(builder, k):
    tape, stock, keep, pads = builder(k)
    diagram, stage, parts, ledger = replay(tape)
    core = frozenset(n for g in stock for n in g)
    assert core in parts and frozenset(keep) in parts
    is_ordinary = builder is branch_a
    core_formula = ordinary(diagram, stock, 1) if is_ordinary else exactly_one_odd(diagram, stock)
    core_count = exact_factor(diagram, stage, core, core_formula)
    assert [len(g) for g in stock] == [6] * k
    assert exact_factor(diagram, stage, keep, ordinary(diagram, (keep,), 0)) == 30
    expected = [core, frozenset(keep)]
    pad_counts = []
    for pad in pads:
        groups = pad["groups"]
        part = frozenset([pad["singleton"], *(n for g in groups for n in g)])
        assert part in parts and len(part) == 22
        assert tuple(map(len, issuer_groups(stage, part))) == (1, 4, 5, 6, 6)
        pieces = [parity(diagram, part, pad["parity"]), *(mixed(diagram, group) for group in groups)]
        if is_ordinary:
            a, b = pad["guarded_groups"]
            pieces.append(diagram.negate(diagram.conjoin(parity(diagram, a, 1), parity(diagram, b, 1))))
        count = exact_factor(diagram, stage, part, each(diagram, pieces))
        pad_counts.append(count)
        expected.append(part)
    outside = sorted(parts.difference(expected), key=lambda group: min(group))
    assert sum(map(len, outside)) == 26
    assert len(tape.rows) - len(OPENING) == 7 * k - 11
    assert len(stage.live) == 28 * k - 12
    summary = {"births_from_common_even_six": len(tape.rows) - len(OPENING),
               "whole_size": len(stage.live), "part_sizes": sorted(map(len, parts)),
               "core_missing_words": core_count, "pad_missing_counts": pad_counts,
               "pad_parities": [h["parity"] for h in pads],
               "price_from_common_even_six": prod(r[-1] for r in ledger[len(OPENING):]),
               "price_on_common_family_clock": family_price(ledger), "ledger": ledger,
               **verify_menu(diagram, stage, parts)}
    # Only the physical roster is needed when constructing the matching.
    compact = [issuer_groups(stage, part) for part in [*expected, *outside]]
    return summary, compact


def match_rosters(a, b):
    a_sizes = [tuple(map(len, groups)) for groups in a]
    b_sizes = [tuple(map(len, groups)) for groups in b]
    assert a_sizes == b_sizes
    name_map = {}
    for part_a, part_b in zip(a, b, strict=True):
        for group_a, group_b in zip(part_a, part_b, strict=True):
            name_map.update(zip(group_a, group_b, strict=True))
    assert len(name_map) == len(set(name_map.values())) == sum(sum(p) for p in a_sizes)
    return {"matched_issuer_sizes": a_sizes, "map": sorted(name_map.items())}


def equal_price(k):
    tape, even = opening()
    stock, _ = ordinary_stock(tape, even, k)
    a, b, c = stock[:3]
    p = tape.pay("common_cross_1", a[0], b[0])
    q = tape.pay("common_cross_2", a[1], b[1])
    open_groups = (a[2:], b[2:], *stock[2:], p, q)
    result = {}
    for label, payer in (("same_two", b[2]), ("use_third", c[0])):
        arm = Tape(tape.rows)
        fresh = arm.pay("equal_price_cross", a[2], payer)
        groups = tuple(tuple(n for n in g if n not in (a[2], payer)) for g in open_groups) + (fresh,)
        core = frozenset(n for g in groups for n in g)
        d, stage, parts, ledger = replay(arm)
        assert core in parts
        core_words = exact_factor(d, stage, core, ordinary(d, groups, 0))
        sizes = tuple(sorted(map(len, groups)))
        room = len(core)
        triples = sizes.count(3)
        result[label] = {"conditional_last_pair_price": ledger[-1][-1], "from_common_even_six_price":
                         prod(step[-1] for step in ledger[len(OPENING):]), "payments": ledger,
                         "common_family_clock_price": family_price(ledger), "core_missing_words": core_words,
                         "whole_part_sizes": sorted(map(len, parts)), "ordinary_group_sizes": sizes,
                         "ordinary_mass_size_minus_twice_groups": room - 2 * len(groups),
                         "same_issuer_pairs": sum(comb(s, 2) for s in sizes),
                         "cross_pairs_with_a_triple": 3 * triples * (room - 3 * triples) + 9 * comb(triples, 2),
                         "squared_part_sizes": sum(len(part)**2 for part in parts)}
        del d, stage
        gc.collect()
    assert result["same_two"]["whole_part_sizes"] == result["use_third"]["whole_part_sizes"]
    assert result["same_two"]["conditional_last_pair_price"] == result["use_third"]["conditional_last_pair_price"]
    assert len(result["same_two"]["ordinary_group_sizes"]) == len(result["use_third"]["ordinary_group_sizes"])
    assert result["same_two"]["same_issuer_pairs"] - result["use_third"]["same_issuer_pairs"] == 2
    return result


def next_draw_probe(k):
    verdict = {}
    for name, builder in (("ordinary", branch_a), ("one_odd", branch_b)):
        tape, stock, _, _ = builder(k)
        stock = tuple(sorted(stock))
        d, stage, parts, _ = replay(tape)
        core = frozenset(n for group in stock for n in group)
        assert core in parts
        prior = [PhysicalRow(*r.pair, r.issue, names_mask(r.issue)) for r in tape.rows]
        by_role = {}
        probability = Fraction()
        for label, pair, multiplicity in (("same_group", stock[0][:2], 15 * k),
                                          ("cross", (stock[0][0], stock[1][0]), 36 * comb(k, 2))):
            issued = six(9 + 6 * len(tape.rows))
            assert offers(d, stage, pair)
            after = apply(d, stage, pair, issued)
            up_to = (*prior, PhysicalRow(*pair, issued, names_mask(issued)))
            result_parts = physical_parts(up_to)
            verify_menu(d, after, result_parts)
            surviving = core.difference(pair)
            loss = comb(len(surviving), 2) - sum(comb(len(surviving & p), 2) for p in result_parts)
            actual_price = Fraction(2, len(stage.live) * (len(core) - 1))
            assert loss == (18 * k * k - 30 * k - 12 if name == "one_odd" and label == "cross" else 0)
            by_role[label] = {"named_pair": pair, "pair_count": multiplicity, "named_pair_price": actual_price,
                              "part_sizes_after": sorted(map(len, result_parts)), "old_meetings_lost": loss}
            if max(map(len, result_parts)) < 6 * k:
                probability += actual_price * multiplicity
        assert len(stage.live) == 28 * k - 12
        verdict[name] = {"roles": by_role, "chance_no_part_reaches_6k": probability}
        del d, stage
        gc.collect()
    if k >= 6:
        assert verdict["ordinary"]["chance_no_part_reaches_6k"] == 0
        assert verdict["one_odd"]["chance_no_part_reaches_6k"] == Fraction(36 * k * (k - 1), (28 * k - 12) * (6 * k - 1))
    return verdict


def ordinary_weight_gap():
    low = Fraction(3495, 1000)
    high = Fraction(3496, 1000)

    def polynomial(x):
        return x**4 + 30 * x**3 + 272 * x**2 + 288 * x - 5760

    def weights(root):
        value = {2: Fraction(0)}
        for s in range(3, 6):
            value[s] = s * (1 + 2 * value[s - 1]) / (root + 2 * s)
        return value

    assert polynomial(low) < 0 < polynomial(high)
    upper_a, lower_a = weights(low), weights(high)
    lower_gap = lower_a[3] + 1 - upper_a[4] - upper_a[5]
    upper_gap = upper_a[3] + 1 - lower_a[4] - lower_a[5]
    assert Fraction(-5, 100) < lower_gap < upper_gap < Fraction(-4, 100)
    return lower_gap, upper_gap


def ordinary_cohort(k):
    assert k % 6 == 0
    r = k // 3
    common, even = opening()
    stock, _ = ordinary_stock(common, even, k)
    blocks = []
    for i in range(r):
        a, b, c = stock[3 * i:3 * i + 3]
        p = common.pay(f"block_{i + 1}_common_1", a[0], b[0])
        q = common.pay(f"block_{i + 1}_common_2", a[1], b[1])
        blocks.append((a[2:], b[2:], c, p, q))
    baseline, cost, examples = None, None, {}
    checked = 0
    for choose_third in product((False, True), repeat=r):
        tape = Tape(common.rows)
        groups, transport = [], {}
        for i, ((a, b, c, p, q), third) in enumerate(zip(blocks, choose_third, strict=True)):
            payer = c[0] if third else b[0]
            if third:
                transport[b[0]] = c[0]
            issue = tape.pay(f"block_{i + 1}_choice", a[0], payer)
            current = [tuple(n for n in g if n not in (a[0], payer)) for g in (a, b, c, p, q)]
            groups.extend((*current, issue))
        d, stage, parts, ledger = replay(tape)
        core = frozenset(n for g in groups for n in g)
        assert core in parts
        exact_factor(d, stage, core, ordinary(d, groups, (1 + 3 * r) % 2))
        current_parts = frozenset(frozenset(transport.get(n, n) for n in part) for part in parts)
        baseline = current_parts if baseline is None else baseline
        assert current_parts == baseline
        price = prod(row[-1] for row in ledger[len(OPENING):])
        cost = price if cost is None else cost
        assert price == cost
        n_other = sum(choose_third)
        sizes = [len(g) for g in groups]
        profile = tuple(sizes.count(s) for s in (3, 4, 5, 6))
        assert profile == (2 * r - n_other, n_other, n_other, 4 * r - n_other)
        examples.setdefault(n_other, {"third_group_choices": n_other, "group_counts_3_to_6": profile,
                                      "mask": choose_third, "final_pairs": [row[1] for row in ledger[-r:]]})
        checked += 1
        del d, stage
        gc.collect()
    return {"blocks": r, "masks_checked": checked, "example_for_each_count": list(examples.values()),
            "price_each_from_common_even_six": cost, "same_part_sizes": sorted(map(len, baseline)),
            "two_triples_weight_minus_one_triple_weight": ordinary_weight_gap(),
            "common_prefix": [(row.tag, row.pair, row.issue) for row in common.rows]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--k", type=int, nargs="+", default=(4, 6, 8))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--next-draw", action="store_true")
    parser.add_argument("--cohort", action="store_true")
    args = parser.parse_args()
    for k in args.k:
        assert k >= 4 and k % 2 == 0
        start = perf_counter()
        if args.next_draw:
            print(json.dumps({"k": k, "next_draw": next_draw_probe(k)}, default=str, separators=(",", ":")), flush=True)
            if args.pilot:
                break
            continue
        if args.cohort:
            print(json.dumps({"k": k, "cohort": ordinary_cohort(k)}, default=str, separators=(",", ":")), flush=True)
            if args.pilot:
                break
            continue
        a, roster_a = branch_result(branch_a, k)
        gc.collect()
        b, roster_b = branch_result(branch_b, k)
        gc.collect()
        matched = match_rosters(roster_a, roster_b)
        assert a["core_missing_words"] > b["core_missing_words"] == k * 32 * 30**(k - 1)
        assert a["pad_missing_counts"] == [1138320] * (k - 2)
        assert b["pad_missing_counts"] == [1614480] * (k - 2)
        assert a["physical_offer_count"] == b["physical_offer_count"]
        result = {"k": k, "ordinary": a, "one_odd": b, "matching": matched, "equal_price": equal_price(k)}
        result["seconds"] = round(perf_counter() - start, 3)
        print(json.dumps(result, default=str, separators=(",", ":")), flush=True)
        if args.pilot:
            break


if __name__ == "__main__":
    main()
