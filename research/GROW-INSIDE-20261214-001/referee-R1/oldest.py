"""Oldest-name referee replay and an independent count by successive substitutions.

Only the previous referee's decision-diagram implementation of the birth law is
imported. The comparison uses the archived data after the replay.
"""

import argparse
import ast
from collections import deque
from functools import cache
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "DEEP-PARTS-20261214-001" / "referee-R1"))
import law


def local_checks():
    """Compare the three substitutions to all completions of the paid letters."""
    checks = []
    for pairs_paid in (1, 2, 3):
        names_left = 6 - 2 * pairs_paid
        size = names_left + pairs_paid
        legal = set()
        counts = [0, 0]
        for word in product((0, 1), repeat=size):
            letters = word[:names_left]
            fresh = word[names_left:]
            candidates = [[(0, 0), (1, 1)] if odd else [(0, 1), (1, 0)] for odd in fresh]
            completions = [letters + sum(paid, ()) for paid in product(*candidates)]
            all_mixed = all(0 in old and 1 in old for old in completions)
            assert all_mixed == (0 in fresh or (0 in letters and 1 in letters))
            old_parity = (pairs_paid + sum(word)) % 2
            assert all(sum(old) % 2 == old_parity for old in completions)
            if all_mixed:
                counts[old_parity] += 1
                legal.add(word)
        assert len(legal) < 2**size
        for i in range(size):
            assert len({w[:i] + w[i + 1:] for w in legal}) == 2**(size - 1)
        assert all(counts)
        checks.append({"pairs_paid": pairs_paid, "variables": size,
                       "counts_by_old_parity": counts, "all_one_variable_deletions_free": True})
    return checks


@cache
def counts(expansions):
    """Counts of compressed words for a specified original parity (even, odd)."""
    if expansions == 0:
        return 1, 1
    complete, slots = 1, 3
    while complete + slots <= expansions:
        complete += slots
        slots *= 3
    extra = expansions - complete
    child_slots = slots // 3
    complete_child = (complete - 1) // 3
    child_counts = [counts(complete_child + min(child_slots, max(0, extra - i * child_slots)))
                    for i in range(3)]
    (e1, o1), (e2, o2), (e3, o3) = child_counts
    even = o1 * e2 * e3 + e1 * o2 * e3 + e1 * e2 * o3
    odd = e1 * e2 * e3 + o1 * o2 * e3 + o1 * e2 * o3 + e1 * o2 * o3
    return even, odd


def expected_words(birth):
    expansions, partial = divmod(birth + 1, 3)
    this_count = sum(counts(expansions))
    if partial == 0:
        return this_count
    next_count = sum(counts(expansions + 1))
    return 2 * next_count + (8 * this_count if partial == 1 else 0)


def parity_formula(birth):
    """Construct the predicted compressed relation using only the issue order.

    The oldest queue starts with names 3 through 8. At study birth zero one
    pair of this six has already paid for the six beginning with name 15.
    """
    queue = deque((3,))
    complete, partial = divmod(birth + 1, 3)
    expansions = {}
    for group in range(complete):
        old = queue.popleft()
        children = tuple(15 + 18 * group + 6 * i for i in range(3))
        expansions[old] = children
        queue.extend(children)
    partial_group = queue[0] if partial else None
    current = {}
    for old in queue:
        if old != partial_group:
            current[old] = (tuple(range(old, old + 6)),)
    constraints = []
    bdd = law.BDD

    def value(old):
        if old in expansions:
            children = [value(child) for child in expansions[old]]
            x, y, z = children
            constraints.append(bdd.not_(bdd.and_(x, bdd.and_(y, z))))
            return bdd.not_(bdd.xor(x, bdd.xor(y, z)))
        if old != partial_group:
            return bdd.bit(old)
        letters = tuple(range(old + 2 * partial, old + 6))
        children = tuple(15 + 18 * complete + 6 * i for i in range(partial))
        current[old] = (tuple((x,) for x in letters) +
                        tuple(tuple(range(x, x + 6)) for x in children))
        all_zero, all_one = 1, 1
        for x in letters:
            bit = bdd.bit(x)
            all_zero = bdd.and_(all_zero, bdd.not_(bit))
            all_one = bdd.and_(all_one, bit)
        mixed = bdd.not_(bdd.or_(all_zero, all_one))
        all_fresh_odd = 1
        for child in children:
            all_fresh_odd = bdd.and_(all_fresh_odd, bdd.bit(child))
        constraints.append(bdd.or_(mixed, bdd.not_(all_fresh_odd)))
        return bdd.parity(letters + children, 1 ^ (partial % 2))

    value(3)
    root = 1
    for condition in constraints:
        root = bdd.and_(root, condition)
    groups = sorted(g for entry in current.values() for g in entry)
    return root, groups


