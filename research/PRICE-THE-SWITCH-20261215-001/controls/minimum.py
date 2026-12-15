"""Compare minimum-word updates against literal physical births."""

from argparse import ArgumentParser
from itertools import combinations, product
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from early import Diagram, SEED, launches, pay
from reconstruct import partitions


def mask(names):
    return sum(1 << (name - 1) for name in names)


def minimums(diagram, state):
    root, live = state
    names = tuple(sorted(live))

    def walk(node, index, left, word):
        if node == 1 or left < 0 or left > len(names) - index:
            return
        if node == 0:
            for suffix in combinations(names[index:], left):
                yield word | mask(suffix)
            return
        name, lo, hi = diagram.nodes[node]
        current = names[index]
        assert current <= name
        if current != name:
            lo = hi = node
        yield from walk(lo, index + 1, left, word)
        yield from walk(hi, index + 1, left - 1, word | mask((current,)))

    return set(walk(root, 0, len(live) // 4, 0))


def retained(names, rows):
    for candidate in partitions(names, len(names) // 4):
        if all(mask(one) in rows for one in product(*candidate)):
            yield candidate


def partition_update(partitions_, paid, fresh):
    answer = set()
    for candidate in partitions_:
        same = next((group for group in candidate if set(paid) <= set(group)), None)
        if same is None:
            continue
        others = [group for group in candidate if group != same]
        for row in product(*others):
            start = mask(row)
            answer.update(start | mask(two) for two in combinations(fresh, 2))
            answer.update(start | mask((survivor, new)) for survivor in set(same) - set(paid) for new in fresh)
    return answer


def fibre_update(diagram, state, old_rows, paid, fresh):
    old_payers = mask(paid)
    half = {}
    answer = set()
    for row in old_rows:
        paid_bits = row & old_payers
        if paid_bits == 0 and not diagram.allows(state[0], row | old_payers):
            answer.update(row | mask((new,)) for new in fresh)
        if paid_bits.bit_count() == 1:
            remaining = row ^ paid_bits
            half[remaining] = half.get(remaining, 0) | paid_bits
    for remaining, both in half.items():
        if both == old_payers:
            answer.update(remaining | mask(two) for two in combinations(fresh, 2))
    return answer


def check_orbits(diagram, tape, state, all_partitions):
    names = tuple(sorted(state[1]))
    old_rows = minimums(diagram, state)
    candidates = list(retained(names, old_rows)) if all_partitions else None
    fresh = tuple(range(9 + 6 * len(tape), 15 + 6 * len(tape)))
    representative = 0
    labelled = 0
    for paid, multiplicity, child in launches(diagram, state, len(tape)):
        evidence = minimums(diagram, child)
        assert evidence == fibre_update(diagram, state, old_rows, paid, fresh), (tape, paid)
        if candidates is not None:
            assert evidence == partition_update(candidates, paid, fresh), (tape, paid)
        representative += 1
        labelled += multiplicity
    return {"tape": tape, "old_minimum_words": len(old_rows), "retained_partitions": len(candidates) if candidates else None,
            "payment_representatives": representative, "labelled_payments": labelled}


def replay(diagram, tape):
    state = diagram.primitive(SEED), frozenset(SEED)
    for n, pair in enumerate(tape):
        state, status = pay(diagram, state, pair, tuple(range(9 + 6 * n, 15 + 6 * n)))
        assert status == "paid", (n, pair)
    return state


def shortcut_control():
    d = Diagram()
    tape = ((1, 2), (3, 4))
    state = replay(d, tape)
    minima = minimums(d, state)
    row = {5, 6, 9, 15}
    paid = (7, 8)
    alternatives = [mask((row - {5}) | {name}) for name in (7, 8, 16)]
    assert {mask(row), *alternatives} <= minima
    assert d.allows(state[0], mask(row | set(paid)))
    after, status = pay(d, state, paid, tuple(range(21, 27)))
    assert status == "paid"
    assert d.allows(after[0], mask(row | {21}))
    return {"preparation": tape, "B": sorted(row), "payer_pair": paid, "exchange_member": 5,
            "each_exchange_valid": [7, 8, 16], "one_fresh_candidate": sorted(row | {21}), "missing": False}


def main(pilot):
    tapes = {0: [()], 1: [((1, 2),)]}
    if not pilot:
        tapes |= {2: [((1, 2), (3, 4)), ((1, 2), (3, 9))],
                  3: [((1, 2), (3, 4), (9, 10)), ((1, 2), (3, 9), (4, 10))],
                  4: [((1, 2), (3, 4), (5, 6), (7, 9)), ((1, 2), (3, 9), (4, 10), (5, 11))]}
    coverage = []
    for rank, choices in tapes.items():
        for tape in choices:
            d = Diagram()
            coverage.append(check_orbits(d, tape, replay(d, tape), rank <= 1))
    return {"checked": coverage, "strictly_inadequate_separate_exchange_test": shortcut_control()}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(main(args.pilot), indent=2))
