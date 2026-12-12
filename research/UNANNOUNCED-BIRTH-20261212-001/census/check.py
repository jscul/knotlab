"""Census of one legal extra write at each of the five ordinary prefixes."""

import argparse
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path

import networkx as nx


PRIOR = Path(__file__).resolve().parents[2] / "RHYTHM-RECOVERY-20261212-001" / "baseline" / "check.py"
spec = spec_from_file_location("previous_baseline", PRIOR)
baseline = module_from_spec(spec)
spec.loader.exec_module(baseline)
replay = baseline.replay
reader = baseline.reader


def ordinary_prefixes():
    (_, seven), (f, g) = replay.union_initial()
    planned = replay.plan(seven, f, g, crosses=True)
    prefix = [seven]
    for i, pair in enumerate(planned, 1):
        start = prefix[-1]
        inc = replay.Incidence(start.roster)
        group = inc.automorphisms()
        chosen, = [pairs for _, pairs in inc.patterns(group) if tuple(sorted(pair)) in pairs]
        assert chosen == reader.offers(start.roster)
        stage = start.copy()
        replay.advance(stage, pair, f"ordinary write {i}")
        prefix.append(stage)
    return prefix, (f, g), planned


def fingerprint(inc):
    degrees = [sum(row) for row in inc.adj]
    return tuple(sorted((degree, tuple(sorted((count, degrees[j]) for j, count in enumerate(row) if count)))
                        for degree, row in zip(degrees, inc.adj)))


def isomorphisms(old, new):
    if fingerprint(old) != fingerprint(new):
        return iter(())
    return nx.isomorphism.GraphMatcher(old.graph, new.graph,
                                       node_match=lambda a, b: a == b,
                                       edge_match=lambda a, b: a == b).isomorphisms_iter()


def lift(old, new, mapping):
    return baseline.prefix_name_map(old, new, mapping)


def order_variants(writes):
    alternatives = {tuple(writes)}
    for a, b in ((0, 1), (2, 3)):
        if b < len(writes):
            swapped = set()
            for seq in alternatives:
                step = list(seq)
                step[a], step[b] = step[b], step[a]
                swapped.add(tuple(step))
            alternatives |= swapped
    return alternatives


def marked_histories(seven, prefix, final, check_every_order=True):
    """Erase the extra label and try every possible final extra knot."""
    reference = replay.Incidence(prefix.roster)
    roles = [tuple(sorted(row)) for row in prefix.roster]
    assigned = {}
    degree = Counter(n for row in final.roster for n in row)
    visible = {n for n, count in degree.items() if count == 1}
    actual_id = {frozenset(row): i for i, row in enumerate(final.roster)}
    for h, row in enumerate(final.roster):
        if len(set(row) & visible) != 6:
            continue
        older = [row for i, row in enumerate(final.roster) if i != h]
        candidate = replay.Incidence(older)
        for mapping in isomorphisms(reference, candidate):
            named = lift(reference, candidate, mapping)
            role = tuple(actual_id[frozenset(named[n] for n in row)] for row in roles)
            for suffix in order_variants(role[7:]):
                # A stays in the tuple because it can exchange with G before an opening.
                key = (role[3], role[5], role[6], *suffix, h)
                assigned.setdefault(key, named)
    assert assigned
    assert (3, 5, 6, *range(7, len(prefix.roster)), len(final.roster) - 1) in assigned

    checked = 0
    checked_h = set()
    for history, named in sorted(assigned.items()):
        if not check_every_order and history[-1] in checked_h:
            continue
        tape = seven.copy()
        mapping = {n: named[n] for row in seven.roster for n in row}
        inverse = {v: k for k, v in mapping.items()}
        for later, index in enumerate(history[3:]):
            row = set(final.roster[index])
            inputs = tuple(sorted(inverse[n] for n in row if n in inverse))
            if later < len(history[3:]) - 1:
                assert inputs in reader.offers(tape.roster)
            fresh = replay.advance(tape, inputs, "compatible marked order")
            supplied = sorted(row - inverse.keys())
            mapping.update(zip(fresh, supplied, strict=True))
            inverse.update(zip(supplied, fresh, strict=True))
        assert {frozenset(mapping[n] for n in row) for row in tape.roster} == set(map(frozenset, final.roster))
        assert replay.equivalent(tape, final, mapping)
        checked += 1
        checked_h.add(history[-1])
    return {"interpretations_zero_based_A_F_G_ordinary_writes_H": sorted(assigned),
            "extra_holder_candidates": sorted({key[-1] for key in assigned}),
            "replayed": checked}


