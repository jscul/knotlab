"""Check the named small-part replays and four common-family services."""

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
from retirement import Diagram, Numbering, Replay, Row, SEED, State, literal_play, names_mask
from retirement import new_six, part_parity, rows_as_data
from study import physical_parts, pair_weight
from passive import word_filter


def stock_sixes(maker, how_many):
    stock = [(3, 4, 5, 6, 7, 8), maker.pay(1, 2)]
    while len(stock) < how_many:
        a, b, *stock = stock
        stock.extend(maker.pay(a[i], b[i]) for i in range(3))
        maker.pay(*a[3:5])
        maker.pay(*b[3:5])
        stock.append(maker.pay(a[5], b[5]))
    return stock


def filter_odd(maker, group):
    a = maker.pay(*group[:2])
    b = maker.pay(*group[2:4])
    maker.pay(a[0], b[0])
    if len(group) == 6:
        maker.pay(group[4], a[1])


def ordinary_missing(diagram, a, b, spare):
    factor = diagram.and_(word_filter(diagram, a, None, True), word_filter(diagram, b, None, True))
    if len(spare) == 4:
        factor = diagram.and_(factor, word_filter(diagram, spare, None, True))
    return diagram.and_(factor, word_filter(diagram, (*a, *b, *spare), int(len(spare) != 4), False))


def ordinary_part(first_size, spare_size=0):
    make = Numbering()
    spare = ()
    if first_size == 3:
        a, b = stock_sixes(make, 2)
        extras = [make.pay(a[i], b[i]) for i in range(3)]
        a, b = a[3:], b[3:]
    else:
        first, second, other, *extras = stock_sixes(make, 3)
        extras.append(make.pay(first[0], second[0]))
        extras.append(make.pay(first[1], other[0]))
        extras.append(make.pay(first[2], other[1]))
        if spare_size == 4:
            spare = other[2:]
        else:
            if spare_size == 2:
                left, right, *extras = extras
                extras.extend(make.pay(left[i], right[i]) for i in range(3))
                make.pay(*left[3:5])
                make.pay(*right[3:5])
                spare = left[5], right[5]
            extras.append(other[2:])
        a, b = second[1:], first[3:]
    for unused in extras:
        filter_odd(make, unused)
    assert (len(a), len(b)) == (first_size, 3)
    cut, entered = Replay.start().play(make.tape)
    part = cut.state.part_of(a[0])
    assert part.names == frozenset((*a, *b, *spare))
    diagram = Diagram()
    allowed, live = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), cut.tape)
    missing = diagram.negate(allowed)
    factor = ordinary_missing(diagram, a, b, spare)
    assert missing == diagram.and_(factor, diagram.exists(missing, part.names))
    assert diagram.exists(missing, live.difference(part.names)) == factor
    return make, cut, entered, a, b, spare


def named_alternatives(cut, a, b, new):
    old = tuple(sorted((*a, *b)))
    actual_pair = tuple(sorted((a[0], b[0])))
    watch = a[1], b[1]
    assert cut.state.can_meet(*watch)
    rows = [Row(*p, new, names_mask(new)) for p in combinations(old, 2)]
    retained = []
    classes = defaultdict(list)
    initial = State.from_parts((cut.state.part_of(a[0]),))
    a_set = set(a)
    for row in rows:
        pair = row.x, row.y
        # All later calculations can use just the original part, because
        # neither replacement can change any of the other physical parts.
        current = cut.pay(row)
        local = initial.copy()
        row.pay(local)
        assert {p.names for p in local.parts} <= physical_parts(current.tape)
        if pair == actual_pair:
            actual = row, local
            assert not local.can_meet(*watch)
            continue
        available = all(local.part_of(v) is not None for v in watch)
        verdict = "saved" if local.can_meet(*watch) else ("lost" if available else "spent")
        tag = tuple(sorted(("R" if x in a_set else "T", x in actual_pair) for x in pair))
        detail = {
            "rival": pair, "early_watch": verdict, "classes_of_its_payers": tag,
            "resulting_local_sizes": sorted(map(len, local.parts)),
        }
        retained.append(detail)
        classes[tag].append((row, local))
    assert len(retained) == comb(len(old), 2) - 1
    return actual, watch, retained, classes


