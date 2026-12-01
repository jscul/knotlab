"""Recount the minimal covers and middle bindings from allowed states.

A crossing triple selects one member from each of three blocks of three.
The same rule applies to the three upper groups, whose members are free
block readings. A read of 000 at either level has 64 possible underlying
states. Simultaneous complement treats 111, and making each block constant
gives witnesses for all six unequal readings for every set of crossing
not-all-equal laws.

For an exclusion by containment, choose any inclusion-minimal subcollection
of the middle triples that still binds the free upper readings. Keep the
complete cover on each retained triple. The other triples' raw laws are
disjoint from these covers, since a raw crossing law specifies its blocks
uniquely. The resulting carrier uses only laws in the original carrier and
still binds the top. Additional stage laws may restrict its allowed states.
"""

import argparse
from ast import literal_eval
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path


TRIPLES = tuple(product(range(3), repeat=3))
TRIPLE_IDS = {triple: index for index, triple in enumerate(TRIPLES)}


def majority_readings(state):
    return tuple(int(sum(state[start : start + 3]) >= 2) for start in (0, 3, 6))


def violation_masks():
    states = tuple(product((0, 1), repeat=9))
    zero = tuple(state for state in states if majority_readings(state) == (0, 0, 0))
    one = {state for state in states if majority_readings(state) == (1, 1, 1)}
    assert {tuple(1 - bit for bit in state) for state in zero} == one

    by_state = []
    for state in zero:
        failures = []
        for trip in TRIPLES:
            a, b, c = (state[3 * group + member] for group, member in enumerate(trip))
            failures.append(a == b == c)
        by_state.append(failures)
    by_triple = tuple(
        sum(1 << index for index, fails in enumerate(column) if fails)
        for column in zip(*by_state)
    )
    counts = Counter(sum(row) for row in by_state)
    return by_triple, len(zero), dict(sorted(counts.items()))


def minimal_sets(violations, state_count, first_limit):
    """Search subsets in increasing item order, pruning lost private witnesses.

    A selected triple must be the only violation on at least one state, or
    deleting it would leave a binding. Adding triples cannot recover a lost
    private witness. We also prune when the remaining triples cannot exclude
    a still-allowed equal-reading state. A completed binding can have no
    inclusion-minimal strict superset.
    """
    future = [0] * (len(violations) + 1)
    for i in reversed(range(len(violations))):
        future[i] = future[i + 1] | violations[i]

    minimal = set()
    examined = 0

    def extend(selected, untouched, private_witnesses, start, stop):
        nonlocal examined
        examined += 1
        if untouched == 0:
            minimal.add(selected)
            return
        if untouched & ~future[start]:
            return
        for i in range(start, stop):
            fails = violations[i]
            own_witnesses = untouched & fails
            if not own_witnesses:
                continue
            retained_witnesses = tuple(witnesses & ~fails for witnesses in private_witnesses)
            if all(retained_witnesses):
                extend(
                    selected | (1 << i),
                    untouched & ~fails,
                    (*retained_witnesses, own_witnesses),
                    i + 1,
                    len(violations),
                )

    extend(0, (1 << state_count) - 1, (), 0, first_limit)
    return minimal, examined


def relabellings():
    orders = tuple(permutations(range(3)))
    return tuple(
        tuple(
            1 << TRIPLE_IDS[
                tuple(within[group][old[groups[group]]] for group in range(3))
            ]
            for old in TRIPLES
        )
        for groups in orders
        for within in product(orders, repeat=3)
    )


def selected_indices(mask):
    indices = []
    while mask:
        least = mask & -mask
        indices.append(least.bit_length() - 1)
        mask ^= least
    return tuple(indices)


def classify(minimal, mappings, pilot):
    """Build each entire class once and partition the enumerated sets."""
    remaining = set(minimal)
    class_of = {}
    class_sizes = Counter()
    while remaining:
        indices = selected_indices(min(remaining))
        relabelled = {sum(mapping[i] for i in indices) for mapping in mappings}
        if not pilot:
            assert relabelled <= remaining
        lexicographic_representative = min(relabelled, key=selected_indices)
        class_sizes[len(indices)] += 1
        for equivalent in relabelled:
            assert equivalent not in class_of
            class_of[equivalent] = lexicographic_representative, len(relabelled)
        remaining.difference_update(relabelled)
    return class_of, dict(sorted(class_sizes.items()))


def parity_covers():
    """Construct all four-law covers on two members per block."""
    covers = set()
    for omitted in TRIPLES:
        pairs = tuple(tuple(member for member in range(3) if member != miss) for miss in omitted)
        for parity in (0, 1):
            mask = sum(
                1 << TRIPLE_IDS[tuple(pair[bit] for pair, bit in zip(pairs, bits))]
                for bits in product((0, 1), repeat=3)
                if sum(bits) % 2 == parity
            )
            covers.add(mask)
    return covers


def mask_of(triples):
    mask = sum(1 << TRIPLE_IDS[tuple(triple)] for triple in triples)
    assert len(triples) == mask.bit_count()
    return mask


