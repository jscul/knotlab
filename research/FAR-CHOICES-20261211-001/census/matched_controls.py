#!/usr/bin/env python3
"""Matched distant interventions with exact signed projections and literal histories."""

import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path

from roster_census import (neighbors, physical_roster, separating_roster, step_counts)
from census import literal_history
from controls import knotlab_projection, named_record


def naes(knots):
    return {frozenset((name + 1) * sign for name in knot) for sign in (-1, 1) for knot in knots}


def forget(clauses, names):
    """Exact existential elimination, preserving all assignments to other names."""
    for name in names:
        signed = name + 1
        positive = {clause for clause in clauses if signed in clause}
        negative = {clause for clause in clauses if -signed in clause}
        rest = clauses - positive - negative
        for first in positive:
            for second in negative:
                resolved = (first - {signed}) | (second - {-signed})
                if not any(-literal in resolved for literal in resolved):
                    rest.add(resolved)
        clauses = rest
    return clauses


def projection(knots, names, omitted=None):
    visible = set(names)
    hidden = sorted({name for knot in knots for name in knot} - visible)
    retained = [knot for index, knot in enumerate(knots) if omitted != index]
    return forget(naes(retained), hidden)


def missing_words(clauses, names):
    assert all(len(clause) == len(names) for clause in clauses)
    return sorted("".join("0" if name + 1 in clause else "1" for name in names) for clause in clauses)


def to_clauses(reading):
    return {frozenset((name + 1) * (1 if letter == "0" else -1)
                      for name, letter in zip(reading["names"], word, strict=True))
            for word in reading["missing_words"]}


def exact_complete(knots):
    """Try all candidate complete widths and verify each signed projection and omission."""
    record, literals = named_record(knots)
    shared = literals[:len(record.links)]
    available = literals[len(record.links):]
    readings = []
    all_owners_have_available_names = all(record.available)
    for measured_shared in combinations(shared, len(shared) - len(knots) + 1):
        names = sorted(set(available) | set(measured_shared))
        clauses = projection(knots, names)
        if (not clauses or any(len(clause) != len(names) for clause in clauses)
                or len(clauses) == 1 << len(names)):
            continue
        if any(forget(clauses, [name]) for name in names):
            continue
        omissions = [not projection(knots, names, omitted=index) for index in range(len(knots))]
        if all_owners_have_available_names:
            assert all(omissions)
        if all(omissions):
            readings.append({"names": names, "missing_words": missing_words(clauses, names),
                             "all_physical_omissions_free": True})
    return readings


def move_summary(knots, pairs, readings):
    record, literals = named_record(knots)
    by_literal = {name: internal for internal, name in enumerate(literals)}
    indexed = {}
    for reading in readings:
        indices = [by_literal[name] for name in reading["names"]]
        measured = sum(1 << name for name in indices)
        indexed[measured] = tuple(sum(1 << name for name, letter in zip(indices, word, strict=True) if letter == "1")
                                  for word in reading["missing_words"])
    computed = physical_roster(record, indexed)
    assert computed == separating_roster(record)
    decisions = [tuple(sorted(by_literal[name] for name in pair)) in computed for pair in pairs]
    return {"physical_choices": len(computed), "unary_choices": sum(len(move) == 1 for move in computed),
            "meeting_choices": sum(len(move) == 2 for move in computed), "pair_offered": decisions,
            "widths": sorted({len(reading["names"]) for reading in readings}), "readings": readings}


def visible_owners(knots, roots, radius):
    record, _ = named_record(knots)
    ordinary = neighbors(record.size, record.links)
    return {owner for root in roots for owner, steps in step_counts(ordinary, root).items() if steps <= radius}


def named_view(knots, owners, pair):
    occurrences = defaultdict(list)
    for owner, knot in enumerate(knots):
        for name in knot:
            occurrences[name].append(owner)
    local = {name for owner in owners for name in knots[owner]}
    return {"root_names": pair, "knots": {owner: knots[owner] for owner in sorted(owners)},
            "occurrences": {name: (sorted(owners.intersection(occurrences[name])), len(occurrences[name]))
                            for name in sorted(local)}}


