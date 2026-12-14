"""Check the order that pays two names of the last-issued six in the condition.

Run from the repository root. The sole imported growth code is the preceding
referee's independent decision-diagram completion law. The closed expression
and its two word counts are computed separately from that step.
"""

import argparse
import ast
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "DEEP-PARTS-20261214-001" / "referee-R1"))
from law import BDD, raw_step, normalize, seed_part


def fresh(first):
    return tuple(range(first, first + 6))


def initial():
    world = [seed_part()]
    for first, x, y in ((9, 1, 2), (15, 3, 4)):
        (part,) = world
        raw, h = raw_step(part, x, y, fresh(first), separate_fresh=True)
        world = normalize(raw, h)
    return world


def condition(world):
    # Along the tested order, both the widest condition and its mixed six
    # are unique. Neither the word-count tiebreak nor a fallback is needed.
    (part,) = world
    block, = (b for b in part.blocks if b.joint)
    other, = (b for b in part.blocks if b is not block)
    assert other.groups == (fresh(9),) and other.root == 1
    last_six, = (g for g in block.groups if len(g) > 1)
    assert len(last_six) == 6
    return part, block, last_six


def pay(world, pair, new_six):
    part, old, last_six = condition(world)
    assert set(pair) < set(last_six) and len(set(pair)) == 2
    expected = (set(old.names) - set(pair)) | set(new_six)
    raw, h = raw_step(part, *pair, new_six, separate_fresh=True)
    changed, = (b for b in raw if new_six in b.groups)
    assert len(changed.factor()) == 1
    world = normalize(raw, h)
    new_part, block, group = condition(world)
    assert set(block.names) == expected and group == new_six
    assert new_part.parity == part.parity ^ 1 and block.root == changed.root
    return world


def from_quartets(quartets, last_six):
    """Direct conjunction over the four-name remainders, read newest to oldest."""
    preceding_parity = BDD.bit(last_six[0])
    result = 1
    for quartet in reversed(quartets):
        all_zero, all_one = 1, 1
        for x in quartet:
            all_zero = BDD.and_(all_zero, BDD.not_(BDD.bit(x)))
            all_one = BDD.and_(all_one, BDD.bit(x))
        constant = BDD.or_(all_zero, all_one)
        forbidden = BDD.and_(constant, preceding_parity)
        result = BDD.and_(result, BDD.not_(forbidden))
        preceding_parity = BDD.xor(BDD.not_(preceding_parity), BDD.parity(quartet, 1))
    return result


def measured(block):
    """Read the published signature directly from the actual decision diagram."""
    fibers = {g[0]: (1, 1) for g in block.groups}
    marginal = []
    for group in block.groups:
        symbol = group[0]
        fibers[symbol] = (0, 1)
        ones = sum(BDD.parity_counts(block.root, fibers))
        marginal.append((len(group), ones))
        fibers[symbol] = (1, 1)
    return len(block.groups), block.word_count, tuple(block.parities), tuple(sorted(marginal))