def compare_deposit(source, minimal, class_of, by_size, relabelling_count):
    raw = source.read_bytes()
    recorded = json.loads(raw)
    expected_counts = [list(pair) for pair in by_size.items()]
    assert recorded["by_size"] == expected_counts
    assert len(recorded["classes"]) == len({value[0] for value in class_of.values()})

    seen = set()
    rows = []
    for class_index, row in enumerate(recorded["classes"]):
        representative = mask_of(row["representative"])
        assert representative in minimal
        rep, members = class_of[representative]
        assert representative == rep
        assert rep not in seen
        assert representative.bit_count() == row["size"]
        assert members == row["members"]
        seen.add(rep)
        rows.append(
            {
                "class_index": class_index,
                "size": row["size"],
                "labelled_sets": members,
                "relabellings_fixing_representative": relabelling_count // members,
                "representative": row["representative"],
            }
        )

    if "sets" in recorded:
        assert len(recorded["sets"]) == len(minimal)
        assert {mask_of(triples) for triples in recorded["sets"]} == minimal
    crosscheck_json = source.with_name("minimal_crosscheck.json")
    crosscheck_log = source.with_name("minimal_crosscheck.log")
    json_counts = None
    if crosscheck_json.is_file():
        json_counts = json.loads(crosscheck_json.read_bytes())["by_size"]
        assert json_counts == expected_counts
    raw_log = crosscheck_log.read_bytes() if crosscheck_log.is_file() else None
    log_counts = None
    if raw_log and raw_log.strip():
        log_counts = [list(pair) for pair in literal_eval(raw_log.decode().strip())]
        assert log_counts == expected_counts
    return {
        "minimal_summary_sha256": sha256(raw).hexdigest(),
        "all_summary_rows_match": True,
        "explicit_labelled_set_list_deposited": "sets" in recorded,
        "separate_sat_crosscheck_json_deposited": json_counts is not None,
        "separate_sat_crosscheck_json_counts_matched": json_counts,
        "separate_sat_crosscheck_log_bytes": len(raw_log) if raw_log is not None else None,
        "separate_sat_crosscheck_log_counts_matched": log_counts,
        "classes_in_reported_order": rows,
    }


def compare_prior_two_holder_table(source, minimal):
    counts = Counter()
    for mask in minimal:
        triples = tuple(TRIPLES[index] for index in selected_indices(mask))
        holdings = Counter(pair for triple in triples for pair in enumerate(triple))
        if max(holdings.values()) <= 2:
            doubled_pairs = sum(
                sum(a == b for a, b in zip(first, second)) == 2
                for first, second in combinations(triples, 2)
            )
            used_once = sum(count == 1 for count in holdings.values())
            counts[len(triples), len(holdings), used_once, doubled_pairs] += 1

    rows = [
        {
            "laws": laws,
            "used": used,
            "used_once": used_once,
            "doubled_pairs": doubled_pairs,
            "count": count,
        }
        for (laws, used, used_once, doubled_pairs), count in sorted(counts.items())
    ]
    assert rows == json.loads(source.read_bytes())["direct"]["minimal"]
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pilot", action="store_true", help="read sets whose first triple is (0, 0, 0)"
    )
    args = parser.parse_args()

    violations, state_count, violations_per_state = violation_masks()
    first_limit = 1 if args.pilot else len(TRIPLES)
    minimal, examined = minimal_sets(violations, state_count, first_limit)
    by_size = dict(sorted(Counter(mask.bit_count() for mask in minimal).items()))
    mappings = relabellings()
    assert len(set(mappings)) == len(mappings)
    class_of, classes_by_size = classify(minimal, mappings, args.pilot)
    expected_four = parity_covers()
    actual_four = {mask for mask in class_of if mask.bit_count() == 4}
    assert actual_four == expected_four

    result = {
        "scope": "minimal crossing middle bindings and minimal direct covers",
        "pilot": args.pilot,
        "possible_triples": len(TRIPLES),
        "equal_reading_states_per_value": state_count,
        "crossing_laws_violated_per_equal_reading_state_histogram": violations_per_state,
        "subset_search_nodes": examined,
        "minimal_labelled_sets_found": len(minimal),
        "labelled_sets_by_size": by_size,
        "relabellings": len(mappings),
        "classes": sum(classes_by_size.values()),
        "classes_by_size": classes_by_size,
        "four_law_covers_equal_parity_family": True,
        "four_law_covers": len(actual_four),
    }
    if not args.pilot:
        assert class_of.keys() == minimal
        set_masks = b"".join(mask.to_bytes(4, "little") for mask in sorted(minimal))
        result["labelled_sets_sorted_little_endian_uint32_masks_sha256"] = (
            sha256(set_masks).hexdigest()
        )
        source = Path(__file__).resolve().parent.parent / "out" / "minimal.json"
        result["deposit"] = compare_deposit(
            source, minimal, class_of, by_size, len(mappings)
        )
        prior = source.parents[2] / "TWO-STACK-20261130-001" / "referee-R1" / "holders.json"
        result["at_most_two_holders_matches_prior_table"] = compare_prior_two_holder_table(
            prior, minimal
        )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
