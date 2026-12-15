"""Check a specified chain on all eight independent preparations.

After the first payment each old or new six must be mixed in a missing word,
and their parities must add to one. Paying one name from each of two different
mixed groups leaves both remainders mixed and issues a mixed six. The total
parity changes by one. The common preparation uses this rule to make six
specified triples. Each private payment leaves its input triple intact at one
or shortens it to two opposite letters at zero. Paying two names of a rival
triple makes its six even: if the two payers could be equal, one of the two
old completions would make that triple constant. This is why forcing either
rival prevents the next fresh name from meeting its proposed old partner.

Run at the repository root with
timeout 1200 taskset -c 0 prlimit --as=8589934592 -- .venv/bin/python -B \
research/ENABLING-CHAIN-20261214-001/referee-R1/choice_chain.py
Use --pilot for the all-one history. JSON goes to stdout.
"""

import argparse
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter


RESEARCH = Path(__file__).resolve().parents[2]
PRIOR = RESEARCH / "THREE-INPUTS-20261214-001" / "referee-R1"
sys.path.insert(0, str(PRIOR))
from literal_three import Diagram, SEED, Solver, physical_clauses, witness
from literal_histories import History


# All labels below are physical names, starting at one.
PREFIX = (
    (1, 2), (3, 9), (4, 15), (16, 21), (22, 27), (28, 33),
    (34, 39), (40, 45), (5, 17), (23, 29), (35, 41),
)
# Each entry is (common payer, payer at bit 1, payer at bit 0).
SWITCHES = ((51, 57, 6), (52, 63, 18), (53, 69, 24))
GATES = ((8, 10), (93, 20), (99, 26))
RIVALS = ((30, 31), (36, 37), (42, 43))
RANK = {name: name for name in range(1, 111)}


def test(diagram, history, pair):
    assert set(pair) <= history.live, pair
    return diagram.meet(history.allowed, pair)


def literal_query(diagram, history, pair):
    allowed = test(diagram, history, pair)
    clauses = list(physical_clauses(SEED))
    for payers, six in history.rows:
        clauses.extend(physical_clauses(payers + six))
    with Solver(name="g4", bootstrap_with=clauses) as physical:
        ones = witness(diagram, history.allowed, pair, history.live, RANK, physical)
    assert allowed == (ones is not None), pair
    # witness() verifies both missing words against the original physical clauses.
    return {
        "pair": pair, "both_unpaid": True, "legal": allowed,
        "missing_word_ones_mask": None if ones is None else hex(sum(1 << (n - 1) for n in ones)),
    }


def matched_roster(history, swaps):
    return frozenset(swaps.get(name, name) for name in history.live)


def add_swap(swaps, x, y):
    assert x not in swaps and y not in swaps and x != y
    swaps[x] = y
    swaps[y] = x


