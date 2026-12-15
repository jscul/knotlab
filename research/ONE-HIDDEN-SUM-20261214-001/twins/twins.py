"""Price two reached, untouched J families at one family rank."""

from argparse import ArgumentParser
from fractions import Fraction
from functools import cache
from itertools import combinations
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "AFTER-RESET-20261214-001/panels"))
from retirement import Diagram, Numbering, Replay, Row, SEED, State, literal_play, names_mask
from retirement import new_six, rows_as_data
from study import pair_weight, physical_parts
from passive import word_filter


PREFIX = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (13, 14), (39, 40), (41, 42), (45, 51))
RIVAL = (45, 46)
SOURCE_WATCH = (43, 47)
EVENTS = ("W1", "W2", "W3", "A1", "A2", "I", "K", "B", "T", "R1", "R2", "RJ", "K1", "K2", "KJ")
AFTER = {
    "W2": ("W1",), "W3": ("W2",), "A2": ("A1",), "B": ("I",),
    "R1": ("T",), "R2": ("R1",), "RJ": ("R2",),
    "K1": ("K",), "K2": ("K1",), "KJ": ("K2", "B"),
}
R_BRANCH = ("T", "R1", "R2", "RJ")
K_BRANCH = ("K1", "K2", "KJ")
MAIN_BRANCH = tuple(label for label in EVENTS if label not in R_BRANCH)
BITS = {tag: 1 << i for i, tag in enumerate(EVENTS)}
ALL = (1 << len(EVENTS)) - 1


def count(mask, tags):
    return sum(bool(mask & BITS[tag]) for tag in tags)


def ready(mask, mode):
    for tag in EVENTS:
        if mask & BITS[tag] or not all(mask & BITS[n] for n in AFTER.get(tag, ())):
            continue
        if mode == "W_first" and tag not in ("W1", "W2", "W3") and not mask & BITS["W3"]:
            continue
        if mode == "W_before_both_Js" and tag in ("RJ", "KJ") and not mask & BITS["W3"]:
            continue
        yield tag


def playing_size(mask, tag):
    if tag == "T":
        return 2
    if tag in R_BRANCH:
        return 6 + 4 * count(mask, ("R1", "R2"))
    detached = bool(mask & BITS["B"] and mask & BITS["K"])
    k_total = 6 + 4 * count(mask, K_BRANCH)
    if detached and tag in K_BRANCH:
        return k_total
    all_main = 16 + 4 * count(mask, MAIN_BRANCH)
    return all_main - (k_total if detached else 0)


def register(mask, tag):
    n = 18 + 4 * mask.bit_count()
    return Fraction(2, n * (playing_size(mask, tag) - 1))


def partition_multiplicity():
    # A and W roles are chronological. I and K have different physical
    # work, so their pair labels are distinguishable even if born together.
    return 90 * 30 * 30 * 6 * (90 * 36) ** 2


def count_orders(mode):
    @cache
    def tail(mask):
        if mask == ALL:
            return 1, Fraction(1)
        histories = 0
        mass = Fraction()
        for tag in ready(mask, mode):
            ways, then = tail(mask | BITS[tag])
            histories += ways
            mass += register(mask, tag) * then
        return histories, mass

    orders, one_labelling = tail(0)
    one_side = partition_multiplicity() * one_labelling
    return {
        "role_orders": orders, "prefix_masks": tail.cache_info().currsize,
        "one_slot_sequence_mass_summed_over_role_orders": one_labelling,
        "physical_slot_sequences_per_side_per_order": partition_multiplicity(),
        "both_mirrored_sides_histories": 2 * orders * partition_multiplicity(),
        "both_sides_rank_15_chance": 2 * one_side,
        "counted_copy_expectation": 4 * one_side,
        "chance_when_fixed_source_watch_also_required": 2 * one_side * Fraction(9, 10),
    }


def make_prefix():
    numbering = Numbering()
    for x, y in PREFIX:
        numbering.pay(x, y)
    before, _ = Replay.start().play(numbering.tape[:-1])
    row = numbering.tape[-1]
    actual = before.pay(row)
    family = frozenset((43, 44, *range(46, 51), *range(52, 57), *range(57, 63)))
    local = State.from_parts(p for p in actual.state.parts if p.names <= family)
    assert sorted(map(len, local.parts)) == [2, 16]
    return numbering, before, actual, local


