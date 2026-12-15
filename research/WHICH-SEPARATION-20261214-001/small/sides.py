"""Physical controls for parity and subsequent losses on discarded parts."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "AFTER-RESET-20261214-001/panels"))
from retirement import Diagram, Numbering, Replay, Row, SEED, literal_play, names_mask
from retirement import new_six, part_parity, rows_as_data
from study import physical_parts, pair_weight
from passive import word_filter


NINE = ((1, 2), (3, 4), (5, 6), (7, 8), (21, 27), (9, 10), (11, 12), (13, 14), (45, 51))
FOUR_CHANGING = ((1, 2), (3, 9), (4, 5), (6, 21))
TWO_CHANGING = ((1, 2), (3, 4), (5, 6), (9, 15))


def make_cut(tape):
    maker = Numbering()
    for x, y in tape:
        maker.pay(x, y)
    cut, price = Replay.start().play(maker.tape)
    return maker, cut, price


def ordinary_factor(diagram, groups, free, total):
    names = tuple(n for group in groups for n in group) + tuple(free)
    root = word_filter(diagram, names, total, False)
    for group in groups:
        root = diagram.and_(root, word_filter(diagram, group, None, True))
    return root, names


def parity_check(diagram, truth, groups, free, total, independent):
    allowed, live = truth
    wanted, names = ordinary_factor(diagram, groups, free, total)
    missing = diagram.negate(allowed)
    old_context = diagram.exists(diagram.and_(missing, wanted), set(names))
    assert old_context
    product = diagram.and_(wanted, old_context)
    if independent:
        assert product == missing and diagram.exists(missing, live.difference(names)) == wanted
    else:
        assert diagram.and_(product, missing) == product


def sizes(cut):
    return sorted(map(len, cut.state.parts))


def literal_at(diagram, rows):
    return literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), rows)


class Comparison:
    def __init__(self, cut, maker, pair, substitute):
        self.number = maker
        f = maker.row(*pair)
        rival = Row(*substitute, f.fresh, names_mask(f.fresh))
        self.actual = cut.pay(f)
        self.rival = cut.pay(rival)
        self.actual_f = f
        self.rival_f = rival
        self.price = pair_weight(cut.state, pair)
        self.rival_price = pair_weight(cut.state, substitute)
        original_part = cut.state.part_of(pair[0]).names
        self.family_price = Fraction(1, comb(len(original_part), 2))
        self.family_names = original_part.difference(pair).union(f.fresh)
        self.diagram = Diagram()
        prior = literal_at(self.diagram, cut.tape)
        self.actual_truth = literal_play(self.diagram, *prior, (f,))
        self.rival_truth = literal_play(self.diagram, *prior, (rival,))
        self.log = []

    def pay(self, x, y):
        assert {x, y} <= self.family_names
        row = self.number.row(x, y)
        price = pair_weight(self.actual.state, (x, y))
        acting = len(self.actual.state.part_of(x))
        family_price = Fraction(2, len(self.family_names) * (acting - 1))
        self.actual = self.actual.pay(row)
        self.rival = self.rival.pay(row)
        self.actual_truth = literal_play(self.diagram, *self.actual_truth, (row,))
        self.rival_truth = literal_play(self.diagram, *self.rival_truth, (row,))
        self.price *= price
        self.family_price *= family_price
        self.family_names = self.family_names.difference((x, y)).union(row.fresh)
        self.log.append({"row": rows_as_data((row,))[0], "acting_size": acting, "next_global_probability": price,
                         "next_family_probability": family_price})
        return row.fresh

    def watch(self, watched, actual, rival):
        for truth, state, offered in ((self.actual_truth, self.actual.state, actual),
                                       (self.rival_truth, self.rival.state, rival)):
            predicate, live = truth
            assert set(watched) <= live
            assert self.diagram.meet(predicate, watched) is offered
            assert state.can_meet(*watched) is offered

    def section(self, groups, free, total, control, independent=False):
        truth = self.rival_truth if control else self.actual_truth
        parity_check(self.diagram, truth, groups, free, total, independent)

    def spend_f_issue(self):
        w = self.actual_f.fresh
        for i in (0, 2, 4):
            self.pay(*w[i:i + 2])
        assert all(self.actual.state.part_of(n) is None and self.rival.state.part_of(n) is None for n in w)

    def odd_filter(self, mark):
        a = self.pay(*mark[:2])
        b = self.pay(*mark[2:4])
        self.pay(a[0], b[0])
        self.pay(mark[4], a[1])

    def make_j(self, mark):
        a = self.pay(*mark[:2])
        b = self.pay(*mark[2:4])
        watch = mark[4], a[1]
        self.watch(watch, True, True)
        j = self.pay(a[0], b[0])
        self.watch(watch, False, True)
        return watch, j

    def data(self):
        return {"actual_f": rows_as_data((self.actual_f,))[0], "rival_f": rows_as_data((self.rival_f,))[0],
                "hypothetical_next_draw_rival_f_price": self.rival_price,
                "common_suffix": self.log, "actual_global_probability_f_through_end": self.price,
                "actual_family_probability_f_through_end": self.family_price,
                "end_actual_global_sizes": sizes(self.actual), "end_rival_global_sizes": sizes(self.rival)}


def nine_births(long):
    maker, cut, prefix_price = make_cut(NINE)
    first, other = (15, 22), (39, 46)
    for p in (first, other):
        assert cut.state.can_meet(*p)
    opposite_row = maker.row(*other)
    opposite = cut.pay(opposite_row)
    assert not opposite.state.can_meet(*first)
    diagram = Diagram()
    predicate, living = literal_at(diagram, cut.tape)
    after, names = literal_play(diagram, predicate, living, (opposite_row,))
    assert diagram.meet(predicate, first) and set(first) <= names and not diagram.meet(after, first)
    maker.next_name = opposite_row.fresh[0]
    comparison = Comparison(cut, maker, first, (15, 16))
    assert sizes(comparison.actual) == [6, 16, 26]
    d, e, f, z = tuple(range(39, 45)), tuple(range(46, 51)), tuple(range(52, 57)), tuple(range(57, 63))
    comparison.watch(other, False, True)
    assert comparison.actual.state.part_of(d[0]).names == frozenset(d)
    comparison.section((d,), (), 0, False, True)
    comparison.section((e, f, z), (), 0, False, True)
    comparison.section((d,), (), 1, True)
    comparison.section((e, f, z), (), 1, True)
    joint_odd = comparison.diagram.and_(
        word_filter(comparison.diagram, d, 1, False),
        word_filter(comparison.diagram, e + f + z, 1, False),
    )
    assert not comparison.diagram.and_(comparison.diagram.negate(comparison.rival_truth[0]), joint_odd)
    seed_other_pairs = [p for p in combinations(SEED, 2) if p != NINE[0]]
    assert all(set(p).intersection(x for pair in NINE[1:4] for x in pair) for p in seed_other_pairs)

    result = {"prefix": rows_as_data(cut.tape), "prefix_global_price": prefix_price,
              "first_division_global_price": comparison.price, "early_watch": other,
              "opposite_division_part_sizes": sizes(opposite), "actual_part_sizes_at_f": sizes(comparison.actual),
              "alternate_seed_pairs_missing_a_retained_input": len(seed_other_pairs),
              "discarded_guarded_six": d, "other_discarded_sixteen": (e, f, z)}
    if long:
        comparison.spend_f_issue()
        additions = [comparison.pay(e[i], f[i]) for i in range(3)]
        for target in additions:
            comparison.odd_filter(target)
        assert comparison.actual.state.part_of(z[0]).names == frozenset(z)
        comparison.section((z,), (), 0, False, True)
        comparison.section((z,), (), 1, True)
        watch, j = comparison.make_j(z)
        result.update({"released_from_sixteen": z, "last_watch_at_j": watch, "j_issue": j})
    result.update(comparison.data())
    return result


def four_port_predicate(diagram, ports, offsets, second_hole, mixed):
    predicate = 0
    for row in range(1, 16):
        if row == second_hole or row.bit_count() % 2:
            continue
        term = 1
        for i, names in enumerate(ports):
            term = diagram.and_(term, word_filter(diagram, names, ((row >> i) & 1) ^ offsets[i], False))
        predicate = diagram.negate(diagram.and_(diagram.negate(predicate), diagram.negate(term)))
    for group in mixed:
        predicate = diagram.and_(predicate, word_filter(diagram, group, None, True))
    return predicate


def verify_four_port(cut, ports, offsets, hole, mixed):
    diagram = Diagram()
    allowed, live = literal_at(diagram, cut.tape)
    assert frozenset(n for port in ports for n in port) == live
    assert diagram.negate(allowed) == four_port_predicate(diagram, ports, offsets, hole, mixed)


def first_possible_four_changing():
    """Enumerate seed prefixes up to permuting still-available names of each origin."""
    prefixes = [Replay.start()]
    diagnostic = []
    for depth in range(4):
        sites_checked = 0
        next_level = []
        for cut in prefixes:
            cohorts = (SEED, *(row.fresh for row in cut.tape))
            fresh = new_six(9 + 6 * depth)
            for part in cut.state.parts:
                for table in part._network.tables.values():
                    if table.arity == 4 and len(table.excluded) == 2:
                        left, right = table.excluded
                        assert left ^ right != table.names | table.links
                    sites_checked += 1
                if depth == 3:
                    continue
                groups = [sorted(part.names.intersection(group)) for group in cohorts]
                for a, b in combinations_with_replacement((g for g in groups if g), 2):
                    if a is b:
                        if len(a) < 2:
                            continue
                        pair = a[:2]
                    else:
                        pair = (a[0], b[0])
                    next_level.append(cut.pay(Row(*pair, fresh, names_mask(fresh))))
        diagnostic.append({"births": depth, "prefixes": len(prefixes), "physical_tables": sites_checked})
        prefixes = next_level
    return diagnostic


def two_changing_controls(long):
    maker, cut, _ = make_cut(TWO_CHANGING)
    a, b, c, x = tuple(range(10, 15)), tuple(range(16, 21)), tuple(range(21, 27)), tuple(range(27, 33))
    verify_four_port(cut, ((7,), (8,), a + b + x, c), (0, 0, 1, 1), 3, (a, b, c, x))
    results = []
    for both, pair, watch in ((True, (10, 21), (7, 11)), (False, (7, 10), (21, 11))):
        maker, cut, _ = make_cut(TWO_CHANGING)
        compared = Comparison(cut, maker, pair, (27, 28))
        compared.watch(watch, False, True)
        initial_sizes = sizes(compared.actual)
        if both:
            compared.section((), (7, 8), 1, False, True)
        else:
            compared.section((c,), (), 0, False, True)
            compared.section((c,), (), 1, True)
        named = {"both_changing_ports_discarded": both, "early_watch": watch,
                 "part_sizes_just_after_f": initial_sizes, "prefix": rows_as_data(cut.tape)}
        if long:
            compared.spend_f_issue()
            mark = compared.pay(7, 8) if both else c
            compared.section((mark,), (), 0, False, True)
            compared.section((mark,), (), 1, True)
            at_j, j = compared.make_j(mark)
            named.update({"independent_even_six": mark, "later_watch": at_j, "j_issue": j})
        named.update(compared.data())
        results.append(named)
    return results


def issued_pair_options(part, issuer, alternate):
    groups = defaultdict(list)
    for n in sorted(part.names):
        groups[issuer[n], alternate.part_of(n) is not None].append(n)
    seen = 0
    for a, b in combinations_with_replacement(groups.values(), 2):
        if a is b:
            if len(a) < 2:
                continue
            pair, multiplicity = (a[0], a[1]), comb(len(a), 2)
        else:
            pair, multiplicity = (a[0], b[0]), len(a) * len(b)
        seen += multiplicity
        yield pair, multiplicity
    assert seen == comb(len(part), 2)


def compare_discarded_paths(start, f, rival_f, actual, rival, discarded, cohorts, depth):
    future = [new_six(f.fresh[0] + 6 * (i + 1)) for i in range(depth)]
    issuer = {n: i for i, names in enumerate((*cohorts, f.fresh, *future)) for n in names}
    cohorts_as_sets = {frozenset(names) for names in (*cohorts, f.fresh, *future) if len(names) == 6}
    tally = [Counter() for _ in future]
    mass = [defaultdict(Fraction) for _ in future]
    audit = []
    example_inconsistent = None

    def visit(current, aside, local, shared, k, weight):
        nonlocal example_inconsistent
        if k == depth:
            return
        c, p = tally[k], mass[k]
        n = sum(map(len, current.parts))
        fresh = future[k]
        for part in current.parts:
            if part.names.isdisjoint(local):
                p["other_part_outside_bounded_test"] += weight * Fraction(len(part), n)
                continue
            assert part.names <= local
            unit = Fraction(2, n * (len(part) - 1))
            total = Fraction()
            for pair, multiplicity in issued_pair_options(part, issuer, aside):
                c["legal_draw_classes_tested"] += 1
                unit_cost = unit * multiplicity
                total += unit_cost
                price = weight * unit_cost
                if any(aside.part_of(x) is None for x in pair):
                    c["missing"] += 1
                    p["missing"] += price
                    continue
                if not aside.can_meet(*pair):
                    c["refused"] += 1
                    p["refused"] += price
                    continue
                row = Row(*pair, fresh, names_mask(fresh))
                left, right = current.copy(), aside.copy()
                move = row.pay(left)
                row.pay(right)
                c["legal_on_both"] += 1
                p["legal_on_both"] += price
                survivors = part.names.difference(pair)
                splits = [sub.names & survivors for sub in move.parts]
                for first, second in combinations(splits, 2):
                    for x in first:
                        for y in second:
                            if right.part_of(x) is None or right.part_of(y) is None:
                                c["watch_name_spent"] += 1
                            elif right.can_meet(x, y):
                                assert aside.can_meet(x, y)
                                c["restored_watch"] += 1
                                example_inconsistent = rows_as_data((*shared, row))
                            elif aside.can_meet(x, y):
                                c["watch_also_lost_on_rival"] += 1
                            else:
                                c["watch_already_absent_on_rival"] += 1
                for sub in move.parts:
                    names = sub.names
                    if names not in cohorts_as_sets or len(names) != 6 or part_parity(sub):
                        continue
                    if any(right.part_of(x) is None for x in names):
                        c["isolated_even_with_missing_rival_slot"] += 1
                        continue
                    counterpart = right.part_of(min(names))
                    assert names <= counterpart.names
                    if len(counterpart) > 6 or part_parity(counterpart):
                        c["isolated_even_with_odd_rival_support"] += 1
                        example_inconsistent = rows_as_data((*shared, row))
                    else:
                        c["isolated_even_on_both"] += 1
                if len(audit) == k:
                    assert {p0.names for p0 in left.parts} == physical_parts((*start.tape, f, *shared, row))
                    assert {p0.names for p0 in right.parts} == physical_parts((*start.tape, rival_f, *shared, row))
                    audit.append(rows_as_data((*shared, row)))
                visit(left, right, local.difference(pair).union(fresh), (*shared, row), k + 1, price)
            assert total == Fraction(len(part), n)

    visit(actual, rival, discarded, (), 0, Fraction(1))
    prev = Fraction(1)
    for layer in mass:
        assert sum(layer.values()) == prev
        prev = layer.get("legal_on_both", 0)
    return {"layers": [{"draw_classes": counts, "mass": probabilities}
                        for counts, probabilities in zip(tally, mass, strict=True)],
            "physical_audit_prefixes": audit, "counterexample": example_inconsistent}


def four_changing_control(depth, pilot):
    maker, cut, entry_price = make_cut(FOUR_CHANGING)
    a, b, c, d = tuple(range(10, 15)), tuple(range(15, 21)), tuple(range(22, 27)), tuple(range(27, 33))
    verify_four_port(cut, ((7,), (8,), a + b, c + d), (0, 0, 0, 0), 15, (a, b, c, d))
    assert any(t.arity == 4 and len(t.excluded) == 2 and t.excluded[0] ^ t.excluded[1] == t.names | t.links
               for p in cut.state.parts for t in p._network.tables.values())
    actual_f = maker.row(7, 10)
    w = actual_f.fresh
    early = (8, 11)
    paid = cut.pay(actual_f)
    assert cut.state.can_meet(*early) and not paid.state.can_meet(*early)
    assert sizes(paid) == [12, 16]
    diagram = Diagram()
    truth = literal_at(diagram, paid.tape)
    parity_check(diagram, truth, (a[1:], b, w), (), 0, True)
    parity_check(diagram, truth, (c, d), (8,), 1, True)
    remaining = frozenset((8, *c, *d))
    cohorts = (SEED, *(r.fresh for r in cut.tape))
    origins = {n: i for i, names in enumerate(cohorts) for n in names}
    old_names = sorted(n for p in cut.state.parts for n in p.names)
    classes = defaultdict(list)
    early_counts = Counter()
    for x, y in combinations(old_names, 2):
        if (x, y) == (7, 10):
            continue
        row = Row(x, y, w, names_mask(w))
        other = cut.state.copy()
        row.pay(other)
        assert {p.names for p in other.parts} == physical_parts((*cut.tape, row))
        if any(other.part_of(n) is None for n in early):
            early_counts["spent"] += 1
        elif other.can_meet(*early):
            early_counts["saved"] += 1
        else:
            early_counts["lost"] += 1
        key = tuple(sorted((origins[n], n in (7, 10)) for n in (x, y)))
        classes[key].append((row, other))
    tests = []
    chosen = sorted(classes.items())
    if pilot:
        chosen = chosen[-1:]
    for key, family in chosen:
        rival_f, rival = family[0]
        one = compare_discarded_paths(cut, actual_f, rival_f, paid.state, rival, remaining, cohorts, depth)
        tests.append({"input_roles": key, "rival_pairs": [(r.x, r.y) for r, _ in family], **one})
    return {
        "earlier_prefix_census": first_possible_four_changing(),
        "prefix": rows_as_data(cut.tape), "prefix_global_probability": entry_price,
        "actual_f": rows_as_data((actual_f,))[0], "global_f_probability": pair_weight(cut.state, (7, 10)),
        "early_watch": early, "early_watch_status_on_named_rivals": early_counts,
        "discarded_names": sorted(remaining), "post_f_part_sizes": sizes(paid),
        "all_rival_classes": len(classes), "tests": tests,
    }


def private_odd_preparation(number, six):
    x = number.pay(*six[:2])
    y = number.pay(*six[2:4])
    number.pay(x[0], y[0])
    number.pay(six[4], x[1])


def guarded_triples(long):
    maker = Numbering()
    maker.pay(1, 2)
    groups = [maker.pay(3 + i, 9 + i) for i in range(3)]
    for six in groups[1:]:
        private_odd_preparation(maker, six)
    u = maker.pay(15, 16)
    assert u == tuple(range(81, 87))
    cut, _ = Replay.start().play(maker.tape)
    path = Comparison(cut, maker, (6, 12), (81, 82))
    path.watch((7, 13), False, True)
    w = path.actual_f.fresh
    assert w == tuple(range(87, 93))
    data = {"prefix": rows_as_data(cut.tape), "early_watch": (7, 13)}
    if long:
        path.odd_filter(path.pay(17, 18))
        path.odd_filter(path.pay(19, 20))
        path.section((w,), (), 0, False, True)
        path.section((w,), (), 1, True)
        first_watch, first_j = path.make_j(w)
        data.update({"first_J_watch": first_watch, "first_J_issue": first_j,
                     "first_J_global_probability_from_f": path.price,
                     "first_J_family_probability_from_f": path.family_price})
        replacement = path.pay(*w[4:])
        assert all(path.actual.state.part_of(n) is None and path.rival.state.part_of(n) is None for n in w)
        path.section((replacement,), (), 0, False, True)
        path.section((replacement,), (), 1, True)
        later_watch, later_j = path.make_j(replacement)
        data.update({"second_J_watch": later_watch, "second_J_issue": later_j, "redemption": replacement})
    data.update(path.data())
    return data


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {
        "four_changing": four_changing_control(args.depth, args.pilot),
        "two_changing": two_changing_controls(not args.pilot),
        "nine_births": nine_births(not args.pilot),
        "guarded_triple_receipt_side": guarded_triples(not args.pilot),
    }
    output = json.dumps(result, indent=2, default=str) + "\n"
    if args.output is None:
        print(output, end="")
    else:
        with args.output.open("x") as out:
            out.write(output)


if __name__ == "__main__":
    main()
