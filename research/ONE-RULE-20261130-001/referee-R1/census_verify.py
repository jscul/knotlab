"""Recount opportunity denominators and verify every positive from raw states."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import resource
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
EXCLUDED_FROM_REPLAY = {"run", "without_witnessed_111", "seconds", "process_peak_kib"}


def relevant(record):
    if isinstance(record, dict):
        return {key: relevant(value) for key, value in record.items() if key not in EXCLUDED_FROM_REPLAY}
    if isinstance(record, list):
        return [relevant(item) for item in record]
    return record


def pair_extension_count(blocks, width):
    """Each disjoint unordered triple extends exactly three unordered pairs."""
    containing = [0] * width
    for index, block in enumerate(blocks):
        for name in block:
            containing[name] |= 1 << index
    universe = (1 << len(blocks)) - 1
    compatible = [universe ^ (containing[a] | containing[b] | containing[c]) for a, b, c in blocks]

    extensions = 0
    for i, choices in enumerate(compatible):
        remaining = choices >> (i + 1)
        while remaining:
            first = remaining & -remaining
            j = i + first.bit_length()
            extensions += (choices & compatible[j]).bit_count()
            remaining ^= first
    count, residue = divmod(extensions, 3)
    if residue:
        raise AssertionError("disjoint pair extensions did not count each triple three times")
    return count


def evaluate(state, block, rule):
    count = sum((state >> name) & 1 for name in block)
    return count >= 2 if rule == "majority" else count % 2 == 1


def code(positions, readings):
    result = np.zeros(len(readings[0]), dtype=np.uint32)
    for index, values in zip(positions, readings, strict=True):
        result |= values.astype(np.uint32) << index
    return result


def validate_stage(row):
    width = row["distinctions"]
    supports = [set(support) for support in row["supports"]]
    blocks = [block for block in combinations(range(width), 3)
              if all(not set(block) <= support for support in supports)]
    strict = [block for block in blocks if all(len(set(block) & support) <= 1 for support in supports)]
    eligible_count = pair_extension_count(blocks, width)
    strict_count = pair_extension_count(strict, width)

    state = np.arange(1 << width, dtype=np.uint32)
    failures = np.zeros(len(state), dtype=np.uint8)
    failure_index = np.zeros(len(state), dtype=np.uint8)
    for index, support in enumerate(supports):
        support_mask = sum(1 << name for name in support)
        seen = state & support_mask
        bad = (seen == 0) | (seen == support_mask)
        failures += bad
        failure_index[bad] = index
    allowed = state[failures == 0]
    one_failure = state[failures == 1]
    broken = failure_index[failures == 1]
    if len(allowed) != row["allowed_states"]:
        raise AssertionError("different allowed-state count")

    checked = Counter()
    for rule, result in row["readings"].items():
        counts = (len(blocks), len(strict), eligible_count, strict_count)
        keys = ("eligible_blocks", "strict_eligible_blocks", "eligible_disjoint_triples",
                "strict_eligible_disjoint_triples")
        if tuple(result[key] for key in keys) != counts or result["exact_locality_projections"] != 0:
            raise AssertionError(f"different locality or disjointness counts for {rule}")
        by_support = [code(range(len(support)), [(allowed >> name) & 1 for name in sorted(support)])
                      for support in supports] if result["bound_triples"] else []

        for triple in result["bound_triples"]:
            readings = triple["blocks"]
            positive = [evaluate(allowed, block, rule) for block in readings]
            if np.unique(code((2, 1, 0), positive)).tolist() != triple["words"] or triple["words"] != list(range(1, 7)):
                raise AssertionError("different allowed reading words")
            tested = [evaluate(one_failure, block, rule) for block in readings]
            equal = (tested[0] == tested[1]) & (tested[1] == tested[2])
            needed = np.unique(broken[equal]).tolist()
            if needed != triple["laws_needed"]:
                raise AssertionError("different laws needed")
            if any(law >= row["start_knots"] for law in needed) != triple["a_birth_needed"]:
                raise AssertionError("different start birth flag")
            if any(law >= row["before_round_knots"] for law in needed) != triple["a_current_round_birth_needed"]:
                raise AssertionError("different current-round birth flag")
            if (len({name for block in readings for name in block}) != 9 or
                    any(tuple(block) not in blocks for block in readings) or
                    all(tuple(block) in strict for block in readings) != triple["strict"]):
                raise AssertionError("different distinction or strict gate")
            for value in positive:
                for key in by_support:
                    # Locality means the projections of the output values are disjoint.
                    yes = np.bincount(key[value], minlength=1 + int(key.max()))
                    no = np.bincount(key[~value], minlength=len(yes))
                    if not np.any((yes != 0) & (no != 0)):
                        raise AssertionError("a reading is determined by one knot")
                    checked["single_knot_comparisons"] += 1
            checked[f"{rule}_bound_triples"] += 1
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--census", type=Path, required=True)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve().parent != HERE:
        parser.error("write the result beside this script")
    began = perf_counter()
    source = json.loads(args.census.read_text())
    replay = json.loads(args.replay.read_text()) if args.replay else None
    if replay and (replay["run"]["witness_seed"] == source["run"]["witness_seed"] or relevant(replay) != relevant(source)):
        raise AssertionError("different witness seed replay did not recover the exact census")

    checked = Counter()
    for row in source["stages"]:
        checked.update(validate_stage(row))
    report = {
        "stages_checked": len(source["stages"]),
        "allowed_state_counts_checked": len(source["stages"]),
        "disjoint_denominators_checked": len(source["stages"]) * 4,
        "direct_positive_checks": checked,
        "independent_witness_seed_replay_matched": bool(replay),
        "replayed_witness_seed": replay["run"]["witness_seed"] if replay else None,
        "seconds": round(perf_counter() - began, 4),
        "peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