def role_rows():
    named_pairs = ((57, 58), (59, 60), (61, 62), (47, 48), (49, 50), (53, 54), (55, 56), (52, 93),
                   (43, 44), (111, 112), (113, 114), (117, 123),
                   (99, 100), (101, 102), (801, 807))
    starts = tuple(range(63, 130, 6)) + (801, 807, 813)
    return {tag: Row(*pair, new_six(begin), names_mask(new_six(begin)))
            for tag, pair, begin in zip(EVENTS, named_pairs, starts, strict=True)}


def native_masks(local, rows):
    frontier = {0: local}
    states = edges = 0
    for _ in range(len(EVENTS) + 1):
        next_frontier = {}
        for mask, state in frontier.items():
            states += 1
            for tag in ready(mask, "all"):
                row = rows[tag]
                assert state.can_meet(row.x, row.y)
                assert len(state.part_of(row.x)) == playing_size(mask, tag)
                successor = state.copy()
                row.pay(successor)
                new_mask = mask | BITS[tag]
                if new_mask in next_frontier:
                    assert {p.names for p in successor.parts} == {p.names for p in next_frontier[new_mask].parts}
                else:
                    next_frontier[new_mask] = successor
                edges += 1
        frontier = next_frontier
    return {"representative_physical_masks": states, "representative_next_payments": edges}


def independent_factor(diagram, truth, names, expected):
    missing = diagram.negate(truth[0])
    names = frozenset(names)
    exterior = diagram.exists(missing, names)
    assert diagram.and_(expected, exterior) == missing
    elsewhere = truth[1].difference(names)
    assert (diagram.exists(missing, elsewhere) if elsewhere else missing) == expected


def j_predicate(diagram, tail, a, b):
    both_odd = diagram.and_(word_filter(diagram, a, 1, False), word_filter(diagram, b, 1, False))
    joined = word_filter(diagram, (*tail, *a, *b), 0, False)
    joined = diagram.and_(joined, diagram.negate(both_odd))
    for issue in (a, b):
        joined = diagram.and_(joined, word_filter(diagram, issue, None, True))
    return joined


def pre_source_literal(diagram, before):
    seed = frozenset(SEED)
    truth = literal_play(diagram, diagram.primitive(SEED), seed, before.tape)
    old = frozenset(range(43, 57))
    expected = j_predicate(diagram, (43, 44), tuple(range(45, 51)), tuple(range(51, 57)))
    independent_factor(diagram, truth, old, expected)
    assert diagram.meet(diagram.negate(expected), SOURCE_WATCH)
    return diagram.negate(expected), old


def parity_sector(diagram, truth, r, r_bit, k, k_bit):
    missing = diagram.negate(truth[0])
    wanted = diagram.and_(word_filter(diagram, r, r_bit, True), word_filter(diagram, k, k_bit, True))
    fixed_exterior = diagram.exists(diagram.and_(missing, wanted), set(r + k))
    if fixed_exterior:
        product = diagram.and_(wanted, fixed_exterior)
        assert diagram.and_(missing, product) == product
    return bool(fixed_exterior)


