"""Compare four passive marked roles in the same unmarked present."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from functools import cache
from gc import collect
import json
from math import comb
from pathlib import Path

from passive import EVEN_ENTRY
from study import (
    Diagram, Numbering, Replay, Row, SEED, body_bijection, literal_play, names_mask,
    new_six, pair_weight, physical_parts,
)


def prepare(lengths):
    """Grow every role in one family and follow the issue of the actual last old names."""
    number = Numbering()
    for pair in EVEN_ENTRY:
        source = number.pay(*pair)

    u = number.pay(*source[:2])
    v = number.pay(source[2], u[0])
    w = number.pay(u[1], v[0])
    z = number.pay(u[2], v[1])
    detached = number.pay(*source[3:5])
    stock = [number.pay(w[i], z[i]) for i in range(3)]
    passive = number.pay(source[5], v[2])
    stock.append(passive)

    arms = []
    for group, length in zip(stock, lengths, strict=True):
        u = number.pay(*group[:2])
        v = number.pay(*group[2:4])
        full = number.pay(u[0], v[0])
        left, right = u[1:], v[1:]
        fours = []
        for _ in range(length // 2):
            spare = number.pay(left[0], right[0])
            fours.extend((left[1:], right[1:]))
            continued = number.pay(full[0], spare[0])
            left, right = full[1:], spare[1:]
            full = continued
        arms.append({
            "internal_crosses": length, "old_guard": group[4:], "body": (*fours, left, right, full),
        })

    for arm in arms:
        arm["guard"] = number.pay(*arm["old_guard"])
    marker = number.tape[-1].fresh
    assert (number.tape[-1].x, number.tape[-1].y) == passive[4:]
    assert marker == arms[-1]["guard"]
    return tuple(number.tape), number.next_name, arms, detached, passive


def partition_after(cut, paying, fresh):
    state = cut.state.copy()
    state.step(*paying, fresh)
    paid = Row(*paying, fresh, names_mask(fresh))
    menus = physical_parts(cut.tape + (paid,))
    assert menus == {part.names for part in state.parts}
    return menus


def check_primitive_bijection(anchor, destination, mapping):
    """Replay primitive conjunctions and move the first Boolean result by the whole bijection."""
    diagram = Diagram()
    root = diagram.primitive(SEED)
    seed = frozenset(SEED)
    first, old_names = literal_play(diagram, root, seed, anchor.tape)
    second, new_names = literal_play(diagram, root, seed, destination.tape)
    assert set(mapping) == old_names and set(mapping.values()) == new_names
    complement = cache(diagram.negate)

    @cache
    def transported(node):
        if node < 2:
            return node
        before, left, right = diagram.nodes[node]
        name = mapping[before]
        low, high = transported(left), transported(right)
        if all(child < 2 or diagram.nodes[child][0] > name for child in (low, high)):
            return diagram.node(name, low, high)
        false_branch = diagram.and_(diagram.node(name, 1, 0), low)
        true_branch = diagram.and_(diagram.node(name, 0, 1), high)
        return complement(diagram.and_(complement(false_branch), complement(true_branch)))

    assert transported(first) == second
    transported.cache_clear()
    complement.cache_clear()


def first_uses(cut, arms, fresh, one_slot):
    mark = arms[-1]["guard"]
    marked = frozenset(mark)
    part = cut.state.part_of(mark[0])
    older = part.names.difference(marked)
    body = frozenset(n for group in arms[-1]["body"] for n in group)
    n = sum(map(len, cut.state.parts))
    s = len(part)
    unit = pair_weight(cut.state, (mark[0], min(older)))
    assert sum(Fraction(2 * comb(len(p), 2), n * (len(p) - 1)) for p in cut.state.parts) == 1
    counts = Counter()
    per_slot = {}
    slots = mark[:1] if one_slot else mark
    for slot in slots:
        profile = {}
        for q in sorted(older):
            paid = slot, q
            survivors = older.difference((q,))
            menus = partition_after(cut, paid, fresh)
            lost = comb(len(survivors), 2) - sum(comb(len(p.intersection(survivors)), 2) for p in menus)
            continued, = (p for p in menus if fresh[0] in p)
            can_meet = len(continued.intersection(part.names.difference(paid)))
            assert (2 * can_meet < s - 2) == (q in body)
            profile[q] = lost, can_meet
            counts[lost, can_meet, q in body] += 1
        if per_slot:
            assert profile == next(iter(per_slot.values()))
        per_slot[slot] = profile

    minimum = min(lost for lost, _, _ in counts)
    least = sum(count for (lost, _, _), count in counts.items() if lost == minimum)
    slots_checked = len(per_slot)
    assert minimum == (len(body) - 1) * (s - 6 - len(body))
    assert least == slots_checked * len(body)
    assert all(lost > minimum for lost, _, internal in counts if not internal)
    completed = sum(counts.values())
    assert completed == slots_checked * len(older)
    family_size = s + 6
    return {
        "named_slots_checked": slots_checked, "older_partners_per_slot": len(older),
        "marked_body_size": len(body), "minimum_older_old_loss": minimum,
        "paying_part_size": s, "global_sizes": sorted(map(len, cut.state.parts)),
        "minimum_and_service_chance_global": least * unit,
        "minimum_and_service_chance_family": least * Fraction(2, family_size * (s - 1)),
        "minimum_and_service_chance_acting_part": least * Fraction(2, s * (s - 1)),
        "any_mark_with_older_chance_global": completed * unit,
        "any_mark_with_older_chance_family": completed * Fraction(2, family_size * (s - 1)),
        "distinct_outcomes": [
            {"older_old_lost": lost, "old_survivors_meeting_new_issue": available,
             "paid_older_name_in_body": internal, "draws": count, "joint_global_chance": count * unit}
            for (lost, available, internal), count in sorted(counts.items())
        ],
        "each_older_name": next(iter(per_slot.values())),
        "all_legal_pair_draws_global": sum(comb(len(part), 2) for part in cut.state.parts),
        "other_global_draw_mass": 1 - completed * unit,
        "eligible_global": n,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    assignments = ((4, 6, 8, 2), (6, 8, 2, 4), (8, 2, 4, 6), (2, 4, 6, 8))
    anchor = None
    reports = []
    tested_lengths = assignments[:1] if args.pilot else assignments
    for lengths in tested_lengths:
        tape, next_name, arms, detached, first_passive = prepare(lengths)
        cut, full_path_price = Replay.start().play(tape)
        assert cut.state.part_of(detached[0]).names == frozenset(detached)
        assert sorted(map(len, cut.state.parts)) == [2, 6, 24, 180]
        if anchor is None:
            anchor = cut, arms
        mapping = body_bijection(anchor[0], cut, anchor[1], arms)
        check_primitive_bijection(anchor[0], cut, mapping)
        collect()
        marker = tape[-1].fresh
        reports.append({
            "assignment": lengths, "named_history": [(r.x, r.y, r.fresh) for r in tape],
            "named_global_path_probability": full_path_price,
            "first_passive_reset_input_issue": first_passive, "detached_even_issue": detached,
            "last_paid_pair": (tape[-1].x, tape[-1].y), "marker": marker,
            "whole_unmarked_bijection": mapping,
            "primitive_boolean_predicate_matches_under_bijection": True,
            **first_uses(cut, arms, new_six(next_name), args.pilot),
        })

    text = json.dumps(reports, indent=2, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as output:
            output.write(text)


if __name__ == "__main__":
    main()
