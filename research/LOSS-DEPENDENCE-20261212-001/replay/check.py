"""Check the named matched intervention and its predeclared controls."""

import argparse
import importlib.util
import json
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "UNTOUCHED-GROUPS-20261212-001/early/check.py"
SPEC = importlib.util.spec_from_file_location("untouched_physical_checks", SOURCE)
PREVIOUS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREVIOUS)
PHYSICAL = PREVIOUS.EARLIER.PHYSICAL
BASE = ((39, 40), (41, 42), (45, 46), (43, 47))
EXCHANGE = ((39, 40), (41, 47), (45, 46), (42, 43))
TAIL = ((51, 52), (53, 54), (69, 70), (55, 71))
CONTROLS = {"swap_slots_2_and_3": (BASE[0], BASE[2], BASE[1], BASE[3]),
            "swap_slots_3_and_4": (BASE[0], BASE[1], BASE[3], BASE[2])}
MONITORED = {4: (2, 3), 8: (6, 7)}
NAMES = {2: tuple(range(51, 57)), 3: tuple(range(57, 63)), 4: tuple(range(63, 69)),
         6: tuple(range(75, 81)), 7: tuple(range(81, 87))}
OPEN = PREVIOUS.OPEN
LOST = PREVIOUS.LOST
PRIMITIVE = json.loads((HERE.parent / "primitive.json").read_text())
assert set(PREVIOUS.FORBIDDEN) == set(product((0, 1), repeat=8)) - {
    tuple(map(int, w)) for w in PRIMITIVE["allowed"]}
assert all(PRIMITIVE[key] for key in ("binding", "loss_on_erasure", "coexistence"))


def candidates(q):
    yield EXCHANGE
    # Construct the fallback list only if the first candidate fails.
    names = {x for pair in BASE for x in pair}

    def match(available, remaining, prefix):
        if not remaining:
            yield prefix
            return
        fresh = {name for name in remaining if 45 + 6 * len(prefix) <= name < 51 + 6 * len(prefix)}
        for pair in combinations(sorted(remaining & available), 2):
            yield from match((available - set(pair)) | fresh, remaining - set(pair), (*prefix, pair))

    yield from sorted((p for p in match(set(q), names, ()) if p not in (BASE, EXCHANGE)),
                      key=lambda p: (sum(a != b for a, b in zip(p, BASE)), p))


def run(start, pairs):
    states = [start]
    prefix_checks = []
    suppliers = dict.fromkeys(start.Q, 0)
    for number, pair in enumerate(pairs, 1):
        before = states[-1]
        if not set(pair) <= before.inner_live:
            return states, {"prefix_checks": prefix_checks, "unavailable_pair": (number, pair)}
        verdicts = before.trial(pair)
        born = tuple(range(45 + 6 * (number - 1), 51 + 6 * (number - 1)))
        prefix_checks.append({"birth": number, "inputs": pair,
                              "input_suppliers": [suppliers[n] for n in pair],
                              "fresh_names": born, "whole_K1_K2_K3_XY_XX": verdicts})
        if verdicts != [[True, True, True]] * 2:
            return states, {"prefix_checks": prefix_checks, "refused_birth": number}

        after = before.copy()
        after.write(pair, f"birth {number}")
        assert after.rows[-1] == (*pair, *born)
        for tape in after.tapes:
            PHYSICAL.PHYS.raw_agreement(tape)
        states.append(after)
        suppliers.update(dict.fromkeys(born, number))

    visits = []
    for birth, group_births in MONITORED.items():
        if birth >= len(states):
            continue
        first, second = states[birth - 1:birth + 1]
        visit = PREVIOUS.one_comparison(first, second, group_births)
        assert visit["old_sixes"] == tuple(NAMES[i] for i in group_births)
        visits.append(visit)
    return states, {"prefix_checks": prefix_checks, "monitored": visits}


def cut_counts(trace):
    return tuple((row["before_XY_XX"], row["after_XY_XX"]) for row in trace["monitored"])


