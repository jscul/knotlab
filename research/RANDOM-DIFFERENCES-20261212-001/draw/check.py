"""Deterministic arithmetic checks, plus a disposable timing-only draw."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path

from menus import PairedHistory, Q, base_rows, cross_counts, fresh_six, offer_count, sample


SOURCE = Path(__file__).resolve().parents[2] / "CHOOSING-PARTNERS-20261212-001" / "replay" / "check.py"
spec = spec_from_file_location("literal_physical_replay", SOURCE)
literal = module_from_spec(spec)
spec.loader.exec_module(literal)
archive = literal.WRITER
ORDINARY = ((39, 40), (41, 45), (42, 46), (43, 44))


def original_tapes():
    arms = archive.initial()
    _, q, _ = archive.first_round(arms)
    assert q == Q and tuple(tuple(t.roster) for t in arms) == base_rows()
    return arms


def exact_law(tape, proposed):
    assert proposed[0] != proposed[1]
    assert set(proposed) <= tape.live
    return literal.trial_verdict(tape, proposed)


def check_literal_partitions(fast, arms):
    for t, partition in zip(arms, fast.full_parts):
        expected = {pair for group in partition for pair in combinations(group, 2)}
        missing = t.dd.negate(t.allowed)
        found = {pair for pair in combinations(sorted(t.live), 2)
                 if literal.has_offer(t.dd, missing, *pair)}
        assert found == expected
        assert set().union(*map(set, partition)) == t.live


def matched_short_control():
    fast, arms = PairedHistory(), original_tapes()
    phases = []
    check_literal_partitions(fast, arms)
    for n, pair in enumerate((*ORDINARY, (57, 58), (63, 64)), 1):
        out = fast.birth(pair)
        assert all(literal.advance(t, pair, "finite control") == out for t in arms)
        check_literal_partitions(fast, arms)
        phases.append({"birth": n, "internal_menu_sizes": [sorted(map(len, p)) for p in fast.parts],
                       "legal_internal_pairs": [offer_count(p) for p in fast.parts]})
    result = fast.result()
    assert [(r["birth_ids"], r["split_birth"]) for r in result["reports"]] == [
        ((3, 4), 3), ((4, 5), None), ((5, 6), None),
    ]
    assert result["maximum_disjoint_new_reports"] == [(3, 4)] and not result["disjoint_new_reports_with_descent"]
    later = (59, 65)
    assert [exact_law(t, later) for t in arms] == [[False, True, True], [True, True, True]]
    choices_at_split = phases[2]["legal_internal_pairs"]
    assert choices_at_split == [121, 153]
    assert [len(part) for part in fast.parts] == [2, 1]
    return {"phases": phases, **result,
            "last_Q_double_next_chance_after_three_ordinary_births":
                {"uniform_names": str(Fraction(2, 18)), "uniform_pairs": str(Fraction(1, choices_at_split[0]))}}


def far_control(length, changed, physical):
    fast = PairedHistory()
    arms = original_tapes() if physical else None

    def write(pair):
        new = fast.birth(pair)
        if arms is not None:
            assert all(literal.advance(t, pair, "distant control") == new for t in arms)
            check_literal_partitions(fast, arms)
        return new

    assert len(fast.parts[0]) == 1
    tips = []
    for i in (0, 2, 4):
        tips.append(write(Q[i:i + 2]))
        assert len(fast.parts[0]) == 1
    for i in range(3):
        for _ in range(length):
            tips[i] = write(tips[i][:2])
            assert len(fast.parts[0]) == 1
    before = len(fast.pairs)
    assert all(fast.ids[0][a] == fast.ids[0][b] for a, b in combinations(
        (tips[0][0], tips[1][0], *tips[2][:2]), 2
    ))
    cross = write((tips[0][0], tips[1][0]))
    double_inputs = tips[0][1:3] if changed else tips[2][:2]
    double = write(double_inputs)
    observed = cross_counts(fast.ids, cross, double)
    assert observed == ((36, 36) if changed else (0, 36))
    if not changed:
        assert fast.reports[-1]["birth_ids"] == (before + 1, before + 2)
        assert fast.reports[-1]["split_birth"] == before + 1
        assert fast.result()["maximum_disjoint_new_reports"] == [(before, before + 1)]
    if arms:
        result = archive.compare(arms, cross, double, tuple(bool(r) for r in observed))
        assert [result[key]["cross_group_offers"] for key in archive.ARM_NAMES] == list(observed)
    return {
        "doubles_after_each_initial_Q_double": length, "all_prefixes_before_final_cross_one_menu": True,
        "literal_projection_for_every_step": physical, "last_cross_inputs": (tips[0][0], tips[1][0]),
        "last_double_inputs": double_inputs, "groups_of_final_compared_report": (cross, double),
        "cross_offers_at_designated_report": observed,
        **fast.result(),
    }


def fixed_parity_slices(tape, four):
    dd = archive.Diagram()
    missing = dd.negate(tape.dd.copy_to(tape.allowed, dd))
    return tuple(bool(dd.all(archive.fixed(dd, missing, dict(zip(four, letters)))
                             for letters in product((0, 1), repeat=4) if sum(letters) % 2 == parity))
                 for parity in (0, 1))


def pairing_control():
    trials = []
    for setup, names, expected in (((), Q[:4], (36, 36)),
                                   (ORDINARY[:2], (42, 43, 44, 46), (0, 36))):
        arms = original_tapes()
        for pair in setup:
            archive.both_add(arms, pair, "base for four-input control")
        for tape in arms:
            assert tape.offers(names) == set(combinations(names, 2))
        slices = [fixed_parity_slices(t, names) for t in arms]
        reports = []
        for first in combinations(names, 2):
            second = tuple(n for n in names if n not in first)
            pair_tapes = archive.copy_arms(arms)
            made = archive.both_add(pair_tapes, first, "first pairing of four names")
            later = archive.both_add(pair_tapes, second, "second pairing of four names")
            result = archive.compare(pair_tapes, made, later, tuple(bool(n) for n in expected))
            observed = tuple(result[key]["cross_group_offers"] for key in archive.ARM_NAMES)
            assert observed == tuple(36 * any(truth) for truth in slices) == expected
            reports.append({"inputs_in_order": (first, second), "cross_offers": observed})
        trials.append({"earlier_births": setup, "four_names": names, "all_six_original_pairs_offered": True,
                       "full_parity_slice_exists_even_then_odd": slices, "literal_comparisons": reports})
    return trials


def descent_control():
    outcomes = {}
    for label, source in (("follow_V", fresh_six(4)), ("follow_W", fresh_six(3))):
        tape = PairedHistory()
        for pair in ORDINARY:
            tape.birth(pair)
        u = tape.birth(source[:2])
        tape.birth((source[2], u[0]))
        w = tape.birth((source[3], u[1]))
        v = tape.birth(source[4:])
        result = tape.result()
        observed = cross_counts(tape.ids, w, v)
        if label == "follow_V":
            assert observed == (0, 36)
            assert result["maximum_disjoint_new_reports"] == [(3, 4), (7, 8)]
            assert result["disjoint_new_reports_with_descent"] == [
                {"first_report_end": 4, "second_report_end": 8,
                 "ancestor_and_descendant": [(4, 7), (4, 8)]},
            ]
        else:
            assert observed == (36, 36) and not result["disjoint_new_reports_with_descent"]
        arms = original_tapes()
        for pair in tape.pairs:
            archive.both_add(arms, pair, "descent control")
        archive.compare(arms, w, v, tuple(bool(n) for n in observed))
        outcomes[label] = {"cross_offers_of_second_comparison": observed, **result}
    return outcomes


def third_birth_arithmetic():
    # Inside the four remaining Q names and the six U names, the complete
    # menu has three pair orbits after the first double, of sizes 6,24,15.
    by_second = []
    for second, multiplicity in (((41, 42), 6), ((41, 45), 24), ((45, 46), 15)):
        partial = PairedHistory()
        for pair in (ORDINARY[0], second):
            partial.birth(pair)
        assert len(partial.parts[0]) == 1 and offer_count(partial.parts[0]) == 91
        new = []
        for third in combinations(sorted(partial.internal), 2):
            trial = PairedHistory()
            for pair in (ORDINARY[0], second, third):
                trial.birth(pair)
            if trial.reports:
                assert trial.reports[-1]["split_birth"] == 3
                new.append(third)
        by_second.append({"second_pair": second, "multiplicity": multiplicity, "eligible_third_pairs": 91,
                          "third_pairs_producing_a_new_report": new})
    counts = [len(r["third_pairs_producing_a_new_report"]) for r in by_second]
    assert counts == [12, 3, 0]
    numerator = sum(r["multiplicity"] * len(r["third_pairs_producing_a_new_report"]) for r in by_second)
    probability = Fraction(numerator, 45 * 91)
    assert probability == Fraction(16, 455)
    return {"by_second_pair_symmetry": by_second,
            "probability_under_both_weightings": str(probability)}


def check_outside():
    old = original_tapes()
    source = old[1]
    observe = sorted(source.live - set(Q))
    even_missing = []
    for t in old:
        pins = dict(zip(Q, (1, 1, 0, 0, 0, 0)))
        even_missing.append(archive.fixed(t.dd, t.dd.negate(t.allowed), pins))
    dd = archive.Diagram()
    both = dd.all(t.dd.copy_to(root, dd) for t, root in zip(old, even_missing))
    assert both
    odd = archive.fixed(source.dd, source.dd.negate(source.allowed), dict(zip(Q, (1, 0, 0, 0, 0, 0))))
    assert odd
    exteriors = [dict(zip(observe, map(int, d.example(root, observe))))
                 for d, root in ((dd, both), (source.dd, odd))]
    for pair in ORDINARY:
        final = archive.both_add(old, pair, "same exterior control")
    prior = tuple(range(final[0] - 6, final[0]))
    counts = []
    for pins in exteriors:
        row = []
        for tape in old:
            hole = archive.fixed(tape.dd, tape.dd.negate(tape.allowed), pins)
            row.append(sum(literal.has_offer(tape.dd, hole, a, b) for a, b in product(prior, final)))
        counts.append(row)
    assert counts == [[0, 0], [0, 36]]
    return {"cross_offers_for_same_even_and_odd_pins": counts,
            "fixed_name_order": observe, "fixed_ones": [sorted(n for n, bit in pins.items() if bit) for pins in exteriors]}


def main(pilot):
    lengths = (0,) if pilot else (0, 1, 2, 5, 10, 32)
    output = {"ordinary_and_inherited": matched_short_control(),
              "far_control_and_mutation": [far_control(distance, changed, physical=(distance <= 1))
                                            for distance in lengths for changed in (False, True)]}
    if not pilot:
        output.update({"all_pairings_of_selected_four_names": pairing_control(),
                       "physical_descent_control": descent_control(),
                       "third_birth_probability": third_birth_arithmetic(),
                       "older_exterior_control": check_outside()})
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--feasibility", choices=("uniform_names", "uniform_pairs"))
    args = parser.parse_args()
    if args.feasibility:
        result = sample(args.feasibility, seed=4309999, births=16)
    else:
        result = main(args.pilot)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
