"""Exact short retirement census and matched successor comparisons."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "CROSSED-RETURN-20261214-001/profiles"))
from study import (Diagram, Numbering, Replay, Row, SEED, State, literal_play, names_mask,
                   new_six, pair_weight, physical_parts)


def literal_equal(a, b):
    diagram = Diagram()
    allowed = diagram.primitive(SEED)
    seed = frozenset(SEED)
    assert literal_play(diagram, allowed, seed, a.tape) == literal_play(diagram, allowed, seed, b.tape)
    assert {p.names for p in a.state.parts} == {p.names for p in b.state.parts}


def opening():
    maker = Numbering()
    seed_double = maker.row(1, 2)
    x = maker.row(3, 4)
    y = maker.row(5, 9)
    left, left_price = Replay.start().play((seed_double, y, x))
    right, right_price = Replay.start().play((seed_double, x, y))
    literal_equal(left, right)
    assert left_price == right_price and sorted(map(len, left.state.parts)) == [20]
    assert (left.tape[-1].fresh, right.tape[-1].fresh) == (x.fresh, y.fresh)
    return maker, left, right, (x.fresh, y.fresh)


def two_seed_doubles_control():
    maker = Numbering()
    a = maker.row(1, 2)
    b = maker.row(3, 4)
    left, _ = Replay.start().play((a, b))
    right, _ = Replay.start().play((b, a))
    literal_equal(left, right)
    mapping = {}
    for x, y in zip((a.x, a.y, *a.fresh), (b.x, b.y, *b.fresh), strict=True):
        mapping[x], mapping[y] = y, x
    scopes = (SEED, (a.x, a.y, *a.fresh), (b.x, b.y, *b.fresh))
    assert {frozenset(mapping.get(n, n) for n in scope) for scope in scopes} == set(map(frozenset, scopes))
    assert left.world_description(mapping) == right.world_description()
    return {"seed_pair_exchange": sorted(mapping.items()), "marks": (a.fresh, b.fresh)}


def exact_scores(cut, mark, fresh):
    marked = frozenset(mark)
    old_part = cut.state.part_of(mark[0]).names
    older = old_part.difference(marked)
    counts = Counter()
    first_slot_counts = None
    for x in mark:
        local = Counter()
        for y in sorted(older):
            paid = x, y
            row = Row(*paid, fresh, names_mask(fresh))
            menus = physical_parts(cut.tape + (row,))
            updated = cut.state.copy()
            row.pay(updated)
            assert menus == {part.names for part in updated.parts}
            old_survivors = older.difference((y,))
            lost = comb(len(old_survivors), 2) - sum(comb(len(p & old_survivors), 2) for p in menus)
            follow, = (p for p in menus if fresh[0] in p)
            reach = len(follow.intersection(old_part.difference(paid)))
            local[lost, reach] += 1
        if first_slot_counts is None:
            first_slot_counts = local
        assert local == first_slot_counts
        counts.update(local)
    unit = pair_weight(cut.state, (mark[0], min(older)))
    mass = unit * sum(counts.values())
    return {
        "marker": mark, "service_chance": mass, "other_draw_chance": 1 - mass,
        "paying_part": len(old_part), "older_partners_per_slot": len(older),
        "first_draw_outcomes": [
            {"older_meetings_lost": loss, "old_survivors_meeting_new_issue": reach,
             "pairs": n, "unrestricted_chance": unit * n}
            for (loss, reach), n in sorted(counts.items())
        ],
    }


def zero_is_possible(diagram, root, names):
    """Whether one missing word sets all three proposed distinctions to zero."""
    variables = frozenset(names)
    last = max(variables)
    seen = set()
    pending = [root]
    while pending:
        node = pending.pop()
        if not node or node in seen:
            continue
        if node == 1:
            return True
        label, low, high = diagram.nodes[node]
        if label > last:
            return True
        seen.add(node)
        pending.append(low)
        if label not in variables:
            pending.append(high)
    return False


def label_free_triples(cut, mark):
    diagram = Diagram()
    allowed, _ = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), cut.tape)
    missing = diagram.negate(allowed)
    even, odd = 1, 0
    for n in sorted(mark, reverse=True):
        even, odd = diagram.node(n, even, odd), diagram.node(n, odd, even)
    even_words = diagram.and_(missing, even)
    odd_words = diagram.and_(missing, odd)
    assert even_words and odd_words
    available = cut.state.part_of(mark[0]).names.difference(mark)
    return [triple for triple in combinations(sorted(available), 3)
            if zero_is_possible(diagram, even_words, triple) and not zero_is_possible(diagram, odd_words, triple)]


def rows_as_data(rows):
    return [(r.x, r.y, r.fresh) for r in rows]


def matched_successors(treatment):
    maker, start_x, start_y, marks = opening()
    common, last = [], []
    for i, mark in enumerate(marks):
        a = maker.row(*mark[:2])
        b = maker.row(*mark[2:4])
        common.extend((a, b))
        if treatment != "doubles":
            common.append(maker.row(a.fresh[0], b.fresh[0]))
        if treatment == "one_extra_cross" and i == 0:
            common.append(maker.row(a.fresh[1], b.fresh[1]))
        last.append(maker.row(*mark[4:]))
    x, x_price = start_x.play((*common, last[1], last[0]))
    y, y_price = start_y.play((*common, *last))
    assert (x.tape[-1], y.tape[-1]) == tuple(last)
    for end in (x, y):
        assert all(end.state.part_of(n) is None for n in (*marks[0], *marks[1]))
    literal_equal(x, y)
    fresh = new_six(maker.next_name)
    fixed = min(x.state.parts, key=lambda p: min(p.names))
    probe = next(fixed.pairs())
    same_next = Row(*probe, fresh, names_mask(fresh))
    assert pair_weight(x.state, probe) == pair_weight(y.state, probe)
    literal_equal(x.pay(same_next), y.pay(same_next))
    result_x, result_y = (exact_scores(cut, row.fresh, fresh) for cut, row in zip((x, y), last, strict=True))
    assert result_x["service_chance"] == result_y["service_chance"]
    if treatment == "cross":
        for result, cut, row in zip((result_x, result_y), (x, y), last, strict=True):
            result["parity_distinguishing_exterior_triples"] = label_free_triples(cut, row.fresh)
    return {
        "treatment": treatment, "common_pre_redemption_payments": rows_as_data(common),
        "initial_tapes": (rows_as_data(start_x.tape), rows_as_data(start_y.tape)),
        "redemptions": rows_as_data(last), "number_of_births_at_end": len(x.tape),
        "same_full_present_by_identity": True,
        "same_named_next_birth_control": (probe, pair_weight(x.state, probe)),
        "prescribed_suffix_prices": (x_price, y_price), "successors": (result_x, result_y),
    }


def table_tree_key(part, remaining):
    """Canonical form under renaming of active names, preserving the residual mark."""
    network = part._network
    tables = network.tables
    adjacent = {h: {} for h in tables}
    for link, (a, b) in network.links.items():
        adjacent[a][link] = b
        adjacent[b][link] = a

    def encode(holder, entrance):
        table = tables[holder]
        children = [(link, encode(other, link)) for link, other in adjacent[holder].items() if link != entrance]
        orders = [table.excluded]
        if len(table.excluded) == 2:
            orders.append(table.excluded[::-1])
        forms = []
        for rows in orders:
            def bits(name):
                return sum((name in row) << i for i, row in enumerate(rows))

            forms.append((
                table.parity, len(rows), -1 if entrance is None else bits(entrance),
                tuple(sorted((n in remaining, bits(n)) for n in table.names)),
                tuple(sorted((bits(link), child) for link, child in children)),
            ))
        return min(forms)

    center = set(tables)
    while len(center) > 2:
        leaves = {n for n in center if len(center.intersection(adjacent[n].values())) <= 1}
        center.difference_update(leaves)
    return min(encode(holder, None) for holder in center)


def part_parity(part):
    """Each link in a normalized part enters two fixed parity equations."""
    return sum(table.parity for table in part._network.tables.values()) % 2


def pair_types(part, remaining):
    """Interchanging still-available names of the same issuing knot is exact."""
    groups = defaultdict(list)
    for n in sorted(part.names):
        issue = (n - 9) // 6 + 1 if n > 8 else 0
        groups[issue, n in remaining].append(n)
    for a, b in combinations_with_replacement(groups.values(), 2):
        if a is b:
            if len(a) >= 2:
                yield (a[0], a[1]), comb(len(a), 2)
        else:
            yield (a[0], b[0]), len(a) * len(b)


@dataclass
class WeightedCut:
    part: object
    remaining: frozenset
    mass: Fraction


def add_gap(table, part, remaining, weight):
    key = table_tree_key(part, remaining)
    if key not in table:
        table[key] = WeightedCut(part, remaining, Fraction())
    table[key].mass += weight


def retirement_census(start, mark, depth):
    remaining = frozenset(mark)
    part = start.state.part_of(mark[0])
    frontier = {table_tree_key(part, remaining): WeightedCut(part, remaining, Fraction(1))}
    first_name = max(n for p in start.state.parts for n in p.names) + 1
    statistics = []
    outcomes = Counter()
    for step in range(1, depth + 1):
        next_frontier = {}
        representatives = 0
        fresh = new_six(first_name + 6 * (step - 1))
        for info in frontier.values():
            state = State.from_parts((info.part,))
            denom = comb(len(info.part), 2)
            seen = 0
            for pair, multiplicity in pair_types(info.part, info.remaining):
                representatives += 1
                seen += multiplicity
                weight = info.mass * Fraction(multiplicity, denom)
                updated = state.copy()
                move = updated.step(*pair, fresh)
                residual = info.remaining.difference(pair)
                if not residual:
                    newest = updated.part_of(fresh[0])
                    outcomes["even_reset" if len(newest) == 6 and part_parity(newest) == 0 else "other"] += weight
                    continue
                following = updated.part_of(min(residual))
                assert residual <= following.names
                if len(following) == 2:
                    # Its next service is inevitable and exhausts the mark.
                    outcomes["even_reset" if part_parity(following) == 1 else "other"] += weight
                else:
                    add_gap(next_frontier, following, residual, weight)
            assert seen == denom
        open_mass = sum(v.mass for v in next_frontier.values())
        assert open_mass + sum(outcomes.values()) == 1
        assert all(part.remaining for part in next_frontier.values())
        statistics.append({
            "services": step, "representative_draws": representatives, "open_states": len(next_frontier),
            "confirmed_even_reset": outcomes["even_reset"], "confirmed_other_retirement": outcomes["other"],
            "unresolved": open_mass,
        })
        frontier = next_frontier
    return statistics, frontier


def compare_frontiers(depth):
    _, left, right, (x, y) = opening()
    left_stats, left_open = retirement_census(left, x, depth)
    right_stats, right_open = retirement_census(right, y, depth)
    shared = sum(min(left_open[k].mass, right_open[k].mass) for k in left_open.keys() & right_open.keys())
    open_x = left_stats[-1]["unresolved"] - shared
    open_y = right_stats[-1]["unresolved"] - shared
    known = left_stats[-1]["confirmed_even_reset"] - right_stats[-1]["confirmed_even_reset"]
    return {
        "cut_depth": depth, "x": left_stats, "y": right_stats, "matched_open_mass": shared,
        "remaining_only_x": open_x, "remaining_only_y": open_y,
        "discounted_bounds_on_P_X_minus_P_Y": (known - open_y, known + open_x),
        "source_issues": (x, y), "unmarked_part_sizes": sorted(map(len, left.state.parts)),
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=4)
    parser.add_argument("--census-only", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    assert args.depth >= 1
    report = {"retirement": compare_frontiers(args.depth)}
    if not args.census_only:
        report["exchangeable_seed_controls"] = two_seed_doubles_control()
        _, x, y, (a, b) = opening()
        report["initial_parity_distinguishing_exterior_triples"] = (label_free_triples(x, a), label_free_triples(y, b))
        report["matched_successors"] = [
            matched_successors(treatment) for treatment in ("doubles", "cross", "one_extra_cross")
        ]
    dump = json.dumps(report, indent=2, default=str) + "\n"
    if args.output is None:
        print(dump, end="")
    else:
        with args.output.open("x") as output:
            output.write(dump)


if __name__ == "__main__":
    main()
