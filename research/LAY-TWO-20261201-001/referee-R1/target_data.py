"""Reconstruct the two-layer targets from their construction records."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path


CROSSING_16 = ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))
CROSSING_9 = tuple(
    (i, i + 3, 6 + (i + shift) % 3)
    for shift, i in product(range(2), range(3))
)
GROUPS_16 = ((0, 1, 6), (2, 3, 7), (4, 5, 8))
GROUPS_9 = ((0, 1, 2), (3, 4, 5), (6, 7, 8))
LAYOUTS = tuple(format(n, "04b") for n in range(16))
TARGETS = (*LAYOUTS, "24", "27", "36")
SIX_WORDS = {"001", "010", "011", "100", "101", "110"}
LOW_DISTINCTIONS = 18
FULL = (1 << (1 << LOW_DISTINCTIONS)) - 1
STUDY = Path(__file__).resolve().parent.parent
TWO_STACK = STUDY.parent / "TWO-STACK-20261130-001"


def cover(blocks, members, parity):
    """Select one distinction per block with the declared parity of member choices."""
    return [
        tuple(3 * block + pair[choice] for block, pair, choice in zip(blocks, members, choices))
        for choices in product(range(2), repeat=3)
        if sum(choices) % 2 == parity
    ]


def target(name):
    """Return laws in the order used in the study's saved histories."""
    if name == "24":
        return [
            law
            for index, crossing in enumerate(CROSSING_9)
            for law in cover(crossing, [(index // 3, 1 + index // 3)] * 3, 0)
        ]
    if name == "27":
        # Rows p and columns q of the referee's table, as (C shift, C member).
        destination = (
            ((0, 0), (1, 0), (1, 1)),
            ((1, 1), (0, 2), (0, 0)),
            ((0, 2), (1, 1), (1, 2)),
        )
        return [
            (3 * i + p, 9 + 3 * i + q, 18 + 3 * ((i + shift) % 3) + member)
            for i, p, q in product(range(3), repeat=3)
            for shift, member in (destination[p][q],)
        ]
    if name == "36":
        return [
            (3 * a + member, 3 * b + member, 3 * c + (member + shift) % 3)
            for a, b, c in CROSSING_9
            for shift, member in product(range(2), range(3))
        ]
    if len(name) == 4 and set(name) <= {"0", "1"}:
        earlier = set()
        laws = []
        for crossing, digit in zip(CROSSING_16, name):
            member_pairs = [(0, 2 if block in earlier else 1) for block in crossing]
            laws.extend(cover(crossing, member_pairs, int(digit)))
            earlier.update(crossing)
        return laws
    raise ValueError(f"Unknown target {name!r}")


def values(word, distinctions):
    return tuple((word >> d) & 1 for d in distinctions)


def majority_mask(a, b, c):
    return (a & b) | (b & c) | (c & a)


def raw_bit_mask(d):
    run = 1 << d
    mask = ((1 << run) - 1) << run
    length = 2 * run
    while length < 1 << LOW_DISTINCTIONS:
        mask |= mask << length
        length *= 2
    return mask


def word_mask(masks, word):
    result = FULL
    for index, mask in enumerate(masks):
        result &= mask if word & (1 << index) else ~mask
    return result


def majority_word(raw, groups):
    return "".join(str(int(sum(values(raw, group)) >= 2)) for group in groups)


def project_counts(counts, project):
    projected = Counter()
    for word, count in counts.items():
        projected[project(word)] += count
    return dict(sorted(projected.items()))


def read_triple(word, crossing):
    return "".join(map(str, values(word, crossing)))


def knot_test(image):
    return {
        "K1": len(image) < 8,
        "K2": all(len({word[:i] + word[i + 1:] for word in image}) == 4 for i in range(3)),
        "K3": bool(image),
    }


def locality_failures(laws, groups):
    """Give each reading both values while a chosen knot's values stay fixed."""
    raw_groups = [[3 * b + j for b in group for j in range(3)] for group in groups]
    group_masks = [sum(1 << d for d in group) for group in raw_groups]
    blocks = tuple(tuple(range(3 * b, 3 * b + 3)) for b in range(9))
    failures = []
    for index, law in enumerate(laws):
        for g, raw_group in enumerate(raw_groups):
            (held,) = set(law).intersection(raw_group)
            before = group_masks[(g + 1) % 3]
            after = before | (group_masks[g] ^ (1 << held))
            before_words = tuple(sum(values(before, block)) >= 2 for block in blocks)
            after_words = tuple(sum(values(after, block)) >= 2 for block in blocks)
            before_middle = sum(bit << i for i, bit in enumerate(before_words))
            after_middle = sum(bit << i for i, bit in enumerate(after_words))
            assert values(before, law) == values(after, law)
            assert all(len(set(values(state, check))) == 2 for state in (before, after) for check in laws)
            for b in groups[g]:
                if before_words[b] == after_words[b]:
                    failures.append([b, index])
            if majority_word(before_middle, groups)[g] == majority_word(after_middle, groups)[g]:
                failures.append([9 + g, index])
    return sorted(failures)


def structural_counts(laws):
    holders = Counter(d for law in laws for d in law)
    pairs = Counter(pair for law in laws for pair in combinations(sorted(law), 2))
    assert len(set(laws)) == len(laws) and all(len(set(law)) == 3 for law in laws)
    return {
        "laws": len(laws),
        "distinctions_held": len(holders),
        "holder_counts": dict(sorted(Counter(holders.values()).items())),
        "holdings_beyond_two": sum(max(0, h - 2) for h in holders.values()),
        "one_take_bound": len(laws) - 2,
        "pairs_of_distinctions_repeated": sum(c > 1 for c in pairs.values()),
    }


def cover_layout(laws, crossings):
    holders = Counter(d for law in laws for d in law)
    layouts = []
    for crossing in crossings:
        cover_laws = [law for law in laws if tuple(d // 3 for d in law) == crossing]
        assert len(cover_laws) == 4
        all_shared = any(all(holders[d] == 4 for d in law) for law in cover_laws)
        all_private = any(all(holders[d] == 2 for d in law) for law in cover_laws)
        assert all_shared != all_private
        layouts.append("0" if all_shared else "1")
    return "".join(layouts)


def recount(name, suffix_limit=None):
    laws = target(name)
    sixteen = name in LAYOUTS
    crossings = CROSSING_16 if sixteen else CROSSING_9
    groups = GROUPS_16 if sixteen else GROUPS_9
    own_crossing = [crossings.index(tuple(d // 3 for d in law)) for law in laws]
    low_bits = [raw_bit_mask(d) for d in range(LOW_DISTINCTIONS)]
    low_majorities = [majority_mask(*low_bits[3 * i:3 * i + 3]) for i in range(6)]
    low_masks = [word_mask(low_majorities, word) for word in range(64)]
    suffix_count = 8 if sixteen else 512
    suffixes = range(min(suffix_count, suffix_limit)) if suffix_limit is not None else range(suffix_count)
    weight = 64 if sixteen else 1
    lower_counts = Counter()
    projection_counts = {
        key: [[0, 0] for _ in laws]
        for key in ("top_equal", "own_crossing_equal", "top_and_own_crossing_equal")
    }
    single_failure_counts = [0] * len(laws)
    for suffix in suffixes:
        # With nothing held in a free block, each majority represents four assignments.
        # Otherwise each suffix fixes all nine raw distinctions in its three blocks.
        high_bits = [FULL * bit for bit in values(suffix, range(9))]
        bits = low_bits + high_bits
        high_majority = suffix if sixteen else int(majority_word(suffix, GROUPS_9)[::-1], 2)
        readings = low_majorities + [FULL * bit for bit in values(high_majority, range(3))]
        higher = [majority_mask(*(readings[b] for b in group)) for group in groups]
        top_equal = [word_mask(higher, word) for word in (0, 7)]
        crossing_equal = [
            [word_mask([readings[b] for b in crossing], word) for word in (0, 7)]
            for crossing in crossings
        ]
        holds = [(bits[a] ^ bits[b]) | (bits[b] ^ bits[c]) for a, b, c in laws]
        allowed = FULL
        one_failure = 0
        for good in holds:
            one_failure = (one_failure & good) | (allowed & ~good)
            allowed &= good

        for word, mask in enumerate(low_masks):
            count = (allowed & mask).bit_count()
            if count:
                lower_counts[word + 64 * high_majority] += count * weight

        for i, good in enumerate(holds):
            extra = one_failure & ~good
            if not extra:
                continue
            single_failure_counts[i] += extra.bit_count() * weight
            for equal_index in range(2):
                top = extra & top_equal[equal_index]
                own = extra & crossing_equal[own_crossing[i]][equal_index]
                projection_counts["top_equal"][i][equal_index] += top.bit_count() * weight
                projection_counts["own_crossing_equal"][i][equal_index] += own.bit_count() * weight
                projection_counts["top_and_own_crossing_equal"][i][equal_index] += (top & own).bit_count() * weight

    reference = {
        word for word in range(512)
        if all(len(set(values(word, crossing))) == 2 for crossing in crossings)
    }
    top_counts = project_counts(lower_counts, lambda word: majority_word(word, groups))
    crossing_counts = [
        project_counts(lower_counts, lambda word: read_triple(word, crossing))
        for crossing in crossings
    ]
    within_counts = [
        project_counts(lower_counts, lambda word: read_triple(word, group))
        for group in groups
    ]
    result = {
        **structural_counts(laws),
        "raw_assignments_accounted_for": (1 << LOW_DISTINCTIONS) * len(suffixes) * weight,
        "allowed_states": sum(lower_counts.values()),
        "middle_word_counts": dict(sorted(lower_counts.items())),
        "middle_image_size": len(lower_counts),
        "middle_image_equals_upper_system": set(lower_counts) == reference,
        "upper_system_size": len(reference),
        "top_counts": top_counts,
        "top_K1_K2_K3": knot_test(top_counts),
        "crossing_triple_counts": crossing_counts,
        "crossing_triples_K1_K2_K3": [knot_test(image) for image in crossing_counts],
        "within_group_counts": within_counts,
        "states_admitted_by_single_deletion": single_failure_counts,
        "deletion_counts": projection_counts,
    }
    if sixteen:
        result["held_middle_image_size"] = len({word % 64 for word in lower_counts})
        result["allowed_assignments_to_held_distinctions"] = result["allowed_states"] // 512
    if sixteen or name == "24":
        result["cover_layout"] = cover_layout(laws, crossings)
    if suffix_limit is None:
        result["locality_comparisons"] = 12 * len(laws)
        result["locality_comparisons_without_a_witness"] = locality_failures(laws, groups)
    return result


def read_json(path):
    return json.loads(path.read_text())


def compare_fields(expected, saved):
    return {
        "fields_compared": len(expected),
        "differences": sorted(key for key, value in expected.items() if saved.get(key) != value),
    }


def compare_layout(name, result, saved):
    return compare_fields({
        "layout": name,
        "middle words": result["held_middle_image_size"],
        "middle = upper laws allow": result["middle_image_equals_upper_system"],
        "top exactly unequal": set(result["top_counts"]) == SIX_WORDS,
        "each crossing triple exactly unequal": all(set(c) == SIX_WORDS for c in result["crossing_triple_counts"]),
        "every law needed": all(any(pair) for pair in result["deletion_counts"]["top_equal"]),
        "laws": [list(law) for law in target(name)],
    }, saved)


def compare_three(result, saved):
    counts = {
        key: [{"0": zero, "7": one} for zero, one in pairs]
        for key, pairs in result["deletion_counts"].items()
    }
    # The source encodes the A reading in bit 0. The recount spells A first.
    images = {
        key: [sorted(int(word[::-1], 2) for word in image) for image in result[key]]
        for key in ("crossing_triple_counts", "within_group_counts")
    }
    return compare_fields({
        "raw_assignments_accounted_for": result["raw_assignments_accounted_for"],
        "allowed_states": result["allowed_states"],
        "laws": [list(law) for law in target("27")],
        "holder_counts": {str(h): n for h, n in result["holder_counts"].items()},
        "shared_raw_pairs": result["pairs_of_distinctions_repeated"],
        "lower_image_size": result["middle_image_size"],
        "upper_image_size": result["upper_system_size"],
        "lower_image_equals_upper": result["middle_image_equals_upper_system"],
        "crossing_triple_images": images["crossing_triple_counts"],
        "reading_block_images": images["within_group_counts"],
        "top_counts": {str(int(word[::-1], 2)): n for word, n in result["top_counts"].items()},
        "top_equal_counts_by_deleted_law": counts["top_equal"],
        "own_upper_equal_counts_by_deleted_law": counts["own_crossing_equal"],
        "equal_at_top_and_own_upper_by_deleted_law": counts["top_and_own_crossing_equal"],
        "locality_comparisons": result["locality_comparisons"],
    }, saved)


def compare_two_stack(name, result, variant, saved):
    counts = result["deletion_counts"]
    return compare_fields({
        "variant": variant,
        "knots": [list(law) for law in target(name)],
        "holders": sorted(result["holder_counts"]),
        "allowed states": result["allowed_states"],
        "nine majorities: words": result["middle_image_size"],
        "upper laws allow": result["upper_system_size"],
        "image equals the upper system": result["middle_image_equals_upper_system"],
        "each upper triple exactly not-all-equal": [set(c) == SIX_WORDS for c in result["crossing_triple_counts"]],
        "top words": sorted(int(word, 2) for word in result["top_counts"]),
        "top exactly not-all-equal": set(result["top_counts"]) == SIX_WORDS,
        "each law needed for the top": [any(pair) for pair in counts["top_equal"]],
        "every law needed for the top": all(any(pair) for pair in counts["top_equal"]),
        "each law needed for its own upper triple": [any(pair) for pair in counts["own_crossing_equal"]],
        "every law needed for its own triple": all(any(pair) for pair in counts["own_crossing_equal"]),
        "readings read at a single knot": result["locality_comparisons_without_a_witness"],
    }, saved)


def compare_deletion_counts(name, result, saved):
    comparisons = []
    for i, row in enumerate(saved["single_raw_law_deletions"]):
        own = tuple(d // 3 for d in row["law"])
        index = CROSSING_9.index(own)
        comparisons.append(compare_fields({
            "law": list(target(name)[i]),
            "additional_states_after_deletion": result["states_admitted_by_single_deletion"][i],
            "top_000_and_111": result["deletion_counts"]["top_equal"][i],
        }, row))
        comparisons.append(compare_fields({str(index): result["deletion_counts"]["own_crossing_equal"][i]}, {
            str(index): row["each_upper_law_000_and_111"][index],
        }))
    majority_counts = {str(word): count for word, count in result["middle_word_counts"].items()}
    comparisons.append(compare_fields({"majority_word_counts": majority_counts}, saved))
    return {
        "fields_compared": sum(row["fields_compared"] for row in comparisons),
        "differences": [row["differences"] for row in comparisons if row["differences"]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=TARGETS)
    parser.add_argument("--suffix-limit", type=int, help="Use a prefix of the suffix assignments for timing.")
    args = parser.parse_args()
    if args.suffix_limit is not None and args.suffix_limit <= 0:
        parser.error("--suffix-limit must be positive")
    selected = (args.target,) if args.target else TARGETS
    checked = {name: recount(name, args.suffix_limit) for name in selected}
    if args.suffix_limit is None:
        binding_rows = read_json(STUDY / "out/binding16.json")
        assert len(binding_rows) == len(LAYOUTS) and {item["layout"] for item in binding_rows} == set(LAYOUTS)
        binding_rows = {item["layout"]: item for item in binding_rows}
        prior_deletion_counts = read_json(TWO_STACK / "referee-R1/carriers_counts.json")
        for name, result in checked.items():
            if name in LAYOUTS:
                result["record_comparison"] = compare_layout(name, result, binding_rows[name])
            elif name == "27":
                result["record_comparison"] = compare_three(result, read_json(TWO_STACK / "referee-R1/three_carrier.json"))
            else:
                variant = "four" if name == "24" else "six"
                result["record_comparison"] = compare_two_stack(
                    name, result, variant, read_json(TWO_STACK / f"out/{variant}.json"),
                )
                result["prior_deletion_counts_comparison"] = compare_deletion_counts(
                    name, result, prior_deletion_counts[variant],
                )
    document = {"equal_word_order": ["000", "111"], "targets": checked}
    print(json.dumps(document, indent=1))


if __name__ == "__main__":
    main()
