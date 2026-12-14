"""Verify the referee law against physical assignments on named histories."""

from itertools import combinations
import json
from pathlib import Path
from random import Random

from law import IllegalMove, State


STUDY = Path(__file__).resolve().parent.parent


def mask(names):
    return sum(1 << name for name in names)


def subsets(full):
    subset = 0
    while True:
        yield subset
        if subset == full:
            return
        subset = (subset - full) & full


def physical_masks(rows):
    return [mask(range(1, 9)), *(mask(row) for row in rows)]


def missing_from_tables(state, word):
    # For a fixed exterior word, leaf elimination gives the only possible
    # interior bits of the parity tables. Check the exclusions on that filling.
    def read(network, holder, inward):
        table = network.tables[holder]
        ones = {name for name in table.names if (word >> name) & 1}
        for link in table.links:
            if link == inward:
                continue
            first, second = network.links[link]
            outward = second if first == holder else first
            valid, bit = read(network, outward, link)
            if not valid:
                return False, 0
            if bit:
                ones.add(link)
        bit = (len(ones) & 1) ^ table.parity
        if bit:
            if inward is None:
                return False, 0
            ones.add(inward)
        return ones not in table.excluded, bit

    return all(read(part._network, next(iter(part._network.tables)), None)[0]
               for part in state.parts)


def exhaustive_small():
    # The second birth has the two distinct placements after the first:
    # across its two sixes, or within one of those sixes.
    first = (1, 2, *range(9, 15))
    same_six = (9, 10, *range(15, 21))
    two_sixes = (3, 9, *range(15, 21))
    words = named_pairs = 0
    for rows in ((), (first,), (first, same_six), (first, two_sixes)):
        state = State.seed()
        for x, y, *fresh in rows:
            before = state.copy()
            move = state.step(x, y, fresh)
            assert before.part_of(x) is move.old and before.part_of(y) is move.old
            assert state.part_of(x) is None and before.part_of(fresh[0]) is None
        knots = physical_masks(rows)
        hidden = mask(name for row in rows for name in row[:2])
        fillings = tuple(subsets(hidden))
        outside = mask(range(1, 9 + 6 * len(rows))) ^ hidden
        missing_words = set()
        charge_test = PhysicalMissing(rows)
        for word in subsets(outside):
            for fill in fillings:
                complete = word | fill
                if all((letters := complete & knot) in (0, knot)
                       or letters.bit_count() & 1 for knot in knots):
                    missing = False
                    break
            else:
                missing = True
            assert missing_from_tables(state, word) == missing
            assert charge_test(word) == missing
            if missing:
                missing_words.add(word)
            words += 1
        for x, y in combinations(range(1, 9 + 6 * len(rows)), 2):
            bits = (1 << x) | (1 << y)
            if outside & bits == bits:
                offered = any(word ^ bits in missing_words for word in missing_words)
                assert state.can_meet(x, y) == offered
                named_pairs += 1
        for part in state.parts:
            part.check_complete(exhaustive=True)

    state = State.seed()
    state.step(*first[:2], first[2:])
    for illegal in ((1, 9, range(15, 21)), (3, 3, range(15, 21)),
                    (3, 4, range(1, 7)), (3, 4, (15,) * 6)):
        try:
            state.step(*illegal)
        except IllegalMove:
            assert state.part_of(3) is state.part_of(4)
        else:
            raise AssertionError(illegal)
    print(f"Exhaustive physical projection: {words:,} words, {named_pairs:,} distinct pairs")


def two_pair_release():
    actual = State.seed()
    actual.step(1, 2, range(9, 15))
    for length in range(3):
        first_fresh = 15 + 6 * length
        actual.step(3 + length, 9 + length, range(first_fresh, first_fresh + 6))
    replay = actual.copy()
    both = actual.step(6, 12, range(33, 39))
    assert {part.names for part in both.released} == {
        frozenset((7, 8)), frozenset((13, 14))
    }
    for x, y, start in ((7, 8, 39), (13, 14, 45)):
        fresh = frozenset(range(start, start + 6))
        for state in (actual, replay):
            state.step(x, y, fresh)
            part = state.part_of(start)
            assert part.names == fresh
            independent = State.from_parts((part,))
            for word in subsets(part.name_mask):
                assert missing_from_tables(independent, word) == (word.bit_count() in (2, 4))
    print("Two ordinary pairs released together: both redemptions give independent even mixed sixes")


