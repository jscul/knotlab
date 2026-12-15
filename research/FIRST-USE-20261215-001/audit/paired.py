"""Literal F/G replay and a symmetric third control, independent of native menus."""

from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1"))
from literal_histories import Diagram, SEED


W = frozenset(range(417, 423))
Y = frozenset(range(423, 429))
SOURCE = RESEARCH / "KEEP-TRIPLES-20261215-001/replay/turnover.json"
sys.setrecursionlimit(4000)


def conjunction(diagram, roots):
    result = 1
    for root in roots:
        result = diagram.and_(result, root)
    return result


def either(diagram, first, second):
    return diagram.negate(diagram.and_(diagram.negate(first), diagram.negate(second)))


def parity(diagram, roster, value):
    even, odd = 1, 0
    for name in sorted(roster, reverse=True):
        even, odd = diagram.node(name, even, odd), diagram.node(name, odd, even)
    return (even, odd)[value]


def mixed(diagram, roster):
    all_zero = conjunction(diagram, (diagram.node(name, 1, 0) for name in roster))
    all_one = conjunction(diagram, (diagram.node(name, 0, 1) for name in roster))
    return diagram.and_(diagram.negate(all_zero), diagram.negate(all_one))


def compact(diagram, states):
    clean = Diagram()

    @cache
    def copy(root):
        if root < 2:
            return root
        name, no, yes = diagram.nodes[root]
        return clean.node(name, copy(no), copy(yes))

    return clean, {label: (copy(root), live) for label, (root, live) in states.items()}


def issue_groups(roster):
    groups = defaultdict(set)
    for name in roster:
        issue_rank = 0 if name <= 8 else 1 + (name - 9) // 6
        groups[issue_rank].add(name)
    return [tuple(sorted(group)) for _, group in sorted(groups.items())]


def literal_parts(diagram, state):
    root, live = state
    remaining = issue_groups(live)
    for group in remaining:
        if len(group) > 1:
            assert diagram.meet(root, group[:2])
    parts = []
    while remaining:
        anchor, *other = remaining
        attached = [bucket for bucket in other if diagram.meet(root, (anchor[0], bucket[0]))]
        parts.append(frozenset(name for bucket in [anchor, *attached] for name in bucket))
        remaining = [bucket for bucket in other if bucket not in attached]
    return parts


def pay(diagram, state, pair, fresh):
    root, live = state
    if not set(pair) <= live:
        return None, "missing"
    if not diagram.meet(root, pair):
        return None, "refused"
    allowed = diagram.exists(diagram.and_(root, diagram.primitive((*pair, *fresh))), set(pair))
    assert allowed != 1
    return (allowed, (live - set(pair)) | set(fresh)), "paid"


def prepayment_price(diagram, state, pair):
    root, live = state
    assert diagram.meet(root, pair)
    size = sum(len(group) for group in issue_groups(live)
               if pair[0] in group or diagram.meet(root, (pair[0], group[0])))
    return Fraction(2, len(live) * (size - 1))


def replay(pilot):
    stored = json.loads(SOURCE.read_text())["panel"]["together"]
    tapes = {label: stored[key]["all_draw_prices"] for label, key in (("F", "same"), ("G", "different"))}
    diagram = Diagram()
    states = dict.fromkeys(tapes, (diagram.primitive(SEED), frozenset(SEED)))
    charged = {label: [] for label in tapes}
    for rank in range(1, 72):
        for label, tape in tapes.items():
            row = tape[rank - 1]
            assert row["rank"] == rank
            pair, fresh = tuple(row["paid"]), tuple(row["issue"])
            if not pilot or rank >= 69:
                price = prepayment_price(diagram, states[label], pair)
                assert price == Fraction(row["global_probability"]), (rank, label, price)
                charged[label].append(price)
            state, status = pay(diagram, states[label], pair, fresh)
            assert status == "paid", (rank, label, status)
            states[label] = state
        if rank == 69:
            states.update({f"early_{label}": state for label, state in states.items()})
        if len(diagram.nodes) > 32000:
            diagram, states = compact(diagram, states)
    return diagram, states, tapes, charged