def exact_overlap(edited, ordinary):
    left, right = (replay.Incidence(tape.roster) for tape in (edited, ordinary))
    mapping = next(isomorphisms(left, right), None)
    if mapping is None:
        return False
    named = lift(left, right, mapping)
    assert replay.equivalent(edited, ordinary, named)
    accepted = reader.offers(edited.roster)
    assert {tuple(sorted(named[n] for n in pair)) for pair in accepted} == reader.offers(ordinary.roster)
    return True


def classify_prefix(seven, ordinary, number, pilot):
    prefix, next_ordinary = ordinary[number:number + 2]
    index = replay.Incidence(prefix.roster)
    syms = index.automorphisms()
    actual = baseline.holder_numbers(index, prefix)
    admitted = baseline.legal_pairs(prefix)
    selected = reader.offers(prefix.roster)
    assert selected <= admitted
    buckets = defaultdict(list)
    reports = []
    distinct = 0
    class_count = 0
    state_count = Counter()
    pair_count = Counter()
    for makers, orbit in index.patterns(syms):
        representative = min(orbit)
        legal = orbit & admitted
        wanted = orbit & selected
        assert not legal or legal == orbit
        assert not wanted or wanted == orbit
        if not legal:
            assert replay.trial_verdict(prefix, representative) == [False, True, True]
            continue
        class_count += 1
        if pilot and class_count > 2 and not wanted:
            continue
        for pair in sorted(orbit):
            physical = index.map_pair(representative, pair, syms)
            assert {physical[n] for n in representative} == set(pair)
        final = prefix.copy()
        replay.advance(final, representative, "interruption")
        replay.raw_agreement(final)
        enlarged = replay.Incidence(final.roster)
        group = buckets[fingerprint(enlarged)]
        for other, label in group:
            if next(isomorphisms(enlarged, other), None) is not None:
                break
        else:
            distinct += 1
            label = distinct
            group.append((enlarged, label))
        decision = baseline.next_decision(final, seed=9000 + 100 * number + class_count)
        ordinary_overlap = exact_overlap(final, next_ordinary)
        histories = marked_histories(seven, prefix, final, check_every_order=ordinary_overlap or pilot)
        outcome = decision["status"]
        state_count[outcome] += 1
        pair_count[outcome] += len(orbit)
        reports.append({"extra_pair_example": representative, "available_pairs_in_orbit": len(orbit),
                        "maker_choices_zero_based": sorted(tuple(sorted(actual[n] for n in m)) for m in makers),
                        "would_be_chosen_as_ordinary_write": bool(wanted),
                        "same_enlarged_roster_as_ordinary": ordinary_overlap,
                        "unmarked_enlarged_class": label, "possible_histories": histories,
                        "next_decision_by_old_rule": decision})

    return {"ordinary_position_one_based": number + 1, "old_rows": len(prefix.roster),
            "available_names": len(prefix.live), "all_available_pairs": len(baseline.all_pairs(prefix)),
            "legal_available_pairs": len(admitted), "legal_input_orbits": class_count,
            "ordinary_chosen_pairs": len(selected), "physical_holder_automorphisms": len(syms),
            "checked_distinct_unmarked_enlargements": distinct, "next_decision_status_by_orbit": state_count,
            "next_decision_status_by_labeled_pair": pair_count, "classes": reports}


def group_factor(tape, group):
    dd = tape.dd
    missing = dd.negate(tape.allowed)
    other = missing
    for name in group:
        other = dd.hide(other, name)
    group_even_mixed = dd.weight(group, (2, 4))
    assert missing == dd.both(group_even_mixed, other)


def pair_count_between(tape, a, b):
    a = sorted(set(a) & tape.live)
    b = sorted(set(b) & tape.live)
    assert a and b and not set(a).intersection(b)
    missing = tape.dd.negate(tape.allowed)
    answers = [replay.has_offer(tape.dd, missing, u, v) for u, v in product(a, b)]
    verdict = replay.trial_verdict(tape, (a[0], b[0]))
    assert verdict == [answers[0], True, True]
    return [sum(answers), len(answers)]


