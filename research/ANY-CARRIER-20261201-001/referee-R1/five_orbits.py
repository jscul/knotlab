"""Count classes of four middle triples, with one minimal cover per triple.

Inputs are the declared not-all-equal law and the three-by-three block
reading. The four middle triples are the even-parity member of the single
size-four class. This program reconstructs both local cover families and all
admitted relabellings from these definitions.
"""

import argparse
import json
import resource
from collections import Counter
from functools import reduce
from itertools import combinations, permutations, product
from operator import or_
from pathlib import Path
from time import perf_counter


PERMUTATIONS = tuple(permutations(range(3)))
LOCAL_LAWS = tuple(product(range(3), repeat=3))
LAW_INDEX = {law: i for i, law in enumerate(LOCAL_LAWS)}
MIDDLE_TRIPLES = ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))
IDENTITY_BLOCKS = tuple(range(6))


def cover_families():
    # Each block state is one three-bit integer. A forbidden top word has
    # three equal majorities. Read all such raw states, including complements.
    equal_readings = [
        states for states in product(range(8), repeat=3)
        if len({state.bit_count() >= 2 for state in states}) == 1
    ]
    all_states = (1 << len(equal_readings)) - 1
    failures = [
        sum(1 << i for i, states in enumerate(equal_readings)
            if len({(state >> member) & 1 for state, member in zip(states, law)}) == 1)
        for law in LOCAL_LAWS
    ]
    families = []
    for size in (4, 5):
        covers = []
        for cover in combinations(range(len(LOCAL_LAWS)), size):
            masks = [failures[law] for law in cover]
            if reduce(or_, masks) != all_states:
                continue
            if any(reduce(or_, masks[:i] + masks[i + 1:]) == all_states for i in range(size)):
                continue
            covers.append(cover)
        families.append(tuple(covers))
    return tuple(families), len(equal_readings)


def local_relabelling(destination_places, member_map):
    law_map = []
    for law in LOCAL_LAWS:
        image = [0, 0, 0]
        for source, destination in enumerate(destination_places):
            image[destination] = member_map[source][law[source]]
        law_map.append(LAW_INDEX[tuple(image)])
    return law_map


def local_fixed_counts(families):
    counts = {}
    first_cover_images = [set() for _ in families]
    expected_middle_cover = tuple(
        sorted(LAW_INDEX[tuple(block % 2 for block in triple)] for triple in MIDDLE_TRIPLES)
    )
    assert expected_middle_cover in families[0]
    for places in PERMUTATIONS:
        for member_map in product(range(6), repeat=3):
            law_map = local_relabelling(places, tuple(PERMUTATIONS[i] for i in member_map))
            fixed = []
            for covers, images in zip(families, first_cover_images):
                transformed = [tuple(sorted(law_map[law] for law in cover)) for cover in covers]
                fixed.append(sum(source == image for source, image in zip(covers, transformed)))
                images.add(transformed[0])
            counts[places, member_map] = tuple(fixed)
    assert all(images == set(covers) for images, covers in zip(first_cover_images, families))
    return counts


def middle_relabellings():
    # Each upper group has two used blocks (0 and 1 in that group) and one
    # unused block. A relabelling that preserves the middle triples fixes the
    # unused index within its source and destination groups.
    relabellings = {}
    for groups in PERMUTATIONS:
        for exchanges in product(range(2), repeat=3):
            block_map = tuple(2 * groups[group] + (slot ^ exchanges[group])
                              for group in range(3) for slot in range(2))
            images = tuple(tuple(sorted(block_map[b] for b in triple)) for triple in MIDDLE_TRIPLES)
            if set(images) == set(MIDDLE_TRIPLES):
                relabellings[block_map] = tuple(MIDDLE_TRIPLES.index(image) for image in images)
    assert set(relabellings.values()) == set(permutations(range(4)))
    assert len(relabellings) == 24
    return relabellings


COMPOSITION = tuple(
    tuple(PERMUTATIONS.index(tuple(following[place] for place in current))
          for current in PERMUTATIONS)
    for following in PERMUTATIONS
)


def middle_cycles(block_map, triple_map):
    visited = set()
    for start, triple in enumerate(MIDDLE_TRIPLES):
        if start in visited:
            continue
        position = start
        length = 0
        while position not in visited:
            visited.add(position)
            position = triple_map[position]
            length += 1
        assert position == start

        block_paths = []
        destination_places = []
        for source in triple:
            block = source
            path = []
            for _ in range(length):
                path.append(block)
                block = block_map[block]
            block_paths.append(tuple(path))
            destination_places.append(triple.index(block))
        yield length, tuple(destination_places), tuple(block_paths)