def rename(diagram, root, mapping):
    @cache
    def visit(current):
        if current < 2:
            return current
        initial_name, no, yes = diagram.nodes[current]
        name = mapping.get(initial_name, initial_name)
        no, yes = visit(no), visit(yes)
        if all(arm < 2 or diagram.nodes[arm][0] > name for arm in (no, yes)):
            return diagram.node(name, no, yes)
        return either(diagram, diagram.and_(diagram.node(name, 1, 0), no),
                      diagram.and_(diagram.node(name, 0, 1), yes))

    return visit(root)


def restrict(diagram, state, roster, value):
    root, live = state
    missing = diagram.and_(diagram.negate(root), parity(diagram, roster, value))
    assert missing
    return diagram.negate(missing), live


def verify_formula(diagram, f, main, tape):
    old_groups = {rank: [tape[rank + i - 1]["issue"] for i in (1, 2, 3)] for rank in range(45, 62, 4)}
    banks = frozenset(name for group in old_groups.values() for issue in group for name in issue)
    assert len(banks) == 90 and banks <= main
    ordinary = issue_groups(main - W - Y - banks)
    assert len(ordinary) == 35 and sum(len(group) - 2 for group in ordinary) == 70
    assert all(3 <= len(group) <= 6 for group in ordinary)
    raw = conjunction(diagram, (mixed(diagram, group) for group in ordinary))
    for group in old_groups.values():
        three_odd = conjunction(diagram, (parity(diagram, issue, 1) for issue in group))
        raw = conjunction(diagram, [raw, diagram.negate(three_odd), *(mixed(diagram, issue) for issue in group)])
    not_both_odd = diagram.negate(diagram.and_(parity(diagram, W, 1), parity(diagram, Y, 1)))
    outside = diagram.exists(diagram.negate(f[0]), main)
    expected = conjunction(diagram, [raw, mixed(diagram, W), mixed(diagram, Y), not_both_odd,
                                      parity(diagram, main, 1), outside])
    assert expected == diagram.negate(f[0])
    return ordinary


def next_mass(diagram, state):
    parts = literal_parts(diagram, state)
    total = len(state[1])
    mass = defaultdict(Fraction)
    counts = defaultdict(int)
    for part in parts:
        w, y = len(part & W), len(part & Y)
        old = len(part) - w - y
        classes = {"W_W": comb(w, 2), "Y_Y": comb(y, 2), "W_Y": w * y,
                   "W_older": w * old, "Y_older": y * old, "other": comb(old, 2)}
        price = Fraction(2, total * (len(part) - 1))
        for label, count in classes.items():
            mass[label] += count * price
            counts[label] += count
    assert sum(mass.values()) == 1
    return {"parts": sorted(map(len, parts)), "pair_counts": counts, "mass": mass,
            "part_size_above_41_over_50_of_total": sum(Fraction(len(part), total)
                                                       for part in parts if 50 * len(part) > 41 * total)}


def comparison(diagram, states, pair, first_fresh):
    outcomes, prices, after = {}, {}, {}
    fresh = tuple(range(first_fresh, first_fresh + 6))
    for label, state in states.items():
        new, result = pay(diagram, state, pair, fresh)
        outcomes[label] = result
        if new is not None:
            after[label] = new
            prices[label] = prepayment_price(diagram, state, pair)
        else:
            prices[label] = Fraction()
    equal = [[left, right] for left, right in combinations(after, 2) if after[left] == after[right]]
    return after, {"pair": pair, "global_prices": prices, "outcomes": outcomes, "equal_relations": equal}


def cross_tests(diagram, states, payer_w, payer_y, older, first_fresh):
    expected = {
        "W_X_Y": ((payer_w, payer_y), {"F": "paid", "G": "refused", "H": "refused"}, []),
        "W_X_older": ((payer_w, older), {"F": "paid", "G": "refused", "H": "paid"}, [["F", "H"]]),
        "Y_X_older": ((payer_y, older), {"F": "paid", "G": "paid", "H": "refused"}, [["F", "G"]]),
    }
    result = {}
    for label, (pair, outcomes, equal) in expected.items():
        _, checked = comparison(diagram, states, pair, first_fresh)
        assert checked["outcomes"] == outcomes and checked["equal_relations"] == equal
        result[label] = checked
    return result


