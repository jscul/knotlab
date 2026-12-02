"""Check the held-pair obstruction, its hypotheses, and the second strict six-law family.

Run with --pilot for a timed prefix. The full run emits the counts as JSON.
All triples in memory use group-local, zero-based slots. The data file consumed
from the crossing-specific study supplies its chosen pool indices only.
"""

import argparse
import json
from collections import Counter
from itertools import combinations, permutations, product
from math import prod
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver


RESEARCH = Path(__file__).resolve().parents[2]
BINARY_TRIPLES = tuple(product(range(2), repeat=3))
SIX = ((0, 0, 0), (0, 0, 1), (1, 1, 0), (1, 1, 1), (2, 2, 0), (2, 2, 2))
SEVEN = ((0, 0, 0), (0, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 1), (2, 1, 2), (2, 2, 2))


def encode(digits):
    index = 0
    for digit in digits:
        index = 3 * index + digit
    return index


def tower_law(letters):
    return tuple(encode(word) for word in zip(*letters, strict=True))


def tower(pattern, height):
    if not height:
        return [(0, 0, 0)]
    return [tower_law(letters) for letters in product(pattern, repeat=height)]


def shared_pairs(law):
    return [(g, h, law[g], law[h]) for g, h in combinations(range(3), 2)]


def parts(laws):
    pending = set(laws)
    holders = {}
    for law in laws:
        for pair in shared_pairs(law):
            holders.setdefault(pair, []).append(law)
    answer = []
    while pending:
        part = [pending.pop()]
        for law in part:
            for pair in shared_pairs(law):
                for other in holders.pop(pair, []):
                    if other in pending:
                        pending.remove(other)
                        part.append(other)
        answer.append(len(part))
    return sorted(answer)


def faithful_crossings(laws, width):
    """All same-group cases are free by opposite group constants. Group-constant
    assignments give all six unequal words on every transversal. It suffices
    to ask for 000 on each absent held transversal, also giving 111 by a flip.
    """
    held = [sorted({law[g] for law in laws}) for g in range(3)]
    present = set(laws)
    tested = 0
    with Solver() as solver:
        for law in laws:
            literal = raw_literals(law, width)
            solver.add_clause(literal)
            solver.add_clause([-x for x in literal])
        for triple in product(*held):
            if triple in present:
                continue
            assert solver.solve(assumptions=[-x for x in raw_literals(triple, width)])
            tested += 1
    return tested


def raw_literals(law, width):
    return [1 + g * width + slot for g, slot in enumerate(law)]


def cube_checks(pilot):
    masks = (1, 15, 22, 57, 127, 255) if pilot else range(1, 256)
    counts = Counter()
    for mask in masks:
        pattern = [t for index, t in enumerate(BINARY_TRIPLES) if mask & (1 << index)]
        counts["nonempty patterns"] += 1
        sizes = parts(pattern)
        sufficiently_many = all(len({t[g] for t in pattern}) == 2 for g in range(3))
        if sufficiently_many:
            counts["using two slots of each group"] += 1
        for h in (1, 2, 3):
            target = tower(pattern, h)
            expected = sorted(prod(xs) for xs in product(sizes, repeat=h))
            assert parts(target) == expected
            counts["component-size lists checked"] += 1
        if len(sizes) != 1 or not sufficiently_many:
            continue
        counts["connected using two slots of each group"] += 1
        pairs = []
        for g in range(3):
            pairs.append(next((x, y) for x, y in combinations(pattern, 2)
                              if x[g] != y[g] and all(x[j] == y[j] for j in range(3) if j != g)))
        eight = {tower_law(letters) for letters in product(*pairs)}
        slots = [set(x[g] for x in eight) for g in range(3)]
        assert all(len(s) == 2 for s in slots)
        assert eight == set(product(*slots)) and eight <= set(target)
        counts["complete eight-law sets found by the construction at height 3"] += 1
    broken_counts = Counter()
    for bits in product(range(2), repeat=6):
        broken = sum(bits[a] == bits[2 + b] == bits[4 + c] for a, b, c in BINARY_TRIPLES)
        broken_counts[broken] += 1
    assert sum(broken_counts.values()) == 64 and broken_counts[1] == 0
    return {"patterns on two slots per group": counts,
            "states by number of failed laws in the complete eight": broken_counts}


