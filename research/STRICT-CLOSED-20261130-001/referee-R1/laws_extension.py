"""Check newly closed stages on the larger published free-edit sample, without an edit."""

import argparse
from collections import Counter
import gzip
from itertools import combinations
import json
from random import Random
import sys
from time import perf_counter

from pysat.solvers import Solver

from laws_free import HERE, RESEARCH, TARGETS, mask

sys.path.insert(0, str(RESEARCH / "NAE-LAYER-20261127-001/referee-R1"))
from growth_rule import advance, loose


def starts(per_size):
    for offset in (0, 1000, 2000):
        file = RESEARCH / f"FORBID-EDITS-20261126-001/xcount_E1_{offset}.jsonl.gz"
        previous = None
        found = 0
        with gzip.open(file, "rt") as stream:
            for line in stream:
                prefix = line.partition(",")[0]
                if prefix == previous:
                    continue
                row = json.loads(line)
                assert row["start"] == found + offset
                previous = prefix
                found += 1
                yield row["start"], tuple(map(tuple, row["supports"]))
                if found == per_size:
                    break
        assert found == per_size


def closed_after_cut(ordinary, law):
    if ordinary.status != "funded":
        return None
    for b in ordinary.births:
        floor = max(0, 3 - len(b.parents))
        retained = floor if law == "arity floor" else max(floor, len(b.fresh) - 1)
        if min(len(b.fresh), retained):
            return None
    start = ordinary.supports[:-len(ordinary.births)]
    result = start + tuple(b.inputs for b in ordinary.births)
    assert not loose(result)
    return result


def search(stage):
    names = sorted(set().union(*map(set, stage)))
    stage_masks = list(map(mask, stage))
    blocks = [(b, mask(b)) for b in combinations(names, 3)
              if all((mask(b) & km).bit_count() <= 1 for km in stage_masks)]
    # One actual all-zero-majority witness is enough to reject a candidate.
    # Keep a cheap subset of allowed words. Every candidate it leaves is decided exactly.
    sample = []
    rng = Random(611301)
    for _ in range(10_000):
        state = rng.getrandbits(1 + names[-1])
        if all(state & km not in (0, km) for km in stage_masks):
            sample.append(state)
            if len(sample) == 256:
                break
    assert sample
    zeros = [sum(1 << i for i, s in enumerate(sample) if (s & bm).bit_count() < 2)
             for _, bm in blocks]
    clauses = []
    for knot in stage:
        clauses.append([v + 1 for v in knot])
        clauses.append([-v - 1 for v in knot])
    total = exact = 0
    without_equal = []
    for i, (a, am) in enumerate(blocks):
        for j in range(i + 1, len(blocks)):
            b, bm = blocks[j]
            if am & bm:
                continue
            pair_witness = zeros[i] & zeros[j]
            for k in range(j + 1, len(blocks)):
                c, cm = blocks[k]
                if (am | bm) & cm:
                    continue
                total += 1
                if pair_witness & zeros[k]:
                    continue
                exact += 1
                maj_zero = [[-x-1, -y-1] for block in (a, b, c) for x, y in combinations(block, 2)]
                with Solver(bootstrap_with=clauses + maj_zero) as check:
                    if not check.solve():
                        without_equal.append((a, b, c))
    return {"strict blocks": len(blocks), "disjoint strict triples": total,
            "exact residual checks": exact, "triples excluding equal majorities": without_equal}


def main(pilot):
    totals = {law: Counter() for law in ("one fewer", "arity floor")}
    records = []
    preclosed = []
    new_by_stage = {}
    for index, stage in starts(24 if pilot else 1000):
        growth = advance(stage)
        if growth.status == "closed":
            result = search(stage)
            preclosed.append({"entry": index, "stage": stage, **result})
        for law, counts in totals.items():
            candidate = closed_after_cut(growth, law)
            if candidate is not None:
                if candidate not in new_by_stage:
                    new_by_stage[candidate] = search(candidate)
                result = new_by_stage[candidate]
                records.append({"larger sample entry": index, "law": law, "stage": candidate, **result})
                counts["newly closed"] += 1
            else:
                counts[{"funded": "funded and open", "closed": "closed before growth",
                        "stalled": "stalled"}[growth.status]] += 1
    controls = {name: search(stage) for name, stage in TARGETS.items()}
    assert sorted(len(row["triples excluding equal majorities"]) for row in controls.values()) == [2, 4]
    for row in records + preclosed:
        if row["triples excluding equal majorities"]:
            raise AssertionError(f"Positive requires locality and deletion checks: {row}")
    return {"scope": "one unedited round; six, seven and eight starting knots in the archived free-edit extension",
            "per size": 24 if pilot else 1000, "counts": totals, "new closures": records,
            "pre-existing closures": preclosed, "positive controls": controls}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    tic = perf_counter()
    result = main(args.pilot)
    result["seconds"] = round(perf_counter() - tic, 6)
    name = "laws_extension_pilot.json" if args.pilot else "laws_extension.json"
    (HERE / name).write_text(json.dumps(result, indent=2) + "\n")
    print(name, result["seconds"], result["counts"])
