"""Recount the partition by directly matching the five lists of raw laws."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
from struct import Struct


HERE = Path(__file__).resolve().parent
TRIPLES = ((0, 3, 6), (0, 4, 7), (1, 3, 7), (2, 4, 6), (0, 5, 8))
NINE = tuple(range(9))
THREE = tuple(range(3))
FIVE = tuple(range(5))
PERMS = tuple(permutations(THREE))
RAW = tuple(product(THREE, repeat=3))
POSITION = {item: 1 << i for i, item in enumerate(RAW)}
ROW = Struct("<5I")
ROW_INDEX = Struct("<I")
CLASS_INFO = Struct("<3I")
THROUGH = tuple(tuple((t, triple.index(b)) for t, triple in enumerate(TRIPLES) if b in triple)
                for b in NINE)


def actions_from_incidences():
    through = tuple(tuple(t for t, _ in incident) for incident in THROUGH)
    signatures = {(b // 3, through[b]): b for b in NINE}
    assert len(signatures) == len(NINE)
    actions = []
    for triple_map in permutations(FIVE):
        for group_map in PERMS:
            moved = tuple((group_map[b // 3], tuple(sorted(triple_map[t] for t in through[b])))
                          for b in NINE)
            if set(moved) != set(signatures):
                continue
            blocks = tuple(signatures[key] for key in moved)
            place_orders = tuple(tuple(sorted(THREE, key=lambda a: blocks[triple[a]]))
                                 for triple in TRIPLES)
            assert all(tuple(blocks[triple[a]] for a in places) == TRIPLES[triple_map[t]]
                       for t, (triple, places) in enumerate(zip(TRIPLES, place_orders)))
            actions.append((blocks, triple_map, place_orders))
    return tuple(actions)


@cache
def laws(cover):
    return tuple(item for i, item in enumerate(RAW) if cover & (1 << i))


@cache
def reindex(cover, order):
    return sum(POSITION[tuple(law[a] for a in order)] for law in laws(cover))


def apply_action(row, action):
    _, triple_map, places = action
    carried = [0] * len(FIVE)
    for mask, destination, order in zip(row, triple_map, places):
        carried[destination] = reindex(mask, order)
    return tuple(carried)


@cache
def cover_transports(source):
    """For one cover, tabulate the full assignment to its three block maps."""
    movements = defaultdict(list)
    for perm_ids in product(range(len(PERMS)), repeat=3):
        a, b, c = (PERMS[i] for i in perm_ids)
        destination = sum(POSITION[a[i], b[j], c[k]] for i, j, k in laws(source))
        movements[destination].append(perm_ids)
    return movements


@cache
def local_profile(mask):
    return min(cover_transports(mask)), tuple(tuple(sum(t[place] == m for t in laws(mask)) for m in THREE)
                                               for place in THREE)


def possible_frames(row, actions):
    """A candidate invariant filters comparisons; raw-law matches decide equality."""
    best_profile = None
    conditioned = []
    for action in actions:
        moved = apply_action(row, action)
        profiles = tuple(local_profile(mask) for mask in moved)
        local = tuple(key for key, _ in profiles)
        if best_profile is not None and local > best_profile[0]:
            continue
        colored = tuple(tuple(sorted(zip(*(profiles[t][1][a] for t, a in incident))))
                        for incident in THROUGH)
        candidate = (local, colored)
        if best_profile is None or candidate < best_profile:
            best_profile = candidate
            conditioned.clear()
        if candidate == best_profile:
            conditioned.append(moved)
    return best_profile, conditioned


def compatible_map_count(source, target, *, all_maps):
    # Match each cover as a raw law list and require shared blocks to agree on
    # which member permutation was used. Every block occurs in some cover.
    alternatives = []
    for triple, old, new in zip(TRIPLES, source, target):
        choices = cover_transports(old).get(new)
        if not choices:
            return 0
        alternatives.append((triple, choices))
    alternatives.sort(key=lambda pair: len(pair[1]))
    held = [-1] * 9

    def count(i):
        if i == len(alternatives):
            return 1
        (a, b, c), choices = alternatives[i]
        was_a, was_b, was_c = held[a], held[b], held[c]
        total = 0
        for pa, pb, pc in choices:
            if (was_a not in (-1, pa) or was_b not in (-1, pb) or was_c not in (-1, pc)):
                continue
            held[a], held[b], held[c] = pa, pb, pc
            total += count(i + 1)
            if total and not all_maps:
                return total
        held[a], held[b], held[c] = was_a, was_b, was_c
        return total

    return count(0)


@dataclass
class Representative:
    first: int
    oriented: tuple[int, ...]
    stabilizer: int
    multiplicity: int = 1


def run(data, limit):
    actions = actions_from_incidences()
    assert len(actions) == 4
    variants = defaultdict(list)
    row_classes = sha256()
    seen_count = 0
    candidate_comparisons = 0
    for i, row in enumerate(ROW.iter_unpack(data)):
        if limit is not None and i >= limit:
            break
        key, frames = possible_frames(row, actions)
        for known in variants[key]:
            candidate_comparisons += 1
            if any(compatible_map_count(moved, known.oriented, all_maps=False) for moved in set(frames)):
                known.multiplicity += 1
                first = known.first
                break
        else:
            first = i
            oriented = frames[0]
            count = sum(compatible_map_count(moved, oriented, all_maps=True) for moved in frames)
            assert count > 0
            variants[key].append(Representative(first, oriented, count))
        row_classes.update(ROW_INDEX.pack(first))
        seen_count += 1

    class_info = sorted((k.first, k.multiplicity, k.stabilizer) for known in variants.values() for k in known)
    stabs = Counter(stab for _, _, stab in class_info)
    return {
        "source_sha256": sha256(data).hexdigest(),
        "source_rows_checked": seen_count,
        "source_prefix_limit": limit,
        "middle_block_automorphisms": [blocks for blocks, _, _ in actions],
        "invariant_buckets": len(variants),
        "distinct_carriers": len(class_info),
        "candidate_comparisons": candidate_comparisons,
        "classes_by_stabilizer_size": dict(sorted(stabs.items())),
        "ordered_row_class_first_index_sha256": row_classes.hexdigest(),
        "class_first_index_row_count_stabilizer_sha256": sha256(
            b"".join(CLASS_INFO.pack(*info) for info in class_info)).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "enumerate_rows.bin")
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.input.read_bytes(), args.limit)
    expected = json.loads(args.expected.read_text())
    fields = ("source_sha256", "source_rows_checked", "source_prefix_limit",
              "ordered_row_class_first_index_sha256", "class_first_index_row_count_stabilizer_sha256")
    assert all(result[key] == expected[key] for key in fields)
    assert sorted(map(list, result["middle_block_automorphisms"])) == sorted(expected["middle_block_automorphisms"])
    result["agrees_with"] = args.expected.name
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(f'{result["source_rows_checked"]} rows; {result["distinct_carriers"]} classes; '
          'row partition and stabilizers agree')


if __name__ == "__main__":
    main()