def contrast(ordinary, f, g):
    seven = ordinary[0]
    a = seven.roster[3][2:]
    different = seven.copy()
    new = replay.advance(different, (a[0], g[0]), "extra across the two previous doubles")
    across = {label: pair_count_between(different, f, group)
              for label, group in (("A", a), ("G", g), ("extra", new))}
    assert all(count == 0 for count, _ in across.values())
    side = (set(a) | set(g) | set(new)) & different.live
    expected = {tuple(sorted(pair)) for pair in product(side, different.live - side)}
    assert not expected.intersection(baseline.legal_pairs(different))
    dd = different.dd
    missing = dd.negate(different.allowed)
    old_other, old_side = missing, missing
    for n in sorted(side):
        old_other = dd.hide(old_other, n)
    for n in sorted(different.live - side):
        old_side = dd.hide(old_side, n)
    assert missing == dd.both(old_other, old_side)
    wanted = reader.offers(different.roster)
    assert len(wanted) == 25 and all(len(set(p) & set(a)) == len(set(p) & set(g)) == 1 for p in wanted)
    ordinary_cross = pair_count_between(ordinary[1], f, g)
    assert ordinary_cross == [25, 25] and not exact_overlap(different, ordinary[1])
    after_repeat = different.copy()
    second = min(wanted)
    replay.advance(after_repeat, second, "old rule repeats the A–G cross")
    assert not reader.offers(after_repeat.roster)

    f3 = ordinary[3]
    remaining = sorted(f3.live & set(f))
    assert len(remaining) == 3
    example = tuple(remaining[:2])
    changed = f3.copy()
    h = replay.advance(changed, example, "extra double with three F names remaining")
    assert reader.offers(changed.roster) == set()
    group_factor(changed, h)
    assert not exact_overlap(changed, ordinary[4])
    replay.raw_agreement(different)
    replay.raw_agreement(changed)
    return {
        "A_G_extra_before_first": {"inputs": (a[0], g[0]), "post_groups_crossing_F": across,
                                   "two_missing_factors_and_cross_menu_separate": True,
                                   "old_rule_accepts_more_A_G_crosses": len(wanted),
                                   "second_A_G_cross_then_silence": second,
                                   "normal_opening_keeps_F_G_crosses": ordinary_cross},
        "extra_F_double_before_fourth": {"inputs": example, "F_remaining": sorted(changed.live & set(f)),
                                       "only_mixed_even_words_in_its_detached_missing_factor": True,
                                       "legal_next_pairs": len(baseline.legal_pairs(changed)),
                                       "old_rule_silent": True},
    }


def record_comparison(tape, rows, trial=False):
    groups = [tape.roster[i][2:] for i in rows]
    assert all(set(g) <= tape.live for g in groups)
    dd = tape.dd
    root = dd.negate(tape.allowed)
    answers = [replay.has_offer(dd, root, u, v) for u, v in product(*groups)]
    assert len(answers) == 36 and len(set(answers)) == 1
    if trial:
        assert replay.trial_verdict(tape, (groups[0][0], groups[1][0])) == [answers[0], True, True]
    return {"births_since_seven": len(tape.roster) - 7,
            "compared_group_births_since_seven": [i - 6 for i in rows],
            "cross_offers_of_36": sum(answers), "groups": groups,
            "first_group_allows_odd_missing_word": bool(dd.both(root, dd.parity(groups[0], 1)))}


def ordinary_rounds(ordinary, pilot):
    # Use the ordinary reference choices, checking the unchanged rule throughout.
    stages = ordinary.copy()
    f, g = [row[2:] for row in stages[-1].roster[-2:]]
    completed = [record_comparison(stages[-1], (10, 11), trial=True)]
    for _ in range(1 if pilot else 3):
        tape = stages[-1]
        crossing = bool(completed[-1]["cross_offers_of_36"])
        for pair in replay.plan(tape, f, g, crossing):
            chosen = reader.offers(stages[-1].roster)
            assert tuple(sorted(pair)) in chosen
            shape = replay.Incidence(stages[-1].roster)
            orbit, = [names for _, names in shape.patterns(shape.automorphisms()) if tuple(sorted(pair)) in names]
            assert chosen == orbit
            updated = stages[-1].copy()
            replay.advance(updated, pair, "unchanged ordinary continuation")
            stages.append(updated)
        f, g = [row[2:] for row in stages[-1].roster[-2:]]
        after = record_comparison(stages[-1], (len(stages[-1].roster) - 2, len(stages[-1].roster) - 1), trial=True)
        assert bool(after["cross_offers_of_36"]) != crossing
        completed.append(after)
    replay.raw_agreement(stages[-1])
    return stages, completed


def ready_comparisons(stages):
    available = []
    for tape in stages[2:]:
        parents = baseline.ancestry(tape.roster)
        for j in range(8, len(tape.roster)):
            neighbors = (j - 1, j)
            if all(5 in parents[i] and set(tape.roster[i][2:]) <= tape.live for i in neighbors):
                available.append(record_comparison(tape, neighbors))
    return available