def fixed_carrier_sum(block_map, triple_map, fixed_covers):
    # On a cycle of middle triples the cover at the first triple determines
    # all the others. The composition after one lap must fix that cover.
    cycles = tuple(middle_cycles(block_map, triple_map))
    sum_four = sum_five = 0
    for member_map in product(range(6), repeat=6):
        fixed_four = fixed_five = 1
        for _, places, paths in cycles:
            composed = []
            for path in paths:
                permutation = member_map[path[0]]
                for block in path[1:]:
                    permutation = COMPOSITION[member_map[block]][permutation]
                composed.append(permutation)
            local_four, local_five = fixed_covers[places, tuple(composed)]
            fixed_four *= local_four
            fixed_five *= local_five
            if not (fixed_four or fixed_five):
                break
        sum_four += fixed_four
        sum_five += fixed_five
    cycle_type = "+".join(map(str, sorted(length for length, *_ in cycles)))
    return cycle_type, sum_four, sum_five


def exact_average(fixed_sum, group_order):
    quotient, remainder = divmod(fixed_sum, group_order)
    assert remainder == 0
    return quotient


def count_classes(block_limit):
    start = perf_counter()
    families, equal_states = cover_families()
    fixed_covers = local_fixed_counts(families)
    relabellings = middle_relabellings()
    member_group_order = 6**6
    group_order = len(relabellings) * member_group_order
    prepared = perf_counter()

    rows = []
    for block_map, triple_map in list(relabellings.items())[:block_limit]:
        cycle_type, sum_four, sum_five = fixed_carrier_sum(block_map, triple_map, fixed_covers)
        rows.append({"triple_permutation": triple_map, "cycle_type": cycle_type,
                     "four_law_fixed_sum": sum_four, "five_law_fixed_sum": sum_five})
    assert next(iter(relabellings)) == IDENTITY_BLOCKS

    identity_row = rows[0]
    member_only_four = exact_average(identity_row["four_law_fixed_sum"], member_group_order)
    member_only_five = exact_average(identity_row["five_law_fixed_sum"], member_group_order)
    # Independent four-law check. After normalizing the member pairs, the
    # blocks with coincident pairs link the two incident cover parities. One
    # parity bit remains per connected component. Count by assigning the
    # four positions two values and choosing links only between equal values.
    four_law_member_control = sum(
        2**sum(values[a] == values[b] for a, b in combinations(range(4), 2))
        for values in product(range(2), repeat=4)
    )
    assert member_only_four == four_law_member_control == 216
    result = {
        "weighting": "One count per class under the stated relabellings, before growth pruning.",
        "middle_triples": MIDDLE_TRIPLES,
        "equal_reading_raw_states": equal_states,
        "local_cover_counts": {"four_law": len(families[0]), "five_law": len(families[1])},
        "local_cover_classes_per_size": 1,
        "five_law_labelled_choices_on_fixed_middle": len(families[1])**4,
        "member_group_order": member_group_order,
        "middle_group_order": len(relabellings),
        "full_group_order": group_order,
        "middle_relabellings_read": len(rows),
        "group_elements_read": len(rows) * member_group_order,
        "four_law_member_only_classes": member_only_four,
        "five_law_member_only_classes": member_only_five,
        "rows": rows,
    }
    if len(rows) == len(relabellings):
        assert Counter(row["cycle_type"] for row in rows) == {
            "1+1+1+1": 1, "1+1+2": 6, "2+2": 3, "1+3": 8, "4": 6,
        }
        for size in ("four_law", "five_law"):
            totals = Counter()
            for row in rows:
                totals[row["cycle_type"]] += row[f"{size}_fixed_sum"]
            result[f"{size}_fixed_sums_by_cycle_type"] = dict(totals)
            result[f"{size}_full_relabelling_classes"] = exact_average(sum(totals.values()), group_order)
        # Four-law components up to permuting the middle triples. Each
        # connected component has its own parity bit. Grouped by component
        # sizes 1+1+1+1, 1+1+2, 2+2, 1+3, and 4, respectively.
        assert result["four_law_full_relabelling_classes"] == 5 + 6 + 3 + 8 + 12 == 34

    result["preparation_seconds"] = round(prepared - start, 6)
    result["count_seconds"] = round(perf_counter() - prepared, 6)
    result["peak_rss_kib_linux"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--block-limit", type=int, choices=range(1, 25), default=24)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = count_classes(args.block_limit)
    if args.output is not None:
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
