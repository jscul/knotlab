"""Regenerate and read the seed-1 W_shrink prefix for two P6 copies sharing blocks."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import random
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from readings import PATTERNS, Stage, block_triple, gate, split, tensor_stage


HERE = Path(__file__).resolve().parent
COVER = PATTERNS["P6"]
INDEX_PAIR = (0, 3)
SEED = 1
LOCAL_CROSSINGS = ((0, 1, 2), (0, 1, 3))
SELECTED_CROSSINGS = tuple(COVER[i] for i in INDEX_PAIR)
STAGE_DISTINCTIONS = tuple(3 * block + offset
                           for block in (*SELECTED_CROSSINGS[0], SELECTED_CROSSINGS[1][2])
                           for offset in range(3))
CANDIDATES = tuple(knot for start in (6, 9)
                   for knot in product(range(3), range(3, 6), range(start, start + 3)))
LOCAL_DISTINCTIONS = 12
STATE_COUNT = 1 << LOCAL_DISTINCTIONS
UNIVERSE = (1 << STATE_COUNT) - 1


def truth_masks():
    true = tuple(sum(1 << state for state in range(STATE_COUNT) if state & (1 << index))
                 for index in range(LOCAL_DISTINCTIONS))
    mixed = tuple(UNIVERSE ^ ((true[a] & true[b] & true[c]) |
                             (UNIVERSE ^ (true[a] | true[b] | true[c])))
                  for a, b, c in CANDIDATES)
    zero = tuple(sum(1 << state for state in range(STATE_COUNT)
                     if ((state >> (3 * block)) & 7).bit_count() < 2)
                 for block in range(4))
    domains = tuple(zero[a] & zero[b] & zero[c] for a, b, c in LOCAL_CROSSINGS)
    return mixed, domains


def extensions(indices, law_masks, domain):
    for index in indices:
        domain &= law_masks[index]
    return domain


def draw(rng, law_masks, crossing_domains):
    order = list(range(len(CANDIDATES)))
    rng.shuffle(order)
    kept = set(order)
    # For each crossing, the all-one case is the complement of the all-zero case.
    equal_domain = crossing_domains[0] | crossing_domains[1]
    assert not extensions(kept, law_masks, equal_domain)
    for index in order:
        trial = kept - {index}
        if not extensions(trial, law_masks, equal_domain):
            kept = trial

    needs = [tuple(i for i in sorted(kept) if extensions(kept - {i}, law_masks, domain))
             for domain in crossing_domains]
    assert set(needs[0]) | set(needs[1]) == kept
    return tuple(sorted(kept)), needs


def stage_with_pair(indices):
    first, second = SELECTED_CROSSINGS
    assert first[:2] == second[:2] and first[2] != second[2]
    replacement = {i: tuple(STAGE_DISTINCTIONS[x] for x in CANDIDATES[i]) for i in indices}
    untouched = tuple(knot for knot in tensor_stage(COVER, 2) if block_triple(knot) not in (first, second))
    assert all(a not in STAGE_DISTINCTIONS and b not in STAGE_DISTINCTIONS for a, b, _ in untouched)
    return (*untouched, *replacement.values()), replacement


def projection(allowed, shared_mask):
    words = set()
    while allowed:
        bit = allowed & -allowed
        words.add((bit.bit_length() - 1) & shared_mask)
        allowed ^= bit
    return words


def direct_copy_projection(knots, members, selected, law_masks, copy):
    """Read a resampled copy on the local states; outside pairs extend by private values."""
    held = {x for i in members for x in knots[i]}
    rest = {x for i, knot in enumerate(knots) if i not in members for x in knot}
    shared = held & rest
    shared_mask = sum(1 << i for i, x in enumerate(STAGE_DISTINCTIONS) if x in shared)
    own = {i for i in selected if (i >= 27) == bool(copy)}
    part_words = projection(extensions(own, law_masks, UNIVERSE), shared_mask)
    other_words = projection(extensions(set(selected) - own, law_masks, UNIVERSE), shared_mask)
    return {"shared": len(shared), "S states on I": len(part_words), "T states on I": len(other_words),
            "T does not reach S": part_words <= other_words, "S does not reach T": other_words <= part_words,
            "two-way": part_words == other_words}


def exception_witness(selected, law_masks, domain, copy, need):
    """A freed reading and a whole-pair extension agreeing on the copy's distinctions."""
    own = [i for i in selected if (i >= 27) == bool(copy)]
    held = {x for i in own for x in CANDIDATES[i]}
    held_mask = sum(1 << v for v in held)
    omitted = next(i for i in need if i not in own)
    unbound = extensions(set(selected) - {omitted}, law_masks, domain)
    freed_state = (unbound & -unbound).bit_length() - 1
    full = extensions(selected, law_masks, UNIVERSE)
    extended_state = next(state for state in range(STATE_COUNT)
                          if full & (1 << state) and state & held_mask == freed_state & held_mask)
    crossing_distinctions = {3 * block + offset for block in LOCAL_CROSSINGS[copy] for offset in range(3)}
    return {
        "crossing": SELECTED_CROSSINGS[copy],
        "omitted partner knot": [STAGE_DISTINCTIONS[v] for v in CANDIDATES[omitted]],
        "distinction order": STAGE_DISTINCTIONS,
        "distinctions absent from the copy": [STAGE_DISTINCTIONS[v] for v in sorted(crossing_distinctions - held)],
        "freed crossing state": [freed_state >> v & 1 for v in range(LOCAL_DISTINCTIONS)],
        "whole pair extension": [extended_state >> v & 1 for v in range(LOCAL_DISTINCTIONS)],
    }