def replay(diagram, common, bits, reference):
    state = common
    swaps = {}
    private_payments = []
    for index, (bit, (common_payer, at_one, at_zero)) in enumerate(zip(bits, SWITCHES)):
        options = [(common_payer, at_one), (common_payer, at_zero)]
        assert all(test(diagram, state, pair) for pair in options)
        selected = options[0] if bit else options[1]
        state = state.after(diagram, selected)
        private_payments.append(selected)
        if not bit:
            add_swap(swaps, at_one, at_zero)
        assert matched_roster(state, swaps) == reference[index]

    private_swaps = [(x, y) for x, y in swaps.items() if x < y]
    fork_swaps = []
    stages = []
    last_forced_rival = None
    last_before = None
    for i, (gate, rival) in enumerate(zip(GATES, RIVALS)):
        # The queried physical names agree under all previous roster matches.
        assert all(name not in swaps for name in gate + rival)
        selected_test = literal_query(diagram, state, gate)
        rival_test = literal_query(diagram, state, rival)
        assert rival_test["legal"]
        legal = selected_test["legal"]
        assert legal == all(bits[:i + 1])
        details = {"gate": selected_test, "rival": rival_test}
        if i:
            fresh, old = gate
            assert fresh in state.rows[-1][1] and old in last_before.live
            assert fresh in last_forced_rival.rows[-1][1] and old in last_forced_rival.live
            control = literal_query(diagram, last_forced_rival, gate)
            assert not control["legal"]
            same_names = (*GATES[i - 1], *RIVALS[i - 1], old)
            if legal:
                assert stages[-1]["paid"] == GATES[i - 1]
                # Confirm every pair directly in the common state before either payment.
                assert all(test(diagram, last_before, pair) for pair in combinations(same_names, 2))
            details.update({
                "after_previous_rival": control,
                "same_pre_payment_part_on_positive": True if legal else None,
                "pre_payment_names_checked_on_positive": same_names if legal else None,
            })

        last_before = state
        last_forced_rival = state.after(diagram, rival)
        selected = gate if legal else rival
        state = state.after(diagram, selected) if legal else last_forced_rival
        if not legal:
            for x, y in zip(gate, rival):
                add_swap(swaps, x, y)
                fork_swaps.append((x, y))
        assert matched_roster(state, swaps) == reference[len(SWITCHES) + i]
        details["paid"] = selected
        details["issued"] = state.rows[-1][1]
        stages.append(details)
    return {
        "bits": bits, "private_payments": private_payments,
        "private_swaps_to_all_one": private_swaps,
        "additional_swaps_aligning_post_payment_rosters": fork_swaps,
        "gates": stages,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    diagram = Diagram()
    state = History(diagram.primitive(SEED), frozenset(SEED))
    for pair in PREFIX:
        state = state.after(diagram, pair)
    reference = []
    baseline = state
    for pair in (*[(e, d) for e, d, _ in SWITCHES], *GATES):
        baseline = baseline.after(diagram, pair)
        reference.append(baseline.live)
    panel = [(1, 1, 1)] if args.pilot else list(product((0, 1), repeat=3))
    histories = [replay(diagram, state, bits, reference) for bits in panel]

    readings = [[int(h["gates"][i]["gate"]["legal"]) for h in histories] for i in range(3)]
    if not args.pilot:
        assert [sum(column) for column in readings] == [4, 2, 1]
        for i, reading in enumerate(readings):
            depends = [
                j for j in range(3)
                if any(reading[k] != reading[k ^ (1 << (2 - j))] for k in range(8))
            ]
            assert depends == list(range(i + 1))
    print(json.dumps({
        "method": "Conjoin the physical eight-name primitives, project each paid pair, and test both missing words. Independently check the two words of every recorded legal query against the full physical clauses.",
        "primitive_allowed_weights": [0, 1, 3, 5, 7, 8],
        "prefix": PREFIX, "private_choices_common_one_zero": SWITCHES,
        "private_triples_before_choices": [[6, 7, 8], [18, 19, 20], [24, 25, 26]],
        "rival_triples_before_choices": [[30, 31, 32], [36, 37, 38], [42, 43, 44]],
        "gates": GATES, "rivals": RIVALS,
        "panel": "Three separate binary choices, equal weight per history. Both options checked legal at every actual private prefix.",
        "matching": "After each private payment its swap aligns the full unpaid roster with the all-one history. All gate and rival labels are fixed by the private swaps. After a selected rival, two additional swaps can align the resulting roster with the all-gates history. They fix every later gate and rival.",
        "certificate": "Mask bit n-1 is the value at physical name n. Flip the two queried physical names to get the second missing word.",
        "original_base_comparison": "This construction uses different preparatory payments and one binary choice per input. The probes include surviving original names from the prepared triples. These are not the saved 64 histories or the restricted untouched-six rival pool.",
        "readings_in_lexicographic_bit_order": readings, "histories": histories,
        "elapsed_seconds": round(perf_counter() - started, 6),
    }, indent=1))


if __name__ == "__main__":
    main()

