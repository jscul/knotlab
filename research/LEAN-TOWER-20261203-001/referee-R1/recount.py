#!/usr/bin/env python3
"""Recount the nine-distinction patterns from the laws each state violates.

The census includes every labelled pattern with a nonempty choice at each
slot. The gate check also includes all 512 subsets of the nine available
laws, since a growth stage can leave some slots empty.
"""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path


DISTINCTIONS = tuple(range(9))
STATES = tuple(range(1 << len(DISTINCTIONS)))
LAWS = tuple((a, 3 + a, 6 + c) for a in range(3) for c in range(3))
FOUR_MEETING_ONCE = ((0, 3, 6), (1, 3, 7), (1, 4, 6), (0, 4, 7))
NONCONSTANT_TOP = set(range(1, 7))


def state_word(state, distinctions):
    return sum(1 << position for position, d in enumerate(distinctions) if state & (1 << d))


def violation_masks(laws):
    return tuple(
        sum(1 << k for k, law in enumerate(laws) if state_word(state, law) in (0, 7))
        for state in STATES
    )


def top_word(state):
    return sum(1 << group for group in range(3) if ((state >> (3 * group)) & 7).bit_count() >= 2)


def projection_masks():
    masks = {}
    for size in (1, 2, 3):
        for distinctions in combinations(DISTINCTIONS, size):
            words = [0] * (1 << size)
            for state in STATES:
                words[state_word(state, distinctions)] |= 1 << state
            masks[distinctions] = words
    return masks


def gate_checks(laws, allowed, projections):
    held = sorted({d for law in laws for d in law})
    knots = {tuple(sorted(law)) for law in laws}
    pairs = list(combinations(held, 2))
    free_pairs = {pair for pair in pairs if all(allowed & word for word in projections[pair])}
    frozen = [d for d in held if not all(allowed & word for word in projections[(d,)])]
    tied = [pair for pair in pairs if pair not in free_pairs and not set(pair).intersection(frozen)]
    non_native = [law for law in sorted(knots) if not set(combinations(law, 2)) <= free_pairs]
    tested_triples = [
        triple for triple in combinations(held, 3)
        if triple not in knots and set(combinations(triple, 2)) <= free_pairs
    ]
    extra = []
    for triple in tested_triples:
        missing = [word for word, states in enumerate(projections[triple]) if not allowed & states]
        if missing:
            extra.append({"distinctions": triple, "missing_words": missing})
    return {
        "allowed_states": allowed.bit_count(),
        "held_distinctions_tested": len(held),
        "held_pairs_tested": len(pairs),
        "native_laws_tested": len(knots),
        "eligible_nonlaw_triples_tested": len(tested_triples),
        "frozen_distinctions": frozen,
        "tied_pairs": tied,
        "non_native_laws": non_native,
        "extra_bonds": extra,
    }


def allowed_mask(pattern_mask, failed):
    return sum(1 << state for state, failures in enumerate(failed) if not pattern_mask & failures)


def components(laws, shared):
    adjacent = {
        law: {other for other in laws if len(set(law).intersection(other)) >= shared}
        for law in laws
    }
    remaining = set(laws)
    parts = []
    while remaining:
        part = set()
        frontier = {min(remaining)}
        while frontier:
            law = frontier.pop()
            part.add(law)
            frontier.update(adjacent[law] - part)
        remaining.difference_update(part)
        parts.append(sorted(part))
    return parts