def options(actual, alternative, issued_at):
    """Permute available siblings while preserving presence on both histories."""
    for part in actual.parts:
        groups = defaultdict(list)
        for n in sorted(part.names):
            groups[issued_at[n], alternative.part_of(n) is not None].append(n)
        seen = 0
        for a, b in combinations_with_replacement(groups.values(), 2):
            if a is b:
                if len(a) < 2:
                    continue
                pair, multiplicity = (a[0], a[1]), comb(len(a), 2)
            else:
                pair, multiplicity = (a[0], b[0]), len(a) * len(b)
            seen += multiplicity
            yield pair, multiplicity, part
        assert seen == comb(len(part), 2)


def later_watches(old, actual, before_alt, after_alt):
    counts = Counter()
    for x, y in combinations(sorted(n for n in old.names if actual.part_of(n) is not None), 2):
        if actual.can_meet(x, y):
            continue
        if any(after_alt.part_of(n) is None for n in (x, y)):
            counts["watch_input_spent"] += 1
        elif after_alt.can_meet(x, y):
            assert before_alt.can_meet(x, y)
            counts["restored"] += 1
        else:
            counts["watch_not_restored"] += 1
    return counts


def detached_issues(prior, actual, rival, issued_groups):
    counts = Counter()
    for part in actual.parts:
        mark = part.names
        if len(mark) != 6 or mark not in issued_groups or part_parity(part) != 0:
            continue
        earlier = prior.part_of(min(mark))
        if earlier is not None and earlier.names == mark:
            continue
        if any(rival.part_of(n) is None for n in mark):
            counts["isolated_six_rival_input_spent"] += 1
            continue
        counterpart = rival.part_of(min(mark))
        assert mark <= counterpart.names
        # Both parities are possible on an intact issue whenever it can
        # flip a single slot with another name. It depends only on parity
        # outside its mandatory mixing predicate.
        if len(counterpart) > 6 or part_parity(counterpart) == 1:
            counts["isolated_six_rival_odd"] += 1
        else:
            counts["isolated_six_rival_even"] += 1
    return counts


