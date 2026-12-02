"""Read selected checkpoints directly from every allowed state and structural block roster."""

import argparse
from collections import defaultdict
from itertools import combinations, permutations, product
import json
from pathlib import Path
from time import perf_counter

from rates_audit_replay import allowed_words, archive, truth_columns


def bit_positions(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def majority(values, block):
    x, y, z = (values[i] for i in block)
    return (x & y) | (y & z) | (z & x)


def exact_rosters(stage):
    size = 1 + max(max(t) for t in stage)
    assert size <= 22
    models = list(bit_positions(allowed_words(size, stage)))
    values = [0] * size
    for i, state in enumerate(models):
        for x in bit_positions(state):
            values[x] |= 1 << i
    full = (1 << len(models)) - 1
    negated = [full ^ value for value in values]
    feasible_patterns = ((0, 0, 1), (0, 1, 0), (0, 1, 1))
    columns = (negated, values)
    law_groups = []
    for a, b, c in stage:
        law_groups.append([columns[i][a] & columns[j][b] & columns[k][c] for i, j, k in feasible_patterns])
    held_pairs = {p for knot in stage for p in combinations(knot, 2)}
    masks, majors, blocks = [], [], []
    for block in combinations(range(size), 3):
        if any(pair in held_pairs for pair in combinations(block, 2)):
            continue
        mask = majority(values, block)
        opposite = full ^ mask
        # Both majorities on a common allowed word of each single raw knot defeat determination by that knot.
        # Each omitted word is the complement of a checked word and gives the same answer.
        if not all(any(mask & group and opposite & group for group in groups) for groups in law_groups):
            continue
        blocks.append(block)
        masks.append(sum(1 << x for x in block))
        majors.append(mask)
    rosters = []
    opposite = [full ^ mask for mask in majors]
    for i, j in combinations(range(len(blocks)), 2):
        if masks[i] & masks[j]:
            continue
        both_zero = opposite[i] & opposite[j]
        i_only = majors[i] & opposite[j]
        j_only = opposite[i] & majors[j]
        if not (both_zero and i_only and j_only):
            continue
        used = masks[i] | masks[j]
        for k in range(j + 1, len(blocks)):
            if masks[k] & used:
                continue
            zero_k = opposite[k]
            if not (both_zero & zero_k) and (i_only & zero_k) and (j_only & zero_k):
                rosters.append((i, j, k))
    return blocks, masks, rosters, len(models)


def sign_pairs(rosters, masks):
    members = defaultdict(list)
    for i, roster in enumerate(rosters):
        used = sum(masks[b] for b in roster)
        for b in roster:
            members[b].append((i, used))
    for b, entries in members.items():
        for (p, first), (q, second) in combinations(entries, 2):
            if first & second == masks[b]:
                yield b, p, q


def abstract_screen(rosters, masks, seeds):
    """Enumerate free-reading bindings from every sign pair using a literal 512-state table."""
    full, values = truth_columns(9)
    state_mask = {}
    for t in product(range(3), range(3, 6), range(6, 9)):
        x, y, z = (values[i] for i in t)
        state_mask[t] = (x | y | z) & ~(x & y & z)
    a, b, c = [majority(values, group) for group in ((0, 1, 2), (3, 4, 5), (6, 7, 8))]
    one_hot = [a & ~b & ~c, ~a & b & ~c, ~a & ~b & c]
    zero = full & ~(a | b | c)
    seen = set()
    budget = 2_000_000
    nodes = most = 0

    def restriction(roster, placed):
        return state_mask[tuple(sorted(placed[b] for b in roster))]

    def search(candidates, chosen, placed, allowed, held):
        nonlocal nodes, most
        nodes += 1
        most = max(most, len(chosen))
        if nodes > budget or any(not (allowed & word) for word in one_hot):
            return
        if not (allowed & zero):
            seen.add(frozenset(chosen))
        next_slots = [sum(x // 3 == group for x in placed.values()) for group in range(3)]
        for offset, i in enumerate(candidates):
            if nodes > budget:
                return
            roster = rosters[i]
            old = [placed[x] // 3 for x in roster if x in placed]
            if len(old) != len(set(old)):
                continue
            new = [x for x in roster if x not in placed]
            if any(held & masks[x] for x in new):
                continue
            groups = [g for g, used in enumerate(next_slots) if g not in old and used < 3]
            for allocation in permutations(groups, len(new)):
                extended = dict(placed)
                extended.update({x: 3 * g + next_slots[g] for x, g in zip(new, allocation)})
                search(candidates[offset + 1:], (*chosen, i), extended, allowed & restriction(roster, extended),
                       held | sum(masks[x] for x in new))

    for anchor, i, j in seeds:
        if nodes > budget:
            break
        left, right = rosters[i], rosters[j]
        a, b = [x for x in left if x != anchor]
        right_remainder = [x for x in right if x != anchor]
        for c, d in permutations(right_remainder):
            placed = {anchor: 0, a: 3, b: 6, c: 4, d: 7}
            held = sum(masks[x] for x in placed)
            eligible = [k for k, r in enumerate(rosters) if k not in (i, j)
                        and all(x in placed or not (held & masks[x]) for x in r)]
            search(eligible, (i, j), placed, restriction(left, placed) & restriction(right, placed), held)
    return {"most compatible": most, "binding sets": len(seen), "screen finished": nodes <= budget}, nodes


def independently_read(stage):
    blocks, masks, rosters, states = exact_rosters(stage)
    seeds = list(sign_pairs(rosters, masks))
    results = {"knots": len(stage), "distinctions": 1 + max(max(t) for t in stage),
               "strict bound triples": len(rosters), "sign pairs": len(seeds)}
    nodes = 0
    if seeds:
        screen, nodes = abstract_screen(rosters, masks, seeds)
        results.update(screen)
    return results, states, {tuple(blocks[i] for i in r) for r in rosters}, nodes


def observed_stages(arm, bias, run, birth):
    entry = archive(arm)[bias, run]
    if arm == "refuse-all":
        row = next(r for r in entry["rows"] if r["knots"] == birth)
        yield "all knots", [tuple(k) for k in entry["final stage"][:birth]], row
    else:
        row = next(r for r in entry["rows"] if r["births"] == birth)
        for lens, field in (("all knots", "final stage"), ("born knots only", "final born")):
            if lens in row:
                yield lens, [tuple(k) for k in entry[field][:row[lens]["knots"]]], row[lens]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", required=True, help="closing bias, run index, arm, birth checkpoint")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = []
    for config in args.case:
        b, run, arm, birth = config.split(",")
        start = perf_counter()
        row = {"b": float(b), "run": int(run), "arm": arm, "birth": int(birth), "readings": {}}
        values = {}
        for lens, stage, observed in observed_stages(arm, float(b), int(run), int(birth)):
            recomputed, states, rosters, nodes = independently_read(stage)
            comparison = {k: v == observed[k] for k, v in recomputed.items()}
            assert all(comparison.values()), (config, lens, recomputed, observed)
            row["readings"][lens] = {"reading": recomputed, "allowed states": states, "screen search nodes": nodes,
                                     "matches": comparison}
            values[lens] = stage, rosters
        if len(values) == 2:
            whole, all_rosters = values["all knots"]
            born, born_rosters = values["born knots only"]
            size = row["readings"]["all knots"]["reading"]["distinctions"]
            assert allowed_words(size, whole) == allowed_words(size, born)
            missed = born_rosters - all_rosters
            assert all_rosters <= born_rosters
            row["born-only strict rosters"] = len(missed)
            if missed:
                example = min(missed)
                laid = set(whole) - set(born)
                row["example born-only roster"] = example
                row["example structural exclusion by laid knots"] = [
                    k for k in sorted(laid) if any(len(set(k) & set(block)) > 1 for block in example)]
        row["seconds"] = round(perf_counter() - start, 3)
        output.append(row)
        print(config, row["seconds"], row["readings"], flush=True)
        args.output.write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