def one_slot(pilot):
    pattern = [(0, b, c) for b, c in product(range(2), repeat=2)]
    height = 2 if pilot else 3
    laws = sorted(tower(pattern, height))
    pairs = set()
    checked = 0
    for length, law in enumerate(laws, 1):
        keys = set(shared_pairs(law))
        assert length == 1 or keys & pairs
        pairs.update(keys)
        checked += faithful_crossings(laws[:length], 3 ** height)
    return {"input slots per group": [1, 2, 2], "height": height,
            "occupied slots per group": [len({t[g] for t in laws}) for g in range(3)],
            "pair-legal births after one founder": len(laws) - 1,
            "faithful prefixes": len(laws), "absent held transversal projections checked": checked}


def supplied_start(pilot):
    height = 2 if pilot else 3
    laws = tower(SEVEN, height)
    width = 3 ** height
    origin = laws.index(tower_law([SEVEN[3]] * height))
    partner = laws.index(tower_law([SEVEN[4]] * height))
    omit = laws[origin]
    assert sum(t[0] == omit[0] for t in laws) == 1
    assert set(shared_pairs(omit)) & set(shared_pairs(laws[partner]))
    absent_full = faithful_crossings(laws, width)
    absent_missing = faithful_crossings(laws[:origin] + laws[origin + 1:], width)
    with Solver() as solver:
        switches = [1 + 3 * width + i for i in range(len(laws))]
        for t, switch in zip(laws, switches, strict=True):
            raw = raw_literals(t, width)
            solver.add_clause([-switch] + raw)
            solver.add_clause([-switch] + [-x for x in raw])

        def is_forced(index, among):
            active = [switches[j] for j in among if j != index]
            return not solver.solve(assumptions=active + [-x for x in raw_literals(laws[index], width)])

        forced = [i for i in range(len(laws)) if is_forced(i, range(len(laws)))]
        assert all(is_forced(i, forced) for i in forced)
    pending = set(range(len(laws))) - set(forced)
    known_pairs = {pair for i in forced for pair in shared_pairs(laws[i])}
    if not known_pairs:
        founder = min(pending)
        pending.remove(founder)
        known_pairs.update(shared_pairs(laws[founder]))
    while pending:
        available = [i for i in sorted(pending) if known_pairs.intersection(shared_pairs(laws[i]))]
        assert available
        for i in available:
            pending.remove(i)
            known_pairs.update(shared_pairs(laws[i]))
    return {"height": height, "laws": len(laws),
            "supplied faithful proper start": len(laws) - 1,
            "last law index": origin, "last law": [x - 1 for x in raw_literals(omit, width)],
            "held-pair partner index": partner,
            "held-pair partner": [x - 1 for x in raw_literals(laws[partner], width)],
            "absent held transversals taking 000 in the full stage": absent_full,
            "absent held transversals taking 000 in the proper start": absent_missing,
            "laws forced by the others": len(forced),
            "also forced by their own set": len(forced),
            "least supplied laws for a faithful held-pair route": max(1, len(forced)),
            "subsequent pair-legal births": len(laws) - max(1, len(forced))}


def reduced(values):
    return [int(sum(values[i:i + 3]) >= 2) for i in range(0, len(values), 3)]


def local_image(pattern):
    top_counts = Counter()
    for values in product(range(2), repeat=9):
        if any(values[a] == values[3 + b] == values[6 + c] for a, b, c in pattern):
            continue
        top_counts["".join(map(str, reduced(values)))] += 1
    assert len(top_counts) == 6 and "000" not in top_counts and "111" not in top_counts
    return top_counts


def labelled_class():
    perms = tuple(permutations(range(3)))
    copies = set()
    for groups in perms:
        for slots in product(perms, repeat=3):
            copies.add(tuple(sorted(tuple(slots[g][law[g]] for g in groups) for law in SIX)))
    assert len(copies) == 324
    return len(copies)


def shared_distinction_order(laws):
    held = set(enumerate(laws[0]))
    pending = list(laws[1:])
    while pending:
        reached = [law for law in pending if held.intersection(enumerate(law))]
        assert reached
        for law in reached:
            held.update(enumerate(law))
        taken = set(reached)
        pending = [law for law in pending if law not in taken]
    return len(laws)


