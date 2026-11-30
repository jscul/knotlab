"""Targeted countercheck: can the four laws already occur in a census start?

The test checks both cyclic readings of each such arrangement. This is a
targeted witness search, not an enumeration of arbitrary majority blocks.
"""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "NAE-LAYER-20261127-001/referee-R1"))
from growth_rule import advance, supports_of


def cycles(supports):
    for i, center in enumerate(supports):
        if len(center) != 3:
            continue
        partners = [[(j, tuple(y for y in row if y != x))
                     for j, row in enumerate(supports)
                     if i != j and len(row) == 3 and set(row) & set(center) == {x}]
                    for x in center]
        for surround in product(*partners):
            pairs = [pair for _, pair in surround]
            if len(set().union(*pairs)) != 6:
                continue
            laws = sorted([i] + [j for j, _ in surround])
            for shift in (1, 2):
                groups = sorted(tuple(sorted(pair + (center[(p + shift) % 3],)))
                                for p, pair in enumerate(pairs))
                yield laws, groups


def verify(supports, blocks):
    n = len(set().union(*supports))
    universe = (1 << (1 << n)) - 1
    # These bit tables contain one entry per joint assignment.
    tables = []
    for x in range(n):
        repeat = 1 << x
        ones = (1 << repeat) - 1
        tables.append((universe // ((1 << (2 * repeat)) - 1)) * (ones << repeat))
    constraints = []
    for knot in supports:
        positive, negative = 0, universe
        for x in knot:
            positive |= tables[x]
            negative &= tables[x]
        constraints.append(positive & ~negative)
    readings = [(tables[a] & tables[b]) | (tables[a] & tables[c]) | (tables[b] & tables[c])
                for a, b, c in blocks]

    def allowed(skip=-1):
        good = universe
        for j, constraint in enumerate(constraints):
            if j != skip:
                good &= constraint
        return good

    valid = allowed()
    words = {}
    for word in product((0, 1), repeat=3):
        row = valid
        for weight, values in zip(word, readings):
            row &= values if weight else ~values
        words["".join(map(str, word))] = row.bit_count()
    excluded = ((readings[0] & readings[1] & readings[2]) |
                (~(readings[0] | readings[1] | readings[2]) & universe))
    needed = [i for i in range(len(supports)) if excluded & allowed(i)]
    functions = []
    for knot in supports:
        fibers = [valid]
        for x in knot:
            fibers = [part for row in fibers for part in (row & tables[x], row & ~tables[x]) if part]
        functions.append([not any(row & output and row & ~output for row in fibers) for output in readings])
    return {"states": valid.bit_count(), "words": words, "needed": needed,
            "one_knot_determines_reading": [any(column) for column in zip(*functions)]}


def probe(pilot):
    catalogue = json.loads((RESEARCH / "FORBID-EDITS-20261126-001/starts.json").read_text())
    sample = {int(json.loads(line)["start"].split()[-1])
              for path in (RESEARCH / "CHAIN-STEP-20261127-001/out").glob("cs_*.jsonl")
              for line in path.read_text().splitlines()}
    finished = {json.loads(line)["start"] for path in (HERE.parent / "out").glob("maj_*.jsonl")
                for line in path.read_text().splitlines()}
    examples = []
    candidate_count = Counter({key: 0 for key in ('whole_census_starts_carrying_the_four_laws',
                              'planned_starts_carrying_the_four_laws', 'archived_starts_carrying_the_four_laws')})
    planned_cases = {}
    for index, start in enumerate(catalogue):
        old = supports_of(start)
        pairs = list(cycles(old))
        if not pairs:
            continue
        candidate_count["whole_census_starts_carrying_the_four_laws"] += 1
        if index in sample:
            candidate_count["planned_starts_carrying_the_four_laws"] += 1
        if index in finished:
            candidate_count["archived_starts_carrying_the_four_laws"] += 1
        # Test the first funded, capped example and the first arrangement on
        # every matching member of the planned sample.
        if examples and index not in sample:
            continue
        grown = advance(old)
        if index in sample:
            planned_cases[index] = {"status": grown.status, "capped": len(set().union(*grown.supports)) <= 22}
        if grown.status != "funded" or len(set().union(*grown.supports)) > 22:
            continue
        laws, blocks = pairs[0]
        # A pilot runs exactly the first example, including its grown stage.
        data = [verify(s, blocks) for s in (old, grown.supports)]
        if not all(d["needed"] == laws and not any(d["one_knot_determines_reading"])
                   and [w for w, c in d["words"].items() if c == 0] == ["000", "111"]
                   for d in data):
            continue
        examples.append({"census_index": index, "in_sample": index in sample, "in_finished": index in finished,
                         "start_knots": old, "grown_knots": grown.supports,
                         "blocks": blocks, "start": data[0], "round_one": data[1]})
        if pilot:
            break
    return {"search": "four ternary laws in the start with nine distinct members",
            "candidates": dict(candidate_count), "planned_four_law_starts": planned_cases, "verified_examples": examples}


def first_exchange():
    data = json.loads((HERE.parent / "post/first_hit.json").read_text())
    # Preserve rounds of arrival, the original knots and birth inputs.
    swaps = [(0, 1), (3, 5), (4, 6), (7, 8), (11, 13), (12, 14),
             (15, 17), (16, 18), (23, 25), (24, 26)]
    mapping = {u: v for a, b in swaps for u, v in ((a, b), (b, a))}
    def transform(knots):
        return sorted(tuple(sorted(mapping.get(v, v) for v in k)) for k in knots)
    def normalize(knots):
        return sorted(tuple(sorted(k)) for k in knots)
    counts = [3, 7, 13]
    stage = data["round 2"]["knots"]
    assert all(transform(stage[:end]) == normalize(stage[:end]) for end in counts)
    first_row = json.loads((HERE.parent / "out/maj_0.jsonl").read_text().splitlines()[0])["rounds"][1]
    first, other = [ex["blocks"] for ex in first_row["examples"]]
    assert first_row["bound triples"] == 2
    assert transform(first) == normalize(other) and transform(other) == normalize(first)
    return {"renaming_swaps_all_others_fixed": swaps,
            "preserved_knots_at_rounds_0_1_2": counts,
            "exchanged_block_triples_at_round_one": [first, other]}


if __name__ == "__main__":
    begin = perf_counter()
    pilot = sys.argv[1:] == ["--pilot"]
    result = probe(pilot)
    result["first_hit_exchange"] = first_exchange()
    print(f"{'Pilot' if pilot else 'Targeted check'} in {perf_counter() - begin:.3f} seconds")
    if not pilot:
        (HERE / "inheritance.json").write_text(json.dumps(result, indent=2) + "\n")