def pattern_checks(pattern_mask, states_by_violation):
    rows = tuple((pattern_mask >> offset) & 7 for offset in (0, 3, 6))
    sizes = tuple(row.bit_count() for row in rows)
    present = [k for k in range(len(LAWS)) if pattern_mask & (1 << k)]
    laws = [LAWS[k] for k in present]

    top = set()
    zero_after_violating = set()
    for failures, words in states_by_violation.items():
        violated = pattern_mask & failures
        if not violated:
            top.update(words)
        if 0 in words:
            zero_after_violating.add(violated)
    deletion_allows_zero = [k for k in present if 0 in top or (1 << k) in zero_after_violating]
    genuine_necessity = deletion_allows_zero if 0 not in top else []

    # Each A and B group can have at most one 1 under a 000 top. A slot where
    # both have 0 forces C=1 on its choices, so that slot can have at most
    # one choice. Conversely, put the A and B 1s at the two other slots.
    binds = min(sizes) >= 2
    assert top == (NONCONSTANT_TOP if binds else set(range(8)))
    assert genuine_necessity == [k for k in present if binds and sizes[k // 3] == 2]

    one_distinction = components(laws, shared=1)
    held_pair = components(laws, shared=2)
    assert all(part == [other for other in laws if other[:2] == part[0][:2]] for part in held_pair)
    assert all(len(part) < len(laws) for part in held_pair)
    return {
        "row_masks": "".join(map(str, rows)),
        "choice_sizes": "".join(map(str, sorted(sizes))),
        "top_words": sorted(top),
        "deletion_allows_000": deletion_allows_zero,
        "laws_needed_at_top": genuine_necessity if binds else None,
        "one_distinction_component_sizes": sorted(map(len, one_distinction)),
        "held_pair_component_sizes": sorted(map(len, held_pair)),
        "held_C_distinctions": (rows[0] | rows[1] | rows[2]).bit_count(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, choices=range(1, 513), default=512, metavar="N")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    failed = violation_masks(LAWS)
    states_by_violation = {}
    for state, failures in enumerate(failed):
        states_by_violation.setdefault(failures, set()).add(top_word(state))

    projections = projection_masks()
    gate_totals = Counter()
    growth_totals = Counter()
    patterns = []
    count_table = Counter()
    per_law = Counter()
    empty_row_patterns = 0
    for pattern_mask in range(args.limit):
        laws = [law for k, law in enumerate(LAWS) if pattern_mask & (1 << k)]
        gate = gate_checks(laws, allowed_mask(pattern_mask, failed), projections)
        gate_totals["stages"] += 1
        gate_totals["satisfiable_stages"] += bool(gate["allowed_states"])
        for kind in ("held_distinctions_tested", "held_pairs_tested", "native_laws_tested",
                     "eligible_nonlaw_triples_tested"):
            gate_totals[kind] += gate[kind]
        for kind in ("frozen_distinctions", "tied_pairs", "non_native_laws", "extra_bonds"):
            gate_totals[kind] += len(gate[kind])

        if any(not ((pattern_mask >> shift) & 7) for shift in (0, 3, 6)):
            empty_row_patterns += 1
            assert any(0 in tops and pattern_mask & failures == 0
                       for failures, tops in states_by_violation.items())
            continue
        record = pattern_checks(pattern_mask, states_by_violation)
        patterns.append(record)
        binds = 0 not in record["top_words"]
        has_deletion_witness_for_all = len(record["deletion_allows_000"]) == len(laws)
        count_table[record["choice_sizes"], binds, has_deletion_witness_for_all] += 1
        per_law["laws_in_binding_patterns" if binds else "laws_in_nonbinding_patterns"] += len(laws)
        if binds:
            per_law["laws_needed_in_binding_patterns"] += len(record["laws_needed_at_top"])
        per_law["laws_with_a_deletion_witness"] += len(record["deletion_allows_000"])
        growth_totals["founders_tested"] += len(laws)
        growth_totals["founders_reaching_all_by_one_distinction"] += (
            len(laws) if len(record["one_distinction_component_sizes"]) == 1 else 0
        )
        growth_totals["founders_reaching_exactly_a_proper_part_by_held_pair"] += len(laws)

    strict = {
        record["row_masks"] for record in patterns
        if 0 not in record["top_words"]
        and len(record["laws_needed_at_top"]) == sum(map(int, record["choice_sizes"]))
    }
    if args.limit == 512:
        expected = {f"{a}{b}{c}" for a in (3, 5, 6) for b in (3, 5, 6) for c in (3, 5, 6)}
        assert strict == expected
        assert len(patterns) == 7 ** 3
        assert empty_row_patterns == 169
        assert all(record["one_distinction_component_sizes"] == [6]
                   for record in patterns if record["row_masks"] in strict)
        assert gate_totals["satisfiable_stages"] == gate_totals["stages"]
        assert not any(gate_totals[kind] for kind in (
            "frozen_distinctions", "tied_pairs", "non_native_laws", "extra_bonds"
        ))

    four_failed = violation_masks(FOUR_MEETING_ONCE)
    four_control = gate_checks(FOUR_MEETING_ONCE, allowed_mask(15, four_failed), projections)
    four_proper_subsets_with_extra_bonds = sum(
        bool(gate_checks([law for k, law in enumerate(FOUR_MEETING_ONCE) if subset & (1 << k)],
                         allowed_mask(subset, four_failed), projections)["extra_bonds"])
        for subset in range(15)
    )
    summary = {
        "patterns": len(patterns),
        "omitted_empty_row_patterns_allowing_000": empty_row_patterns,
        "assignments_per_pattern": len(STATES),
        "assignments_per_equal_top_word": sum(top_word(state) == 0 for state in STATES),
        "strict_patterns": sorted(strict),
        "rows": [
            {"choices per slot": sizes, "binds its top": binds,
             "every deletion allows 000": witnesses, "patterns": count}
            for (sizes, binds, witnesses), count in sorted(count_table.items())
        ],
        "per_law": dict(per_law),
        "growth": dict(growth_totals),
        "patterns_reaching_all_by_one_distinction": sum(
            len(record["one_distinction_component_sizes"]) == 1 for record in patterns
        ),
        "strict_patterns_holding_all_nine_distinctions": sum(
            record["held_C_distinctions"] == 3 for record in patterns if record["row_masks"] in strict
        ),
        "gate_on_all_subsets": dict(gate_totals),
        "four_meeting_once_control": four_control,
        "four_meeting_once_proper_subsets_tested": 15,
        "four_meeting_once_proper_subsets_with_extra_bonds": four_proper_subsets_with_extra_bonds,
    }
    if args.output:
        report = {
            "encoding": "A0..A2, B0..B2, C0..C2 have IDs 0..8. In words bit 0 is the first "
                        "distinction. Row-mask digit i uses bit j for C slot j. Laws have ID 3i+j.",
            **summary,
            "pattern_records": patterns,
        }
        args.output.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
