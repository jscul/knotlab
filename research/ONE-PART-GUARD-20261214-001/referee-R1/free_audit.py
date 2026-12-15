"""Replay the free samples with the earlier referee law and read whole guards."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import sys


STUDY = Path(__file__).resolve().parents[1]
EARLIER_REFEREE = STUDY.parent / "KEPT-CHANGES-20261214-001" / "referee-R1"
sys.path.insert(0, str(EARLIER_REFEREE))
from law import State
from law_validation import PhysicalMissing


WINDOWS = (200, 400, 800, 1600)


def choose_part(parts, weights, index):
    for part, weight in zip(parts, weights):
        if index < weight:
            return part, index
        index -= weight
    raise AssertionError("draw exceeds the total weight")


def choose_pair(state, rng, weighting):
    parts = list(state.parts)
    if weighting == "first":
        weights = [len(part) if len(part) > 1 else 0 for part in parts]
        part, i = choose_part(parts, weights, rng.randrange(sum(weights)))
        names = sorted(part.names)
        j = i
        while j == i:
            j = rng.randrange(len(part))
    else:
        weights = [len(part) * (len(part) - 1) // 2 for part in parts]
        part, _ = choose_part(parts, weights, rng.randrange(sum(weights)))
        names = sorted(part.names)
        i = rng.randrange(len(part))
        j = rng.randrange(len(part) - 1)
        j += j >= i
    return names[i], names[j]


def issue_start(name):
    return name - (name - 9) % 6


def whole_issued_sixes(part, untouched):
    if len(part) < 18 or len(part) % 6:
        return ()
    network = part._network
    if any(issue_start(name) not in untouched for name in network.owners):
        return ()
    leaves = tuple(holder for holder, table in network.tables.items() if table.names)
    assert len(leaves) * 6 == len(part)
    for holder in leaves:
        table = network.tables[holder]
        assert len(table.names) == 6 and len(table.links) == 1 and table.mixed_group()
        assert table.names == frozenset(range(min(table.names), min(table.names) + 6))
    return leaves


def can_set_odd(network, root, required):
    """Check feasible bit values of the shared labels, moving from leaves inwards."""
    def read(holder, parent):
        table = network.tables[holder]
        if table.names:
            if holder not in required:
                return (0, 1)
            return (table.parity ^ 1,)

        child_options = {}
        for link in table.links - {parent}:
            a, b = network.links[link]
            child_options[link] = read(b if a == holder else a, link)
        if any(not options for options in child_options.values()):
            return ()

        free = sum(len(options) == 2 for options in child_options.values())
        fixed_sum = sum(options[0] for options in child_options.values()) % 2
        valid = []
        for bit in (0,) if parent is None else (0, 1):
            target = (table.parity ^ bit) == fixed_sum
            total = 1 << (free - 1) if free else int(target)
            for row in table.excluded:
                if (parent in row) == bool(bit) and all(
                    (link in row) in options for link, options in child_options.items()
                ):
                    total -= 1
            assert total >= 0
            if total:
                valid.append(bit)
        return tuple(valid)

    return bool(read(root, None))


def is_one_odd(part, leaves):
    network = part._network
    if sum(table.parity for table in network.tables.values()) % 2 == 0:
        return False
    root = next(holder for holder, table in network.tables.items() if not table.names)
    if any(can_set_odd(network, root, pair) for pair in combinations(leaves, 2)):
        return False
    return all(can_set_odd(network, root, (leaf,)) for leaf in leaves)


def exterior_witness(state, excluded_part):
    """Pick one word on the factors outside the candidate part."""
    word = 0
    for part in state.parts:
        if part is excluded_part:
            continue
        network = part._network
        stack = [(next(iter(network.tables)), None, 0)]
        while stack:
            holder, parent, value = stack.pop()
            table = network.tables[holder]
            free = sorted((table.names | table.links) - {parent})
            row = {parent} if value else set()
            if table.parity != value:
                row.add(free[0])
            if row in table.excluded:
                row = next(row ^ {x, y} for x, y in combinations(free, 2)
                           if row ^ {x, y} not in table.excluded)
            for link in table.links - {parent}:
                a, b = network.links[link]
                stack.append((b if a == holder else a, link, int(link in row)))
            word |= sum(1 << name for name in table.names & row)
    return word


def literal_check(rows, state, part):
    """Check all classes of untouched words against the original physical rows."""
    physical = PhysicalMissing(rows)
    exterior = exterior_witness(state, part)
    group_starts = sorted(name for name in part.names if issue_start(name) == name)
    # Only parity and the two constants matter in the sole row that uses an
    # untouched six. Use one representative of each of its four classes.
    classes = ("zero", "one", "even", "odd")
    representatives = dict(zip(classes, (0b000000, 0b111111, 0b000011, 0b000001)))
    allowed = []
    for group_words in product(classes, repeat=len(group_starts)):
        word = sum(representatives[pattern] << start
                   for start, pattern in zip(group_starts, group_words))
        if physical(exterior | word):
            allowed.append(group_words)
    assert allowed
    expected = {tuple("odd" if i == j else "even" for i in range(len(group_starts)))
                for j in range(len(group_starts))}
    return set(allowed) == expected, allowed


def control():
    state = State.seed()
    untouched = set()
    start = 9
    rows = []

    def pay(x, y):
        nonlocal start
        untouched.difference_update((issue_start(x), issue_start(y)))
        untouched.add(start)
        fresh = tuple(range(start, start + 6))
        state.step(x, y, fresh)
        rows.append((x, y, *fresh))
        start += 6
        return fresh

    pay(1, 2)
    for x, y in zip(range(3, 7), range(9, 13)):
        pay(x, y)
    redeemed = pay(7, 8)
    triples = [pay(*redeemed[i:i + 2]) for i in (0, 2, 4)]
    part = state.part_of(triples[0][0])
    leaves = whole_issued_sixes(part, untouched)
    assert len(leaves) == 3 and is_one_odd(part, leaves)
    assert literal_check(rows, state, part)[0]
    pay(triples[0][0], triples[1][0])
    assert len(state.part_of(triples[2][0])) == 6
    return rows


def replay(seed, weighting, births, literal):
    state = State.seed()
    rng = Random(seed)
    untouched = set()
    maximum_groups = dict.fromkeys(WINDOWS, 0)
    maximum_part = dict.fromkeys(WINDOWS, 0)
    candidates = Counter()
    guards = Counter()
    examples = []
    rows = []
    at_420 = None
    for birth in range(1, births + 1):
        x, y = choose_pair(state, rng, weighting)
        start = 9 + 6 * (birth - 1)
        fresh = tuple(range(start, start + 6))
        move = state.step(x, y, fresh)
        if literal:
            rows.append((x, y, *fresh))
        untouched.difference_update((issue_start(x), issue_start(y)))
        untouched.add(start)
        for part in move.parts:
            leaves = whole_issued_sixes(part, untouched)
            if not leaves:
                continue
            n = len(leaves)
            candidates[n] += 1
            one_odd = is_one_odd(part, leaves)
            if one_odd:
                guards[n] += 1
            example = {"seed": seed, "birth": birth, "n_sixes": n, "one_odd": one_odd,
                       "six_starts": sorted(name for name in part.names if issue_start(name) == name)}
            if literal:
                literal_one_odd, sets = literal_check(rows, state, part)
                assert literal_one_odd == one_odd
                example["physical_allowed_group_words"] = sets
            examples.append(example)
        if birth % 20 == 0:
            window = next(end for end in WINDOWS if birth <= end)
            tally = Counter()
            for group in untouched:
                holder = state.part_of(group)
                assert holder is not None
                if all(state.part_of(name) is holder for name in range(group + 1, group + 6)):
                    tally[holder] += 1
            largest_groups = max(tally.values(), default=0)
            if birth == 420:
                at_420 = largest_groups
            maximum_groups[window] = max(maximum_groups[window], largest_groups)
            maximum_part[window] = max(maximum_part[window], max(map(len, state.parts)))
    return {
        "row": {"seed": seed, "draw": weighting, "largest_groups": maximum_groups, "largest_part": maximum_part},
        "whole_parts": candidates,
        "guards": guards,
        "examples": examples,
        "at_420": at_420,
    }


def audit_rows(report, weighting):
    rows = report["rows"]
    assert [row["seed"] for row in rows] == list(range(1, 101))
    assert all(row["draw"] == weighting for row in rows)
    medians = {}
    for window, summary in report["summary"].items():
        groups = sorted(row["largest_groups"][window] for row in rows)
        parts = sorted(row["largest_part"][window] for row in rows)
        assert summary == {
            "max_groups": groups[-1],
            "median_groups": groups[50],
            "max_part": parts[-1],
            "median_part": parts[50],
            "histories_with_50_or_more": sum(g >= 50 for g in groups),
        }
        medians[window] = {"middle_group_counts": groups[49:51], "middle_part_sizes": parts[49:51]}
    return medians


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("weighting", choices=("first", "pairs"))
    parser.add_argument("--seeds", nargs="+", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--literal", action="store_true")
    args = parser.parse_args()

    control_tape = control()
    recorded = json.loads((STUDY / "results" / f"groups_{args.weighting}_1_101_1600.json").read_text())
    medians = audit_rows(recorded, args.weighting)
    counts, guards = Counter(), Counter()
    examples = []
    at_420 = {}
    for seed in args.seeds:
        row = replay(seed, args.weighting, 1600, args.literal)
        assert json.loads(json.dumps(row["row"])) == recorded["rows"][seed - 1], row["row"]
        counts.update(row["whole_parts"])
        guards.update(row["guards"])
        examples.extend(row["examples"])
        at_420[seed] = row["at_420"]
    args.output.write_text(json.dumps({
        "weighting": args.weighting,
        "exactly_replayed_seeds": args.seeds,
        "checkpoints_per_seed": 80,
        "births_checked_for_new_whole_guards_per_seed": 1600,
        "middle_two_recorded_values": medians,
        "whole_parts_by_arity": counts,
        "guards_by_arity": guards,
        "whole_part_appearances": examples,
        "largest_untouched_count_below_50_at_birth_420": {
            seed: count for seed, count in at_420.items() if count < 50
        },
        "control_tape_guard_after_penultimate_birth": control_tape,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
