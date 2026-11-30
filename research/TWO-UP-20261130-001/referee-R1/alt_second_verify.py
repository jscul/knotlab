"""Replay the displayed witness without the search or author implementations."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
GROUPS = ((3, 4, 5), (11, 12, 13), (0, 1, 10), (6, 15, 16), (7, 8, 9), (2, 14))
CLAUSES = ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))
ALL_LOWER_WORDS = tuple(product((0, 1), repeat=6))
ALL_UPPER_WORDS = set(product((0, 1), repeat=3))


def chain_states(length, removed=None):
    states = [0, 1]
    for link in range(length):
        offset = 2 * link
        states = [word | (choice << (offset + 1)) for word in states for choice in range(4)
                  if link == removed or choice != 3 * (word >> offset & 1)]
    return np.array(states, dtype=np.uint32)


def agreements(states, carriers):
    results = []
    for carrier in carriers:
        base = states >> carrier[0] & 1
        results.append(np.logical_and.reduce([(states >> other & 1) == base for other in carrier[1:]]))
    return results


def second_word(word):
    A0, A1, B0, B1, C0, C1 = map(bool, word)
    a, b, c = A0 or A1, B0 or B1, C0 or C1
    d, e, f = A0 and not A1, B0 and not B1, C0 or not C1
    return int(sum((a, b, c)) >= 2), int((b and c) == a), int((e == f) == d)


def vector_code(columns):
    return sum(column.astype(np.uint8) << i for i, column in enumerate(columns))


def bits(word, width):
    return "".join(str(int(word) >> i & 1) for i in range(width))


def pack(values):
    return int.from_bytes(np.packbits(values, bitorder="little").tobytes(), "little")


def determined(partition, output):
    return all(cell & output in (0, cell) for cell in partition)


def raw_bond_locality(states, word_codes, wanted):
    size = states.size
    universe = (1 << size) - 1
    raw_bits = [pack(states >> i & 1) for i in range(17)]
    law_partitions = [
        tuple(pack((states >> (2 * j) & 7) == option) for option in range(1, 7)) for j in range(8)
    ]
    candidates = []
    lookup = {}
    for arity in (2, 3):
        for carrier in combinations(range(17), arity):
            equal_ones = equal_zeros = universe
            for d in carrier:
                equal_ones &= raw_bits[d]
                equal_zeros &= universe ^ raw_bits[d]
            reading = equal_ones | equal_zeros
            if not all(not determined(cells, reading) for cells in law_partitions):
                continue
            support = sum(1 << d for d in carrier)
            lookup[carrier] = len(candidates)
            candidates.append((support, reading, universe ^ reading))

    superset = defaultdict(list)
    for index, (support, _, _) in enumerate(candidates):
        subset = support
        while subset:
            superset[subset].append(index)
            subset = (subset - 1) & support
        superset[0].append(index)

    by_raw_word = np.full(1 << 17, 255, dtype=np.uint8)
    by_raw_word[states] = word_codes
    grouped = defaultdict(list)
    for function in wanted:
        table = np.asarray([(function >> word) & 1 for word in range(64)], dtype=np.uint8)
        values = table[word_codes]
        raw_needed = 0
        for d in range(17):
            changed = by_raw_word[states ^ (1 << d)]
            keep = changed != 255
            if np.any(table[changed[keep]] != values[keep]):
                raw_needed |= 1 << d
        grouped[raw_needed].append((function, pack(values)))

    control = [candidates[lookup[GROUPS[i]]] for i in CLAUSES[0]]
    control_cells = [left & mid & right for left, mid, right in product(*(candidate[1:] for candidate in control))]
    assert sum(bool(cell) for cell in control_cells) == 7
    assert determined(control_cells, control[0][1])

    records = {}
    for support, targets in grouped.items():
        coverage = bonds = 0
        local = Counter()
        for i, (first, f1, f0) in enumerate(candidates):
            for j in range(i + 1, len(candidates)):
                second, s1, s0 = candidates[j]
                if first & second:
                    continue
                paired = (f0 & s0, f1 & s0, f0 & s1, f1 & s1)
                if not all(paired):
                    continue
                combined = first | second
                remaining = support & ~combined
                for k in superset[remaining]:
                    third, t1, t0 = candidates[k]
                    if k <= j or combined & third:
                        continue
                    coverage += 1
                    cells = tuple(cell & t for t in (t0, t1) for cell in paired)
                    free = tuple(bool(cell) for cell in cells)
                    if all(free):
                        continue
                    if any(not (free[i] or free[j]) for i, j in ((0, 1), (2, 3), (4, 5), (6, 7),
                                                                 (0, 2), (1, 3), (4, 6), (5, 7))):
                        continue
                    bonds += 1
                    for function, truth_set in targets:
                        if determined(cells, truth_set):
                            local[function] += 1
        for function, _ in targets:
            records[f"{function:016x}"] = {
                "required raw distinctions": [i for i in range(17) if support >> i & 1],
                "carrier triples with free first pair and required coverage": coverage,
                "eligible lower bonds examined": bonds,
                "determining lower bonds": local[function],
            }
    return len(candidates), records


def study_intermediate_locality(states, second, patterns):
    assertions = 0
    for pattern in patterns:
        counts = [np.zeros(3, dtype=bool) for _ in pattern]
        fixed = []
        for pair in pattern:
            carriers = [carrier for carrier, value in pair]
            assert all(value == 1 for _, value in pair)
            left, right = agreements(states, carriers)
            fixed.append((left | right, left & right))
        for i, answer in enumerate(counts):
            signature = vector_code([row[int(i == j)] for j, row in enumerate(fixed)])
            for value in range(8):
                focus = second[signature == value]
                different = np.bitwise_or.reduce(focus, initial=0) ^ np.bitwise_and.reduce(focus, initial=7)
                if focus.size:
                    answer |= np.asarray([bool(different >> digit & 1) for digit in range(3)])
            assertions += len(answer)
        assert all(np.all(answer) for answer in counts)
    return assertions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--through", type=int, choices=(8, 9, 10, 11), default=11)
    parser.add_argument("--output", type=Path, default=HERE / "alt_second_verified.json")
    args = parser.parse_args()
    assert args.output.resolve().parent == HERE and args.output.name.startswith("alt_second")
    start = perf_counter()
    witness = json.loads((HERE / "alt_second.json").read_text())["witness"]
    study = json.loads((HERE.parent / "out" / "twoup.json").read_text())
    expressions = tuple(int(mask, 16) for mask in witness["masks hexadecimal"])
    truth = np.empty(64, dtype=np.uint8)
    for word in ALL_LOWER_WORDS:
        output = second_word(word)
        ix = sum(bit << i for i, bit in enumerate(word))
        assert output == tuple(mask >> ix & 1 for mask in expressions)
        a, b, c = (bool(word[i] or word[i + 1]) for i in (0, 2, 4))
        assert bool(output[0] and output[1]) == (a and b and c)
        truth[ix] = sum(bit << i for i, bit in enumerate(output))
    unconstrained = {second_word(word) for word in ALL_LOWER_WORDS}
    aux = [word for word in ALL_LOWER_WORDS if all(not all(word[i] for i in clause) for clause in CLAUSES)]
    expected = ALL_UPPER_WORDS - {(1, 1, 1)}
    assert unconstrained == ALL_UPPER_WORDS and set(map(second_word, aux)) == expected
    for drop in range(4):
        before = [word for word in ALL_LOWER_WORDS
                  if all(not all(word[i] for i in clause) for i, clause in enumerate(CLAUSES) if i != drop)]
        assert set(map(second_word, before)) == ALL_UPPER_WORDS

    result = {"chains": {}, "positive control": "A0 is determined by the clause on A0, B0, C0"}
    eight = None
    for length in range(8, args.through + 1):
        states = chain_states(length)
        row_words = vector_code(agreements(states, GROUPS))
        second = truth[row_words]
        actual = {bits(value, 3): int((second == value).sum()) for value in range(8)}
        factor = 3 ** (length - 8)
        assert actual == {word: count * factor for word, count in witness["actual word counts"].items()}
        assertions = study_intermediate_locality(states, second, study[str(length)]["patterns listed"])
        deleted = []
        for link in range(length):
            after = chain_states(length, link)
            reopened = int((truth[vector_code(agreements(after, GROUPS))] == 7).sum())
            expected_count = witness["physical source law removals"][link]["additional raw states with 111"] if link < 8 else 0
            assert reopened == expected_count * factor
            deleted.append(reopened)
        result["chains"][length] = {
            "allowed states": int(states.size), "upper word counts": actual,
            "reopened 111 per source deletion": deleted,
            "comparisons against archived pattern role relations": assertions,
            "site of embedded pattern": "knots 0 through 7",
        }
        if length == 8:
            eight = states, row_words
    assert eight is not None
    top_by_raw = dict(zip(map(int, eight[0]), map(int, truth[eight[1]])))
    assert all(record["count"] == 17 for record in witness["raw support for each reading"])
    for i, record in enumerate(witness["raw support for each reading"]):
        for d, (left, right) in record["single flips"].items():
            before, after = int(left[::-1], 2), int(right[::-1], 2)
            assert before ^ after == 1 << int(d)
            assert (top_by_raw[before] ^ top_by_raw[after]) >> i & 1
    for record in witness["physical source law removals"]:
        raw = int(record["raw witness"][::-1], 2)
        failed = [i for i in range(8) if raw >> (2 * i) & 7 in (0, 7)]
        assert failed == [record["knot"]]
        assert second_word(tuple(map(int, record["six agreements"]))) == (1, 1, 1)

    intermediate = {}
    for bond in witness["intermediate bonds for operands"].values():
        masks = tuple(int(mask, 16) for mask in bond["masks hexadecimal"])
        intermediate.setdefault(masks, bond)
    actual_agreement_words = {int(word) for word in eight[1]}
    auxiliary_codes = [sum(bit << i for i, bit in enumerate(word)) for word in aux]
    physical_deletions = [vector_code(agreements(chain_states(8, i), GROUPS)) for i in range(8)]
    result["intermediate relations"] = []
    for masks, bond in intermediate.items():
        lookup = np.array([sum((mask >> v & 1) << i for i, mask in enumerate(masks))
                           for v in range(64)], dtype=np.uint8)
        found = {bits(lookup[v], 3) for v in actual_agreement_words}
        assert sorted(found) == bond["actual words"] and len(found) == 7
        assert {bits(lookup[v], 3) for v in auxiliary_codes} == found
        assert len(set(lookup)) == 8
        missing = int(bond["missing word"][::-1], 2)
        additions = [int((lookup[group] == missing).sum()) for group in physical_deletions]
        assert [i for i, count in enumerate(additions) if count] == bond["raw source law deletions opening the missing word"]
        result["intermediate relations"].append({
            "readings": bond["readings"], "actual words": sorted(found),
            "missing word": bond["missing word"], "raw states added per law deletion": additions,
        })

    required_masks = {mask for masks in intermediate for mask in masks}
    candidates, coverage = raw_bond_locality(*eight, required_masks)
    assert all(not row["determining lower bonds"] for row in coverage.values())
    result["intermediate first-bond locality"] = {
        "first agreements unread at all source knots": candidates,
        "certificate functions": coverage,
    }
    result["seconds"] = perf_counter() - start
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"knots": list(result["chains"]), "verified intermediate functions": len(coverage),
                      "seconds": result["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