def named_parts(knots):
    copy_indices = {index: tuple(i for i, knot in enumerate(knots) if block_triple(knot) == crossing)
                    for index, crossing in enumerate(COVER)}
    assert all(copy_indices.values())
    copy_pairs = tuple((a, b) for a, left in enumerate(COVER) for b, right in enumerate(COVER)
                       if a < b and left[:2] == right[:2])
    return {**{f"copy {index}": part for index, part in copy_indices.items()},
            **{f"pair {i}": (*copy_indices[a], *copy_indices[b]) for i, (a, b) in enumerate(copy_pairs)}}


def replay(limit):
    rng = random.Random(SEED)
    law_masks, crossing_domains = truth_masks()
    for index in range(limit):
        selected, local_needs = draw(rng, law_masks, crossing_domains)
        knots, replacement = stage_with_pair(selected)
        tied = [any((candidate >= 27) != bool(copy) for candidate in need)
                for copy, need in enumerate(local_needs)]
        with Stage(knots, 2, {1: COVER}) as stage:
            readings = stage.read()
        need_sets = {str(COVER.index(crossing)): None if members is None else [knots[i] for i in members]
                     for (_, crossing), members in readings["need sets"].items()}
        for copy_index, needs in zip(INDEX_PAIR, local_needs, strict=True):
            # The other two pairs can satisfy their own knots with their private blocks.
            assert set(need_sets[str(copy_index)]) == {replacement[i] for i in needs}
        parts = named_parts(knots)
        projections = {part: split(knots, members) for part, members in parts.items()}
        exceptions = {}
        for copy, copy_index in enumerate(INDEX_PAIR):
            name = f"copy {copy_index}"
            projection_direct = direct_copy_projection(knots, parts[name], selected, law_masks, copy)
            assert projection_direct == projections[name]
            if tied[copy] and projection_direct["T does not reach S"]:
                exceptions[name] = exception_witness(selected, law_masks, crossing_domains[copy], copy,
                                                     local_needs[copy])
        yield {
            "row": index,
            "pairs": [{"laws": len(selected), "tied": tied, "sample": [list(CANDIDATES[i]) for i in selected]}],
            "knots": len(knots),
            "top bound": readings["top bound"], "knots needed": readings["knots needed at the top"],
            "crossings bound": readings["crossings"][1]["bound"], "strict": readings["strict"],
            "faithful": gate(knots), "groups": readings["groups"], "stage": knots, "need sets": need_sets,
            "projections": projections, "free crossing and extension witnesses": exceptions,
        }