def named_orders(before, actual, rows, pilot):
    initial = list(EVENTS[:9])
    rr = ("R1", "R2", "RJ")
    kk = ("K1", "K2", "KJ")
    orders = {
        "published_R_then_K": (*initial, *rr, *kk),
        "published_K_then_R": (*initial, *kk, *rr),
        "K_doubles_before_I_and_B_touch": ("T", *rr, "K", "K1", "K2", "I", "B", "KJ", "W1", "W2", "W3", "A1", "A2"),
        "B_touch_before_K_creation": ("I", "B", "K", *kk, "T", *rr, "A1", "W1", "A2", "W2", "W3"),
    }
    if pilot:
        orders = {k: orders[k] for k in ("published_R_then_K", "K_doubles_before_I_and_B_touch")}
    d = Diagram()
    initial_truth = pre_source_literal(d, before)
    source_row = actual.tape[-1]
    alt_row = Row(*RIVAL, source_row.fresh, names_mask(source_row.fresh))
    full_rival = before.pay(alt_row)
    roots = [literal_play(d, *initial_truth, (row,)) for row in (source_row, alt_row)]
    assert tuple(d.meet(x[0], SOURCE_WATCH) for x in roots) == (False, True)
    by_branch = {
        "RJ": (rows["T"].fresh, rows["R1"].fresh, rows["R2"].fresh, (115, 119)),
        "KJ": (rows["K"].fresh, rows["K1"].fresh, rows["K2"].fresh, (103, 803)),
    }
    result = {}
    final = None
    for order_name, order in orders.items():
        states = [actual, full_rival]
        is_live = roots[:]
        mass = Fraction(1)
        mask = 0
        derived_sectors = {}
        for tag in order:
            assert tag in ready(mask, "all")
            row = rows[tag]
            assert playing_size(mask, tag) == len(states[0].state.part_of(row.x))
            if tag in by_branch:
                same, a, b, watched = by_branch[tag]
                tail = same[4:]
                independent_factor(d, is_live[0], (*tail, *a, *b), j_predicate(d, tail, a, b))
                assert all(d.meet(truth[0], watched) for truth in is_live)
            states = [state.pay(row) for state in states]
            is_live = [literal_play(d, *truth, (row,)) for truth in is_live]
            if tag in by_branch:
                assert tuple(d.meet(truth[0], watched) for truth in is_live) == (False, True)
            mask |= BITS[tag]
            mass *= register(mask ^ BITS[tag], tag)
            if order_name.startswith("published") and tag == "T":
                r, k = rows["T"].fresh, rows["K"].fresh
                for name, truth in zip(("actual", "rival"), is_live, strict=True):
                    derived_sectors[name] = [(rb, kb) for rb in (0, 1) for kb in (0, 1) if parity_sector(d, truth, r, rb, k, kb)]
                assert derived_sectors == {"actual": [(0, 0)], "rival": [(0, 0), (0, 1), (1, 0)]}
        assert mask == ALL
        for tag, (same, a, b, watched) in by_branch.items():
            for names in (same[4:], (*a[1:], *b[1:], *rows[tag].fresh)):
                assert states[0].state.part_of(names[0]).names == frozenset(names)
            assert d.meet(is_live[1][0], watched)
        if final is None:
            final = is_live
        assert is_live == final
        assert {p.names for p in states[0].state.parts} == physical_parts(states[0].tape)
        result[order_name] = {"rows": rows_as_data(rows[tag] for tag in order),
                              "named_family_probability": mass, "ready_receipt_parities": derived_sectors}
    return result


def separate_odd_section(diagram, truth, mark):
    missing = diagram.negate(truth[0])
    wanted = word_filter(diagram, mark, 1, True)
    exterior = diagram.exists(diagram.and_(missing, wanted), set(mark))
    assert exterior
    product = diagram.and_(wanted, exterior)
    assert diagram.and_(product, missing) == product