class PhysicalMissing:
    """An exterior-word oracle using the original physical parity equations.

    The odd-only equations on the spent names are soluble exactly when total
    charge is zero. For odd total charge, any solution with constants gives
    a single-constant solution: choose a leaf of the minimal subtree of a
    physical spanning tree containing all constants. After deleting the
    leaf, each component has an even number of other constants, so ordinary
    parity can realize the same boundary bits there.
    """

    def __init__(self, rows):
        self.size = len(rows) + 1
        self.exterior = physical_masks(rows)
        neighbors = [[] for _ in range(self.size)]
        holders = dict.fromkeys(range(1, 9), 0)
        for current, row in enumerate(rows, 1):
            for name in row[:2]:
                prior = holders.pop(name)
                self.exterior[prior] ^= 1 << name
                self.exterior[current] ^= 1 << name
                neighbors[prior].append(current)
                neighbors[current].append(prior)
            holders.update(dict.fromkeys(row[2:], current))
        self.outside = sum(self.exterior)
        self.branches = []
        for held_at, neighbors_here in enumerate(neighbors):
            visited = {held_at}
            branches_here = []
            for first in neighbors_here:
                if first in visited:
                    continue
                component = [first]
                visited.add(first)
                for holder in component:
                    for neighbor in neighbors[holder]:
                        if neighbor not in visited:
                            visited.add(neighbor)
                            component.append(neighbor)
                component_set = set(component)
                branches_here.append((
                    len(component) & 1,
                    sum(self.exterior[holder] for holder in component),
                    sum(n in component_set for n in neighbors_here) & 1,
                ))
            self.branches.append(branches_here)

    def __call__(self, word):
        if (self.size ^ word.bit_count()) & 1 == 0:
            return False
        for exterior, branches in zip(self.exterior, self.branches):
            held_word = word & exterior
            for constant in (0, 1):
                if held_word != exterior * constant:
                    continue
                if all((size ^ (letters & word).bit_count()) & 1 == attachment * constant
                       for size, letters, attachment in branches):
                    return False
        return True


def recorded_oracle():
    path = STUDY.parent / "CARRY-CAUSES-20261213-001/replay/recharge.json"
    rows = list(json.loads(path.read_text())["actual_rows"].values())
    random = Random(1642026)
    births = words = paired = 0
    for omitted in (0, 16, 25, 32, 35, 54, 63, 70, 80):
        state = State.seed()
        kept = []
        withheld_outputs = set()
        for index, row in enumerate(rows, 1):
            x, y, *fresh = row
            if index == omitted or x in withheld_outputs or y in withheld_outputs:
                withheld_outputs.update(fresh)
                continue
            kept.append(row)
            move = state.step(x, y, fresh)
            paired += sum(part.check_complete(exhaustive=True) for part in move.parts)
            oracle = PhysicalMissing(kept)
            assert oracle.outside == sum(part.name_mask for part in state.parts)
            assignments = {0, oracle.outside}
            for exterior in oracle.exterior:
                assignment = random.getrandbits(oracle.outside.bit_length()) & oracle.outside
                assignments.update((assignment, assignment & ~exterior, assignment | exterior))
            for assignment in assignments:
                assert missing_from_tables(state, assignment) == oracle(assignment), (
                    omitted, index, assignment
                )
            births += 1
            words += len(assignments)
    print(f"Recorded tape and 8 replays: {births:,} births, {words:,} sampled physical words, "
          f"{paired:,} individually checked within-part pairs")


def long_tapes():
    births = losses = pairs = maximum = 0
    for path in sorted((STUDY / "results/tapes").glob("tape_*.json")):
        state = State.seed()
        rows = json.loads(path.read_text())["rows"]
        for x, y, *fresh in rows:
            move = state.step(x, y, fresh)
            old_name_sides = [len(move.parts[0]) - 6, *(len(p) for p in move.released)]
            losses += sum(size > 0 for size in old_name_sides) >= 2
            births += 1
            maximum = max(maximum, len(move.parts[0]), *(len(p) for p in move.released))
        pairs += sum(part.check_complete() for part in state.parts)
    print(f"Long actual tapes: {births:,} births, {losses:,} losses, "
          f"{pairs:,} final within-part pairs certified, largest part {maximum:,}")


if __name__ == "__main__":
    exhaustive_small()
    two_pair_release()
    recorded_oracle()
    long_tapes()
