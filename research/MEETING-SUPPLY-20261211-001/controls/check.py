"""Exact small eight-place histories and four-letter composition controls."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys


sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay")
)
from diagram import Diagram, physical_read


WEIGHTS = (0, 1, 3, 5, 7, 8)
SEED = (tuple(range(8)),)
FIRST = SEED + ((0, 1, *range(8, 14)),)
SAME = FIRST + ((2, 3, *range(14, 20)),)
CROSS = FIRST + ((2, 8, *range(14, 20)),)
FIXTURES = {
    "seed": (SEED, (tuple(range(8)),)),
    "one_birth": (FIRST, (tuple(range(2, 8)), tuple(range(8, 14)))),
    "same_maker": (SAME, (tuple(range(4, 8)), tuple(range(8, 14)), tuple(range(14, 20)))),
    "different_makers": (
        CROSS, (tuple(range(3, 8)), tuple(range(9, 14)), tuple(range(14, 20)))
    ),
}


class E8(Diagram):
    def physical_knot(self, names):
        assert len(set(names)) == 8
        return self.weight(names, WEIGHTS)


def available(rows):
    counts = Counter(name for row in rows for name in row)
    assert set(counts.values()) <= {1, 2}
    return tuple(sorted(name for name, count in counts.items() if count == 1))


def decode(mask, names):
    return tuple(name for i, name in enumerate(names) if mask & (1 << i))


def encode(subset, names):
    return sum(1 << i for i, name in enumerate(names) if name in subset)


def assignment(mask, names):
    return {name: (mask >> i) & 1 for i, name in enumerate(names)}


def literal_missing(rows, live):
    """Try physical assignments of all shared names for each available word."""
    present = set().union(*map(set, rows))
    order = live + tuple(sorted(present - set(live)))
    positions = {name: index for index, name in enumerate(order)}
    masks = tuple(sum(1 << positions[name] for name in row) for row in rows)
    extended = tuple(h << len(live) for h in range(1 << (len(order) - len(live))))
    return tuple(
        word for word in range(1 << len(live))
        if not any(all(((word | h) & mask).bit_count() in WEIGHTS for mask in masks)
                   for h in extended)
    )


def check_binding(dd, root, live):
    assert root not in (0, 1)  # K1 and K3
    assert all(dd.hide(root, name) == 1 for name in live)  # K2, literal projection


def check_literal_diagram(rows, live, missing):
    dd = E8()
    root = physical_read(dd, rows, live)
    check_binding(dd, root, live)
    positions = {name: i for i, name in enumerate(live)}
    nodes = {}
    for index in dd.reachable(root):
        name, low, high = dd.nodes[index]
        nodes[index] = (positions[name], low, high)
    rejected = []
    for word in range(1 << len(live)):
        at = root
        while at >= 2:
            i, low, high = nodes[at]
            at = high if (word >> i) & 1 else low
        if at == 0:
            rejected.append(word)
    assert tuple(rejected) == missing


def parity_slices(missing, size):
    """Return every varying set with one outside assignment giving full parity."""
    assert missing and len({word.bit_count() % 2 for word in missing}) == 1
    width = 1 << (size - 1)
    all_bits = (1 << width) - 1
    strides = [1 << i for i in range(size - 1)]
    zeros = [all_bits // ((1 << (2 * stride)) - 1) * ((1 << stride) - 1)
             for stride in strides]
    witnesses = {}
    for pivot in range(size):
        before = (1 << pivot) - 1
        bits = bytearray((width + 7) // 8)
        for word in missing:
            reduced = (word & before) | ((word >> 1) & ~before)
            bits[reduced >> 3] |= 1 << (reduced & 7)

        def visit(mask, starts, after):
            # Starts have zeroes in all varying positions and represent
            # subwords for which all fillings on those positions exist.
            representative = (starts & -starts).bit_length() - 1
            witnesses[mask] = (representative & before) | ((representative & ~before) << 1)
            for reduced_pos in range(after, size - 1):
                next_starts = starts & (starts >> strides[reduced_pos]) & zeros[reduced_pos]
                if next_starts:
                    visit(mask | (1 << (reduced_pos + 1)), next_starts, reduced_pos + 1)

        visit(1 << pivot, int.from_bytes(bits, "little"), pivot)
    return witnesses


def slice_counts(missing, mask):
    """Separate, literal per-outside count for a selected subset."""
    return Counter(word & ~mask for word in missing)


def subset_sample(mask, live, missing, witnesses):
    cardinality = mask.bit_count()
    assert cardinality >= 2
    slices = slice_counts(missing, mask)
    limit = 1 << (cardinality - 1)
    outside = witnesses.get(mask)
    assert (outside is not None) == (max(slices.values()) == limit)
    names = decode(mask, live)
    if outside is not None:
        assert slices[outside] == limit
    return {
        "names": names,
        "all_pairs_offered": all(encode(pair, live) in witnesses
                                 for pair in combinations(names, 2)),
        "required_missing_words_per_slice": limit,
        "largest_missing_slice": max(slices.values()),
        "outside_witness": None if outside is None else
        {name: bit for name, bit in assignment(outside, live).items() if name not in names},
    }


def census(rows, groups):
    live = available(rows)
    assert tuple(sorted(name for group in groups for name in group)) == live
    missing = literal_missing(rows, live)
    assert {word.bit_count() % 2 for word in missing} == {(len(rows) - 1) % 2}
    check_literal_diagram(rows, live, missing)
    witnesses = parity_slices(missing, len(live))
    full = (1 << len(live)) - 1
    group_masks = [encode(group, live) for group in groups]

    def occupancy(mask):
        return "+".join(str((mask & group).bit_count()) for group in group_masks)

    counts = Counter(mask.bit_count() for mask in witnesses)
    maximum = max(counts)
    maxima = tuple(mask for mask in witnesses if mask.bit_count() == maximum)
    minimal_failures = [
        mask for mask in range(1, full + 1) if mask not in witnesses
        and all(mask ^ (1 << i) in witnesses for i in range(len(live)) if mask & (1 << i))
    ]
    by_occupancy = {}
    for mask in minimal_failures:
        by_occupancy.setdefault(occupancy(mask), mask)
    maximal_occupancy = {}
    for mask in maxima:
        maximal_occupancy.setdefault(occupancy(mask), mask)
    assert counts[2] == len(live) * (len(live) - 1) // 2
    return {
        "rows": rows,
        "available_groups": groups,
        "missing_words": len(missing),
        "total_nonsingleton_subsets": full - len(live),
        "meeting_subsets_by_size": {k: counts[k] for k in sorted(counts) if k >= 2},
        "maximum_meeting_size": maximum,
        "maximum_meetings_by_group_occupancy": Counter(map(occupancy, maxima)),
        "maximal_size_samples": [subset_sample(mask, live, missing, witnesses)
                                 for mask in maximal_occupancy.values()],
        "minimal_failures_by_group_occupancy": Counter(map(occupancy, minimal_failures)),
        "minimal_failure_samples": [subset_sample(mask, live, missing, witnesses)
                                    for mask in by_occupancy.values()],
    }, witnesses, missing


def all_second_births():
    """Enumerate actual available pairs and identify the two representatives."""
    groups = FIXTURES["one_birth"][1]
    counters = Counter()
    for pair in combinations(available(FIRST), 2):
        row = (*pair, *range(14, 20))
        actual = FIRST + (row,)
        dd = E8()
        live = available(actual)
        check_binding(dd, physical_read(dd, actual, live), live)
        left, right = pair
        same = any(set(pair) <= set(group) for group in groups)
        if not same or left in groups[0]:
            source_groups = groups
        else:
            source_groups = groups[::-1]
        rename = {name: name for name in (0, 1, *range(14, 20))}
        for source, target in zip(source_groups, groups):
            order = tuple(name for name in (left, right) if name in source)
            order += tuple(name for name in source if name not in pair)
            rename.update(zip(order, target))
        canonical = SAME if same else CROSS
        assert {frozenset(rename[name] for name in knot) for knot in actual} == set(map(frozenset, canonical))
        counters["same_maker" if same else "different_makers"] += 1
    assert counters == {"same_maker": 30, "different_makers": 36}
    return counters


def all_first_births():
    for pair in combinations(available(SEED), 2):
        actual = SEED + ((*pair, *range(8, 14)),)
        dd = E8()
        live = available(actual)
        check_binding(dd, physical_read(dd, actual, live), live)
        renamed_seed = (*pair, *(name for name in SEED[0] if name not in pair))
        rename = dict(zip((*renamed_seed, *range(8, 14)), range(14)))
        assert {frozenset(rename[name] for name in knot) for knot in actual} == set(map(frozenset, FIRST))
    return 28


def comb(names):
    branch = names[0]
    for name in names[1:]:
        branch = (branch, name)
    return branch


def balanced(names):
    if len(names) == 1:
        return names[0]
    middle = len(names) // 2
    return balanced(names[:middle]), balanced(names[middle:])


def plan_from_tree(tree):
    plan = []

    def visit(branch):
        if isinstance(branch, int):
            return branch
        left, right = map(visit, branch)
        plan.append((left, right))
        return -len(plan)

    visit(tree)
    return tuple(plan)


def all_plans(names, plan=()):
    if len(names) == 1:
        yield plan
    else:
        for pair in combinations(names, 2):
            retained = tuple(name for name in names if name not in pair)
            yield from all_plans((*retained, -len(plan) - 1), (*plan, pair))


def fix_all(dd, root, pins):
    for name, bit in sorted(pins.items()):
        root = dd.fix(root, name, bit)
    return root


def verify_plan(old_rows, new_rows, chosen, old_outside, pins):
    original = set(available(old_rows))
    chosen = frozenset(chosen)
    assert len(new_rows) == len(chosen) - 1
    assert set(old_outside) == original - chosen
    missing_parity = ((len(old_rows) - 1) + sum(old_outside.values())) % 2
    present = set().union(*map(set, old_rows))
    active = set(chosen)
    fixed = old_outside.copy()
    for i, row in enumerate(new_rows):
        used, fresh = set(row[:2]), set(row[2:])
        assert len(used) == 2 and used <= active and len(fresh) == 6 and not (fresh & present)
        present.update(fresh)
        assert set(pins[i]) <= fresh and set(pins[i].values()) == {0, 1}
        retained = fresh - set(pins[i])
        assert len(retained) == int(i < len(new_rows) - 1)
        active = (active - used) | retained
        fixed.update(pins[i])
        roster = (*old_rows, *new_rows[:i + 1])
        live = available(roster)
        assert set(live) == active | set(fixed)
        dd = E8()
        root = physical_read(dd, roster, live)
        check_binding(dd, root, live)
        pinned = fix_all(dd, root, fixed)
        # At any unfinished prefix the remaining representatives have exactly
        # the original missing parity with all current loose names fixed.
        expected = dd.parity(active, missing_parity ^ 1) if active else 0
        assert pinned == expected

    occurrence = Counter(name for row in new_rows for name in row)
    assert set(occurrence) & set().union(*map(set, old_rows)) == chosen
    shared = {name for name, count in occurrence.items() if count == 2}
    assert len(shared) == len(chosen) - 2 and not (shared & chosen)
    reached = {len(new_rows) - 1}
    while len(reached) < len(new_rows):
        joined_names = set().union(*(set(new_rows[index]) for index in reached)) & shared
        next_reached = reached | {i for i, row in enumerate(new_rows) if set(row) & joined_names}
        assert len(next_reached) > len(reached)
        reached = next_reached

    new_pins = set().union(*(set(p) for p in pins))
    live = available(new_rows)
    assert set(live) == chosen | new_pins
    dd = E8()
    projected = physical_read(dd, new_rows, live)
    projected = fix_all(dd, projected, {name: fixed[name] for name in new_pins})
    assert projected == dd.parity(chosen, missing_parity)
    check_binding(dd, projected, chosen)
    return dd.count(projected, chosen)


def run_plan(rows, chosen, outside, plan):
    next_name = max(max(row) for row in rows) + 1
    representatives = {name: name for name in chosen}
    new_rows, pins = [], []
    missing_parity = ((len(rows) - 1) + sum(outside.values())) % 2
    for i, pair in enumerate(plan, 1):
        used = tuple(representatives[name] for name in pair)
        fresh = tuple(range(next_name, next_name + 6))
        next_name += 6
        new_rows.append((*used, *fresh))
        if i < len(plan):
            representatives[-i] = fresh[0]
            pins.append(dict(zip(fresh[1:], (1, 0, 0, 0, 0))))
        else:
            pins.append(dict(zip(fresh, (1, missing_parity, 0, 0, 0, 0))))
    return {
        "original_names_consumed": chosen,
        "old_outside_pins": outside,
        "future_rows": new_rows,
        "fresh_pins_by_birth": pins,
        "future_reading_parity": missing_parity,
        "future_reading_words": verify_plan(rows, new_rows, chosen, outside, pins),
    }


def check_named_equivariance(rows, missing, construction):
    new_rows = construction["future_rows"]
    order = sorted(set().union(*map(set, (*rows, *new_rows))))
    labels = [100 + 3 * name for name in range(len(order))]
    Random(20261211).shuffle(labels)
    rename = dict(zip(order, labels))

    def renamed(record):
        return tuple(tuple(rename[name] for name in row) for row in record)

    def renamed_pins(pins):
        return {rename[name]: bit for name, bit in pins.items()}

    old_live = available(rows)
    new_live = available(renamed(rows))
    new_pos = {name: index for index, name in enumerate(new_live)}

    def move(mask):
        return sum(1 << new_pos[rename[name]] for name in decode(mask, old_live))

    moved = tuple(sorted(map(move, missing)))
    assert moved == literal_missing(renamed(rows), new_live)
    old_sets = parity_slices(missing, len(old_live))
    assert set(map(move, old_sets)) == set(parity_slices(moved, len(new_live)))
    chosen = tuple(rename[name] for name in construction["original_names_consumed"])
    n_words = verify_plan(renamed(rows), renamed(new_rows), chosen,
                          renamed_pins(construction["old_outside_pins"]),
                          [renamed_pins(pins) for pins in construction["fresh_pins_by_birth"]])
    assert n_words == construction["future_reading_words"]
    return {"permutation": rename, "missing_words_compared": len(missing),
            "passing_sets_compared": len(old_sets) - len(old_live),
            "renamed_original_names_consumed": chosen, "future_reading_words": n_words}


def projected_factor(dd, missing, live, subset, allowed_weights):
    rest = set(live) - set(subset)
    margin = missing
    for name in sorted(rest):
        margin = dd.hide(margin, name)
    others = missing
    for name in sorted(subset):
        others = dd.hide(others, name)
    assert margin == dd.weight(subset, allowed_weights)
    assert missing == dd.both(margin, others)
    return others


def separation_check():
    rows = FIRST
    for index in range(4):
        start = 14 + 6 * index
        rows += ((2 + index, 8 + index, *range(start, start + 6)),)
        live = available(rows)
        dd = E8()
        check_binding(dd, physical_read(dd, rows, live), live)
    first_pair, second_pair = (6, 7), (12, 13)
    dd = E8()
    live = available(rows)
    outside = sorted(set(live) - set(first_pair) - set(second_pair))
    missing = dd.negate(physical_read(dd, rows, live))
    untouched = projected_factor(dd, missing, live, first_pair, (1,))
    residual = projected_factor(dd, untouched, set(live) - set(first_pair), second_pair, (1,))
    rows_after = rows
    fresh_parts = (tuple(range(38, 44)), tuple(range(44, 50)))
    refused = 0

    def refuse_between(left, right, roster):
        for a, b in product(left, right):
            start = max(max(row) for row in roster) + 1
            trial = (*roster, (a, b, *range(start, start + 6)))
            diagram = E8()
            assert physical_read(diagram, trial, available(trial)) == 1
        return len(left) * len(right)

    refused += refuse_between(first_pair, second_pair, rows_after)
    for spent, fresh in zip((first_pair, second_pair), fresh_parts):
        rows_after += ((*spent, *fresh),)
        exterior = available(rows_after)
        current = physical_read(dd, rows_after, exterior)
        check_binding(dd, current, exterior)
        other_part = projected_factor(dd, dd.negate(current), exterior, fresh, (2, 4))
        if spent == first_pair:
            assert other_part == untouched
            refused += refuse_between(fresh, second_pair, rows_after)
        else:
            left = projected_factor(dd, other_part, set(exterior) - set(fresh), fresh_parts[0], (2, 4))
            assert left == residual
            refused += refuse_between(fresh_parts[0], fresh_parts[1], rows_after)

    pins = dict(zip(outside, map(int, dd.example(residual, outside))))
    for fresh in fresh_parts:
        pins.update(zip(fresh, (1, 1, 0, 0, 0, 0)))
    for later in rows_after[len(rows):]:
        local = dd.physical_knot(later)
        observed = fix_all(dd, local, {name: pins[name] for name in later[2:]})
        assert observed == dd.parity(later[:2], 1)
        check_binding(dd, observed, later[:2])
    assert set(pins) == set(available(rows_after))
    assert fix_all(dd, current, pins) == 0
    return {"release_rows": rows, "independent_future_rows": rows_after[len(rows):],
            "already_separate_pairs": (first_pair, second_pair),
            "forbidden_cross_trials": refused, "simultaneous_missing_word": pins}


def assert_finite_knot(words, q, arity):
    assert 0 < len(words) < q ** arity
    for i in range(arity):
        assert len({word[:i] + word[i + 1:] for word in words}) == q ** (arity - 1)


def latin_check():
    alphabet = range(4)
    all_words = set(product(alphabet, repeat=4))
    missing = {(a, b, c, (a + (b ^ c)) % 4) for a, b, c in product(alphabet, repeat=3)}
    assert_finite_knot(missing, 4, 4)
    assert_finite_knot(all_words - missing, 4, 4)
    assert len(missing) == 64  # Exactly one entry per line.
    displayed = {f"{a}{b}": tuple((a + (b ^ c)) % 4 for c in alphabet)
                 for a, b in product(alphabet, repeat=2)}
    columns = {pair: i for i, pair in enumerate(product(alphabet, repeat=2))}
    row_masks = [sum(1 << columns[c, d] for c, d in enumerate(row))
                 for row in displayed.values()]
    all_columns = (1 << len(columns)) - 1
    intersections = [all_columns] + [0] * ((1 << len(row_masks)) - 1)
    largest_product = 0
    for subset in range(1, len(intersections)):
        bit = subset & -subset
        intersection = intersections[subset ^ bit] & row_masks[bit.bit_length() - 1]
        intersections[subset] = intersection
        largest_product = max(largest_product, subset.bit_count() * intersection.bit_count())
    distinct_rows = len(set(displayed.values()))
    assert largest_product == 8 and distinct_rows == 8
    # Each common hidden letter accounts for one product of left and right
    # allowed pairs. Eight suffice by grouping equal rows; four cannot suffice.
    assert largest_product * len(alphabet) < len(missing) == largest_product * distinct_rows
    first = {(b, c, b ^ c) for b, c in product(alphabet, repeat=2)}
    second = {(a, t, (a + t) % 4) for a, t in product(alphabet, repeat=2)}
    assert_finite_knot(first, 4, 3)
    assert_finite_knot(second, 4, 3)
    result = {(a, b, c, d) for a, b, c, d, t in product(alphabet, repeat=5)
              if (b, c, t) in first and (a, t, d) in second}
    assert result == missing

    # Also realize both pairs by actual writes. The last write consumes the
    # two newly introduced letters and has two fresh available names z, w.
    subtract = {(a, d, (d - a) % 4) for a, d in product(alphabet, repeat=2)}
    compare = {(t, u, z, (u - t + z) % 4) for t, u, z in product(alphabet, repeat=3)}
    assert_finite_knot(subtract, 4, 3)
    assert_finite_knot(compare, 4, 4)
    first_read, second_read, final_read = set(), set(), set()
    pinned_read = set()
    for a, b, c, d, t, u, z, w in product(alphabet, repeat=8):
        if (b, c, t) not in first or (a, d, u) not in subtract or (t, u, z, w) not in compare:
            continue
        if z == w == 0:
            pinned_read.add((a, b, c, d))
        if (a, b, c, d) not in missing:
            first_read.add((a, d, t))
            second_read.add((t, u))
            final_read.add((z, w))
    assert pinned_read == missing and final_read == {(z, w) for z, w in columns if z != w}
    for relation, arity in zip((first_read, second_read, final_read), (3, 2, 2)):
        assert_finite_knot(relation, 4, arity)
    return {
        "missing_relation_words": len(missing),
        "old_allowed_relation_words": len(all_words - missing),
        "each_local_table_words_in_allowed_split": (len(first), len(second)),
        "projection_words_in_allowed_split_bc_ad": len(result),
        "rows_for_split_ab_cd": displayed,
        "distinct_rows_for_split_ab_cd": distinct_rows,
        "most_words_per_one_letter_in_split_ab_cd": largest_product,
        "minimum_hidden_alphabet_for_split_ab_cd": distinct_rows,
        "allowed_word_counts_after_three_actual_writes_bc_ad": (
            len(first_read), len(second_read), len(final_read)
        ),
        "original_reading_words_when_final_two_names_are_zero": len(pinned_read),
    }


def knotlab_check(example):
    contents = []
    rows = example["future_rows"]
    chosen = example["original_names_consumed"]
    present = set().union(*map(set, rows))
    assert len(chosen) == 3
    for row in rows:
        for bits in product((0, 1), repeat=len(row)):
            if sum(bits) not in WEIGHTS:
                contents.append(" ".join(f"{'~' if bit else ''}x{name}" for name, bit in zip(row, bits)))
    for pins in example["fresh_pins_by_birth"]:
        contents.extend(f"{'' if bit else '~'}x{name}" for name, bit in pins.items())
    project_root = Path(__file__).resolve().parents[3]
    process = subprocess.run(
        [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(contents),
         "--loops", *(f"x{name}" for name in chosen[:-1]), "--contact", f"x{chosen[-1]}",
         "--witnesses", *(f"x{name}" for name in sorted(present - set(chosen))), "--json"],
        cwd=project_root, env={**os.environ, "PYTHONPATH": str(project_root / "tools")},
        check=True, capture_output=True, text=True,
    )
    data = json.loads(process.stdout)
    assert data["is_knot"]
    assert len(data["allowed"]) == 4
    assert all(word.count("1") % 2 == example["future_reading_parity"] for word in data["allowed"])
    return data


def wrong_parity_check(old_rows, example):
    additions = example["future_rows"]
    dd = E8()
    fixed = example["old_outside_pins"].copy()
    for pins in example["fresh_pins_by_birth"]:
        fixed.update(pins)
    total = (*old_rows, *additions)
    live = available(total)
    root = physical_read(dd, total, live)
    assert fix_all(dd, root, fixed) == 0
    changed = additions[-1][4]
    assert fixed[changed] == 0
    fixed[changed] = 1  # All freshly pinned letters at that knot remain mixed.
    assert fix_all(dd, root, fixed) == 1
    return {"changed_final_name": changed, "allowed_before": False, "allowed_after": True}


def future_knot_omission_check(example):
    future = example["future_rows"]
    fixed = {name: bit for pins in example["fresh_pins_by_birth"] for name, bit in pins.items()}
    observed = (*example["original_names_consumed"], *fixed)
    for i in range(len(future)):
        retained = (*future[:i], *future[i + 1:])
        dd = E8()
        assert fix_all(dd, physical_read(dd, retained, observed), fixed) == 1
    return len(future)


def compare_slices_literally(missing, size, witnesses):
    for mask in range(1, 1 << size):
        counts = slice_counts(missing, mask)
        limit = 1 << (mask.bit_count() - 1)
        assert (mask in witnesses) == (max(counts.values()) == limit)
    return (1 << size) - 1 - size


def main(pilot):
    selected = ("seed", "one_birth") if pilot else tuple(FIXTURES)
    expected_max = {"seed": 6, "one_birth": 8, "same_maker": 10, "different_makers": 10}
    expected_failures = {"seed": 8, "one_birth": 72, "same_maker": 264, "different_makers": 172}
    studies = {}
    constructions = {}
    compared = 0
    for name in selected:
        rows, groups = FIXTURES[name]
        stats, witnesses, missing = census(rows, groups)
        assert stats["maximum_meeting_size"] == expected_max[name]
        assert sum(stats["minimal_failures_by_group_occupancy"].values()) == expected_failures[name]
        studies[name] = stats
        if len(rows) <= 2:
            compared += compare_slices_literally(missing, len(available(rows)), witnesses)
        sample, = stats["maximal_size_samples"]
        chosen, outside = sample["names"], sample["outside_witness"]
        trees = {"ascending_comb": comb(chosen), "descending_comb": comb(chosen[::-1]),
                 "balanced": balanced(chosen)}
        if pilot:
            trees = {"balanced": trees["balanced"]}
        constructions[name] = {key: run_plan(rows, chosen, outside, plan_from_tree(tree))
                               for key, tree in trees.items()}

    if pilot:
        return {"short_census": studies, "direct_subset_comparisons": compared,
                "balanced_meetings": constructions}

    rows, groups = FIXTURES["one_birth"]
    _, witnesses, missing = census(rows, groups)
    live = available(rows)
    matched = ((2, 3, 4, 5, 6, 8), (2, 3, 4, 5, 8, 9))
    fail, passed = (subset_sample(encode(names, live), live, missing, witnesses) for names in matched)
    assert fail["all_pairs_offered"] and passed["all_pairs_offered"]
    assert fail["largest_missing_slice"] == 31 < 32 == passed["largest_missing_slice"]
    matched_meeting = run_plan(rows, passed["names"], passed["outside_witness"],
                               plan_from_tree(balanced(passed["names"])))

    chosen = (2, 3, 8, 9)
    four_mask = encode(chosen, live)
    four_sample = subset_sample(four_mask, live, missing, witnesses)
    by_order = []
    for plan in all_plans(chosen):
        result = run_plan(rows, chosen, four_sample["outside_witness"], plan)
        by_order.append({"plan": plan, "words": result["future_reading_words"]})
    assert len(by_order) == 18 and {x["words"] for x in by_order} == {8}
    representative = run_plan(rows, chosen, four_sample["outside_witness"],
                              plan_from_tree(balanced(chosen)))
    renamed = check_named_equivariance(rows, missing, representative)

    three = (2, 3, 8)
    three_mask = encode(three, live)
    parity_matches = {}
    for outside, count in sorted(slice_counts(missing, three_mask).items()):
        if count == 4:
            parity_matches.setdefault(1 ^ (outside.bit_count() % 2), outside)
    assert set(parity_matches) == {0, 1}
    three_checks = {}
    for parity, outside in sorted(parity_matches.items()):
        pins = {name: bit for name, bit in assignment(outside, live).items() if name not in three}
        meeting = run_plan(rows, three, pins, plan_from_tree(balanced(three)))
        three_checks[parity] = {"meeting": meeting, "knotlab": knotlab_check(meeting)}

    return {
        "short_census": studies,
        "actual_first_births_checked": all_first_births(),
        "actual_second_births_checked_after_representative_first": all_second_births(),
        "direct_subset_comparisons": compared,
        "maximal_meetings": constructions,
        "same_size_pairwise_control": {"failed": fail, "passed": passed, "meeting": matched_meeting},
        "all_orders_four_names": {"sample": four_sample, "orders": by_order},
        "named_renaming": renamed,
        "three_original_names_both_parities": three_checks,
        "wrong_parity_control": wrong_parity_check(rows, representative),
        "future_single_knot_omissions_checked": future_knot_omission_check(matched_meeting),
        "separation": separation_check(),
        "four_letters": latin_check(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="verify only the first two records")
    args = parser.parse_args()
    print(json.dumps(main(args.pilot), sort_keys=True, separators=(",", ":")))