def two_singles(before, actual, retire_w):
    """Reach R first, then use two B singles into W or a child of W."""
    now = Numbering()
    now.next_name = actual.tape[-1].fresh[-1] + 1
    moves = []

    def pay(a, b):
        issued = now.pay(a, b)
        moves.append(now.tape[-1])
        return issued

    def make_j(group):
        a, b = pay(*group[:2]), pay(*group[2:4])
        return pay(a[0], b[0]), (group[4], a[2])

    w = actual.tape[-1].fresh
    if retire_w:
        children = tuple(pay(*w[j:j + 2]) for j in (0, 2, 4))
        helper = children[0]
    else:
        helper = w
    r = pay(43, 44)
    r_j, r_watch = make_j(r)
    pay(52, helper[0])
    pay(53, helper[1])
    k = pay(54, 55)
    k_j, k_watch = make_j(k)
    d = Diagram()
    initial_truth = pre_source_literal(d, before)
    source_row = actual.tape[-1]
    alt = Row(*RIVAL, source_row.fresh, names_mask(source_row.fresh))
    left, right = actual, before.pay(alt)
    a = literal_play(d, *initial_truth, (source_row,))
    b = literal_play(d, *initial_truth, (alt,))
    sizes = []
    named_price = Fraction(1)
    rows = []
    shift = 3 if retire_w else 0
    for i, row in enumerate(moves):
        size = len(left.state.part_of(row.x))
        sizes.append(size)
        if row.fresh in (r_j, k_j):
            mark, start, watch = (r, shift + 1, r_watch) if row.fresh == r_j else (k, shift + 7, k_watch)
            first, second = moves[start].fresh, moves[start + 1].fresh
            independent_factor(d, a, (*mark[4:], *first, *second), j_predicate(d, mark[4:], first, second))
            assert size == 14
            assert d.meet(a[0], watch) and d.meet(b[0], watch)
        else:
            watch = None
        a, b = literal_play(d, *a, (row,)), literal_play(d, *b, (row,))
        left, right = left.pay(row), right.pay(row)
        if watch:
            assert not d.meet(a[0], watch) and d.meet(b[0], watch)
        if row.fresh in (r, k):
            independent_factor(d, a, row.fresh, word_filter(d, row.fresh, 0, True))
            separate_odd_section(d, b, row.fresh)
        price = Fraction(2, (18 + 4 * i) * (size - 1))
        named_price *= price
        rows.append({"payment": (row.x, row.y, row.fresh), "acting_size": size, "whole_family_price": price})
    expected = ((16, 20, 24, 2, 6, 10, 14, 28, 32, 36, 6, 10, 14) if retire_w
                else (2, 6, 10, 14, 16, 20, 24, 6, 10, 14))
    assert tuple(sizes) == expected
    for ready_group, early in ((r, shift + 1), (k, shift + 7)):
        children_a, children_b, j = (row.fresh for row in moves[early:early + 3])
        for part in (ready_group[4:], (*children_a[1:], *children_b[1:], *j)):
            assert left.state.part_of(part[0]).names == frozenset(part)
    assert len(moves) == 10 + shift
    earlier_watch_at_end = d.meet(b[0], r_watch)
    assert not earlier_watch_at_end and d.meet(b[0], k_watch)
    if retire_w:
        # Independently replay the opposite extremes of the commuting chains.
        order = (*moves[3:7], *moves[:3], *moves[7:])
        copies = (literal_play(d, *initial_truth, (source_row,)), literal_play(d, *initial_truth, (alt,)))
        for row in order:
            if row.fresh == r_j:
                assert all(d.meet(truth[0], r_watch) for truth in copies)
            copies = tuple(literal_play(d, *truth, (row,)) for truth in copies)
            if row.fresh == r_j:
                assert tuple(d.meet(truth[0], r_watch) for truth in copies) == (False, True)
        assert copies == (a, b)
    multiplicity = 2 * (90 * 36) ** 2 * (5 * 6) * (4 * 5) * 3
    if retire_w:
        multiplicity *= 90 * 3
    at_copy_cut = 18 + 4 * len(moves)
    idle = prod(Fraction(n - 36, n) for n in range(at_copy_cut, 18 + 4 * 15, 4))
    exactly_named_order = multiplicity * named_price * idle
    orders = comb(7, 3) if retire_w else 1
    return {
        "representative_rows": rows, "named_price_through_both_copies": named_price,
        "earlier_watch": r_watch, "later_watch": k_watch,
        "earlier_watch_at_common_cut_on_rival": earlier_watch_at_end,
        "slot_tapes_both_sides_per_role_order": multiplicity,
        "role_orders": orders, "rank_of_second_copy": len(moves),
        "required_actual_background_services": 15 - len(moves), "background_services_chance": idle,
        "rank_15_probability_on_supplied_role_order": exactly_named_order,
        "rank_15_probability_both_sides": orders * exactly_named_order,
        "rank_15_counted_copy_expectation": 2 * orders * exactly_named_order,
    }


