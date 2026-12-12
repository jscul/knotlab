#!/usr/bin/env python3
"""Compare compressed updates with the published exact six-name record census."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product
import json
from pathlib import Path
import sys
import time


PREVIOUS = Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "census"
sys.path.insert(0, str(PREVIOUS))

from check import (SIX, available, canonical_check, create, full, key, physical, sat_table, true_rows,
                   verdict, weight_masks)


@dataclass(frozen=True, order=True)
class Reading:
    active: tuple
    ordinary: tuple


def even(names):
    return (tuple(sorted(names)),)


def paired(first, second):
    return tuple(sorted((tuple(sorted(first)), tuple(sorted(second)))))


def reading(active, ordinary):
    return Reading(tuple(sorted(active)), tuple(sorted(ordinary)))


def normalized(form):
    def group(block, ordinary):
        lengths = sorted(map(len, block))
        if lengths == [1, 1] or (ordinary and lengths == [1, 3]):
            return even(block[0] + block[1])
        return block

    return reading((group(block, False) for block in form.active), (group(block, True) for block in form.ordinary))


def rename(form, new_names):
    def group(block):
        return tuple(sorted(tuple(sorted(new_names[name] for name in part)) for part in block))

    return reading(map(group, form.active), map(group, form.ordinary))


def block_name(block):
    lengths = sorted(map(len, block))
    return ("P" if len(block) == 2 else "E") + "".join(map(str, lengths))


def describe_case(first, second):
    label, one, part_one = first
    other_label, two, part_two = second
    if one == two:
        if len(one) == 1:
            return f"within_even/{label}/{block_name(one)}"
        mode = "within_odd" if part_one == part_two else "between_odds"
        return f"{mode}/{label}/{block_name(one)}"
    if label == other_label == "active":
        descriptors = [f"{block_name(block)}:{len(block[index])}" for _, block, index in (first, second)]
        return "cross_active/" + "+".join(sorted(descriptors))
    return ("refused_active_ordinary" if label != other_label else "refused_distinct_ordinary")


def update(form, pair, fresh):
    owners = {name: (label, block, index)
              for label, family in [("active", form.active), ("ordinary", form.ordinary)]
              for block in family for index, part in enumerate(block) for name in part}
    first, second = (owners[name] for name in pair)
    case = describe_case(first, second)
    role, one, part_one = first
    other_role, two, part_two = second
    active, ordinary = set(form.active), set(form.ordinary)
    target = active if role == "active" else ordinary
    born = even(fresh)
    remaining = lambda group: tuple(name for name in group if name not in pair)
    if one == two:
        target.remove(one)
        if len(one) == 1:
            if kept := remaining(one[0]):
                target.add(even(kept))
            target.add(born)
        elif part_one == part_two:
            left, right = map(remaining, one)
            target.add(paired(left, right))
            ordinary.add(born)
        else:
            ordinary.update(even(kept) for part in one if (kept := remaining(part)))
            target.add(born)
        return case, reading(active, ordinary)
    if role != "active" or other_role != "active":
        return case, None

    active.difference_update((one, two))
    ordinary.update(active)
    made = []
    for block, index in ((one, part_one), (two, part_two)):
        if len(block) == 1:
            made.append(remaining(block[0]))
        else:
            made.append(block[1 - index])
            if kept := remaining(block[index]):
                ordinary.add(even(kept))
    return case, reading((paired(*made), born), ordinary)


@lru_cache(maxsize=8192)
def recipes(block, positions):
    offset = dict(positions)
    stable = []
    alternative = []
    parts = [tuple(offset[name] for name in part) for part in block]
    for values in product(*(range(1 << len(part)) for part in parts)):
        counts = [value.bit_count() for value in values]
        if len(parts) == 2 and any(abs(2 * count - len(part)) != 1 for count, part in zip(counts, parts, strict=True)):
            continue
        half = sum(map(len, parts)) // 2
        difference = abs(sum(counts) - half)
        if difference <= 1:
            literal = sum(1 << slot for value, part in zip(values, parts, strict=True)
                          for i, slot in enumerate(part) if value >> i & 1)
            (stable if not difference else alternative).append(literal)
    return stable, alternative


def compressed(form, names):
    if form is None:
        return 0
    parts = [name for block in (*form.active, *form.ordinary) for part in block for name in part]
    assert sorted(parts) == list(names)
    assert len(form.active) >= 1
    positions = {name: index for index, name in enumerate(names)}
    choices = {block: recipes(block, tuple((name, positions[name]) for part in block for name in part))
               for block in (*form.active, *form.ordinary)}
    result = bytearray(((1 << len(names)) + 7) // 8)
    for exception in form.active:
        for words in product(*(masks[block == exception] for block, masks in choices.items())):
            index = sum(words)
            result[index // 8] |= 1 << (index % 8)
    return int.from_bytes(result, "little")


@lru_cache(maxsize=512)
def owners(rows):
    groups = defaultdict(list)
    for index, knot in enumerate(rows):
        for name in knot:
            groups[name].append(index)
    by_owners = defaultdict(list)
    for name, group in groups.items():
        by_owners[tuple(group)].append(name)
    return {places: sorted(names) for places, names in by_owners.items()}


def align_records(source, target):
    if source == target:
        return {name: name for places, names in owners(source).items() if len(places) == 1 for name in names}
    before, after = owners(source), owners(target)
    counts = {places: len(names) for places, names in after.items()}
    sizes = [len(before.get((i,), ())) for i in range(len(source))]
    for order in permutations(range(len(target))):
        if any(len(after.get((j,), ())) != sizes[i] for i, j in enumerate(order)):
            continue
        recoded = {tuple(sorted(order[i] for i in places)): len(names) for places, names in before.items()}
        if recoded == counts:
            return {a: b for i, j in enumerate(order)
                    for a, b in zip(before.get((i,), ()), after.get((j,), ()), strict=True)}
    raise ValueError("expected equivalent physical records", source, target)


def pair_alignment(rows, source, target):
    source, target = set(source), set(target)
    name_map = {}
    for places, names in owners(rows).items():
        if len(places) == 1:
            original = source.intersection(names)
            selected = target.intersection(names)
            for first, second in zip(sorted(original - selected), sorted(selected - original), strict=True):
                name_map[first] = second
                name_map[second] = first
    return name_map


@lru_cache(maxsize=512)
def nonzero(mask, width):
    result = []
    for group, byte in enumerate(mask.to_bytes(((1 << width) + 7) // 8, "little")):
        while byte:
            least = byte & -byte
            result.append(8 * group + least.bit_length() - 1)
            byte ^= least
    return result


def align_words(mask, source_names, target_names, name_map):
    if source_names == target_names and not name_map:
        return mask
    positions = {name: index for index, name in enumerate(target_names)}
    reindexed = [1 << positions[name_map.get(name, name)] for name in source_names]
    out = bytearray(((1 << len(target_names)) + 7) // 8)
    for word in nonzero(mask, len(source_names)):
        bit = 0
        while word:
            least = word & -word
            bit |= reindexed[least.bit_length() - 1]
            word ^= least
        out[bit // 8] |= 1 << (bit % 8)
    return int.from_bytes(out, "little")


def digest(row, width):
    return sha256(row.to_bytes(((1 << width) + 7) // 8, "little")).hexdigest()


def verify_omissions(rows, names):
    allowed = full(len(names))
    for index in range(len(rows)):
        assert physical(rows[:index] + rows[index + 1:], names, SIX) == allowed, (rows, names, index)
    return len(rows)


def reference_trials(rows, published):
    refs = {}
    omission_checks = 0
    for trial in published:
        pair = tuple(trial["pair"])
        child = create(rows, pair, 6)
        names = available(child)
        allowed = physical(child, names, SIX)
        score = verdict(allowed, names)
        assert score["offer"] == trial["offer"]
        assert names == tuple(trial["names_low_bit_first"]) and digest(allowed, len(names)) == trial["sha256"]
        omission_checks += verify_omissions(child, names)
        refs[tuple(trial["makers"])] = (pair, names, allowed ^ full(len(names)))
    return refs, omission_checks


def form_path(rows):
    form = reading((even(rows[0]),), ())
    seen = set(rows[0])
    for knot in rows[1:]:
        pair = tuple(name for name in knot if name in seen)
        fresh = tuple(name for name in knot if name not in seen)
        _, form = update(form, pair, fresh)
        assert form is not None
        seen.update(fresh)
    return form


def published_records():
    with (PREVIOUS / "results.json").open(encoding="utf-8") as stream:
        corpus = json.load(stream)["six"]["stages"]
    return {entry["knots"]: {tuple(row["signature"]): row for row in entry["records"]} for entry in corpus}


def audit_census(corpus, limit):
    levels = []
    first_cases = {}
    controls = {}
    carry = {(): {reading((even(range(6)),), ())}}
    for size in range(1, limit + 1):
        started = time.monotonic()
        counters = Counter()
        case_counts = Counter()
        next_carry = defaultdict(set)
        next_physical = {}
        assert carry.keys() == corpus[size].keys()
        for signature, entry in corpus[size].items():
            rows = tuple(tuple(knot) for knot in entry["knots"])
            names = available(rows)
            allowed = physical(rows, names, SIX)
            missing = allowed ^ full(len(names))
            assert digest(allowed, len(names)) == entry["table"]["sha256"]
            counters["current_omissions"] += verify_omissions(rows, names)
            descriptions = carry[signature]
            literal_history_form = form_path(rows)
            assert normalized(literal_history_form) in {normalized(form) for form in descriptions}
            descriptions.add(literal_history_form)
            normalized_forms = {normalized(form) for form in descriptions}
            recovered = recover_description(names, missing, menu_from_words(names, missing))
            assert normalized_forms == {recovered}
            counters["recovered_normal_forms"] += 1
            counters["raw_descriptions"] += len(descriptions)
            counters["same_record_multiple_raw_descriptions"] += len(descriptions) > 1
            counters["same_record_multiple_normalized_descriptions"] += len(normalized_forms) > 1
            if len(descriptions) > 1 and "convergent_histories" not in controls:
                controls["convergent_histories"] = {"knots": rows, "forms": [asdict(form) for form in sorted(descriptions)]}
            for description in descriptions:
                assert compressed(description, names) == compressed(normalized(description), names) == missing
            swaps = {name: 1001 + 3 * (max(max(row) for row in rows) - name) for row in rows for name in row}
            recoded = tuple(tuple(swaps[name] for name in reversed(row)) for row in reversed(rows))
            out_names = available(recoded)
            recoded_missing = physical(recoded, out_names, SIX) ^ full(len(out_names))
            assert recoded_missing == align_words(missing, names, out_names, swaps)
            for description in descriptions:
                assert compressed(rename(description, swaps), out_names) == recoded_missing
            counters["renamed_records"] += 1

            representatives, omission_checks = reference_trials(rows, entry["pair_class_results"])
            counters["literal_maker_trials"] += len(representatives)
            counters["trial_omissions"] += omission_checks
            maker = {name: i for i, row in enumerate(rows) for name in row if name in names}
            fresh = tuple(range(max(max(row) for row in rows) + 1, max(max(row) for row in rows) + 5))
            for pair in combinations(names, 2):
                after_names = tuple(name for name in names if name not in pair) + fresh
                representative, original_names, exact = representatives[tuple(sorted(maker[name] for name in pair))]
                aligned = align_words(exact, original_names, after_names, pair_alignment(rows, representative, pair))
                counters["physical_pairs"] += 1
                counters["offered_pairs" if aligned else "refused_pairs"] += 1
                writing = None
                for description in descriptions:
                    case, next_form = update(description, pair, fresh)
                    assert (next_form is not None) == bool(aligned), (rows, pair, description, case)
                    assert compressed(next_form, after_names) == aligned, (rows, pair, description, case)
                    if description != normalized(description):
                        _, alternative = update(normalized(description), pair, fresh)
                        assert (alternative is None) == (next_form is None)
                        if next_form:
                            assert normalized(alternative) == normalized(next_form)
                        counters["equivalent_representation_trials"] += 1
                    swapped_pair = tuple(swaps[name] for name in pair)
                    swaps.update({name: 2001 + 3 * (fresh[-1] - name) for name in fresh})
                    swapped_fresh = tuple(swaps[name] for name in fresh)
                    renamed_case, renamed_form = update(rename(description, swaps), swapped_pair, swapped_fresh)
                    assert renamed_case == case
                    if next_form is not None:
                        assert renamed_form == rename(next_form, swaps)
                    else:
                        assert renamed_form is None
                    case_counts[case] += 1
                    if case not in first_cases:
                        first_cases[case] = {"knots": rows, "trial_pair": pair, "before": asdict(description),
                                             "after": asdict(next_form) if next_form else None,
                                             "missing_words_after": aligned.bit_count()}
                    if next_form is None:
                        continue
                    outside_before = {name for block in description.ordinary for part in block for name in part}
                    outside_after = {name for block in next_form.ordinary for part in block for name in part}
                    assert outside_before.difference(pair) <= outside_after
                    assert all(block in next_form.ordinary for block in description.ordinary
                               if not any(name in pair for part in block for name in part))
                    counters["outside_preservation_checks"] += 1
                    if writing is None:
                        new = create(rows, pair, 6)
                        new_signature = key(new)
                        if size + 1 in corpus:
                            ref = tuple(tuple(knot) for knot in corpus[size + 1][new_signature]["knots"])
                        else:
                            ref = next_physical.setdefault(new_signature, new)
                        writing = new_signature, align_records(new, ref)
                    new_signature, alignment = writing
                    next_carry[new_signature].add(rename(next_form, alignment))
        levels.append({"knots": size, "physical_records": len(carry), "checks": dict(sorted(counters.items())),
                       "cases": dict(sorted(case_counts.items())), "reached_next_records": len(next_carry)})
        print(size, len(carry), counters["physical_pairs"], f"{time.monotonic() - started:.3f}s", flush=True)
        carry = next_carry

    final_records = []
    for signature, descriptions in sorted(carry.items()):
        if limit + 1 in corpus:
            rows = tuple(tuple(knot) for knot in corpus[limit + 1][signature]["knots"])
        else:
            rows = next_physical[signature]
        names = available(rows)
        physical_words = physical(rows, names, SIX) ^ full(len(names))
        for description in descriptions:
            assert compressed(description, names) == physical_words
        final_records.append((rows, descriptions))
    return {"levels": levels, "first_examples": first_cases, "collisions": controls,
            "additional_observed_word_sets_at_size": limit + 1,
            "additional_observed_word_sets": len(final_records)}, final_records


def menu_from_words(names, missing):
    """Read the already proved two-letter test directly from actual missing words."""
    def flip(mask, index):
        ones = true_rows(len(names), index)
        shift = 1 << index
        return ((mask & ones) >> shift) | ((mask & (full(len(names)) ^ ones)) << shift)

    once = [flip(missing, index) for index in range(len(names))]
    return {(names[i], names[j]) for i, j in combinations(range(len(names)), 2)
            if missing & flip(once[i], j)}


def cliques(names, pairs):
    by_name = {name: {name} for name in names}
    for first, second in pairs:
        by_name[first].add(second)
        by_name[second].add(first)
    factors = {tuple(sorted(group)) for group in by_name.values()}
    assert len(names) == sum(map(len, factors))
    return factors


def recover_outer_factors(names, missing, menu):
    factors = cliques(names, menu)
    profiles = {group: {weight for weight, words in enumerate(weight_masks(len(names), tuple(names.index(name) for name in group)))
                        if words & missing} for group in factors}
    exceptional = [group for group, weights in profiles.items() if weights != {len(group) // 2}]
    assert len(exceptional) == 1
    active = exceptional[0]
    assert profiles[active] == {len(active) // 2 - 1, len(active) // 2 + 1}
    return active, factors - {active}


def recover_description(names, missing, menu):
    active, ordinary = recover_outer_factors(names, missing, menu)
    slots = {name: index for index, name in enumerate(names)}

    def count_on(group, weight):
        return weight_masks(len(names), tuple(slots[name] for name in group))[weight]

    def letter_sum(words, pair):
        x, y = (true_rows(len(names), slots[name]) for name in pair)
        disagree = (words & (x ^ y)).bit_count()
        return words.bit_count() - 2 * disagree

    plus = missing & count_on(active, len(active) // 2 + 1)
    active_pairs = {pair for pair in combinations(active, 2) if letter_sum(plus, pair) < 0}
    active_groups = cliques(active, active_pairs)
    found_active = []
    for group in sorted(active_groups):
        if len(group) == 2 or len(names) == 6:
            found_active.append(even(group))
            continue
        exceptional = plus & count_on(group, len(group) // 2 + 1)
        if len(group) == 4:
            singles = [name for name in group if exceptional & true_rows(len(names), slots[name]) == exceptional]
            assert len(singles) <= 1
            found_active.append(paired(singles, set(group) - set(singles)) if singles else even(group))
            continue
        assert len(group) == 6
        within_half = {pair for pair in combinations(group, 2) if letter_sum(exceptional, pair) < 0}
        parts = sorted(cliques(group, within_half))
        assert tuple(map(len, parts)) == (3, 3)
        found_active.append(paired(*parts))

    found_ordinary = []
    for group in sorted(ordinary):
        if len(group) in (2, 4):
            found_ordinary.append(even(group))
            continue
        assert len(group) == 6
        scores = {pair: letter_sum(missing, pair) for pair in combinations(group, 2)}
        within_half = {pair for pair, score in scores.items() if score == min(scores.values())}
        parts = sorted(cliques(group, within_half))
        assert tuple(map(len, parts)) == (3, 3)
        found_ordinary.append(paired(*parts))
    return reading(found_active, found_ordinary)


def exact_trial(rows, form, pair, fresh, predicted):
    child = create(rows, pair, 6)
    names = available(child)
    assert child[-1][2:] == fresh
    allowed = physical(child, names, SIX)
    missing = full(len(names)) ^ allowed
    assert compressed(predicted, names) == missing
    assert verdict(allowed, names)["offer"] == bool(predicted)
    return {"knots": rows, "pair": pair, "before": asdict(form), "new_knot": child[-1],
            "after": asdict(predicted) if predicted else None,
            "allowed_digest": digest(allowed, len(names)), "missing_words_after": missing.bit_count(),
            "individual_omissions_freed": verify_omissions(child, names)}


def case_labels():
    expected = {"refused_active_ordinary", "refused_distinct_ordinary", "within_even/active/E6"}
    for role in ("active", "ordinary"):
        expected.update(f"between_odds/{role}/{block}" for block in ("P11", "P13", "P33"))
        expected.update(f"within_odd/{role}/{block}" for block in ("P13", "P33"))
        expected.update(f"within_even/{role}/{block}" for block in ("E2", "E4"))
    even_types = ("E2:2", "E4:4")
    odd_types = ("P11:1", "P13:1", "P13:3", "P33:3")
    for first, second in (*combinations_with_replacement(even_types, 2), *product(even_types, odd_types)):
        expected.add(f"cross_active/{first}+{second}")
    return expected


def extend_coverage(final_records, cases):
    missing_cases = case_labels() - set(cases)
    additional = {}
    ordinary_pair_record = None
    verified_menus = 0
    verified_pairs = 0
    alternative_checks = 0
    for rows, states in final_records:
        names = available(rows)
        missing = physical(rows, names, SIX) ^ full(len(names))
        menu = menu_from_words(names, missing)
        active_names, ordinary_blocks = recover_outer_factors(names, missing, menu)
        recovered = recover_description(names, missing, menu)
        verified_menus += 1
        verified_pairs += len(names) * (len(names) - 1) // 2
        newest = max(max(row) for row in rows)
        fresh = tuple(range(newest + 1, newest + 5))
        for form in sorted(states):
            assert normalized(form) == recovered
            claimed_active = tuple(sorted(name for block in form.active for part in block for name in part))
            claimed_ordinary = {tuple(sorted(name for part in block for name in part)) for block in form.ordinary}
            assert active_names == claimed_active and ordinary_blocks == claimed_ordinary
            for pair in combinations(names, 2):
                case, next_form = update(form, pair, fresh)
                assert bool(next_form) == (pair in menu)
                if form != normalized(form):
                    _, equivalent = update(normalized(form), pair, fresh)
                    assert bool(equivalent) == bool(next_form)
                    if equivalent:
                        assert normalized(next_form) == normalized(equivalent)
                    alternative_checks += 1
                if case in missing_cases and case not in additional:
                    additional[case] = exact_trial(rows, form, pair, fresh, next_form)
                if ordinary_pair_record is None and next_form and any(block_name(block) == "P11" for block in next_form.ordinary):
                    child = create(rows, pair, 6)
                    ordinary_pair_record = (child, next_form)
    if "between_odds/ordinary/P11" in missing_cases and "between_odds/ordinary/P11" not in additional:
        rows, form = ordinary_pair_record
        pair = tuple(name for part in next(block for block in form.ordinary if block_name(block) == "P11") for name in part)
        newest = max(max(row) for row in rows)
        fresh = tuple(range(newest + 1, newest + 5))
        case, successor = update(form, pair, fresh)
        later = exact_trial(rows, form, pair, fresh, successor)
        _, equivalent = update(normalized(form), pair, fresh)
        assert normalized(successor) == normalized(equivalent)
        additional[case] = later
    assert missing_cases == set(additional)
    return {"verified_six_knot_menus": verified_menus, "verified_six_knot_pairs": verified_pairs,
            "verified_normal_forms_recovered_from_words": verified_menus,
            "equivalent_representation_trials": alternative_checks,
            "missing_case_labels_after_five": sorted(missing_cases), "additional_literal_trials": additional}


def menu_counterexample():
    initial = (tuple(range(6)),)
    one = create(initial, (0, 1), 6)
    histories = [create(one, (6, 7), 6), create(one, (2, 6), 6)]
    results = []
    for rows in histories:
        names = available(rows)
        compressed_form = form_path(rows)
        old_missing = physical(rows, names, SIX) ^ full(len(names))
        before_menu = menu_from_words(names, old_missing)
        assert before_menu == set(combinations(names, 2))
        pair = (names[0], names[3])
        child = create(rows, pair, 6)
        child_names = available(child)
        allowed = physical(child, child_names, SIX)
        new_missing = full(len(child_names)) ^ allowed
        successor_menu = menu_from_words(child_names, new_missing)
        coordinates = sorted(tuple(child_names.index(name) for name in pair) for pair in successor_menu)
        results.append({"before": rows, "view_name_order": names, "same_input_coordinates": [0, 3],
                        "literal_input_pair": pair, "first_missing_count": old_missing.bit_count(),
                        "new_knot": child[-1], "successor_names": child_names,
                        "successor_menu_coordinates": coordinates,
                        "old_description": asdict(compressed_form)})
    assert results[0]["successor_menu_coordinates"] != results[1]["successor_menu_coordinates"]
    return results


def mixed_input_controls():
    rows = (tuple(range(6)),)
    for pair in ((0, 1), (2, 6), (3, 7)):
        rows = create(rows, pair, 6)
    form = form_path(rows)
    ordinary = [tuple(name for part in block for name in part) for block in form.ordinary]
    active = tuple(sorted(name for block in form.active for part in block for name in part))
    largest = max(max(row) for row in rows)
    controls = []
    for count in range(3, 7):
        mixed = (ordinary[0][0], *active[:count - 1])
        trials = [("ordinary_and_active", mixed), ("active_only", active[:count])]
        if count <= 4:
            trials.append(("distinct_ordinary", ordinary[0] + ordinary[1][:count - 2]))
        for kind, inputs in trials:
            new_knot = inputs + tuple(range(largest + 1, largest + 7 - count))
            child = (*rows, new_knot)
            names = available(child)
            allowed = physical(child, names, SIX)
            missing = full(len(names)) ^ allowed
            if kind != "active_only":
                assert not missing
            controls.append({"hypothetical_arity_six_write": new_knot, "inputs": inputs, "kind": kind,
                             "measured_names": names, "missing_words": missing.bit_count()})
    return {"source_knots": rows, "source_description": asdict(form), "cases": controls}


def canonical_controls():
    seed = (tuple(range(6)),)
    first = create(seed, (0, 1), 6)
    three = create(first, (2, 6), 6)
    four = create(three, (3, 7), 6)
    refused = create(four, (4, 8), 6)
    results = []
    for rows in (seed, first):
        names = available(rows)
        allowed = physical(rows, names, SIX)
        assert sat_table(rows, names, SIX) == allowed
        results.append({"knots": rows, "canonical": canonical_check(rows, names, SIX, allowed),
                        "individual_omissions_freed": verify_omissions(rows, names)})
    names = available(refused)
    assert sat_table(refused, names, SIX) == full(len(names))
    return {"canonical": results, "independent_sat_refusal": {"knots": refused, "fixed_available_names": names,
                                                                "allowed": 1 << len(names)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-stage", type=int, default=5, choices=range(1, 6))
    parser.add_argument("--canonical", action="store_true")
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    result, final_records = audit_census(published_records(), arguments.max_stage)
    if arguments.max_stage == 5:
        result["extended_coverage"] = extend_coverage(final_records, result["first_examples"])
        result["same_menu_different_successors"] = menu_counterexample()
        result["hypothetical_mixed_inputs"] = mixed_input_controls()
    if arguments.canonical:
        result["independent_controls"] = canonical_controls()
    if arguments.output:
        arguments.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
