"""Independently recount the two built stages and all single-law deletions."""

import argparse
from array import array
from collections import Counter
from itertools import product
import json
from pathlib import Path
import resource
from time import perf_counter

import numpy as np


NAE = set(range(1, 7))
UPPER_BLOCKS = tuple(tuple(range(3 * i, 3 * i + 3)) for i in range(3))
UPPER_LAWS = tuple(
    (i, 3 + i, 6 + (i + shift) % 3) for shift, i in product(range(2), range(3))
)
SAVED = Path(__file__).resolve().parents[1] / "out"


def build(variant):
    laws = []
    owners = []
    for i, blocks in enumerate(UPPER_LAWS):
        if variant == "four":
            # Even parity on two selected members of each block. The first
            # three upper laws use the first pair and the last three the last.
            start = i // 3
            offsets = [(start + a, start + b, start + (a ^ b))
                       for a, b in product(range(2), repeat=2)]
        else:
            offsets = [(j, j, (j + shift) % 3)
                       for shift, j in product(range(2), range(3))]
        for indices in offsets:
            laws.append(tuple(3 * block + j for block, j in zip(blocks, indices)))
            owners.append(i)
    return laws, owners


def bits_of(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def majority(word):
    return int(word.bit_count() >= 2)


def project(word, law):
    result = 0
    for distinction in law:
        result = 2 * result + ((word >> distinction) & 1)
    return result


def top_reads(word):
    return sum(majority((word >> (3 * i)) & 7) << i for i in range(3))


def top_word(word):
    return project(top_reads(word), (0, 1, 2))


def recount(laws, width, prefix):
    """Given values under the first two upper blocks, process all values under the third.

    A transversal law rules out a fixed half of the third block assignments
    precisely when its first two places agree. Intersections of these masks
    separate states violating zero laws from states violating exactly one.
    """
    size = 1 << width
    full = (1 << size) - 1
    reading_width = width // 3
    reading_size = 1 << reading_width
    majority_word = [sum(majority((w >> (3 * i)) & 7) << i for i in range(reading_width))
                     for w in range(size)]
    assignments_by_reading = [0] * reading_size
    ones = [0] * width
    for state in range(size):
        assignments_by_reading[majority_word[state]] |= 1 << state
        for pos in bits_of(state):
            ones[pos] |= 1 << state

    assert all(0 <= a < width <= b < 2 * width <= c < 3 * width for a, b, c in laws)
    columns = [(1 << a, 1 << (b - width), ones[c - 2 * width]) for a, b, c in laws]
    states = array("I")
    readings = array("I")
    only_broken = [[0] * (reading_size ** 3) for _ in laws]
    for a in range(prefix):
        # A demand is active when B matches A at the first two places.
        demands = [(b_bit, b_bit, c_ones) if a & a_bit else (b_bit, 0, full ^ c_ones)
                   for a_bit, b_bit, c_ones in columns]
        for b in range(size):
            once = repeated = 0
            active = []
            for i, (mask, value, bad) in enumerate(demands):
                if b & mask == value:
                    repeated |= once & bad
                    once |= bad
                    active.append((i, bad))
            raw_prefix = a | b << width
            reading_prefix = majority_word[a] | majority_word[b] << reading_width
            for c in bits_of(full ^ once):
                states.append(raw_prefix | c << (2 * width))
                readings.append(reading_prefix | majority_word[c] << (2 * reading_width))

            broken_once = once ^ repeated
            if broken_once:
                for i, bad in active:
                    failed = broken_once & bad
                    if failed:
                        for c_word, c_assignments in enumerate(assignments_by_reading):
                            reading = reading_prefix | c_word << (2 * reading_width)
                            only_broken[i][reading] += (failed & c_assignments).bit_count()
    return states, readings, only_broken


def locality(states, readings, laws, reading_width):
    """Produce all knot-value/reading comparisons with support for both bits."""
    states = np.asarray(states, dtype=np.uint32)
    readings = np.asarray(readings, dtype=np.uint32)
    width = 1 << reading_width
    local = []
    for law in laws:
        key = np.zeros(len(states), dtype=np.uint32)
        for place in law:
            key = 2 * key + ((states >> place) & 1)
        counts = np.bincount(key * width + readings, minlength=8 * width).reshape(8, width)
        observed = [np.flatnonzero(row) for row in counts]
        ambiguous = []
        for i in range(reading_width):
            ambiguous.append([j for j, words in enumerate(observed)
                              if len(words) and np.min((words >> i) & 1) != np.max((words >> i) & 1)])
        local.append({
            "knot": law,
            "knot_word_counts": [int(n) for n in counts.sum(axis=1)],
            "words_allowing_both_values_by_reading": ambiguous,
        })
    return local


def histogram(counts, reading):
    result = [0] * 8
    for word, count in enumerate(counts):
        result[reading(word)] += count
    return result


def knot_test(counts):
    words = [w for w in range(8) if counts[w]]
    return {"K1": len(words) < 8,
            "K2": all(len({project(w, pair) for w in words}) == 4
                      for pair in ((0, 1), (0, 2), (1, 2))),
            "K3": bool(words)}


def equal_word_counts(counts, reading):
    projected = histogram(counts, reading)
    return [projected[0], projected[7]]


def strict_law_count(laws, blocks):
    return sum(max(len(set(law) & set(block)) for block in blocks) <= 1 for law in laws)


def summarize(variant, laws, owners, states, readings, deleted):
    counts = [0] * 512
    for word, count in Counter(readings).items():
        counts[word] = count
    image = set(readings)
    upper_image = {w for w in range(512) if all(project(w, k) in NAE for k in UPPER_LAWS)}

    top_counts = histogram(counts, top_word)
    upper_counts = [histogram(counts, lambda w: project(w, k)) for k in UPPER_LAWS]
    group_counts = [histogram(counts, lambda w: project(w, block)) for block in UPPER_BLOCKS]
    packed = [w | (top_reads(w) << 9) for w in readings]
    local = locality(states, packed, laws, 12)
    local_upper = locality(sorted(image), [top_reads(w) for w in sorted(image)], UPPER_LAWS, 3)
    read_at = [[r, i] for r in range(12) for i, row in enumerate(local)
               if not row["words_allowing_both_values_by_reading"][r]]
    deletion_rows = []
    for i, (law, owner, after) in enumerate(zip(laws, owners, deleted)):
        deletion_rows.append({
            "law": law,
            "upper_law": UPPER_LAWS[owner],
            "additional_states_after_deletion": sum(after),
            "additional_states_by_majority_word": {w: n for w, n in enumerate(after) if n},
            "new_majority_words": [w for w, n in enumerate(after) if n and w not in image],
            "top_000_and_111": equal_word_counts(after, top_word),
            "each_upper_law_000_and_111": [equal_word_counts(after, lambda w: project(w, k))
                                           for k in UPPER_LAWS],
        })
    need_top = [any(row["top_000_and_111"]) for row in deletion_rows]
    need_own = [any(row["each_upper_law_000_and_111"][owner])
                for row, owner in zip(deletion_rows, owners)]

    holders = [sum(x in law for law in laws) for x in range(27)]
    comparable = {
        "variant": variant,
        "knots": [list(law) for law in laws],
        "holders": sorted(set(holders)),
        "allowed states": len(states),
        "nine majorities: words": len(image),
        "upper laws allow": len(upper_image),
        "image equals the upper system": image == upper_image,
        "each upper triple exactly not-all-equal": [set(np.flatnonzero(row)) == NAE for row in upper_counts],
        "top words": [w for w, count in enumerate(top_counts) if count],
        "top exactly not-all-equal": set(np.flatnonzero(top_counts)) == NAE,
        "each law needed for the top": need_top,
        "every law needed for the top": all(need_top),
        "each law needed for its own upper triple": need_own,
        "every law needed for its own triple": all(need_own),
        "readings read at a single knot": read_at,
    }
    saved = json.loads((SAVED / f"{variant}.json").read_text())
    same_law_set = set(laws) == {tuple(sorted(law)) for law in saved["knots"]}
    assert len(laws) == len(set(laws)) and same_law_set
    assert len(states) == sum(counts)
    assert all(counts[i] == counts[i ^ 511] for i in range(512))
    assert all(all(row[i] == row[i ^ 511] for i in range(512)) for row in deleted)
    assert comparable == saved, {k for k in set(comparable) | set(saved) if comparable.get(k) != saved.get(k)}

    upper_deletions = []
    for i, law in enumerate(UPPER_LAWS):
        new_words = [w for w in range(512) if project(w, law) not in NAE
                     and all(project(w, k) in NAE for j, k in enumerate(UPPER_LAWS) if j != i)]
        upper_deletions.append({
            "law": law,
            "additional_words_after_deletion": new_words,
            "top_000_and_111": [sum(top_word(w) == v for w in new_words) for v in (0, 7)],
        })
    for row, owner in zip(deletion_rows, owners):
        row["same_majority_image_as_upper_law_deletion"] = (
            row["new_majority_words"] == upper_deletions[owner]["additional_words_after_deletion"]
        )

    cases = {
        "top_deletions_restoring_both_equal_words": sum(all(row["top_000_and_111"]) for row in deletion_rows),
        "own_upper_deletions_restoring_both_equal_words": sum(
            all(row["each_upper_law_000_and_111"][owner]) for row, owner in zip(deletion_rows, owners)
        ),
        "different_upper_deletion_projections_checked": len(laws) * (len(UPPER_LAWS) - 1),
        "different_upper_deletion_projections_restoring_an_equal_word": sum(
            any(count_pair) for row, owner in zip(deletion_rows, owners)
            for i, count_pair in enumerate(row["each_upper_law_000_and_111"]) if i != owner
        ),
        "raw_deletions_matching_upper_law_deletion_image": sum(
            row["same_majority_image_as_upper_law_deletion"] for row in deletion_rows
        ),
        "raw_stage_locality_comparisons": len(laws) * 12,
        "raw_stage_locality_comparisons_with_ambiguity": len(laws) * 12 - len(read_at),
        "upper_stage_locality_comparisons": len(UPPER_LAWS) * 3,
        "upper_stage_locality_comparisons_with_ambiguity": sum(
            bool(words) for row in local_upper for words in row["words_allowing_both_values_by_reading"]
        ),
    }

    return {
        "saved_field_count": len(saved),
        "same_labelled_law_set_as_saved": same_law_set,
        "saved_fields_independently_matched": comparable,
        "holders_by_distinction": holders,
        "lower_laws_passing_strictness": strict_law_count(laws, [[3 * i + j for j in range(3)] for i in range(9)]),
        "upper_laws_passing_strictness": strict_law_count(UPPER_LAWS, UPPER_BLOCKS),
        "majority_word_counts": {w: n for w, n in enumerate(counts) if n},
        "top_words_counts": top_counts,
        "top_knot_test": knot_test(top_counts),
        "upper_law_words_counts": upper_counts,
        "upper_law_knot_tests": [knot_test(row) for row in upper_counts],
        "within_upper_block_words_counts": group_counts,
        "within_upper_block_knot_tests": [knot_test(row) for row in group_counts],
        "raw_law_knot_tests": [knot_test(row["knot_word_counts"]) for row in local],
        "single_raw_law_deletions": deletion_rows,
        "single_upper_law_deletions_on_majority_words": upper_deletions,
        "raw_stage_locality": local,
        "upper_stage_locality_for_top_readings": local_upper,
        "control_case_counts": cases,
    }


def small_control():
    """Cross-check all 512 states and every deletion on an unbalanced four-law example."""
    laws = [(0, 3, 6), (0, 3, 7), (0, 4, 7), (2, 5, 8)]
    states, readings, only_broken = recount(laws, 3, 8)
    direct_states = {}
    direct_deleted = [[0] * 8 for _ in laws]
    for state in range(512):
        broken = [i for i, law in enumerate(laws) if project(state, law) not in NAE]
        word = sum(majority((state >> (3 * j)) & 7) << j for j in range(3))
        if not broken:
            direct_states[state] = word
        elif len(broken) == 1:
            direct_deleted[broken[0]][word] += 1
    assert dict(zip(states, readings)) == direct_states
    assert only_broken == direct_deleted
    assert sum(only_broken[0]) > 0
    _, _, with_duplicate = recount([*laws, laws[0]], 3, 8)
    assert not any(with_duplicate[0]) and not any(with_duplicate[-1])

    # A literal of the knot is read there. A separate free bit is ambiguous
    # on both observed knot words. The same implementation must detect both.
    comparison = locality([0, 1, 8, 9], [0, 1, 2, 3], [(0, 1, 2)], 2)[0]
    assert comparison["words_allowing_both_values_by_reading"] == [[], [0, 4]]
    return {"raw_states_checked": 512, "law_deletion_rows_matched": len(laws),
            "allowed_states": len(direct_states), "duplicate_law_deletion_adds_no_state": True,
            "locality_positive_and_negative_controls_pass": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=int, choices=range(1, 513), default=512,
                        metavar="COUNT", help="count of assignments to the first nine distinctions")
    args = parser.parse_args()
    output = {"small_brute_force_control": small_control(),
              "assignments_to_first_nine_distinctions": args.prefix}
    for variant in ("four", "six"):
        laws, owners = build(variant)
        start = perf_counter()
        states, readings, deleted = recount(laws, 9, args.prefix)
        if args.prefix == 512:
            output[variant] = summarize(variant, laws, owners, states, readings, deleted)
        else:
            # Run the same locality computation on the prefix to time its
            # contribution as well as the enumeration itself.
            packed = [w | (top_reads(w) << 9) for w in readings]
            locality(states, packed, laws, 12)
            output[variant] = {"allowed_states_in_prefix": len(states),
                               "sole_violation_states_in_prefix": sum(map(sum, deleted)),
                               "time_seconds": perf_counter() - start}
    if args.prefix != 512:
        output["maximum_resident_kibibytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