def signature(block):
    counts_when_one = []
    fibers = {g[0]: (1, 1) for g in block.groups}
    for group in block.groups:
        symbol = group[0]
        restricted = law.BDD.restrict(block.root, {symbol: 1})
        others = {x: values for x, values in fibers.items() if x != symbol}
        ones = sum(law.BDD.parity_counts(restricted, others))
        counts_when_one.append((len(group), ones))
    return (len(block.groups), block.word_count, block.parities, tuple(sorted(counts_when_one)))


def replay(last_birth, physical_through):
    part, = law.step(law.seed_part(), 1, 2, range(9, 15))
    raw, parity = law.raw_step(part, 3, 4, range(15, 21), separate_fresh=True)
    paid = (3, 4)
    rows = []
    signatures = []
    for birth in range(last_birth + 1):
        fresh_first = 15 + 6 * birth
        block, = [b for b in raw if fresh_first in b.names]
        expected_root, expected_groups = parity_formula(birth)
        assert block.root == expected_root and sorted(block.groups) == expected_groups
        assert law.BDD.support(block.root) == {g[0] for g in block.groups}
        assert law.BDD.factors(block.root) == {block.root}
        assert len(block.names) == 10 + 4 * birth
        assert block.word_count == expected_words(birth)
        assert block.parities == (0, 1) and not block.plain_mixed
        if birth <= physical_through:
            expanded = block.physical_root()
            assert law.BDD.support(expanded) == set(block.names)
            assert law.BDD.factors(expanded) == {expanded}
        parts = law.normalize(raw, parity)
        part, = parts
        joint, = [b for b in part.blocks if b.joint]
        outside, = [b for b in part.blocks if b is not joint]
        assert joint.root == block.root and outside.groups == (tuple(range(9, 15)),)
        assert outside.root == 1
        sig = signature(joint)
        signatures.append(sig)
        rows.append({"birth": birth, "paid": paid, "names": len(joint.names),
                     "variables": len(joint.groups), "untouched_sixes": sum(len(g) == 6 for g in joint.groups),
                     "words": joint.word_count, "compressed_factors": 1,
                     "literal_name_factors": 1 if birth <= physical_through else None})
        if birth != last_birth:
            paid = tuple(sorted(joint.names)[:2])
            first = fresh_first + 6
            raw, parity = law.raw_step(part, *paid, range(first, first + 6), separate_fresh=True)

    old_data = json.loads((HERE.parent / "results" / "oldest_13_1_30.json").read_text())
    archive, = old_data
    matched = 0
    for recorded in archive:
        birth = recorded["t"]
        if "width" not in recorded or birth > last_birth:
            continue
        row = rows[birth]
        assert [recorded[k] for k in ("width", "vars", "groups", "words", "parts")] == [
            row["names"], row["variables"], row["untouched_sixes"], row["words"], 1]
        assert ast.literal_eval(recorded["sig"]) == signatures[birth]
        assert recorded["new_sig"] and signatures[birth] not in signatures[:birth]
        matched += 1
    assert matched == min(29, last_birth)
    return {"local_substitution_checks": local_checks(), "archive_rows_and_signatures_matched": matched,
            "all_reported_births_match_parity_formula": True,
            "all_reported_births_match_count_recurrence": True, "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--births", type=int, default=41)
    parser.add_argument("--physical-through", type=int, default=41)
    args = parser.parse_args()
    print(json.dumps(replay(args.births, args.physical_through), indent=2))