def passes_as_two_reports(first, second, extra, stages):
    if first["cross_offers_of_36"] != 0 or second["cross_offers_of_36"] != 36:
        return False
    if first["births_since_seven"] >= second["births_since_seven"]:
        return False
    if any(min(report["compared_group_births_since_seven"]) <= extra for report in (first, second)):
        return False
    tape = stages[second["births_since_seven"]]
    rows_first, rows_second = (tuple(tick + 6 for tick in report["compared_group_births_since_seven"])
                               for report in (first, second))
    parents = baseline.ancestry(tape.roster)
    actual_opening_outputs = {7, 8} - {6 + extra}
    if not all(5 in parents[i] for i in (*rows_first, *rows_second)):
        return False
    if not any(parents[i] & actual_opening_outputs for i in rows_first):
        return False
    later = tape.roster[first["births_since_seven"] + 7:]
    spent = {n for row in later for n in row[:2]}
    return (all(spent.intersection(group) for group in first["groups"]) and
            all(parents[i].intersection(rows_first) for i in rows_second))


def first_reports(candidates, extra, stages, deadline=None):
    for second in candidates:
        if deadline is not None and second["births_since_seven"] > extra + deadline:
            break
        for first in candidates:
            if passes_as_two_reports(first, second, extra, stages):
                return first, second
    return None


def waits(found, extra):
    return None if found is None else [x["births_since_seven"] - extra for x in found]


def comparison_control(ordinary, pilot):
    stages, scheduled = ordinary_rounds(ordinary, pilot)
    refusal = ordinary[5]
    sym = replay.Incidence(refusal.roster)
    labels = baseline.holder_numbers(sym, refusal)
    f_prime, g_prime = (labels.index(i) for i in (10, 11))
    report_alternatives = sorted({tuple(sorted((labels[mapping[f_prime]], labels[mapping[g_prime]])))
                                  for mapping in sym.automorphisms()})
    assert report_alternatives == [(9, 11), (10, 11)]
    for pair in report_alternatives:
        assert record_comparison(refusal, pair, trial=True)["cross_offers_of_36"] == 0
    first_orbit = [[i - 6 for i in p] for p in report_alternatives]
    if pilot:
        return {"standard_reports": scheduled, "first_refusal_physical_symmetry_options": first_orbit}
    first = scheduled[0]
    assert first["compared_group_births_since_seven"] == [4, 5]
    assert all(extra in first["compared_group_births_since_seven"] for extra in (4, 5))
    eligible = ready_comparisons(stages)
    reports = {}
    for extra in range(6):
        scheduled_pair = first_reports(scheduled, extra, stages)
        alternative_pair = first_reports(eligible, extra, stages, 15)
        if alternative_pair is not None:
            for event in alternative_pair:
                report_tape = stages[event["births_since_seven"]]
                rows = tuple(tick + 6 for tick in event["compared_group_births_since_seven"])
                assert record_comparison(report_tape, rows, trial=True) == event
        reports[extra] = {
            "ordinary_first_refusal_strictly_later": min(first["compared_group_births_since_seven"]) > extra,
            "first_pair_of_standard_report_times_even_if_late": waits(scheduled_pair, extra),
            "first_pair_on_one_path_with_other_comparisons_within_15": waits(alternative_pair, extra),
            "other_comparison_witness_on_that_path": alternative_pair,
        }
    assert reports[4]["first_pair_of_standard_report_times_even_if_late"] == [11, 16]
    assert reports[5]["first_pair_of_standard_report_times_even_if_late"] == [10, 15]
    v = stages[2].roster[8][2:]
    assert set(v) <= stages[-1].live
    assert reports[1]["first_pair_on_one_path_with_other_comparisons_within_15"] is None
    return {"standard_reports": scheduled, "first_refusal_physical_symmetry_options": first_orbit,
            "by_extra_at_an_indistinguishable_ordinary_write": reports,
            "other_observations_on_one_old_rule_path": eligible,
            "from_ordinary_births_1_on_old_rule_inputs": [row[:2] for row in stages[-1].roster[7:]],
            "second_opening_six_untouched_on_this_path": v,
            "old_choice_counts_at_every_stage": [len(reader.offers(t.roster)) for t in stages]}


def main(pilot):
    ordinary, (f, g), plan = ordinary_prefixes()
    positions = (0, 4) if pilot else range(5)
    return {"ordinary_first_round_input_pairs": plan,
            "ordinary_first_round_roster": ordinary[-1].roster,
            "positions": [classify_prefix(ordinary[0], ordinary, i, pilot) for i in positions],
            "known_controls": contrast(ordinary, f, g),
            "old_comparison_schedule": comparison_control(ordinary, pilot)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(main(parser.parse_args().pilot), sort_keys=True, separators=(",", ":")))