def check_continuations(predecessor, left, right, a, b, first_name, horizon):
    f, actual = left
    rival_f, alternative = right
    next_sixes = [new_six(first_name + 6 * j) for j in range(horizon)]
    common_issues = (f.fresh, *next_sixes)
    issued_at = {n: i for i, names in enumerate((a, b, *common_issues)) for n in names}
    issued_groups = {frozenset(names) for names in common_issues}
    pairing_stats = [Counter() for _ in range(horizon)]
    path_mass = [defaultdict(Fraction) for _ in range(horizon)]
    audits = []
    attempted = None

    def visit(state, other_state, common, depth, weight):
        nonlocal attempted
        if depth == horizon:
            return
        fresh = next_sixes[depth]
        total = sum(len(part) for part in state.parts)
        counts = pairing_stats[depth]
        masses = path_mass[depth]
        counts["starting_pair_classes"] += 1
        total_draw_price = Fraction()
        for pair, multiplicity, paying_part in options(state, other_state, issued_at):
            counts["actual_draw_representatives"] += 1
            paid_mass = Fraction(2 * multiplicity, total * (len(paying_part) - 1))
            total_draw_price += paid_mass
            chance = weight * paid_mass
            if any(other_state.part_of(n) is None for n in pair):
                counts["missing_input"] += 1
                masses["missing_input"] += chance
                continue
            if not other_state.can_meet(*pair):
                counts["refused_with_inputs_present"] += 1
                masses["refused_with_inputs_present"] += chance
                continue
            row = Row(*pair, fresh, names_mask(fresh))
            next_actual, next_other = state.copy(), other_state.copy()
            row.pay(next_actual)
            row.pay(next_other)
            watches = later_watches(paying_part, next_actual, other_state, next_other)
            releases = detached_issues(state, next_actual, next_other, issued_groups)
            counts.update(watches)
            counts.update(releases)
            if watches["restored"] or releases["isolated_six_rival_odd"]:
                if attempted is None:
                    attempted = rows_as_data((*common, row))
            if len(audits) == depth:
                continuation = (*common, row)
                assert {p.names for p in next_actual.parts} <= physical_parts((*predecessor, f, *continuation))
                assert {p.names for p in next_other.parts} <= physical_parts((*predecessor, rival_f, *continuation))
                audits.append(rows_as_data(continuation))
            counts["common_legal"] += 1
            masses["common_legal"] += chance
            visit(next_actual, next_other, (*common, row), depth + 1, chance)
        assert total_draw_price == 1

    visit(actual, alternative, (), 0, Fraction(1))
    remaining_mass = Fraction(1)
    for masses in path_mass:
        assert sum(masses.values()) == remaining_mass
        remaining_mass = masses["common_legal"]
    return {
        "rival_representative": (rival_f.x, rival_f.y),
        "layers": [{"services_after_f": j, "representative_counts": dict(counts),
                    "whole_draw_mass_from_entry": dict(weights)}
                   for j, (counts, weights) in enumerate(zip(pairing_stats, path_mass, strict=True), 1)],
        "independent_physical_audit_paths": audits,
        "witness": attempted,
    }


def test_family(first_size, horizon, pilot=False):
    number, cut, entry_price, a, b, _ = ordinary_part(first_size)
    shared_issue = new_six(number.next_name)
    actual, watch, named, classes = named_alternatives(cut, a, b, shared_issue)
    tested = []
    candidate_classes = sorted(classes.items())
    if pilot:
        candidate_classes = candidate_classes[:1]
    for tag, alternatives in candidate_classes:
        item = check_continuations(cut.tape, actual, alternatives[0], a, b, number.next_name + 6, horizon)
        tested.append({"payer_classes": tag,
                       "covered_rivals": [(r.x, r.y) for r, _ in alternatives], **item})
    field = "odd_total_" + str(first_size) + "_plus_three"
    return field, {
        "prescribed_entry": rows_as_data(cut.tape),
        "entry_global_price": entry_price,
        "starting_global_sizes": sorted(map(len, cut.state.parts)),
        "original_groups": (a, b),
        "actual_loss": rows_as_data((actual[0],))[0],
        "price_of_f_global": pair_weight(cut.state, (actual[0].x, actual[0].y)),
        "price_of_f_given_original_part_acts": Fraction(1, comb(len(a) + len(b), 2)),
        "old_watch_at_f": watch,
        "old_watch_rival_tallies": Counter(x["early_watch"] for x in named),
        "all_named_rivals_at_f": named,
        "tested_continuations": tested,
        "witnesses": [item["witness"] for item in tested if item["witness"] is not None],
    }


def projection_with_parity(diagram, allowed, marker, parity, independent):
    missing = diagram.negate(allowed)
    fixed = word_filter(diagram, marker, parity, True)
    outside = diagram.exists(diagram.and_(missing, fixed), set(marker))
    assert outside
    fills = diagram.and_(fixed, outside)
    if independent:
        assert fills == missing
    else:
        assert diagram.and_(fills, missing) == fills


def check_watch_literal(diagram, truth_actual, truth_rival, watch, should_survive):
    x, actual_names = truth_actual
    y, rival_names = truth_rival
    assert set(watch) <= actual_names.intersection(rival_names)
    assert diagram.meet(x, watch) is should_survive
    assert diagram.meet(y, watch)