def expected_signature(birth, even, odd):
    total = even + odd
    marginal = ((1, total // 2),) * (4 * (birth + 1)) + ((6, odd),)
    return 5 + 4 * birth, total, (0, 1), marginal


def verify_projection(block, quartets, last_six):
    """Explicit three-of-four witness for every old letter against the newest parity."""
    q = last_six[0]
    physical_names = [name for quartet in quartets for name in quartet]
    for x in physical_names:
        fixed = {letter: int(letter == quartet[0] and x not in quartet)
                 for quartet in quartets for letter in quartet if x != letter}
        restricted = BDD.restrict(block.root, fixed)
        assert BDD.support(restricted) == {x, q}
        allowed = [BDD.restrict(restricted, {x: a, q: b})
                   for a in (0, 1) for b in (0, 1)]
        assert allowed.count(1) == 3
    return len(physical_names)


def verify_part(part, block):
    companion, = (b for b in part.blocks if b is not block)
    physical = block.physical_root()
    mixed_six = companion.physical_root()
    total = BDD.parity(part.names, part.parity)
    whole = BDD.and_(total, BDD.and_(physical, mixed_six))
    assert BDD.forget(whole, companion.names) == physical
    assert BDD.forget(whole, block.names) == mixed_six
    assert BDD.factors(physical) == {physical}
    assert BDD.factors(whole) == {whole}
    assert BDD.support(physical) == set(block.names)
    assert BDD.support(whole) == set(part.names)


def check_archive(path, seed, samples):
    with path.open() as f:
        archive = json.load(f)
    assert len(archive) == samples
    rng = Random(seed)
    last_completed = Counter()
    comparisons = 0
    for trajectory in archive:
        world = initial()
        for attempt, row in enumerate(trajectory, 1):
            _, block, group = condition(world)
            pair = rng.sample(list(group), 2)
            if "end" in row:
                assert row["end"] == "size limit"
                assert len(block.groups) <= 22 < len(block.groups) + 4
                last_completed[row["t"]] += 1
                assert row["t"] == attempt - 1 == 4
                break
            assert row["t"] == attempt
            world = pay(world, pair, fresh(15 + 6 * attempt))
            _, block, _ = condition(world)
            assert len(world) == row["parts"] and row["new_sig"]
            if "groups" in row:  # Pilot rows did not record this field.
                assert row["groups"] == 1
            assert len(block.names) == row["width"] and block.word_count == row["words"]
            assert len(block.groups) == row["vars"]
            assert measured(block) == ast.literal_eval(row["sig"])
            comparisons += 1
        else:
            raise AssertionError("Uncensored source history")
    return {"runs": samples, "seed": seed, "completed_births_checked": comparisons,
            "censor_counts_by_last_completed_birth": dict(last_completed)}


def run(births, pair_checks, archives):
    start_time = perf_counter()
    world = initial()
    quartets = [(5, 6, 7, 8)]
    even, odd = 16, 14
    rows = []
    all_pairs = []
    for birth in range(births + 1):
        part, block, group = condition(world)
        assert part.parity == birth % 2
        assert len(block.names) == 10 + 4 * birth
        assert BDD.support(block.root) == {g[0] for g in block.groups}
        assert block.root == from_quartets(quartets, group)
        assert measured(block) == expected_signature(birth, even, odd)
        witnesses = verify_projection(block, quartets, group)
        verify_part(part, block)
        rows.append({"birth": birth, "names": len(block.names), "variables": len(block.groups),
                     "words": block.word_count, "words_new_parity_0": even,
                     "words_new_parity_1": odd, "compressed_factors": len(block.factor()),
                     "physical_condition_factors": 1, "physical_whole_part_factors": 1,
                     "companion_names": 6, "total_parity": part.parity,
                     "untouched_sixes_in_condition": 1, "three_of_four_witnesses": witnesses,
                     "elapsed_seconds": round(perf_counter() - start_time, 4)})
        if birth == births:
            break
        new_six = fresh(21 + 6 * birth)
        if birth in pair_checks:
            for pair in combinations(group, 2):
                result = pay(world, pair, new_six)
                _, alternate, _ = condition(result)
                remainder = tuple(x for x in group if x not in pair)
                assert alternate.root == from_quartets(quartets + [remainder], new_six)
            all_pairs.append({"after_birth": birth, "tested_pairs": 15})
        pair = group[:2]
        world = pay(world, pair, new_six)
        quartets.append(group[2:])
        even, odd = 8 * (even + odd), 6 * even + 8 * odd
    result = {
        "order": "two names of the most recently issued six in the condition",
        "path": "take the two smallest of the eligible six after testing the stated alternatives",
        "units": "compressed words have one bit per explicit letter and one for the mixed six",
        "factor_test": "finest products on the raw changed relation before normalization",
        "timings": "elapsed wall time, one core",
        "rows": rows, "all_pair_checks": all_pairs,
    }
    if archives:
        result["archive_replay"] = [
            check_archive(HERE.parent / "results" / f"newest_{s}_{n}_30.json", s, n)
            for s, n in ((1, 5), (12, 50))]
    result["elapsed_seconds"] = round(perf_counter() - start_time, 4)
    result["peak_rss_kib"] = getrusage(RUSAGE_SELF).ru_maxrss
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--births", type=int, required=True)
    parser.add_argument("--pair-check-after", type=int, nargs="*", default=[])
    parser.add_argument("--archives", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.births, set(args.pair_check_after), args.archives), indent=2))