def reflected_bijection(first, second, reflection):
    left = defaultdict(list)
    right = defaultdict(list)
    for name, (owners, total) in first["occurrences"].items():
        label = (tuple(sorted(reflection[owner] for owner in owners)), total)
        left[label].append(name)
    for name, (owners, total) in second["occurrences"].items():
        right[(tuple(owners), total)].append(name)
    assert left.keys() == right.keys()
    certified = dict(zip(first["root_names"], second["root_names"], strict=True))
    for label, sources in left.items():
        targets = right[label]
        assert len(sources) == len(targets)
        for name in sources:
            if name in certified:
                assert certified[name] in targets
        used = {certified[name] for name in sources if name in certified}
        certified.update(zip(sorted(set(sources) - certified.keys()), sorted(set(targets) - used), strict=True))
    mapped = {reflection[owner]: sorted(certified[name] for name in clause) for owner, clause in first["knots"].items()}
    assert mapped == {owner: sorted(knot) for owner, knot in second["knots"].items()}
    return sorted(certified.items())


def inherit(previous, new_knot, inputs, after):
    before = set(previous["names"])
    fresh = set(new_knot) - set(inputs)
    joined = to_clauses(previous) | naes([new_knot])
    inherited = []
    for spent in inputs:
        names = sorted((before | fresh) - {spent})
        missed = missing_words(forget(joined, [spent]), names)
        matched = {"names": names, "missing_words": missed, "all_physical_omissions_free": True}
        assert matched in after
        inherited.append({"forgotten_name": spent, "reading": matched})
    return inherited


def balance(knots):
    letters = {}
    for knot in knots:
        fresh = [name for name in knot if name not in letters]
        need_ones = 2 - sum(letters[name] for name in knot if name in letters)
        assert 0 <= need_ones <= len(fresh)
        letters.update((name, int(index < need_ones)) for index, name in enumerate(fresh))
    assert all(sum(letters[name] for name in knot) == 2 for knot in knots)
    for name in sorted(letters):
        letters[name] ^= 1
        assert all(0 < sum(letters[used] for used in knot) < 4 for knot in knots)
        letters[name] ^= 1
    return {"common_solution": letters, "single_name_flips_verified": len(letters)}


def next_knot(knots, inputs):
    start = max(name for knot in knots for name in knot) + 1
    return list(inputs) + list(range(start, start + 4 - len(inputs)))


def renaming_key(reading, name_map):
    names = [name_map[name] for name in reading["names"]]
    order = sorted(range(len(names)), key=names.__getitem__)
    missing = tuple(sorted("".join(word[index] for index in order) for word in reading["missing_words"]))
    return tuple(names[index] for index in order), missing