def spare_control(spare_size):
    maker, source, entry_weight, a, b, spare = ordinary_part(5, spare_size)
    assert len(spare) == spare_size
    actual_row = maker.row(a[0], b[0])
    w = actual_row.fresh
    rival_row = Row(b[0], b[2], w, names_mask(w))
    actual = source.pay(actual_row)
    rival = source.pay(rival_row)
    early = a[1], b[1]
    diagram = Diagram()
    allowed = diagram.negate(ordinary_missing(diagram, a, b, spare))
    live = frozenset((*a, *b, *spare))
    assert diagram.meet(allowed, early)
    truth_actual = literal_play(diagram, allowed, live, (actual_row,))
    truth_rival = literal_play(diagram, allowed, live, (rival_row,))
    check_watch_literal(diagram, truth_actual, truth_rival, early, False)
    all_rival_survivors = live.difference((rival_row.x, rival_row.y))
    assert all(rival.state.can_meet(x, y) for x, y in combinations(all_rival_survivors, 2))
    log = []
    weight = pair_weight(source.state, (actual_row.x, actual_row.y))
    family_weight = Fraction(1, comb(len(live), 2))
    family_size = len(live) + 4

    def play(x, y):
        nonlocal actual, rival, weight, family_weight, family_size, truth_actual, truth_rival
        row = maker.row(x, y)
        n = len(actual.state.part_of(x))
        price = pair_weight(actual.state, (x, y))
        price_family = Fraction(2, family_size * (n - 1))
        actual, rival = actual.pay(row), rival.pay(row)
        truth_actual = literal_play(diagram, *truth_actual, (row,))
        truth_rival = literal_play(diagram, *truth_rival, (row,))
        weight *= price
        family_weight *= price_family
        family_size += 4
        log.append({"physical_payment": rows_as_data((row,))[0], "actual_acting_part": n,
                    "next_global_chance": price, "next_family_chance": price_family})
        return row.fresh

    for i in range(0, 6, 2):
        play(*w[i:i + 2])
    assert all(actual.state.part_of(n) is None and rival.state.part_of(n) is None for n in w)
    play(a[1], spare[0])
    d = play(a[2], a[3])
    assert actual.state.part_of(d[0]).names == frozenset(d)
    projection_with_parity(diagram, truth_actual[0], d, 0, True)
    projection_with_parity(diagram, truth_rival[0], d, 1, False)

    u = play(*d[:2])
    v = play(*d[2:4])
    later = d[4], u[1]
    check_watch_literal(diagram, truth_actual, truth_rival, later, True)
    play(u[0], v[0])
    check_watch_literal(diagram, truth_actual, truth_rival, later, False)
    return {
        "prescribed_entry": rows_as_data(source.tape), "seed_to_entry_global_chance": entry_weight,
        "original_five_triple_spare": (a, b, spare),
        "starting_global_sizes": sorted(map(len, source.state.parts)),
        "actual_f": rows_as_data((actual_row,))[0], "changed_f": rows_as_data((rival_row,))[0],
        "watched_early_meeting": early, "new_part_D": d, "watched_meeting_at_J": later,
        "common_suffix": log, "end_actual_sizes": sorted(map(len, actual.state.parts)),
        "end_rival_sizes": sorted(map(len, rival.state.parts)),
        "global_chance_from_before_f_to_J_inclusive": weight,
        "family_chance_from_before_f_to_J_inclusive": family_weight,
        "full_global_chance_from_seed_to_J_inclusive": entry_weight * weight,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", type=int, default=4)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    assert args.horizon >= 1
    choices = (5,) if args.pilot else (3, 5)
    out = dict(test_family(k, args.horizon, args.pilot) for k in choices)
    out["positive_spare_four_control"] = spare_control(4)
    out["positive_two_free_control"] = spare_control(2)
    result = json.dumps(out, indent=2, default=str) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        with args.output.open("x") as stream:
            stream.write(result)


if __name__ == "__main__":
    main()
