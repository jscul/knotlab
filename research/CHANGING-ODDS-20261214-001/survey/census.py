"""Count separation on two unrestricted draws from four saved histories."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SOURCE = RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1/joined_short.json"
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/referee-R1"))

from short_tapes import Row, State, names_mask, physical_parts


CONTROL_PAIRS = ((50, 105), (50, 100), (22, 23), (22, 27))
LABELS = ("AA", "AB", "BA", "BB")
FIRST_CHECK = {
    "AA": (1212, Fraction(18, 41)),
    "AB": (852, Fraction(81, 290)),
    "BA": (852, Fraction(81, 290)),
    "BB": (564, Fraction(0)),
}


def issue(name):
    return 0 if name <= 8 else 1 + (name - 9) // 6


def make_row(birth, pair):
    start = 9 + 6 * (birth - 1)
    fresh = tuple(range(start, start + 6))
    return Row(*pair, fresh, names_mask(fresh))


def checked_step(state, rows, pair):
    row = make_row(len(rows) + 1, pair)
    result = state.copy()
    move = row.pay(result)
    actual = {part.names for part in result.parts}
    expected = physical_parts(rows + (row,))
    assert actual == expected, (len(rows) + 1, pair, actual ^ expected)
    return result, row, move


def ordered_parts(parts):
    return sorted((tuple(sorted(part.names)) for part in parts), key=lambda ns: (-len(ns), ns))


def payer_classes(state, last=False):
    for names in ordered_parts(state.parts):
        by_issue = defaultdict(list)
        for name in sorted(names, reverse=last):
            by_issue[issue(name)].append(name)
        partition = sorted(by_issue.items())
        found = 0
        for (a, left), (b, right) in combinations_with_replacement(partition, 2):
            if a == b:
                multiplicity = comb(len(left), 2)
                if not multiplicity:
                    continue
                pair = left[:2]
            else:
                multiplicity = len(left) * len(right)
                pair = (left[0], right[0])
            found += multiplicity
            yield tuple(sorted(pair)), multiplicity, len(names)
        assert found == comb(len(names), 2)


def separation(move, row, previous_fresh=()):
    # Only the predecessor of this birth can separate, and all its pairs met.
    old = move.old.name_mask ^ (1 << row.x) ^ (1 << row.y)
    sides = [part.name_mask & old for part in move.parts]
    assert sum(sides) == old and not (row.fresh_mask & old)
    old_sides = sum(bool(side) for side in sides)
    previous_mask = names_mask(previous_fresh)
    new = [side & previous_mask for side in sides]
    earlier = [side & ~previous_mask for side in sides]
    fresh_old = any(new[i] and older for i in range(len(sides))
                    for j, older in enumerate(earlier) if i != j)
    return old_sides > 1, fresh_old


def second_draw(start, rows, first_fresh, last=False):
    eligible = sum(len(part) for part in start.parts)
    counts = Counter()
    representatives = 0
    for pair, multiplicity, size in payer_classes(start, last):
        _, row, move = checked_step(start, rows, pair)
        event, fresh_old = separation(move, row, first_fresh)
        assert not fresh_old or event
        counts[size, event, fresh_old] += multiplicity
        representatives += 1
    weighted = Counter()
    part_sizes = Counter(len(part) for part in start.parts)
    for size, parts in part_sizes.items():
        assert sum(count for (s, _, _), count in counts.items() if s == size) == parts * comb(size, 2)
    for (size, event, fresh_old), count in counts.items():
        weighted[event, fresh_old] += Fraction(2 * count, eligible * (size - 1))
    assert sum(weighted.values()) == 1
    return weighted, counts, representatives


def find_controls(start, rows, classes, last=False):
    by_issue = {tuple(map(issue, row["first_pair"])): row for row in classes}
    assert len(by_issue) == len(classes)
    result = {}
    for left, right in CONTROL_PAIRS:
        label = f"{left},{right}"
        if not start.can_meet(left, right):
            result[label] = {"legal": False, "first_pair_and_E2": 0, "first_pair_and_fresh_old_E2": 0}
            continue
        row = by_issue[issue(left), issue(right)]
        child, first, move = checked_step(start, rows, (left, right))
        assert separation(move, first)[0] == row["E1"]
        follow, _, _ = second_draw(child, rows + (first,), first.fresh, last)
        assert follow[True, False] + follow[True, True] == row["E2"]
        assert follow[True, True] == row["fresh_old_E2"]
        result[label] = {
            "legal": True,
            "representative": row["first_pair"],
            "first_pair_weight": row["first_pair_weight"],
            "E1": row["E1"],
            "post_first_sizes": row["post_first_sizes"],
            "E2_given_pair": row["E2"],
            "fresh_old_given_pair": row["fresh_old_E2"],
            "first_pair_and_E2": row["E2"] * row["first_pair_weight"],
            "first_pair_and_fresh_old_E2": row["fresh_old_E2"] * row["first_pair_weight"],
        }
    return result


def survey(tape, last=False, first_limit=None):
    state = State.seed()
    rows = ()
    assert {part.names for part in state.parts} == physical_parts(rows)
    for pair in tape:
        state, row, _ = checked_step(state, rows, tuple(pair))
        rows += (row,)

    parts = ordered_parts(state.parts)
    eligible = sum(map(len, parts))
    names = sorted(name for part in parts for name in part)
    expected_pairs = {pair for part in parts for pair in combinations(part, 2)}
    assert {pair for pair in combinations(names, 2) if state.can_meet(*pair)} == expected_pairs

    weights = Counter()
    first_rows = []
    named_ordered_paths = 0
    second_representatives = 0
    first_classes = list(payer_classes(state, last))
    for pair, multiplicity, size in first_classes[:first_limit]:
        child, row, move = checked_step(state, rows, pair)
        event, _ = separation(move, row)
        follow, raw_follow, reps = second_draw(child, rows + (row,), row.fresh, last)
        second_representatives += reps
        named_ordered_paths += multiplicity * sum(raw_follow.values())
        prob_pair = Fraction(2, eligible * (size - 1))
        for (next_event, fresh_old), value in follow.items():
            weights[event, next_event, fresh_old] += prob_pair * multiplicity * value

        first_rows.append({
            "first_pair": pair,
            "payers_from_births": tuple(map(issue, pair)),
            "first_class_multiplicity": multiplicity,
            "first_pair_weight": prob_pair,
            "E1": event,
            "post_first_sizes": tuple(map(len, ordered_parts(child.parts))),
            "E2": follow[True, False] + follow[True, True],
            "fresh_old_E2": follow[True, True],
            "second_counts_by_paid_part_size_E2_fresh_old": {
                f"{size}/{int(e)}/{int(f)}": n for (size, e, f), n in sorted(raw_follow.items())
            },
        })

    completed = len(first_rows) == len(first_classes)
    if completed:
        assert sum(weights.values()) == 1
        assert sum(row["first_class_multiplicity"] for row in first_rows) == len(expected_pairs)

    joint = {(a, b): sum(weights[a, b, c] for c in (False, True))
             for a in (False, True) for b in (False, True)}
    return {
        "source_births_replayed": len(rows),
        "eligible_names": eligible,
        "present_parts": parts,
        "part_sizes": tuple(map(len, parts)),
        "legal_first_pairs": len(expected_pairs),
        "first_event_pairs": sum(row["first_class_multiplicity"] for row in first_rows if row["E1"]),
        "named_ordered_two_draw_paths": named_ordered_paths,
        "first_classes": len(first_rows),
        "second_classes": second_representatives,
        "total_weight": sum(weights.values()),
        "complete": completed,
        "E1": joint[True, False] + joint[True, True],
        "E2": joint[False, True] + joint[True, True],
        "joint_E1_E2": {f"{int(a)}{int(b)}": value for (a, b), value in joint.items()},
        "both": joint[True, True],
        "fresh_old_E2": weights[False, True, True] + weights[True, True, True],
        "E1_and_fresh_old_E2": weights[True, True, True],
        "named_controls": find_controls(state, rows, first_rows, last) if completed else None,
        "first_class_details": first_rows,
    }


def same_menu_candidates(results):
    records = defaultdict(list)
    for label, result in results.items():
        for row in result["first_class_details"]:
            records[row["post_first_sizes"]].append((label, row))
    counts = Counter()
    examples = {}
    for sizes, candidates in sorted(records.items()):
        for (a, x), (b, y) in combinations(candidates, 2):
            if x["E2"] == y["E2"]:
                continue
            category = "between_starts" if a != b else "within_start"
            if a != b and x["first_pair"] == y["first_pair"]:
                category = "same_physical_first_pair_between_starts"
            counts[category] += 1
            if category not in examples:
                examples[category] = {
                    "post_first_sizes": sizes,
                    "cases": [{"history": label, "first_pair": row["first_pair"], "E2": row["E2"],
                               "fresh_old_E2": row["fresh_old_E2"]} for label, row in ((a, x), (b, y))],
                }
    return {"counts_of_class_comparisons": counts, "examples": examples}


def anchor_matching(anchor, tape):
    matching = {}
    for first, other in zip(anchor, tape, strict=True):
        changes = set(first).symmetric_difference(other)
        if changes:
            left, right = sorted(changes)
            assert left not in matching and right not in matching
            matching[left], matching[right] = right, left
    assert [sorted(matching.get(name, name) for name in pair) for pair in tape] == anchor
    return matching


def matched_first_pairs(results, tapes):
    legal = {}
    matchings = {}
    anchor_live = set(name for part in results["AA"]["present_parts"] for name in part)
    for label, result in results.items():
        matching = anchor_matching(tapes["AA"]["tape"], tapes[label]["tape"])
        matchings[label] = matching
        live = {matching.get(name, name) for part in result["present_parts"] for name in part}
        assert live == anchor_live
        by_issues = {row["payers_from_births"]: row for row in result["first_class_details"]}
        legal[label] = {
            tuple(sorted(matching.get(name, name) for name in pair)): by_issues[tuple(map(issue, pair))]
            for part in result["present_parts"] for pair in combinations(part, 2)
        }

    comparisons = {}
    for first, second in combinations(LABELS, 2):
        left, right = legal[first], legal[second]
        shared = left.keys() & right.keys()
        after_matches = [pair for pair in shared if left[pair]["post_first_sizes"] == right[pair]["post_first_sizes"]]
        comparisons[first + "/" + second] = {
            "shared_legal_payers": len(shared),
            "equal_post_first_menus": len(after_matches),
            "different_E2_at_equal_post_first_menus": sum(left[p]["E2"] != right[p]["E2"] for p in after_matches),
            "different_fresh_old_E2_at_equal_post_first_menus": sum(
                left[p]["fresh_old_E2"] != right[p]["fresh_old_E2"] for p in after_matches),
        }

    by_signature = defaultdict(list)
    common = set.intersection(*(set(named) for named in legal.values()))
    for pair in sorted(common):
        signature = tuple(legal[label][pair]["post_first_sizes"] for label in LABELS)
        by_signature[signature].append(pair)
    count_rivals = 0
    nonzero_mixed_gaps = 0
    for rivals in by_signature.values():
        for pair, other in combinations(rivals, 2):
            if not set(pair).intersection(other):
                continue
            count_rivals += 1
            gaps = [legal[label][pair]["fresh_old_E2"] - legal[label][other]["fresh_old_E2"] for label in LABELS]
            nonzero_mixed_gaps += bool(gaps[0] - gaps[1] - gaps[2] + gaps[3])
    return {
        "anchor": "AA",
        "matchings": matchings,
        "between_start_comparisons": comparisons,
        "always_legal_payer_pairs": len(common),
        "always_legal_rivals_with_shared_payer_and_equal_post_sizes_in_every_case": count_rivals,
        "nonzero_mixed_gaps_in_fresh_old_E2_in_these_rivals": nonzero_mixed_gaps,
    }


def read_arguments():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=LABELS, action="append")
    parser.add_argument("--pilot-first", type=int)
    parser.add_argument("--last-representatives", action="store_true")
    parser.add_argument("--output", required=True, type=Path)
    return parser.parse_args()


def main():
    args = read_arguments()
    data = SOURCE.read_bytes()
    source_histories = json.loads(data)["ways"]
    results = {}
    for label in args.case or LABELS:
        tape = source_histories[label]["tape"]
        assert len(tape) == 18
        results[label] = survey(tape, args.last_representatives, args.pilot_first)
        if results[label]["complete"]:
            result = results[label]
            result["matches_preliminary_one_draw_result"] = (result["legal_first_pairs"], result["E1"]) == FIRST_CHECK[label]
    completed = all(row["complete"] for row in results.values())
    result = {
        "source_sha256": sha256(data).hexdigest(),
        "last_representatives": args.last_representatives,
        "histories": results,
        "equal_post_first_permissions": same_menu_candidates(results) if completed else None,
        "same_matched_first_draw": matched_first_pairs(results, source_histories)
        if completed and set(results) == set(LABELS) else None,
    }
    with args.output.open("x") as file:
        json.dump(result, file, default=str, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