def deletion_witnesses(height):
    levels = [tower(SIX, level) for level in range(height + 1)]
    alphabet = [tuple(c for a, _, c in SIX if a == source) for source in range(3)]
    words = list(product(range(3), repeat=height))
    total = 0
    for p, word in enumerate(words):
        a = []
        b = []
        for other in words:
            if other == word:
                a.append(0)
                b.append(0)
                continue
            ix = next(i for i in range(height) if word[i] != other[i])
            successor = int(other[ix] == (word[ix] + 1) % 3)
            a.append(successor)
            b.append(1 - successor)
        allowed = {encode(choice) for choice in product(*(alphabet[i] for i in word))}
        assert len(allowed) == 2 ** height
        for q in sorted(allowed):
            c = [int(i in allowed and i != q) for i in range(len(words))]
            values = (a, b, c)
            expected = (p, p, q)
            for depth in reversed(range(height + 1)):
                x, y, z = values
                failed = [t for t in levels[depth] if x[t[0]] == y[t[1]] == z[t[2]]]
                assert failed == [expected] and x[expected[0]] == 0
                if depth:
                    values = tuple(reduced(xs) for xs in values)
                    expected = tuple(ix // 3 for ix in expected)
            total += 1
    assert total == len(levels[-1])
    return {"height": height, "deletions": total, "unique specified failure at every layer": total,
            "top 000 witnesses": total}


def crossing_specific(pilot):
    name = RESEARCH / "STRICT-FORM-20261202-001/out/strict7_on_on.json"
    data = json.loads(name.read_text())
    subslots = tuple(product(range(3), repeat=3))
    covers = [[] for _ in SEVEN]
    pool = [tower_law((upper, raw)) for upper in SEVEN for raw in subslots]
    for index in data["stage"]:
        covers[index // 27].append(subslots[index % 27])
    local_words = [local_image(cover) for cover in covers]
    assert len(set(map(tuple, covers))) > 1
    order = [pool[i] for i in data["birth order"]]
    assert len(order) == len(set(order)) and set(order) == {pool[i] for i in data["stage"]}
    prefixes = 3 if pilot else len(order)
    pairs = set()
    for k, t in enumerate(order[:prefixes], 1):
        current = set(shared_pairs(t))
        assert k == 1 or current & pairs
        pairs.update(current)
        faithful_crossings(order[:k], 9)

    # Each majority equal to zero means at most one of its three inputs equals
    # one. Each flag must be set when at least two raw values in its block are
    # one. The at-most-one conditions on the flags suffice for an equal top 000.
    with Solver() as solver:
        for block in range(9):
            children = range(1 + 3 * block, 4 + 3 * block)
            for first, second in combinations(children, 2):
                solver.add_clause([-first, -second, 28 + block])
        for group in range(3):
            for u, v in combinations(range(28 + 3 * group, 31 + 3 * group), 2):
                solver.add_clause([-u, -v])
        switches = [37 + i for i in range(len(order))]
        for law, switch in zip(order, switches, strict=True):
            raw = raw_literals(law, 9)
            solver.add_clause([-switch] + raw)
            solver.add_clause([-switch] + [-x for x in raw])
        assert not solver.solve(assumptions=switches)
        for k, law in enumerate(order[:prefixes]):
            assert solver.solve(assumptions=switches[:k] + switches[k + 1:])
            positive = set(x for x in solver.get_model() if x > 0)
            bits = [int(i in positive) for i in range(1, 28)]
            assert reduced(reduced(bits)) == [0, 0, 0]
            failed = [t for t in order if len({bits[x - 1] for x in raw_literals(t, 9)}) == 1]
            assert failed == [law]
    held = {x for t in order for x in raw_literals(t, 9)}
    return {"pool size": len(pool), "stage size": len(order), "held distinctions": len(held),
            "laws by crossing": [len(x) for x in covers],
            "distinct local covers": len(set(map(tuple, covers))),
            "crossings whose own local image is the six unequal words": len(local_words),
            "top words of upper laws alone": sorted(local_image(SEVEN)),
            "pair-legal faithful prefixes checked": prefixes,
            "top deletion witnesses checked": prefixes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    start = monotonic()
    result = {
        "pilot": pilot,
        "binary-slot obstruction checks": cube_checks(pilot),
        "one-slot counterexample": one_slot(pilot),
        "supplied start counterexample on the seven-law pattern": supplied_start(pilot),
        "six-law family": {
            "base laws, group-local slots": SIX, "labelled patterns": labelled_class(),
            "one-layer states by top word": local_image(SIX),
            "absent held base transversals taking 000": faithful_crossings(SIX, 3),
            "base laws reached by shared distinctions": shared_distinction_order(SIX),
            "deletion and middle-layer checks": [deletion_witnesses(h) for h in range(1, 3 if pilot else 5)],
        },
        "crossing-specific stage": crossing_specific(pilot),
    }
    result["seconds"] = round(monotonic() - start, 3)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
