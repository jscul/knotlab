"""Bound the archived reader's memory at the first omitted start of each shard.

The list of one-byte majority arrays is still an argument to array conversion
when the four-byte result is allocated. Count those array payloads alone.
The raw rows do not identify the exit cause of an incomplete shard.
"""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import resource
from time import perf_counter

import numpy as np

from growth_replay import CAP, FORMS, HERE, iter_stages, load_archive, load_sample


BYTES_PER_ENTRY = np.dtype(np.bool_).itemsize + np.dtype(np.float32).itemsize
BUDGET_BYTES = 4 * (1 << 30)


def memory_bound(supports, names):
    positions = {distinction: position for position, distinction in enumerate(sorted(names))}
    law_masks = [sum(1 << positions[distinction] for distinction in row) for row in supports]
    states = np.arange(1 << len(positions), dtype=np.uint32)
    allowed = np.ones(states.size, dtype=np.bool_)
    for mask in law_masks:
        values = states & mask
        allowed &= (values != 0) & (values != mask)
    allowed_count = int(allowed.sum())
    block_masks = (sum(1 << position for position in block) for block in combinations(range(len(positions)), 3))
    block_count = sum(all((block & law).bit_count() <= 1 for law in law_masks) for block in block_masks)
    return {"allowed states": allowed_count, "strict candidate blocks before checking locality": block_count,
            "minimum bytes for simultaneous array payloads": BYTES_PER_ENTRY * allowed_count * block_count}


def missing_starts(sample):
    archive = HERE.parent / "out"
    order = list(sample)
    for directory in (archive / "first_pass", archive):
        for form in FORMS:
            _, chunks = load_archive(directory, form, order)
            for chunk in chunks:
                if chunk["start_records"] < chunk["allotted"]:
                    index = order[chunk["chunk"]::len(chunks)][chunk["start_records"]]
                    yield directory.name, form, chunk, index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="Use a prefix of incomplete shards")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    sample = load_sample()
    targets = list(missing_starts(sample))[:args.limit]
    rows = []
    counts = Counter()
    size_counts = Counter()
    for archive, form, chunk, index in targets:
        stages = []
        for number, supports in iter_stages(sample[index], form):
            if number == 0:
                continue
            names = set().union(*map(set, supports))
            size = len(names)
            if size > CAP or BYTES_PER_ENTRY * (1 << size) * comb(size, 3) <= BUDGET_BYTES:
                continue
            stage = {"round": number, "distinctions": size} | memory_bound(supports, names)
            stage["exceeds reported memory budget"] = stage["minimum bytes for simultaneous array payloads"] > BUDGET_BYTES
            stages.append(stage)
            size_counts[size] += 1
        counts["incomplete shards checked"] += 1
        counts["shards with an over-budget stage in the first omitted start"] += any(
            stage["exceeds reported memory budget"] for stage in stages
        )
        rows.append({"archive": archive, "form": form, "chunk": chunk, "first omitted census index": index,
                     "stages whose array payloads could exceed the budget": stages})
    result = {"budget bytes": BUDGET_BYTES, "array bytes per block-state pair": BYTES_PER_ENTRY,
              "counts": counts, "size_counts": size_counts, "shards": rows,
              "wall_seconds": round(perf_counter() - started, 3),
              "peak_resident_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    output = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(output, end="")
    else:
        args.output.write_text(output)


if __name__ == "__main__":
    main()
