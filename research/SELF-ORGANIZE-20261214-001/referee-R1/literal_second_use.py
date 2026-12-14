"""Independently check the 18-birth two-join tape and its later uses."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
from time import perf_counter

from literal_histories import (
    Diagram,
    History,
    ROOTS,
    SEED,
    advance,
    inside_payment,
    menus_for,
    physical_menu,
)
from literal_named_follow import parity_counts, primitive_payment_check


ORDER = ("AA", "AB", "BA", "BB")
AFTER_CONTRIBUTIONS = (
    (13, 19), (14, 20), (5, 6), (7, 8), (57, 63),
    (51, 52), (53, 54), (55, 75), (56, 81), (45, 46), (47, 48), (49, 99),
)


def make_panel(diagram):
    base = History(diagram.primitive(SEED), frozenset(SEED))
    base = base.after(diagram, (1, 2)).after(diagram, (3, 4))
    panel = {}
    for label in ORDER:
        history, swaps = base, {}
        for root, option in zip(ROOTS, label):
            history = history.after(diagram, root[:2])
            payment, new_swaps = inside_payment(root, history.rows[-1][1][0], option)
            history = history.after(diagram, payment)
            swaps.update(new_swaps)
        panel[label] = history, swaps
    for payment in AFTER_CONTRIBUTIONS:
        panel = advance(diagram, panel, payment)
    return panel


def full_menus(diagram, panel, probe):
    menus, sizes, incomplete, closures, live = menus_for(diagram, panel)
    outside = live.difference(*closures)
    outcomes = Counter()
    outside_outcomes = Counter()
    for pair in combinations(sorted(live), 2):
        row = "".join("1" if pair in menu else "0" for menu in menus.values())
        outcomes[row] += 1
        if set(pair) <= outside:
            outside_outcomes[row] += 1
    assert sum(outcomes.values()) == comb(len(live), 2)
    assert sum(outside_outcomes.values()) == comb(len(outside), 2)
    result = {key: probe in menu for key, menu in menus.items()}
    assert result == primitive_payment_check(diagram, panel, probe)
    assert all(swaps.get(n, n) == n for _, swaps in panel.values() for n in probe)

    missing = {}
    for key, (history, _) in panel.items():
        relation = diagram.negate(history.allowed)
        missing[key] = parity_counts(diagram, relation, sorted(history.live))

    return {
        "live_names_per_history": len(live),
        "names_outside_both_closures": len(outside),
        "legal_pairs_per_history": {key: len(menu) for key, menu in menus.items()},
        "part_sizes": sizes,
        "incomplete_menus": incomplete,
        "all_pair_patterns": dict(sorted(outcomes.items())),
        "outside_pair_patterns": dict(sorted(outside_outcomes.items())),
        "missing_words_as_even_and_odd": missing,
        "probe": probe,
        "probe_names_outside_both_closures": set(probe) <= outside,
        "probe_legality_verified_by_primitive_payment": "".join("1" if result[key] else "0" for key in ORDER),
    }


def competing_uses(diagram, history):
    first = (50, 105)
    second = (50, 100)
    requested_pairs = ((22, 102), (22, 117))
    cases = [history.after(diagram, payment) for payment in (first, second)]
    common = set.intersection(*(set(h.live) for h in cases))
    menus = [physical_menu(diagram, h.allowed, common) for h in cases]
    patterns = Counter("".join("1" if pair in menu else "0" for menu in menus)
                       for pair in combinations(sorted(common), 2))
    assert sum(patterns.values()) == comb(len(common), 2)
    requested = {}
    for pair in requested_pairs:
        passed = tuple(pair in menu for menu in menus)
        assert passed == tuple(primitive_payment_check(diagram, {"AA": (h, {})}, pair)["AA"] for h in cases)
        requested[str(pair)] = "".join("1" if legal else "0" for legal in passed)
    return {
        "competing_legal_payments_in_order": (first, second),
        "fresh_names_in_each_branch": cases[0].rows[-1][1],
        "live_names_common_to_both_branches": len(common),
        "all_common_pair_patterns": dict(sorted(patterns.items())),
        "requested_pair_legality_verified_by_physical_payment": requested,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    start = perf_counter()
    diagram = Diagram()
    panel = make_panel(diagram)
    first = full_menus(diagram, panel, (50, 105))
    common = advance(diagram, panel, (105, 106))
    second = full_menus(diagram, common, (50, 117))
    choice = competing_uses(diagram, panel["AA"][0])
    output = {
        "history_order": ORDER,
        "each_starting_payment_is_legal": {key: len(h.rows) for key, (h, _) in panel.items()},
        "starting_payment_tapes": {key: [pair for pair, _ in h.rows] for key, (h, _) in panel.items()},
        "matching_swaps": {key: swaps for key, (_, swaps) in panel.items()},
        "after_eighteen_births": first,
        "common_nineteenth_payment": (105, 106),
        "after_nineteenth_birth": second,
        "aa_competing_uses_after_eighteen_births": choice,
        "elapsed_seconds": perf_counter() - start,
    }
    with args.output.open("x") as file:
        json.dump(output, file, indent=2)
        file.write("\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