def run(pilot):
    diagram, all_states, tapes, charged = replay(pilot)
    states = {label: all_states[label] for label in ("F", "G")}
    f, g = states.values()
    assert f[1] == g[1] and len(f[1]) == 292 and f != g
    state_w_even = restrict(diagram, f, W, 0)
    assert state_w_even == g
    h = restrict(diagram, f, Y, 0)
    states["H"] = h
    assert rename(diagram, g[0], dict(zip(sorted(W | Y), [*sorted(Y), *sorted(W)]))) == h[0]
    main = next(part for part in literal_parts(diagram, f) if W <= part)
    assert len(main) == 242 and Y <= main
    stock = verify_formula(diagram, f, main, tapes["F"])
    masses = {label: next_mass(diagram, state) for label, state in states.items()}
    assert masses["F"]["mass"]["W_Y"] == Fraction(72, 292 * 241)
    assert masses["G"]["mass"]["Y_older"] == Fraction(2760, 292 * 235)
    assert [masses[label]["part_size_above_41_over_50_of_total"] for label in ("F", "G", "H")] == [
        Fraction(242, 292), 0, 0
    ]
    result = {"preparation_prices_checked": len(charged["F"]),
              "preparation_price_from_seed": {label: prod(values) for label, values in charged.items()}
              if not pilot else None,
              "ordinary_stock": stock, "stock_units": 70, "first_draw": masses,
              "cut_71_crosses": cross_tests(diagram, states, min(W), min(Y), 184, 435)}
    if pilot:
        return result

    early_f, early_g = all_states["early_F"], all_states["early_G"]
    name_map = {153: 165}
    early_g = rename(diagram, early_g[0], name_map), (early_g[1] - {153}) | {165}
    assert early_f[1] == early_g[1] and early_f != early_g
    early = {"F": early_f, "G": early_g}
    _, z_cross = comparison(diagram, early, (165, 186), 423)
    _, z_w = comparison(diagram, early, (165, 417), 423)
    joined, z_double = comparison(diagram, early, (165, 166), 423)
    assert z_cross["equal_relations"] == [["F", "G"]]
    assert z_w["outcomes"] == {"F": "paid", "G": "refused"}
    assert z_double["equal_relations"] == []
    staged, k = comparison(diagram, joined, (144, 162), 429)
    assert staged == {"F": f, "G": g}
    result["cut_69_controls"] = {"restored_outside_single": z_cross, "restored_W_cross": z_w,
                                 "restored_double": z_double, "then_K": k}

    next_name = 435
    private_prices = []
    for cohort in (sorted(W), sorted(Y)):
        for pair in zip(cohort[::2], cohort[1::2]):
            states, spent = comparison(diagram, states, pair, next_name)
            assert len(states) == 3 and spent["equal_relations"] == []
            private_prices.append(spent)
            next_name += 6
    states, exterior = comparison(diagram, states, (186, 192), next_name)
    assert len(states) == 3 and exterior["equal_relations"] == []
    result["private_and_exterior_work"] = {"payments": private_prices + [exterior],
                                           "parts": {label: sorted(map(len, literal_parts(diagram, state)))
                                                     for label, state in states.items()},
                                           "crosses": cross_tests(diagram, states, 435, 453, 184, next_name + 6)}

    failure_35_bound = Fraction(20, 103) ** 8
    both_refuse_first_family_payment = Fraction(72, 242 * 241)
    assert failure_35_bound < both_refuse_first_family_payment
    failure_59_upper = Fraction(321, 125000)
    assert Fraction(4, 35) ** 11 < failure_59_upper ** 4
    lower = (1 - failure_35_bound + both_refuse_first_family_payment) / 2
    upper = (1 + failure_59_upper + Fraction(66, 1128)) / 2
    assert lower > Fraction(500616, 10**6)
    assert upper < Fraction(530540, 10**6)
    result["F_refuses_G_rigorous_bracket"] = {"lower": lower, "upper": upper,
                                              "lower_decimal": float(lower), "upper_decimal": float(upper)}
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    options = parser.parse_args()
    report = json.dumps(run(options.pilot), indent=2, default=str) + "\n"
    if options.output:
        options.output.write_text(report)
    else:
        print(report, end="")
