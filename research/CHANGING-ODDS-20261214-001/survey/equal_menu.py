"""Verify the equal-permissions control directly from the primitive knot."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
SOURCE = RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1/joined_short.json"
sys.path.insert(0, str(RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1"))
from literal_histories import Diagram, History, SEED


def issue(name):
    return 0 if name <= 8 else 1 + (name - 9) // 6


def primitive_parts(diagram, state):
    """Recover the complete parts by querying the actual allowed relation."""
    remaining = set(state.live)
    parts = []
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        neighbors = {name for name in remaining if diagram.meet(state.allowed, (first, name))}
        assert neighbors
        parts.append(frozenset(neighbors | {first}))
        remaining -= neighbors
    return parts


def audit_first_menu(diagram, state, parts):
    legal = {pair for part in parts for pair in combinations(sorted(part), 2)}
    assert legal == {pair for pair in combinations(sorted(state.live), 2) if diagram.meet(state.allowed, pair)}


def following_counts(diagram, first, parts, limit=None):
    latest = frozenset(first.rows[-1][1])
    tallies = Counter()
    representatives = 0
    for part in parts:
        by_birth = defaultdict(list)
        for name in sorted(part, reverse=True):
            by_birth[issue(name)].append(name)
        for a, b in combinations_with_replacement(sorted(by_birth), 2):
            if representatives == limit:
                return {"partial_representatives": representatives}
            left, right = by_birth[a], by_birth[b]
            if a == b:
                if len(left) < 2:
                    continue
                pair = tuple(left[:2])
                count = comb(len(left), 2)
            else:
                pair = left[0], right[0]
                count = len(left) * len(right)

            after = first.after(diagram, pair)
            new = frozenset(after.rows[-1][1])
            survivors = part.difference(pair)
            # Reconstruct each meeting class among the previous part's survivors.
            remaining = set(survivors)
            sides = []
            while remaining:
                one = min(remaining)
                side = {two for two in remaining if one == two or diagram.meet(after.allowed, (one, two))}
                sides.append(side)
                remaining -= side
            flag = len(sides) >= 2
            fresh_old = any((left_side & latest) and (other_side - latest)
                            for left_side in sides for other_side in sides if left_side is not other_side)
            assert (survivors | new).issubset(after.live)
            tallies[len(part), flag, fresh_old] += count
            representatives += 1

    assert sum(tallies.values()) == sum(comb(len(part), 2) for part in parts)
    weights = Counter()
    for (s, event, fresh_old), n in tallies.items():
        weights[event, fresh_old] += Fraction(2 * n, len(first.live) * (s - 1))
    assert sum(weights.values()) == 1
    return {
        "E2": str(weights[True, False] + weights[True, True]),
        "fresh_old_E2": str(weights[True, True]),
        "representatives": representatives,
        "named_counts_by_size_E2_fresh_old": {
            f"{s}/{int(e)}/{int(f)}": n for (s, e, f), n in sorted(tallies.items())
        },
    }


def matched_next_draws(diagram, left, right, matching):
    tests = []
    for pair, witness in (((22, 34), (117, 105)), ((22, 105), (117, 34))):
        paid = [pair, tuple(matching[n] for n in pair)]
        meetings = [witness, tuple(matching[n] for n in witness)]
        survives = []
        for start, payment, meeting in zip((left, right), paid, meetings, strict=True):
            assert not set(payment).intersection(meeting)
            assert meeting[0] in start.rows[-1][1] and meeting[1] not in start.rows[-1][1]
            assert diagram.meet(start.allowed, meeting)
            after = start.after(diagram, payment)
            survives.append(diagram.meet(after.allowed, meeting))
        assert survives == [True, False]
        tests.append({"paid_pairs": paid, "surviving_meetings": meetings, "still_legal": survives})
    return tests


def named_panel():
    results = {}
    controls = ((22, 23), (22, 27))
    histories = json.loads(SOURCE.read_text())["ways"]
    for label, source in histories.items():
        diagram = Diagram()
        stage = History(diagram.primitive(SEED), frozenset(SEED))
        for pair in source["tape"]:
            stage = stage.after(diagram, tuple(pair))
        results[label] = {}
        for payers in controls:
            first = stage.after(diagram, payers)
            parts = primitive_parts(diagram, first)
            results[label][str(payers)] = following_counts(diagram, first, parts)
    assert [item[str(controls[0])]["fresh_old_E2"] for item in results.values()] == ["16/35", "10/33", "0", "0"]
    assert all(item[str(controls[1])]["fresh_old_E2"] == "0" for item in results.values())
    return results


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-pairs", type=int, help="time several second-draw classes only")
    parser.add_argument("--named-panel", action="store_true", help="check the two common named rivals across all starts")
    args = parser.parse_args()
    if args.named_panel:
        print(json.dumps(named_panel(), indent=2))
        return

    tape = json.loads(SOURCE.read_text())["ways"]["AA"]["tape"]
    diagram = Diagram()
    stage = History(diagram.primitive(SEED), frozenset(SEED))
    for pair in tape:
        stage = stage.after(diagram, tuple(pair))

    rival_payers = ((21, 33), (21, 50))
    first = [stage.after(diagram, pair) for pair in rival_payers]
    partitions = [primitive_parts(diagram, history) for history in first]
    sizes = [sorted(map(len, parts)) for parts in partitions]
    assert sizes[0] == sizes[1] == [6, 6, 16, 22, 34]
    for history, parts in zip(first, partitions, strict=True):
        audit_first_menu(diagram, history, parts)

    # Exchange the two sixes named here and match the alternative surviving payer.
    moved = {50: 33}
    for a, b in zip(range(39, 45), range(105, 111), strict=True):
        moved[a], moved[b] = b, a
    match = {name: moved.get(name, name) for name in first[0].live}
    assert set(match.values()) == first[1].live
    assert {frozenset(match[name] for name in part) for part in partitions[0]} == set(partitions[1])
    assert all(match[name] == name for name in first[0].rows[-1][1])

    result = {"rival_first_payers": rival_payers, "part_sizes": sizes[0], "moved_names": moved}
    result["conditional_following_draws"] = [following_counts(diagram, history, parts, args.pilot_pairs)
                                             for history, parts in zip(first, partitions, strict=True)]
    if args.pilot_pairs is None:
        assert [r["E2"] for r in result["conditional_following_draws"]] == ["20/77", "50/231"]
        result["matched_next_draws"] = matched_next_draws(diagram, *first, match)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
