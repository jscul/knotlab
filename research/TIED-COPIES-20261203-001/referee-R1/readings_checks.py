"""Controls for the finite-stage reader with direct allowed-state enumeration."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from readings import PATTERNS, Stage, gate, grow, plain_crossings, split, tensor_stage


def held(knots):
    return sorted({x for knot in knots for x in knot})


def satisfies(knot, state):
    a, b, c = knot
    return state[a] != state[b] or state[b] != state[c]


def states(knots):
    distinctions = held(knots)
    for bits in product((0, 1), repeat=len(distinctions)):
        state = dict(zip(distinctions, bits))
        if all(satisfies(knot, state) for knot in knots):
            yield state


def words(rows, distinctions):
    return {tuple(state[x] for x in distinctions) for state in rows}


def gate_by_enumeration(knots):
    projections = list(states(knots))
    if not projections:
        return "no allowed state"
    distinctions = held(knots)
    if any(len(words(projections, (x,))) != 2 for x in distinctions):
        return "frozen distinction"
    if any(len(words(projections, pair)) != 4 for pair in combinations(distinctions, 2)):
        return "tied pair"
    recorded = set(knots)
    for triple in combinations(distinctions, 3):
        expected = 6 if triple in recorded else 8
        if len(words(projections, triple)) != expected:
            return "unexpected triple relation"
    return "faithful"


def compare_small_gates(masks):
    possible = tuple(combinations(range(5), 3))
    counts = Counter()
    examples = {}
    for use in masks:
        knots = tuple(knot for i, knot in enumerate(possible) if use >> i & 1)
        expected = gate_by_enumeration(knots)
        renamed = tuple(tuple(41 - 7 * x for x in knot) for knot in reversed(knots))
        assert gate(knots) == gate(renamed) == (expected == "faithful"), (knots, expected)
        counts[expected] += 1
        examples.setdefault(expected, knots)
    return {"stages": len(masks), "renamings": len(masks), "outcomes": counts, "examples": examples}


def reading_row(state, height, bottom_width, loose_blocks):
    row = {}
    first = {block: state[bottom_width + block] if block in loose_blocks
             else int(sum(state[x] for x in range(3 * block, 3 * block + 3)) >= 2)
             for block in range(bottom_width // 3)}
    row[height - 1] = first
    for level in range(height - 2, -1, -1):
        source = row[level + 1]
        row[level] = {i: int(sum(source[3 * i + s] for s in range(3)) >= 2)
                      for i in range(len(source) // 3)}
    return row


def direct_read(knots, height, facts):
    """Collapse each entirely loose bottom block to its freely attainable reading."""
    width = 3 ** (height + 1)
    active_blocks = {x // 3 for x in held(knots)}
    loose_blocks = set(range(width // 3)) - active_blocks
    distinctions = sorted({x for block in active_blocks for x in range(3 * block, 3 * block + 3)}
                          | {width + block for block in loose_blocks})
    projections = {fact: set() for fact in facts}
    loosens = {fact: set() for fact in facts}
    for bits in product((0, 1), repeat=len(distinctions)):
        state = dict(zip(distinctions, bits))
        violations = [i for i, knot in enumerate(knots) if not satisfies(knot, state)]
        if len(violations) > 1:
            continue
        reads = reading_row(state, height, width, loose_blocks)
        for level, triple in facts:
            word = tuple(reads[level][x] for x in triple)
            if not violations:
                projections[level, triple].add(word)
            elif word[0] == word[1] == word[2]:
                loosens[level, triple].add(violations[0])
    needs = {fact: None if any(len(set(word)) == 1 for word in projections[fact])
             else tuple(sorted(loosens[fact])) for fact in facts}
    return projections, needs, 1 << len(distinctions)


def compare_reading(knots, height, crossings):
    top = (0, (0, 1, 2))
    facts = [top, *((level, triple) for level, triples in crossings.items() for triple in triples)]
    projections, needs, rows = direct_read(knots, height, facts)
    with Stage(knots, height, crossings) as stage:
        result = stage.read()
        assert {fact: stage.triple_relation(*fact) for fact in facts} == projections
        assert {top: result["top need set"], **result["need sets"]} == needs
        for level, triple in facts:
            for index in range(len(knots)):
                predicted_bound = needs[level, triple] is not None and index not in needs[level, triple]
                assert stage.bound(level, triple, omit=index) == predicted_bound
    expected_strict = needs[top] == tuple(range(len(knots))) and all(need is not None for need in needs.values())
    assert result["strict"] == expected_strict
    return {"compressed assignments": rows, "knots": len(knots), "readings": len(facts),
            "deletion comparisons": len(facts) * len(knots), "strict": result["strict"],
            "top words": len(projections[top]), "work groups": result["groups"]}


def compare_split(knots, part_indices):
    part = tuple(knot for i, knot in enumerate(knots) if i in part_indices)
    rest = tuple(knot for i, knot in enumerate(knots) if i not in part_indices)
    shared = sorted(set(held(part)) & set(held(rest)))
    left, right = words(states(part), shared), words(states(rest), shared)
    actual = split(knots, part_indices)
    assert (actual["shared"], actual["S states on I"], actual["T states on I"]) == (len(shared), len(left), len(right))
    assert actual["T does not reach S"] == (left <= right)
    assert actual["S does not reach T"] == (right <= left)
    assert actual["two-way"] == (left == right)
    return actual


def check_plain_towers(names, heights):
    rows = []
    six_words = {word for word in product((0, 1), repeat=3) if len(set(word)) == 2}
    for name in names:
        cover = PATTERNS[name]
        for height in heights:
            start = perf_counter()
            knots = tensor_stage(cover, height)
            assert len(knots) == len(set(knots)) == len(cover) ** height
            with Stage(knots, height, plain_crossings(cover, height)) as stage:
                reading = stage.read()
                assert stage.triple_relation(0, (0, 1, 2)) == six_words
            reading_seconds = perf_counter() - start
            start = perf_counter()
            assert gate(knots)
            gate_seconds = perf_counter() - start
            assert reading["strict"]
            group_size = len(cover) ** (height - 1)
            assert reading["groups"] == [group_size] * len(cover)
            if height > 1:
                predecessor = tensor_stage(cover, height - 1)
                for rule in ("copy", "write"):
                    assert grow(cover, predecessor, rule) == tuple(sorted(knots))
            rows.append({"cover": name, "height": height, "knots": len(knots), "work groups": reading["groups"],
                         "reading seconds": round(reading_seconds, 5), "gate seconds": round(gate_seconds, 5)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    p6 = PATTERNS["P6"]
    plain = tensor_stage(p6, 2)
    pair = plain[:6] + plain[18:24]
    result = {"gate": compare_small_gates((*range(32), 1023) if args.pilot else range(1024)),
              "plain towers": check_plain_towers(("P6",) if args.pilot else PATTERNS, (1, 2, 3)),
              "first cover readings": {name: compare_reading(cover, 1, {}) for name, cover in PATTERNS.items()},
              "part projections": {
                  "shared restrictions in one direction": compare_split(tuple(combinations(range(4), 3)), [0]),
                  "no shared distinctions": compare_split(((0, 1, 2), (3, 4, 5)), [0]),
                  "plain copies sharing two blocks": compare_split(pair, range(6)),
              }}
    if args.pilot:
        result["height 2 readings"] = {"one plain copy": compare_reading(pair[:6], 2, {1: p6})}
    else:
        result["height 2 readings"] = {
            "two plain copies sharing two blocks": compare_reading(pair, 2, {1: p6}),
            "the same two copies with one knot removed": compare_reading(pair[1:], 2, {1: p6}),
        }
    result.update({"pilot": args.pilot, "elapsed seconds": round(perf_counter() - start, 5),
                   "peak resident KiB": getrusage(RUSAGE_SELF).ru_maxrss,
                   "memory cap KiB": 2_343_750, "numerical threads": 1,
                   "reader SHA-256": sha256(Path(__file__).with_name("readings.py").read_bytes()).hexdigest(),
                   "gate comparison": "Enumerated assignments, including every word of every held triple",
                   "reader comparison": "Enumerated allowed assignments and assignments violating exactly one knot"})
    output = json.dumps(result, indent=2) + "\n"
    if args.output is None:
        print(output, end="")
    else:
        with args.output.open("x") as handle:
            handle.write(output)


if __name__ == "__main__":
    main()
