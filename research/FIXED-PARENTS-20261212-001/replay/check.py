"""Literal physical replay of the six ordered pairings, with fixed later writes."""

import argparse
import importlib.util
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "LOSS-DEPENDENCE-20261212-001/replay/check.py"
SPEC = importlib.util.spec_from_file_location("loss_dependence_replay", SOURCE)
PRIOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PRIOR)
PREVIOUS = PRIOR.PREVIOUS
PHYSICAL = PRIOR.PHYSICAL.PHYS
SHARED = ((39, 40), (41, 42), (45, 46))
Q_PAIR = (43, 44)
A_PAIR = (47, 48)
PARTNERS = Q_PAIR + A_PAIR
TAIL = ((51, 52), (53, 54), (75, 76), (55, 77))
B = tuple(range(51, 57))
C = tuple(range(57, 63))
D = tuple(range(63, 69))
E = tuple(range(69, 75))
LATER = (tuple(range(81, 87)), tuple(range(87, 93)))
CUTS = {3: (B, C), 4: (B, C), 5: (B, C), 8: LATER, 9: LATER}
PRIMITIVE = json.loads((HERE.parent / "primitive.json").read_text())
assert set(PREVIOUS.FORBIDDEN) == set(product((0, 1), repeat=8)) - {
    tuple(map(int, w)) for w in PRIMITIVE["allowed"]}
assert all(PRIMITIVE[key] for key in ("binding", "loss_on_erasure", "coexistence"))


def literal_cut(state, groups):
    a, b = groups
    scope = set(a + b)
    assert scope <= state.inner_live
    assert all(scope <= tape.live for tape in state.tapes)
    counts = [[0, 0, 0], [0, 0, 0]]
    for pair in product(a, b):
        for arm, verdicts in enumerate(state.trial(pair)):
            assert verdicts[1:] == [True, True]
            for i, verdict in enumerate(verdicts):
                counts[arm][i] += verdict
    offered = PREVIOUS.EARLIER.offered_counts(state, a, b)
    assert [c[0] for c in counts] == offered
    assert set(offered) <= {0, 36}
    pair = (a[0], b[0])
    raw = [PREVIOUS.assignment_check(tape, pair, bool(n)) for tape, n in zip(state.tapes, offered)]
    return {"wholly_available_sixes": groups, "offered_XY_XX": offered,
            "positive_K1_K2_K3_of_36_XY_XX": counts, "representative_pair": pair,
            "raw_trial_and_assignment_check_XY_XX": raw}


def forget_outside(d, tape, table, shown):
    for name in sorted(tape.live - set(shown), reverse=True):
        table = d.hide(table, name)
    return table


def read_B(state):
    readings = []
    for tape in state.tapes:
        d = PHYSICAL.Diagram()
        physical = tape.dd.copy_to(tape.allowed, d)
        allowed = forget_outside(d, tape, physical, B)
        missing = forget_outside(d, tape, d.negate(physical), B)
        assert allowed == 1
        assert not d.both(missing, d.weight(B, (0, 6)))
        parities = [i for i in (0, 1) if d.both(missing, d.parity(B, i))]
        numbers = [d.count(d.both(missing, d.parity(B, i)), B) for i in (0, 1)]
        assert numbers == [30 * int(0 in parities), 32 * int(1 in parities)]
        readings.append({"parities_in_full_missing_words": parities,
                         "B_words_extending_missing_even_odd": numbers, "B_allowed_words": d.count(allowed, B)})
    return readings


def live_from_B(state):
    # Every output after the fifth birth is made using this group or its descendants.
    return state.inner_live & set().union(set(B), *(set(row[2:]) for row in state.rows[6:]))


def menu_at(state):
    offers, _, sizes = PREVIOUS.EARLIER.menu(state)
    scope = live_from_B(state)
    return offers, [{"available_menu_sizes": shape, "offers_inside_Q_and_descendants": len(choices),
                     "offers_inside_B_and_descendants": sum(set(p) <= scope for p in choices)}
                    for choices, shape in zip(offers, sizes)]


def replay(start, middle):
    states = [start]
    prefix_receipts, observations, parities, menus, menu_receipts = [], {}, {}, {}, {}
    trial_refused = None
    for birth, pair in enumerate((*SHARED, *middle, *TAIL), 1):
        before = states[-1]
        assert set(pair) <= before.inner_live
        verdicts = before.trial(pair)
        prefix = {"birth": birth, "input_pair": pair, "K1_K2_K3_XY_XX": verdicts}
        prefix_receipts.append(prefix)
        if verdicts != [[True, True, True]] * 2:
            trial_refused = {"birth": birth, "pair": pair, "K1_K2_K3_XY_XX": verdicts}
            break
        after = before.copy()
        after.write(pair, f"birth {birth}")
        output = tuple(range(45 + 6 * (birth - 1), 51 + 6 * (birth - 1)))
        assert after.rows[birth] == (*pair, *output)
        for tape in after.tapes:
            PHYSICAL.raw_agreement(tape)
        prefix["fresh_output"] = output
        prefix["raw_projection_agrees_XY_XX"] = [True, True]
        states.append(after)
        if birth in CUTS:
            observations[birth] = literal_cut(after, CUTS[birth])
        if birth in (3, 4, 5):
            parities[birth] = read_B(after)
        if birth in (5, 9):
            menus[birth], menu_receipts[birth] = menu_at(after)

    chronology = PRIOR.PHYSICAL.lineage(states[-1].rows)
    ancestry = {i: sorted(chronology[i]) for i in (7, 8) if i < len(chronology)}
    assert all(2 in a and 3 not in a for a in ancestry.values())
    observed = [o["offered_XY_XX"] for o in observations.values()]
    loss_at_four = len(observed) > 1 and observed[:2] == [[36, 36], [0, 36]]
    loss_at_nine = len(observed) == 5 and observed[-2:] == [[36, 36], [0, 36]]
    return states, menus, {"middle_pairs": middle, "prefixes": prefix_receipts, "monitored_cuts": observations,
                           "B_readings_at_cuts_3_4_5_XY_XX": parities, "menus_XY_XX": menu_receipts,
                           "refusal": trial_refused, "new_loss_at_4": loss_at_four, "new_loss_at_9": loss_at_nine,
                           "actual_ancestors_of_later_watched_groups": ancestry}