def raw_trials(states, trace):
    for comparison in trace["monitored"]:
        step = comparison["birth"]
        pair = tuple(group[0] for group in comparison["old_sixes"])
        comparison["representative_trial"] = pair
        comparison["raw_assignment_checks_before_after"] = [
            [PREVIOUS.assignment_check(tape, pair, bool(count)) for tape, count in zip(state.tapes, totals)]
            for state, totals in ((states[step - 1], comparison["before_XY_XX"]),
                                  (states[step], comparison["after_XY_XX"]))]


def missing_parities_at_four(states):
    data = {}
    for birth in (2, 3, 4):
        group = NAMES[birth]
        by_preparation = []
        for tape in states[4].tapes:
            d = PHYSICAL.PHYS.Diagram()
            missing = d.negate(tape.dd.copy_to(tape.allowed, d))
            assert not d.both(missing, d.weight(group, (0, 6)))
            by_preparation.append([p for p in (0, 1) if d.both(missing, d.parity(group, p))])
        data["BCD"[birth - 2]] = {"group": group, "missing_parities_XY_XX": by_preparation}
    return data


def compare_menus(reference, other):
    cuts = {}
    for birth in (4, 7, 8):
        before, after = reference[birth], other[birth]
        assert before.inner_live == after.inner_live
        assert all(a.live == b.live for a, b in zip(before.tapes, after.tapes))
        offers_before, _, widths_before = PREVIOUS.EARLIER.menu(before)
        offers_after, _, widths_after = PREVIOUS.EARLIER.menu(after)
        arms = []
        for a, b, sizes_a, sizes_b in zip(offers_before, offers_after, widths_before, widths_after):
            added, removed = b - a, a - b
            arms.append({"baseline_menu_sizes": sizes_a, "changed_menu_sizes": sizes_b,
                         "baseline_offers": len(a), "changed_offers": len(b), "added_offers": len(added),
                         "removed_offers": len(removed), "added_example": min(added, default=None),
                         "removed_example": min(removed, default=None)})
        cuts[birth] = arms
    return cuts


def context(states, trace):
    trace["missing_parities_at_birth_4"] = missing_parities_at_four(states)
    groups = PHYSICAL.lineage(states[-1].rows)
    assert all(2 in groups[n] and 3 not in groups[n] for n in MONITORED[8])
    trace["actual_ancestors_of_later_measured_groups"] = {n: sorted(groups[n]) for n in MONITORED[8]}
    trace["all_counted_losses"] = [row for before, after in zip(states, states[1:])
                                   for row in PREVIOUS.inspect_birth(before, after) if PREVIOUS.is_loss(row)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="replay the baseline through birth 4")
    args = parser.parse_args()
    start = PREVIOUS.MATCHED.start()
    base, baseline = run(start, BASE if args.pilot else BASE + TAIL)
    assert len(base) == (5 if args.pilot else 9)
    assert cut_counts(baseline) == ((OPEN, LOST),) * (1 if args.pilot else 2)
    raw_trials(base, baseline)
    data = {"preparation_order": ["earlier_crosses_XY", "earlier_doubles_XX"], "baseline": baseline}
    if not args.pilot:
        context(base, baseline)
        attempts = []
        for pairs in candidates(start.Q):
            states, result = run(start, pairs + TAIL)
            result["changed_first_four_inputs"] = pairs
            accepted = len(states) == 9 and cut_counts(result) == ((OPEN, OPEN),) * 2
            result["accepted"] = accepted
            attempts.append(result)
            if accepted:
                raw_trials(states, result)
                context(states, result)
                result["internal_menu_comparison_with_baseline_XY_XX"] = compare_menus(base, states)
                break
        data["interventions_in_tested_order"] = attempts
        data["controls"] = {}
        expected = (((OPEN, LOST), (OPEN, OPEN)), ((LOST, LOST), (OPEN, LOST)))
        for (label, early), counts in zip(CONTROLS.items(), expected):
            states, result = run(start, early + TAIL)
            assert len(states) == 9 and cut_counts(result) == counts
            raw_trials(states, result)
            context(states, result)
            result["internal_menu_comparison_with_baseline_XY_XX"] = compare_menus(base, states)
            data["controls"][label] = result
        assert attempts[-1]["accepted"]
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