def sample_counts(rows):
    any_tied = [any(row["pairs"][0]["tied"]) for row in rows]
    return {
        "samples": len(rows),
        "strict": sum(row["strict"] for row in rows),
        "through the gate": sum(row["faithful"] for row in rows),
        "strict and through the gate": sum(row["strict"] and row["faithful"] for row in rows),
        "tied": sum(any_tied),
        "tied in both directions": sum(all(row["pairs"][0]["tied"]) for row in rows),
        "work groups": dict(sorted(Counter(len(row["groups"]) for row in rows).items())),
    }


def compare_archive(rebuilt, archive_rows, archive_splits):
    mismatches = []
    for row in rebuilt:
        archived = archive_rows[row["row"]]
        for key, value in archived.items():
            if row.get(key) != value:
                mismatches.append({"row": row["row"], "field": key, "replay": row.get(key), "archive": value})
    selected = [i for i, row in enumerate(archive_rows)
                if row["strict"] and row["faithful"] and any(row["pairs"][0]["tied"])][:5]
    comparisons = []
    for index, row in enumerate(selected):
        if row >= len(rebuilt):
            continue
        expected = archive_splits[f"tied sample {index}"]
        comparisons.append({"row": row, "splits": list(expected)})
        for split_name, value in expected.items():
            observed = rebuilt[row]["projections"][split_name]
            if observed != value:
                mismatches.append({"row": row, "split": split_name, "replay": observed, "archive": value})
    return comparisons, mismatches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=30, help="length of the regenerated prefix")
    parser.add_argument("--write", action="store_true", help="save the checked replay")
    args = parser.parse_args()
    if not 1 <= args.limit <= 200:
        parser.error("the archive holds rows 0 through 199")
    start = perf_counter()
    rebuilt = list(replay(args.limit))
    data = json.loads((HERE.parent / "out" / "pairtie_P6_0_3_1.json").read_text())
    archive_splits = json.loads((HERE.parent / "out" / "apart.json").read_text())["height 2"]
    assert data["pairs"] == [list(INDEX_PAIR)] and data["seed"] == SEED
    comparisons, mismatches = compare_archive(rebuilt, data["rows"], archive_splits)
    restricted = {f"copy {i}": sum(not row["projections"][f"copy {i}"]["T does not reach S"] for row in rebuilt)
                  for i in range(len(COVER))}
    two_way = {part: sum(row["projections"][part]["two-way"] for row in rebuilt)
               for part in rebuilt[0]["projections"]}
    summary = {
        "pattern": "P6", "first cover": COVER, "height": 2,
        "weighting": "W_shrink", "seed": SEED, "pair": INDEX_PAIR,
        "replayed": sample_counts(rebuilt), "archive recount": sample_counts(data["rows"]),
        "replayed from archive": {"first row": 0, "last row": args.limit - 1},
        "archive projection comparisons": comparisons,
        "copy restricted by rest counts": restricted, "two-way counts": two_way,
        "copy restricted in both members of resampled pair":
            sum(all(not row["projections"][f"copy {i}"]["T does not reach S"] for i in INDEX_PAIR)
                for row in rebuilt),
        "crossing needs the other copy while its own copy is unrestricted": [
            {"row": row["row"], "copy": i, "faithful": row["faithful"]}
            for row in rebuilt
            for i, needs_other in zip(INDEX_PAIR, row["pairs"][0]["tied"], strict=True)
            if needs_other and row["projections"][f"copy {i}"]["T does not reach S"]
        ],
        "mismatches": mismatches, "replay seconds": round(perf_counter() - start, 3),
        "resident KiB": getrusage(RUSAGE_SELF).ru_maxrss,
    }
    if args.write:
        (HERE / "perturb_pairtie_rows.json").write_text(json.dumps({"summary": summary, "rows": rebuilt}, indent=1) + "\n")
    print(json.dumps(summary, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
