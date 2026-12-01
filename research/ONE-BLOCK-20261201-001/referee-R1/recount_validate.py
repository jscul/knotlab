"""Compare the new reader with literal small truth tables and explicit sign pairs."""

import argparse
from itertools import combinations
import json
from pathlib import Path
import random

from recount import HERE, controls, raw_names, read_stage


def literal(stage):
    names = raw_names(stage)
    masks = {x: 1 << i for i, x in enumerate(names)}
    law_masks = [sum(masks[x] for x in law) for law in stage]
    states = [s for s in range(1 << len(names))
              if all(0 < s & law < law for law in law_masks)]
    read = {}
    nonlocal_blocks = set()
    universe = (1 << len(states)) - 1
    for block in combinations(names, 3):
        raw = sum(masks[x] for x in block)
        if any((raw & law).bit_count() > 1 for law in law_masks):
            continue
        pattern = [((s & raw).bit_count() >= 2) for s in states]
        value = sum(y << i for i, y in enumerate(pattern))
        read[block] = raw, value
        for law in law_masks:
            tables = {}
            for s, y in zip(states, pattern):
                f = s & law
                tables[f] = tables.get(f, 0) | (1 << y)
                if tables[f] == 3:
                    break
            else:
                break
        else:
            nonlocal_blocks.add(block)

    rosters = 0
    excludes_equal = 0
    rejected = {"missing_unequal": 0, "determined_by_one_law": 0}
    hits = []
    blocks = sorted(read)
    for i, a in enumerate(blocks):
        support_a, A = read[a]
        for j in range(i + 1, len(blocks)):
            b = blocks[j]
            support_b, B = read[b]
            if support_a & support_b:
                continue
            for c in blocks[j + 1:]:
                support_c, C = read[c]
                if support_c & (support_a | support_b):
                    continue
                rosters += 1
                if not states or (A | B | C) != universe:
                    continue
                excludes_equal += 1
                if not A & ~B & ~C or not B & ~A & ~C or not C & ~A & ~B:
                    rejected["missing_unequal"] += 1
                elif any(block not in nonlocal_blocks for block in (a, b, c)):
                    rejected["determined_by_one_law"] += 1
                else:
                    hits.append((a, b, c))
    return states, rosters, excludes_equal, rejected, hits


def sign_brute(triples):
    seen = set()
    same_one = same_two = sign = 0
    for t, u in combinations(triples, 2):
        shared = set(t) & set(u)
        if len(shared) == 1:
            same_one += 1
            one = {x for b in t for x in b}
            other = {x for b in u for x in b}
            if len(one & other) == 3:
                sign += 1
                seen.update(shared)
        elif len(shared) == 2:
            same_two += 1
    return sorted(seen), sign, same_one, same_two


def extra_cases():
    five = controls()["G5"]
    pairings = (((9, 10), (11, 12)), ((9, 11), (10, 12)), ((9, 12), (10, 11)))

    def tie(at):
        return [(x, a, b) for x, pairs in zip(at, pairings) for a, b in pairs]

    yield "one law determines a majority", five + tie((0, 1, 2))
    yield "equal excluded but missing unequal words", five + tie((0, 1, 2)) + tie((3, 4, 5))
    yield "inconsistent raw stage", list(combinations(range(5), 3)) + [(5, 6, 7), (5, 7, 8)]
    rename = dict(zip(range(9), (408, 123, 199, 256, 78, 53, 73, 404, 701)))
    yield "five-knot stage after renaming", [tuple(rename[x] for x in law) for law in five[::-1]]
    rng = random.Random(7205744)
    for i in range(24):
        n = 9 + i % 3
        possible = list(combinations(range(n), 3))
        yield f"small fixed-seed case {i + 1}", rng.sample(possible, 5 + i % 8)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "recount_validation.json")
    args = parser.parse_args()
    populations = controls()
    stages = {"G5": populations["G5"], "two G5 sharing a block": populations["two G5 sharing a block"]}
    stages.update(extra_cases())
    all_counts = {}
    for name, stage in stages.items():
        states, tested, zero, rejected, triples = literal(stage)
        signs = sign_brute(triples)
        result = read_stage(stage)
        if (triples != result["triples"] or zero != result["excludes_equal"] or rejected != result["rejected"]
                or signs != tuple(result[k] for k in ("sign_blocks", "sign_pairs",
                                  "pairs_sharing_one_block", "pairs_sharing_two_blocks"))):
            raise AssertionError(f"literal count disagrees on {name}")
        all_counts[name] = {"allowed_raw_states": len(states), "tested_rosters": tested,
                            "strict_triples": len(triples), "zero_excluded": zero, "rejected": rejected,
                            "sign_pairs": signs[1]}
    args.output.write_text(json.dumps(all_counts, indent=2) + "\n")
    print("literal controls", len(all_counts),
          "rosters", sum(r["tested_rosters"] for r in all_counts.values()),
          "strict triples", sum(r["strict_triples"] for r in all_counts.values()))


if __name__ == "__main__":
    main()
