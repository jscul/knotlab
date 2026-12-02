"""Recount minimal direct covers and middle bindings from Boolean states.

The same state table applies to a raw cover and a middle binding. At the
middle layer the nine Boolean inputs are free block readings. At the first
layer they are raw distinctions. A crossing law picks one input per group.
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import resource
from time import perf_counter


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
PREDECESSOR = STUDY.parent / "ANY-CARRIER-20261201-001"
PLACEMENTS = tuple(product(range(3), repeat=3))
INDEX = {placement: index for index, placement in enumerate(PLACEMENTS)}
IDENTITY = tuple(range(3))
PERMUTATIONS = tuple(permutations(IDENTITY))
MIDDLE = {
    "t1": (0, 3, 6),
    "t2": (0, 4, 7),
    "t4": (1, 3, 7),
    "t5": (2, 4, 6),
    "t3": (0, 5, 8),
}


def positions(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def mask_of(placements):
    result = 0
    for placement in placements:
        result |= 1 << INDEX[tuple(placement)]
    return result


def incidence():
    """Read both equal-majority words among all 512 states of three blocks."""
    equal_words = Counter()
    unequal_constant_words = set()
    requirement_masks = set()
    for state in product(range(8), repeat=3):
        readings = tuple(int(block.bit_count() >= 2) for block in state)
        equal = readings[0] == readings[1] == readings[2]
        constant = all(block in (0, 7) for block in state)
        if not (equal or constant):
            continue
        excluded_by = []
        for placement in PLACEMENTS:
            a, b, c = ((block >> member) & 1 for block, member in zip(state, placement))
            if a == b == c:
                excluded_by.append(placement)
        if equal:
            equal_words[readings] += 1
            requirement_masks.add(mask_of(excluded_by))
        elif not excluded_by:
            unequal_constant_words.add(readings)

    # A state excludable by a subset of another state's laws suffices for both.
    requirements = []
    for mask in sorted(requirement_masks, key=lambda mask: (mask.bit_count(), mask)):
        if all(mask & smaller != smaller for smaller in requirements):
            requirements.append(mask)
    return requirements, requirement_masks, equal_words, unequal_constant_words


def enumerate_minimal(requirements, first_choices):
    """Partition by the first selected law excluding an uncovered state.

    Each retained law needs a state excluded by it alone. Adding laws can
    only remove such states. A complete binding's strict supersets cannot
    be minimal. No cardinality condition limits the recursion.
    """
    effects = [0] * len(PLACEMENTS)
    for state, requirement in enumerate(requirements):
        for law in positions(requirement):
            effects[law] |= 1 << state

    def visit(chosen, available, uncovered, private):
        if not uncovered:
            yield chosen
            return

        options = 0
        fewest = len(PLACEMENTS) + 1
        for state in positions(uncovered):
            possible = requirements[state] & available
            count = possible.bit_count()
            if count < fewest:
                options, fewest = possible, count
                if count == 0:
                    return

        for branch, law in enumerate(positions(options)):
            if not chosen and first_choices is not None and branch >= first_choices:
                break
            bit = 1 << law
            available ^= bit
            excluded = effects[law]
            remaining_private = tuple(states & ~excluded for states in private)
            if all(remaining_private):
                yield from visit(
                    chosen | bit,
                    available,
                    uncovered & ~excluded,
                    (*remaining_private, uncovered & excluded),
                )

    return list(visit(0, (1 << len(PLACEMENTS)) - 1, (1 << len(requirements)) - 1, ()))


def holding_vectors(mask):
    laws = tuple(PLACEMENTS[i] for i in positions(mask))
    return tuple(tuple(sum(law[group] == member for law in laws) for member in IDENTITY)
                 for group in IDENTITY)


def relabellings(group_orders, free):
    member_orders = tuple(PERMUTATIONS if group in free else (IDENTITY,) for group in IDENTITY)
    for group_order in group_orders:
        for member_order in product(*member_orders):
            yield tuple(
                1 << INDEX[tuple(member_order[group][law[group_order[group]]] for group in IDENTITY)]
                for law in PLACEMENTS
            )


def classes(covers, mappings):
    unassigned = covers.copy()
    output = []
    while unassigned:
        labelled = tuple(positions(unassigned.pop()))
        images = {sum(mapping[law] for law in labelled) for mapping in mappings}
        representative = min(tuple(positions(image)) for image in images)
        if any(image not in covers for image in images):
            raise ValueError("A relabelling lost a minimal cover")
        unassigned.difference_update(images)
        output.append((representative, len(images)))
    return output


def four_law_parity_covers():
    covers = set()
    for omitted in PLACEMENTS:
        pairs = tuple(tuple(member for member in IDENTITY if member != skip) for skip in omitted)
        for parity in (0, 1):
            covers.add(mask_of(tuple(pair[bit] for pair, bit in zip(pairs, bits))
                               for bits in product((0, 1), repeat=3) if sum(bits) % 2 == parity))
    return covers


def admits_chronology(indices):
    """Remove together all laws currently permitted by the chronology test."""
    remaining = [PLACEMENTS[law] for law in indices]
    while remaining:
        holders = Counter(pair for law in remaining for pair in enumerate(law))
        held_back = [law for law in remaining if sum(holders[pair] >= 3 for pair in enumerate(law)) > 1]
        if len(held_back) == len(remaining):
            return False
        remaining = held_back
    return True


def compare_records(covers, cover_classes, requirements):
    recorded_bytes = (STUDY / "out/covers.json").read_bytes()
    recorded_covers = json.loads(recorded_bytes)["sets"]
    prior = json.loads((PREDECESSOR / "out/minimal.json").read_text())
    prior_classes = {
        tuple(positions(mask_of(row["representative"]))): row["members"] for row in prior["classes"]
    }
    sizes = [list(pair) for pair in sorted(Counter(cover.bit_count() for cover in covers).items())]
    crosscheck = json.loads((PREDECESSOR / "out/minimal_crosscheck.json").read_text())
    prior_referee = json.loads((PREDECESSOR / "referee-R1/minimal_audit.json").read_text())
    digest = sha256(b"".join(mask.to_bytes(4, "little") for mask in sorted(covers))).hexdigest()
    return {
        "recorded_masks": len(recorded_covers),
        "recorded_unique_masks": len(set(recorded_covers)),
        "recorded_mask_file_sha256": sha256(recorded_bytes).hexdigest(),
        "recorded_only": sorted(set(recorded_covers) - covers),
        "recount_only": sorted(covers - set(recorded_covers)),
        "recount_sorted_little_endian_uint32_masks_sha256": digest,
        "prior_referee_mask_digest_equal": prior_referee["labelled_sets_sorted_little_endian_uint32_masks_sha256"] == digest,
        "prior_size_counts_equal": prior["by_size"] == sizes,
        "prior_class_representatives_and_sizes_equal": prior_classes == dict(cover_classes),
        "prior_solver_size_counts_equal": crosscheck["by_size"] == sizes,
        "recount_covers_all_equal_words": all(all(mask & row for row in requirements) for mask in covers),
        "recount_has_private_word_per_law": all(
            {mask & row for row in requirements if (mask & row).bit_count() == 1}
            == {1 << law for law in positions(mask)}
            for mask in covers
        ),
    }


def recorded_survivors(covers, options):
    data = json.loads((STUDY / "out/dfs5.json").read_text())
    touched = set()
    stats = []
    for label, triple in MIDDLE.items():
        fresh = len(set(triple) - touched)
        stats.append({"triple": triple, "free_blocks": fresh, "recount": options[fresh],
                      "recorded": data["stats"][f"options {label}"]})
        touched.update(triple)

    checked = 0
    sizes = Counter()
    for survivor in data["survivor_list"]:
        for label, triple in MIDDLE.items():
            laws = survivor[label]
            if any(tuple(member // 3 for member in law) != triple for law in laws):
                raise ValueError("A recorded law is on the wrong middle triple")
            mask = mask_of(tuple(member % 3 for member in law) for law in laws)
            if mask not in covers or mask.bit_count() != len(laws):
                raise ValueError("A recorded direct cover is missing or repeats a law")
            checked += 1
        sizes[tuple(sorted(len(laws) for laws in survivor.values()))] += 1
    return {"cover_choices": stats, "stored_carriers": len(data["survivor_list"]),
            "verified_cover_occurrences": checked,
            "cover_sizes_in_stored_carriers": [
                {"cover_sizes": signature, "rows": count} for signature, count in sorted(sizes.items())
            ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="Time only the first initial branch")
    args = parser.parse_args()
    start = perf_counter()
    requirements, raw_requirements, equal_words, unequal_words = incidence()
    masks = enumerate_minimal(requirements, 1 if args.pilot else None)
    timing = round(perf_counter() - start, 6)
    if args.pilot:
        print(json.dumps({"first_branch_covers": len(masks), "initial_branches": requirements[0].bit_count(),
                          "seconds": timing, "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
        return

    covers = set(masks)
    full_group = list(relabellings(PERMUTATIONS, IDENTITY))
    cover_classes = classes(covers, full_group)
    chronology_counts = Counter()
    for representative, count in cover_classes:
        if admits_chronology(representative):
            chronology_counts[len(representative)] += count
    options = {free: len(classes(covers, list(relabellings((IDENTITY,), range(free)))))
               for free in range(1, 4)}
    profiles = Counter(tuple(sorted(tuple(sorted(vector)) for vector in holding_vectors(mask))) for mask in covers)
    middle_mask = mask_of(tuple(block % 3 for block in triple) for triple in MIDDLE.values())
    middle_images = {sum(mapping[law] for law in positions(middle_mask)) for mapping in full_group}
    five_law = {mask for mask in covers if mask.bit_count() == len(MIDDLE)}
    result = {
        "equal_reading_state_counts": {"".join(map(str, word)): n for word, n in sorted(equal_words.items())},
        "unequal_readings_with_constant_block_states": sorted(unequal_words),
        "distinct_exclusion_requirements": len(raw_requirements),
        "requirements_after_subsumption": len(requirements),
        "minimal_cover_count": len(covers),
        "duplicate_search_outputs": len(masks) - len(covers),
        "counts_by_size": dict(sorted(Counter(mask.bit_count() for mask in covers).items())),
        "classes_by_size": dict(sorted(Counter(len(row) for row, _ in cover_classes).items())),
        "four_law_covers_equal_parity_family": {mask for mask in covers if mask.bit_count() == 4}
        == four_law_parity_covers(),
        "largest_minimal_cover_size": max(mask.bit_count() for mask in covers),
        "individual_covers_passing_chronology_by_size": {
            size: chronology_counts[size] for size in sorted({len(representative) for representative, _ in cover_classes})
        },
        "holding_profiles": [
            {"laws": sum(profile[0]), "sorted_block_vectors": profile, "labelled_covers": count}
            for profile, count in sorted(profiles.items(), key=lambda entry: (sum(entry[0][0]), entry[0]))
        ],
        "five_triple_middle": {
            "representative": list(MIDDLE.values()),
            "labelled_sets": len(five_law),
            "relabelling_group_order": len(full_group),
            "distinct_images": len(middle_images),
            "relabellings_fixing_representative": sum(
                sum(mapping[law] for law in positions(middle_mask)) == middle_mask for mapping in full_group
            ),
            "images_equal_all_five_law_masks": middle_images == five_law,
            "middle_block_degrees": dict(sorted(Counter(block for triple in MIDDLE.values() for block in triple).items())),
        },
        "record_comparison": compare_records(covers, cover_classes, raw_requirements),
        "recorded_survivor_checks": recorded_survivors(covers, options),
        "uncapped_search_seconds": timing,
        "total_seconds": round(perf_counter() - start, 6),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    (HERE / "cover_counts.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"counts_by_size": result["counts_by_size"], "classes_by_size": result["classes_by_size"],
                      "uncapped_search_seconds": timing, "total_seconds": result["total_seconds"]}))


if __name__ == "__main__":
    main()