def repeat_w_first(actual, rows):
    """Restart at the unused R copy while leaving the old K copy intact."""
    first, _ = actual.play(rows[tag] for tag in EVENTS)
    r, a, b, w = (rows[tag].fresh for tag in ("T", "R1", "R2", "RJ"))
    k, ka, kb, kw = (rows[tag].fresh for tag in ("K", "K1", "K2", "KJ"))
    untouched = (frozenset(k[4:]), frozenset((*ka[1:], *kb[1:], *kw)))
    recycled = {43: r[4], 44: r[5]}
    recycled.update(zip(range(46, 51), a[1:], strict=True))
    recycled.update(zip(range(52, 57), b[1:], strict=True))
    recycled.update(zip(range(57, 63), w, strict=True))
    renumbered = {}
    for tag, first_name in zip(EVENTS, range(1209, 1209 + 6 * len(EVENTS), 6), strict=True):
        row = rows[tag]
        fresh = new_six(first_name)
        renumbered[tag] = Row(recycled[row.x], recycled[row.y], fresh, names_mask(fresh))
        recycled.update(zip(row.fresh, fresh, strict=True))

    d = Diagram()
    pre = d.negate(j_predicate(d, r[4:], a, b)), frozenset((*r[4:], *a, *b))
    source = rows["RJ"]
    alt = Row(a[0], a[1], source.fresh, source.fresh_mask)
    truths = [literal_play(d, *pre, (row,)) for row in (source, alt)]
    assert tuple(d.meet(t[0], (r[4], a[2])) for t in truths) == (False, True)
    current = first
    global_price = Fraction(1)
    rank_price = Fraction(1)
    mask = 0
    watch_data = []
    for tag in EVENTS:
        row = renumbered[tag]
        assert len(current.state.part_of(row.x)) == playing_size(mask, tag)
        if tag in ("RJ", "KJ"):
            old = (115, 119) if tag == "RJ" else (103, 803)
            watch = tuple(recycled[n] for n in old)
            assert all(d.meet(t[0], watch) for t in truths)
        global_price *= pair_weight(current.state, (row.x, row.y))
        rate = register(mask, tag)
        rank_price *= rate
        mask |= BITS[tag]
        current = current.pay(row)
        truths = [literal_play(d, *t, (row,)) for t in truths]
        if tag in ("RJ", "KJ"):
            assert tuple(d.meet(t[0], watch) for t in truths) == (False, True)
            watch_data.append({"relative_family_rank": mask.bit_count(), "physical_birth": len(current.tape),
                               "watch": watch, "paid": (row.x, row.y)})
    assert set(untouched) <= {p.names for p in current.state.parts}
    for parent, x, y, z in (("T", "R1", "R2", "RJ"), ("K", "K1", "K2", "KJ")):
        origin, left, right, fresh = (renumbered[t].fresh for t in (parent, x, y, z))
        for names in (origin[4:], (*left[1:], *right[1:], *fresh)):
            assert current.state.part_of(names[0]).names == frozenset(names)
    return {
        "source_copy_birth": len(actual.tape) + EVENTS.index("RJ") + 1,
        "restart_observation_birth": len(first.tape), "second_end_birth": len(current.tape),
        "replacement_of_source_j": (alt.x, alt.y), "second_generation_tape": rows_as_data(renumbered.values()),
        "second_generation_watch_data": watch_data, "old_other_copy_still_unused": sorted(map(sorted, untouched)),
        "rank_15_named_price_in_restarted_family": rank_price, "global_named_probability_after_restart": global_price,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    _, before, actual, local = make_prefix()
    rows = role_rows()
    report = {
        "prefix_from_seed": rows_as_data(actual.tape),
        "rival_to_source": RIVAL,
        "old_watch_at_source": SOURCE_WATCH,
        "named_orders": named_orders(before, actual, rows, args.pilot),
        "interleavings": {mode: count_orders(mode) for mode in ("all", "W_before_both_Js", "W_first")},
        "other_route_with_W_retired": two_singles(before, actual, True),
        "other_route_using_W": two_singles(before, actual, False),
    }
    total = sum(report[k]["rank_15_probability_both_sides"] for k in ("other_route_with_W_retired", "other_route_using_W"))
    total += report["interleavings"]["all"]["both_sides_rank_15_chance"]
    report["total_disjoint_rank_15_probability"] = total
    report["total_disjoint_rank_15_copy_expectation"] = 2 * total
    if not args.pilot:
        report["native_audit"] = native_masks(local, rows)
        report["second_generation_W_first"] = repeat_w_first(actual, rows)
    result = json.dumps(report, indent=2, default=str) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        with args.output.open("x") as out:
            out.write(result)


if __name__ == "__main__":
    main()
