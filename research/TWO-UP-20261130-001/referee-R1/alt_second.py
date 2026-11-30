"""Test compositions of the six agreement readings of one bare chain."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
NAMES = ("A0", "A1", "B0", "B1", "C0", "C1")
CARRIERS = ((3, 4, 5), (11, 12, 13), (0, 1, 10), (6, 15, 16), (7, 8, 9), (2, 14))
PAIR_GROUPS = ((0, 1), (2, 3), (4, 5))
CLAUSES = tuple((a, 2 + b, 4 + (a ^ b)) for a, b in product(range(2), repeat=2))
FULL = (1 << 64) - 1
READINGS = tuple(sum(1 << word for word in range(64) if word >> i & 1) for i in range(6))


def members(mask):
    while mask:
        member = mask & -mask
        yield member.bit_length() - 1
        mask ^= member


def strings(mask, width=3):
    return sorted(bits(word, width) for word in members(mask))


def bits(word, width):
    return "".join(str(word >> i & 1) for i in range(width))


def mask_of(values):
    return sum(1 << int(value) for value in set(values))


def joint_cells(functions, domain):
    cells = [domain]
    for function in functions:
        cells += [cell & function for cell in cells]
        cells[:len(cells) // 2] = [cell & ~function for cell in cells[:len(cells) // 2]]
    return tuple(cells)


def image(functions, domain):
    return mask_of(index for index, cell in enumerate(joint_cells(functions, domain)) if cell)


def pairs_free(wordmask):
    return all(
        {((word >> i) & 1, (word >> j) & 1) for word in members(wordmask)} == set(product(range(2), repeat=2))
        for i, j in combinations(range(3), 2)
    )


def source():
    """Enumerate every 17-bit word and classify it by exact violations."""
    recorded = json.loads((HERE.parent / "out" / "twoup.json").read_text())
    (pattern,) = recorded["8"]["patterns listed"]
    assert {frozenset(tuple(carrier) for carrier, _ in pair) for pair in pattern} == {
        frozenset(CARRIERS[i] for i in pair) for pair in PAIR_GROUPS
    }
    assert all(value == 1 for pair in pattern for _, value in pair)
    distinctions = 17
    raw = np.arange(1 << distinctions, dtype=np.uint32)
    values = tuple((raw >> i & 1).astype(bool) for i in range(distinctions))
    supports = tuple((2 * i, 2 * i + 1, 2 * i + 2) for i in range(8))
    violations = np.zeros(raw.size, dtype=np.uint8)
    for index, (i, j, k) in enumerate(supports):
        same = (values[i] == values[j]) & (values[j] == values[k])
        violations |= same.astype(np.uint8) << index
    words = np.zeros(raw.size, dtype=np.uint8)
    flipable = {}
    for index, (first, *rest) in enumerate(CARRIERS):
        agreement = np.logical_and.reduce([values[first] == values[i] for i in rest])
        words |= agreement.astype(np.uint8) << index
        flipable.update({i: index for i in (first, *rest)})
    raw_live = raw[violations == 0]
    live = mask_of(words[raw_live])
    raw_added = tuple(raw[violations == 1 << index] for index in range(8))
    added = tuple(mask_of(words[group]) & ~live for group in raw_added)
    assert len(raw_live) == 2 * 3**8 and all(len(group) == 2 * 3**7 for group in raw_added)
    flips = []
    for d in range(distinctions):
        index = flipable[d]
        after = raw_live ^ (1 << d)
        before = raw_live[(violations[after] == 0) & ((words[raw_live] >> index & 1) == 0)]
        post = before ^ (1 << d)
        changing = before[words[before] != words[post]]
        witnesses = {}
        for raw_word in changing:
            witnesses.setdefault(int(words[raw_word]), int(raw_word))
        assert all(int(words[raw_word ^ (1 << d)]) == int(words[raw_word]) ^ (1 << index) for raw_word in changing)
        flips.append((index, mask_of(witnesses), witnesses))
    return supports, raw_live, raw_added, words, live, added, flips


def abstract_lower():
    blocked = tuple(READINGS[i] & READINGS[j] & READINGS[k] for i, j, k in CLAUSES)
    single = tuple(
        mask_of(word for word in members(block) if sum(mask >> word & 1 for mask in blocked) == 1)
        for block in blocked
    )
    all_blocked = blocked[0] | blocked[1] | blocked[2] | blocked[3]
    return FULL ^ all_blocked, single


def source_support(result, flips):
    return tuple(
        d for d, (i, words, _) in enumerate(flips)
        if (result ^ (result >> (1 << i))) & words
    )


def pair_gates(i, j):
    result = {}
    for neg_i, neg_j in product(range(2), repeat=2):
        left = READINGS[i] ^ (FULL if neg_i else 0)
        right = READINGS[j] ^ (FULL if neg_j else 0)
        lname = ("~" if neg_i else "") + NAMES[i]
        rname = ("~" if neg_j else "") + NAMES[j]
        for gate, mask in (("&", left & right), ("|", left | right), ("=", FULL ^ left ^ right)):
            result.setdefault(mask, f"({lname} {gate} {rname})")
    assert len(result) == 10
    return result


def direct_readings():
    """All signed thresholds and all signed agreements on nonempty subsets."""
    result = set()
    for size in range(1, 7):
        for indices in combinations(range(6), size):
            for signs in range(1 << size):
                weights = tuple(
                    sum(((word >> index) ^ (signs >> place)) & 1 for place, index in enumerate(indices))
                    for word in range(64)
                )
                for threshold in range(1, size + 1):
                    mask = mask_of(word for word, weight in enumerate(weights) if weight >= threshold)
                    result.update((mask, FULL ^ mask))
                agreement = mask_of(word for word, weight in enumerate(weights) if weight in (0, size))
                result.update((agreement, FULL ^ agreement))
    return result


def operations(left, right):
    return (("&", left & right), ("|", left | right), ("=", FULL ^ left ^ right))


def composed_readings(groups):
    groups = [group.items() for group in groups]
    result = {}
    for i, j in combinations(range(3), 2):
        for (x, ex), (y, ey) in product(groups[i], groups[j]):
            for op, value in operations(x, y):
                result.setdefault(value, (f"({ex} {op} {ey})", "two pairs", (x, y)))
    for (x, ex), (y, ey), (z, ez) in product(*groups):
        value = (x & y) | (y & z) | (z & x)
        result.setdefault(value, (f"majority({ex}, {ey}, {ez})", "majority", (x, y, z)))
    for k in range(3):
        (i, j) = (index for index in range(3) if index != k)
        for (x, ex), (y, ey), (z, ez) in product(groups[i], groups[j], groups[k]):
            for inner_op, inner in operations(x, y):
                for outer_op, value in operations(inner, z):
                    result.setdefault(value, (f"(({ex} {inner_op} {ey}) {outer_op} {ez})", "mixed", (x, y, z)))
    assert all(value ^ FULL in result for value in result)
    return result


def lower_bonds(live):
    """Pair-gate bonds on these six names, modulo output signs and order."""
    primitives = [
        (pair, mask) for pair in combinations(range(6), 2) for mask in pair_gates(*pair)
        if mask < FULL ^ mask
    ]
    disjoint = {}
    any_overlap = {}
    original = {}
    forbidden_cells = set()
    counts = Counter()
    for gates in combinations(primitives, 3):
        indices = tuple(pair for pair, _ in gates)
        functions = tuple(mask for _, mask in gates)
        separate = len({index for pair in indices for index in pair}) == 6
        counts["tested disjoint" if separate else "tested overlapping"] += 1
        cells = joint_cells(functions, live)
        words = mask_of(i for i, cell in enumerate(cells) if cell)
        if words == 255 or not pairs_free(words):
            continue
        partition = tuple(sorted(cell for cell in cells if cell))
        counts["bonds disjoint" if separate else "bonds overlapping"] += 1
        if separate:
            disjoint.setdefault(partition, gates)
            if indices == PAIR_GROUPS:
                original.setdefault(partition, gates)
        else:
            any_overlap.setdefault(partition, gates)
        forbidden_cells.update(
            cell for i, cell in enumerate(joint_cells(functions, FULL)) if cell and not cells[i]
        )
    counts.update({"distinct original partitions": len(original), "distinct disjoint partitions": len(disjoint),
                   "distinct overlapping partitions": len(any_overlap)})
    return counts, original, disjoint, any_overlap, forbidden_cells


def determined_outputs(bonds):
    result = set()
    for cells in bonds:
        functions = [0]
        for cell in cells:
            functions += [previous | cell for previous in functions]
        result.update(functions)
    return result


def original_upper():
    return tuple(
        tuple((READINGS[i] & READINGS[j]) if p == role else (READINGS[i] | READINGS[j])
              for p, (i, j) in enumerate(PAIR_GROUPS))
        for role in range(3)
    )


def intermediate_bonds(groups, live, abstract, aux, added):
    examples = {}
    counts = Counter()
    for row in product(*groups):
        actual = image(row, live)
        if actual.bit_count() != 7 or actual != image(row, abstract):
            continue
        missing_word = next(members(actual ^ 255))
        absent = joint_cells(row, FULL)[missing_word]
        clauses = tuple(i for i, delta in enumerate(aux) if absent & delta)
        knots = tuple(i for i, delta in enumerate(added) if absent & delta)
        counts[len(clauses)] += 1
        record = {
            "readings": [group[gate] for group, gate in zip(groups, row)],
            "masks hexadecimal": [f"{gate:016x}" for gate in row],
            "actual words": strings(actual),
            "missing word": bits(missing_word, 3),
            "auxiliary clause deletions opening the missing word": clauses,
            "raw source law deletions opening the missing word": knots,
        }
        score = (len(clauses), len(knots))
        for gate in row:
            if gate not in examples or score > examples[gate][0]:
                examples[gate] = (score, record)
    return examples, counts


def search(candidates, live, abstract, aux, added, legacy_cell, known_cells, pair_limit):
    """Search for first seven-word image with a new missing-word inverse image."""
    masks = [value for value in candidates]
    columns = [mask_of(i for i, value in enumerate(masks) if value >> word & 1) for word in range(64)]
    roster = (1 << len(masks)) - 1

    @lru_cache(maxsize=4096)
    def columns_for(domain):
        result = 0
        for word in members(domain):
            result |= columns[word]
        return result

    outside_legacy = FULL ^ legacy_cell
    counts = Counter()
    requirements = tuple(dict.fromkeys((*aux, *added, outside_legacy)))
    for i, left in enumerate(masks):
        for j in range(i + 1, len(masks)):
            if pair_limit is not None and counts["pair starts"] >= pair_limit:
                return None, counts, "pair limit"
            counts["pair starts"] += 1
            right = masks[j]
            intersection = left & right
            if not all(intersection & required for required in requirements):
                continue
            positive = intersection & live
            if not positive or not (left & live & ~right) or not (right & live & ~left) or not (live & ~(left | right)):
                continue
            trials = roster ^ ((1 << (j + 1)) - 1)
            trials &= ~columns_for(intersection & abstract)
            for required in requirements:
                trials &= columns_for(intersection & required)
                if not trials:
                    break
            for k in members(trials):
                counts["triple starts"] += 1
                top = (left, right, masks[k])
                if image(top, live) != 127:
                    continue
                counts["seven actual words"] += 1
                if (left & right & masks[k]) in known_cells:
                    counts["already a missing cell at a pair-gate bond"] += 1
                    continue
                return top, counts, "witness"
    return None, counts, "exhausted"


def witness_record(top, candidates, raw_live, raw_added, words, live, added, flips, abstract, aux):
    certificate = []
    joint = joint_cells(top, FULL)
    missing = joint[7]
    for i, raw_group in enumerate(raw_added):
        selected = [int(raw_word) for raw_word in raw_group if missing >> int(words[raw_word]) & 1]
        if not selected:
            certificate.append({"knot": i, "additional raw states with 111": 0})
            continue
        raw = selected[0]
        certificate.append({"knot": i, "additional raw states with 111": len(selected), "raw witness": bits(raw, 17),
                            "six agreements": bits(int(words[raw]), 6), "added agreement words": strings(missing & added[i], 6)})
    support = []
    for result in top:
        witnesses = {}
        for d in source_support(result, flips):
            index, changing, example = flips[d]
            word = next(members((result ^ (result >> (1 << index))) & changing))
            raw = example[word]
            witnesses[d] = [bits(raw, 17), bits(raw ^ (1 << d), 17)]
        support.append({"count": len(witnesses), "single flips": witnesses})
    observations = {
        bits(index, 3): sum(int(cell >> int(words[raw_word]) & 1) for raw_word in raw_live)
        for index, cell in enumerate(joint)
    }
    return {
        "readings": [candidates[value][:2] for value in top],
        "intermediate operands hexadecimal": [[f"{gate:016x}" for gate in candidates[value][2]] for value in top],
        "masks hexadecimal": [f"{value:016x}" for value in top],
        "actual words": strings(image(top, live)),
        "actual word counts": observations,
        "images pairwise free": pairs_free(image(top, live)),
        "abstract four-clause words": strings(image(top, abstract)),
        "unconstrained input words": strings(image(top, FULL)),
        "missing word six-agreement preimage": strings(missing, 6),
        "auxiliary clause removals": [strings(missing & restored, 6) for restored in aux],
        "physical source law removals": certificate,
        "raw support for each reading": support,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit-masks", type=int)
    parser.add_argument("--limit-pairs", type=int)
    parser.add_argument("--min-intermediate-clauses", type=int, default=2)
    parser.add_argument("--output", type=Path, default=HERE / "alt_second.json")
    args = parser.parse_args()
    assert args.output.resolve().parent == HERE and args.output.name.startswith("alt_second")
    start = perf_counter()
    supports, raw_live, raw_added, words, live, added, flips = source()
    abstract, aux = abstract_lower()
    assert live & abstract == live and live.bit_count() == 39 and abstract.bit_count() == 41
    assert all(image(tuple(READINGS[i] for i in clause), live) == 127 for clause in CLAUSES)
    legacy = original_upper()
    assert all(image(row, live) == image(row, abstract) == 127 for row in legacy)
    legacy_cell = 0
    for functions in legacy:
        legacy_cell |= joint_cells(functions, FULL)[7]
    sources_done = perf_counter()

    bond_counts, original, disjoint, overlapping, known_cells = lower_bonds(live)
    original_functions = determined_outputs(original)
    disjoint_functions = determined_outputs(disjoint)
    overlapping_functions = determined_outputs(overlapping)
    assert original_functions <= disjoint_functions
    assert all(all(function & live in original_functions for function in row) for row in legacy)
    bounds_done = perf_counter()

    direct = {value & live for value in direct_readings()}
    groups = [pair_gates(*pair) for pair in PAIR_GROUPS]
    intermediate, intermediate_counts = intermediate_bonds(groups, live, abstract, aux, added)
    full_clause_gates = [{gate for gate in group if gate in intermediate and intermediate[gate][0][0] == 4}
                         for group in groups]
    assert all(all((gate >> (1 << i) ^ gate >> (1 << j)) & 1 == 0 for gate in gate_set)
               for (i, j), gate_set in zip(PAIR_GROUPS, full_clause_gates))
    allowed = [{gate: expr for gate, expr in group.items()
                if gate in intermediate and intermediate[gate][0][0] >= args.min_intermediate_clauses}
               for group in groups]
    roster = composed_readings(allowed)
    candidate_counts = Counter(f"raw roster {kind}" for _, kind, _ in roster.values())
    pool = {}
    for value, formula in roster.items():
        if not all(value & required for required in (*aux, *added)):
            continue
        candidate_counts["touches each deletion's newly allowed values"] += 1
        behavior = value & live
        if behavior in direct or len(source_support(value, flips)) < 10:
            continue
        candidate_counts["depends on ten raw distinctions and differs from direct gates"] += 1
        if behavior in disjoint_functions:
            continue
        pool[value] = formula
    strong_pool = {value: formula for value, formula in pool.items() if value & live not in overlapping_functions}
    candidate_counts["also unread at all disjoint pair-gate bonds"] = len(pool)
    candidate_counts["also unread at all overlapping pair-gate bonds"] = len(strong_pool)
    candidates_done = perf_counter()

    result = {
        "source supports": supports,
        "agreement names and carriers": list(zip(NAMES, CARRIERS)),
        "lower clauses": [[NAMES[i] for i in clause] for clause in CLAUSES],
        "source states": len(raw_live),
        "actual six-agreement words": strings(live, 6),
        "additional auxiliary words": strings(abstract & ~live, 6),
        "extra raw states in each single-knot deletion": [len(group) for group in raw_added],
        "added six-agreement words for each physical deletion": [strings(group, 6) for group in added],
        "pair-gate lower bond counts": bond_counts,
        "intermediate gate counts": list(map(len, allowed)),
        "intermediate bonds by number of essential clauses": intermediate_counts,
        "intermediate gates in all-four-clause bonds per pair": list(map(len, full_clause_gates)),
        "all gates in all-four-clause bonds symmetric within their pair": True,
        "direct gate patterns on actual six input words": len(direct),
        "candidate counts": candidate_counts,
        "legacy controls": [
            {"both pair": role, "words": strings(image(row, live)),
             "raw support counts": [len(source_support(function, flips)) for function in row],
             "each reading determined by a single original relation": all(function & live in original_functions for function in row)}
            for role, row in enumerate(legacy)
        ],
        "bounds": {"candidate prefix per search": args.limit_masks, "pair prefix per search": args.limit_pairs,
                   "minimum auxiliary clauses for intermediate operands": args.min_intermediate_clauses},
        "searches": [],
    }
    for scope, candidates in (("disjoint and overlapping", strong_pool), ("disjoint", pool)):
        used = candidates if args.limit_masks is None else dict(list(candidates.items())[:args.limit_masks])
        top, counts, stop = search(used, live, abstract, aux, added, legacy_cell, known_cells, args.limit_pairs)
        result["searches"].append({"locality included": scope, "candidates": len(used), "counts": counts, "stop": stop})
        if top is not None:
            result["witness"] = witness_record(top, candidates, raw_live, raw_added, words, live, added, flips, abstract, aux)
            used_gates = {gate for value in top for gate in candidates[value][2]}
            result["witness"]["intermediate bonds for operands"] = {
                f"{gate:016x}": intermediate[gate][1] for gate in sorted(used_gates)
            }
            result["witness"]["determining overlapping bond partitions per reading"] = [
                sum(all((cell & function) in (0, cell) for cell in cells) for cells in overlapping)
                for function in top
            ]
            assert result["witness"]["actual words"] == result["witness"]["abstract four-clause words"]
            assert result["witness"]["images pairwise free"] and len(result["witness"]["unconstrained input words"]) == 8
            assert all(group["additional raw states with 111"] > 0 for group in result["witness"]["physical source law removals"])
            break
    end = perf_counter()
    result["seconds"] = {
        "sources": sources_done - start, "locality relations": bounds_done - sources_done,
        "filter expressions": candidates_done - bounds_done, "search and witness": end - candidates_done,
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("candidate counts", "searches", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