def matched(radius):
    offset = radius + 2
    arm = 2 * offset + 1
    line = literal_history(tuple((owner,) for owner in range(2 * arm)), 4)
    knots = line["physical_knots"]
    available = line["available_by_owner"]
    anchor, left, right = arm, 0, 2 * arm
    x, y_left, y_right = [available[owner][0] for owner in (anchor, left, right)]
    pairs = [(x, y_left), (x, y_right)]
    central = (anchor - offset - 1, anchor - offset)
    alter_inputs = [available[owner][0] for owner in central]
    alternative = next_knot(knots, alter_inputs)
    altered_knots = knots + [alternative]

    baseline = exact_complete(knots)
    altered = exact_complete(altered_knots)
    baseline_moves = move_summary(knots, pairs + [alter_inputs], baseline)
    altered_moves = move_summary(altered_knots, pairs, altered)
    assert baseline_moves["pair_offered"] == [True, True, True]
    assert altered_moves["pair_offered"] == [False, True]

    original, _ = named_record(knots)
    after, _ = named_record(altered_knots)
    before_steps = neighbors(original.size, original.links)
    after_steps = neighbors(after.size, after.links)
    for owner in range(len(knots)):
        before = step_counts(before_steps, owner)
        later = step_counts(after_steps, owner)
        assert all(before[other] == later[other] for other in before)
    actual_steps = step_counts(after_steps, anchor)
    assert actual_steps[left] == actual_steps[right] == arm
    distance_from_roots_to_alteration = {owner: {touched: step_counts(after_steps, owner)[touched]
                                                for touched in (*central, len(knots))}
                                         for owner in (anchor, left, right)}
    assert all(min(row.values()) > radius for row in distance_from_roots_to_alteration.values())

    left_view = named_view(altered_knots, visible_owners(altered_knots, (anchor, left), radius), pairs[0])
    right_view = named_view(altered_knots, visible_owners(altered_knots, (anchor, right), radius), pairs[1])
    reflection = {owner: 2 * arm - owner for owner in range(len(knots))}
    bijection = reflected_bijection(left_view, right_view, reflection)

    omitted = [knot for index, knot in enumerate(altered_knots) if index != len(knots)]
    omitted_moves = move_summary(omitted, pairs, exact_complete(omitted))
    assert omitted_moves["pair_offered"] == [True, True]
    assert omitted_moves["readings"] == baseline

    name_map = {name: 2001 - 3 * name for name in {name for knot in altered_knots for name in knot}}
    rename_knots = [[name_map[name] for name in reversed(knot)] for knot in reversed(altered_knots)]
    rename_pairs = [[name_map[name] for name in pair] for pair in pairs]
    rename_readings = exact_complete(rename_knots)
    rename = move_summary(rename_knots, rename_pairs, rename_readings)
    assert rename["pair_offered"] == altered_moves["pair_offered"]
    undo = {new: old for old, new in name_map.items()}
    recovered = {renaming_key(reading, undo) for reading in rename_readings}
    assert recovered == {renaming_key(reading, {name: name for name in name_map}) for reading in altered}

    long_inputs = list(pairs[1])
    long_knot = next_knot(altered_knots, long_inputs)
    longer_knots = altered_knots + [long_knot]
    longer = exact_complete(longer_knots)
    continued = inherit(altered[0], long_knot, long_inputs, longer)
    actual_successor = [long_knot[-1]]
    successor_knot = next_knot(longer_knots, actual_successor)
    successor_knots = longer_knots + [successor_knot]
    successor = exact_complete(successor_knots)
    successor_bindings = [inherit(option["reading"], successor_knot, actual_successor, successor)[0]
                          for option in continued]
    earlier_names = altered[0]["names"]
    assert missing_words(projection(successor_knots, earlier_names), earlier_names) == altered[0]["missing_words"]
    assert all(not projection(successor_knots, earlier_names, omitted=owner) for owner in range(len(altered_knots)))

    return {
        "radius": radius, "equal_owner_step_separation": arm, "equal_name_step_separation": arm + 1,
        "original_history": knots, "alteration": alternative, "altering_input_owners": central,
        "pairs_marked_in_same_reached_record": pairs, "before_alteration": baseline_moves,
        "after_alteration": altered_moves, "roster_after_removing_alteration": omitted_moves,
        "owner_steps_to_alteration": distance_from_roots_to_alteration,
        "all_ordinary_steps_between_old_owners_unchanged": True,
        "left_view": left_view, "right_view": right_view, "view_name_bijection": bijection,
        "renamed_altered_record": {"physical_knots": rename_knots, "queried_pairs": rename_pairs,
                                   "same_pulled_back_readings_and_offers": True},
        "actual_long_meeting": {"birth": long_knot, "complete_readings": len(longer), "inherited": continued},
        "actual_successor": {"birth": successor_knot, "complete_readings": len(successor),
                             "inherited": successor_bindings},
        "earlier_reading_and_omissions_persist_after_both_births": True,
        "finite_changes": balance(successor_knots),
    }


def knotlab_controls():
    short = literal_history(((0,), (1,), (2,)), 4)["physical_knots"]
    last = [short[0][1], short[-1][-1]]
    appended = short + [next_knot(short, last)]
    results = []
    for knots in (short, appended):
        reading = exact_complete(knots)[0]
        names = reading["names"]
        report = knotlab_projection(knots, names)
        forbidden = set(format(word, f"0{len(names)}b") for word in range(1 << len(names)))
        forbidden.difference_update(report["allowed"])
        assert report["is_knot"] and sorted(forbidden) == reading["missing_words"]
        free = [len(knotlab_projection(knots, names, owner)["allowed"]) == 1 << len(names)
                for owner in range(len(knots))]
        assert all(free)
        results.append({"physical_knots": knots, "reading": reading, "free_after_each_omission": free})
    return results


def oldest_first(limit):
    knots = [[0, 1, 2, 3]]
    available = set(knots[0])
    spent = []
    for _ in range(limit):
        name = min(available)
        new = next_knot(knots, [name])
        available.remove(name)
        available.update(new[1:])
        spent.append(name)
        knots.append(new)
    assert spent == list(range(limit))
    return {"written_knots": knots, "spent_names_in_order": spent, "meetings": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--radius", type=int, action="append")
    parser.add_argument("--knotlab", action="store_true")
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    result = {"matched": [matched(radius) for radius in arguments.radius or (1, 2)],
              "oldest_name_first_example": oldest_first(12)}
    if arguments.knotlab:
        result["knotlab"] = knotlab_controls()
    if arguments.output:
        arguments.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
