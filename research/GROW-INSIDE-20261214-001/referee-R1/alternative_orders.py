"""Exact, deterministic inside-birth comparisons from the registered start."""

import argparse
import json
from pathlib import Path
import sys


REFEREE = Path(__file__).resolve().parents[2] / "DEEP-PARTS-20261214-001" / "referee-R1"
sys.path.insert(0, str(REFEREE))
from law import BDD, seed_part, step


def joint_blocks(parts):
    return [(part, block) for part in parts for block in part.blocks if block.joint]


def literal_relation(parts):
    result = 1
    for part in parts:
        result = BDD.and_(result, BDD.parity(part.names, part.parity))
        for block in part.blocks:
            result = BDD.and_(result, block.physical_root())
    return result


def mixed(names):
    all_zero = all_one = 1
    for name in names:
        letter = BDD.bit(name)
        all_zero = BDD.and_(all_zero, BDD.not_(letter))
        all_one = BDD.and_(all_one, letter)
    return BDD.not_(BDD.or_(all_zero, all_one))


def literal_birth(part, payments, fresh):
    """Apply the two required completions directly to the named predicate."""
    x, y = payments
    previous = literal_relation((part,))
    same = BDD.and_(BDD.restrict(previous, {x: 0, y: 0}),
                    BDD.restrict(previous, {x: 1, y: 1}))
    opposite = BDD.and_(BDD.restrict(previous, {x: 0, y: 1}),
                        BDD.restrict(previous, {x: 1, y: 0}))
    completed = BDD.choose(BDD.parity(fresh, 1), same, opposite)
    return BDD.and_(mixed(fresh), completed)


def pay(parts, part, payments, fresh):
    children = step(part, *payments, fresh)
    assert children, (payments, fresh)
    assert literal_relation(children) == literal_birth(part, payments, fresh)
    return [p for p in parts if p is not part] + children


def registered_start():
    parts = [seed_part()]
    for pair, fresh in [((1, 2), tuple(range(9, 15))), ((3, 4), tuple(range(15, 21)))]:
        part = next(p for p in parts if set(pair) <= set(p.names))
        parts = pay(parts, part, pair, fresh)
    assert sorted(len(block.names) for part in parts for block in part.blocks) == [6, 10]
    [(part, block)] = joint_blocks(parts)
    assert len(part.names) == 16 and block.word_count == 30
    assert block.root == BDD.or_(BDD.not_(BDD.bit(15)), mixed(range(5, 9)))
    assert sorted(block.groups) == [(5,), (6,), (7,), (8,), tuple(range(15, 21))]
    [bystander] = [b for b in part.blocks if b is not block]
    assert bystander.groups == (tuple(range(9, 15)),) and bystander.root == 1
    return parts


def largest_groups(block):
    """Pay the least name from each of the two largest variable groups."""
    ordered = sorted(block.groups, key=lambda g: (len(g), min(g)), reverse=True)
    return tuple(sorted(map(min, ordered[:2])))


def oldest_and_newest(block):
    """Pay the least and greatest names of the whole condition."""
    return min(block.names), max(block.names)


def same_growing_predicate(block, birth):
    """Check the proposed closed form on every compressed word at once."""
    singleton_names = sorted(g[0] for g in block.groups if len(g) == 1)
    grouped = [g for g in block.groups if len(g) > 1]
    assert singleton_names == [5, 6, 7]
    assert sorted(map(len, grouped)) == [4] * (birth - 1) + [5, 6]
    all_zero = all_one = 1
    for name in singleton_names:
        letter = BDD.bit(name)
        all_zero = BDD.and_(all_zero, BDD.not_(letter))
        all_one = BDD.and_(all_one, letter)
    parity_for_zero = BDD.parity((g[0] for g in grouped), (birth - 1) % 2)
    excluded = BDD.choose(parity_for_zero, all_zero, all_one)
    assert block.root == BDD.not_(excluded)
    assert block.word_count == 7 * 2 ** (birth + 1)
    assert sum(block.physical_counts) == 7 * 14 ** (birth - 1) * 30 * 62


def describe(parts, block):
    literal = block.physical_root()
    literal_counts = BDD.parity_counts(literal, dict.fromkeys(block.names, (1, 1)))
    assert literal_counts == block.physical_counts
    factors = BDD.factors(literal)
    factor_sizes = [len(BDD.support(factor)) for factor in factors]
    factor_sizes += [1] * (len(block.names) - sum(factor_sizes))
    assert factor_sizes == [len(block.names)]
    return {
        "width": len(block.names),
        "groups": sorted(map(list, block.groups)),
        "compressed_words": block.word_count,
        "named_words_by_parity": literal_counts,
        "literal_factor_sizes": factor_sizes,
        "part_sizes": sorted(len(part.names) for part in parts),
    }


def run(choose, births):
    parts = registered_start()
    [(part, block)] = joint_blocks(parts)
    trace = [{"birth": 0, **describe(parts, block)}]
    for birth in range(1, births + 1):
        fresh = tuple(range(15 + 6 * birth, 21 + 6 * birth))
        pair = choose(block)
        assert len(set(pair)) == 2 and set(pair) <= set(block.names)
        intended = (set(block.names) - set(pair)) | set(fresh)
        parts = pay(parts, part, pair, fresh)
        saved = {"birth": birth, "paid": pair, "issued": fresh}
        successors = joint_blocks(parts)
        if not successors:
            saved.update({"dissolved": True, "parts": [
                {"parity": p.parity, "blocks": [
                    {"groups": sorted(map(list, b.groups)), "compressed_words": b.word_count}
                    for b in p.blocks]}
                for p in parts]})
            trace.append(saved)
            break
        [(part, block)] = successors
        assert set(block.names) == intended
        if choose is largest_groups:
            assert len(block.names) == 10 + 4 * birth
            same_growing_predicate(block, birth)
        trace.append({**saved, "all_unpaid_names_and_fresh_retained": True,
                      **describe(parts, block)})
    return trace


def first_birth(pair):
    parts = registered_start()
    [(part, _)] = joint_blocks(parts)
    parts = pay(parts, part, pair, tuple(range(21, 27)))
    [(_, block)] = joint_blocks(parts)
    return {"paid": pair, **describe(parts, block)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--births", type=int, default=30)
    arguments = parser.parse_args()
    traces = {choose.__name__: run(choose, arguments.births)
              for choose in (largest_groups, oldest_and_newest)}
    controls = {"oldest": first_birth((5, 6)), "newest": first_birth((15, 16))}
    print(json.dumps({"birth_limit": arguments.births, "traces": traces,
                      "first_birth_controls": controls}, indent=2))