def forgetting_control(state):
    # This intentionally discards needed exterior values before the hypothetical write.
    tape = state.tapes[0]
    a, b = B[0], C[0]
    d = PHYSICAL.Diagram()
    truncated = forget_outside(d, tape, tape.dd.copy_to(tape.allowed, d), B + C)
    assert truncated == 1
    row = (a, b, *range(tape.last + 1, tape.last + 7))
    hypothetical = d.both(truncated, d.weight(row, PREVIOUS.WRITER.PHYSICAL))
    wrong = d.hide(d.hide(hypothetical, a), b)
    shown = (set(B + C) - {a, b}) | set(row[2:])
    wrong_k = [bool(wrong != 1), all(d.hide(wrong, n) == 1 for n in shown), d.evaluate(wrong, dict.fromkeys(shown, 0))]
    right_k = state.trial((a, b))[0]
    assert wrong_k == [False, True, True] and right_k == [True, True, True]
    return {"cut": 3, "tested_pair": (a, b), "incorrectly_forget_all_available_names_outside": B + C,
            "K1_K2_K3_after_early_forgetting": wrong_k, "K1_K2_K3_physical_trial": right_k}


def offer_differences(cross, double):
    counts = {}
    for cut in (5, 9):
        counts[cut] = []
        for a, b in zip(cross[cut], double[cut]):
            counts[cut].append({"cross_only": len(a - b), "double_only": len(b - a),
                                "cross_only_example": min(a - b, default=None),
                                "double_only_example": min(b - a, default=None)})
    return counts


def compare_classes(runs):
    doubles = [r for r in runs if r[2]["pairing"] == "doubles"]
    crosses = [r for r in runs if r[2]["pairing"] == "crosses"]
    differences = []
    for cross, double in product(crosses, doubles):
        if len(cross[0]) == len(double[0]) == 10:
            differences.append({"cross_order": cross[2]["order"], "double_order": double[2]["order"],
                                "counts_at_matched_cuts_XY_XX": offer_differences(cross[1], double[1])})
    return differences


def overlap_profile(tape):
    rows = [set(r) for r in tape.roster]
    return dict(sorted(Counter(len(a & b) for a, b in combinations(rows, 2) if a & b).items()))


def recodings(runs):
    doubles = [r for r in runs if r[2]["pairing"] == "doubles"]
    crosses = [r for r in runs if r[2]["pairing"] == "crosses"]
    within, between = [], []
    for group in (doubles, crosses):
        first, _, reference = group[0]
        for other, _, record in group[1:]:
            if len(first) != 10 or len(other) != 10:
                continue
            if reference["pairing"] == "doubles":
                moves = dict(zip(D + E, E + D))
            else:
                names_before = tuple(n for pair in reference["middle_pairs"] for n in pair)
                names_after = tuple(n for pair in record["middle_pairs"] for n in pair)
                moves = dict(zip(names_before, names_after))
            assert all(moves.get(n, n) == n for n in B + C + LATER[0] + LATER[1])
            for cut in (5, 9):
                for a, b in zip(first[cut].tapes, other[cut].tapes):
                    names = {n for row in a.roster for n in row}
                    renaming = {n: moves.get(n, n) for n in names}
                    assert len(set(renaming.values())) == len(names)
                    assert {frozenset(renaming[n] for n in row) for row in a.roster} == set(map(frozenset, b.roster))
                    assert PHYSICAL.equivalent(a, b, renaming)
            within.append({"order": reference["order"], "maps_to_order": record["order"],
                           "nonidentity_pairs_of_names": {a: b for a, b in moves.items() if a != b},
                           "knots_and_full_projections_agree_at_5_9_in_both_preparations": True})
    for cut in (5, 9):
        double, cross = doubles[0][0], crosses[0][0]
        if len(double) <= cut or len(cross) <= cut:
            continue
        profiles = [[overlap_profile(t) for t in s[cut].tapes] for s in (double, cross)]
        assert all(a != b for a, b in zip(*profiles))
        between.append({"birth": cut, "double_intersections_XY_XX": profiles[0],
                        "cross_intersections_XY_XX": profiles[1]})
    return {"within_pairing_class": within, "physical_obstruction_between_classes": between}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="replay the first registered order only")
    args = parser.parse_args()
    start = PREVIOUS.MATCHED.start()
    runs = []
    for i, pair in enumerate(combinations(PARTNERS, 2), 1):
        other = tuple(x for x in PARTNERS if x not in pair)
        states, menus, data = replay(start, (pair, other))
        data["order"] = i
        data["pairing"] = "doubles" if pair in (Q_PAIR, A_PAIR) else "crosses"
        runs.append((states, menus, data))
        if args.pilot:
            break
    result = {"preparations": ["earlier_crosses_XY", "earlier_doubles_XX"], "ordered_histories": [r[2] for r in runs],
              "deliberately_wrong_projection": forgetting_control(runs[0][0][3])}
    if not args.pilot:
        result["named_offer_differences"] = compare_classes(runs)
        result["renaming_controls"] = recodings(runs)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
