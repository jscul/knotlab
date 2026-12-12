"""Replay the old two-inspection preference after every one-birth interruption."""

import argparse
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random
import sys

import networkx as nx


PRIOR = Path(__file__).resolve().parents[2] / "CHOOSING-PARTNERS-20261212-001"
sys.path.insert(0, str(PRIOR / "local"))


def load(label, path):
    spec = spec_from_file_location(label, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


replay = load("prior_symmetry_and_replay", PRIOR / "replay" / "check.py")
reader = load("prior_two_inspections", PRIOR / "local" / "check.py")


def initial():
    (_, seven), (f, g) = replay.union_initial()
    replay.raw_agreement(seven)
    nine = seven.copy()
    u, v = [replay.advance(nine, (f[i], g[i]), f"opening cross {i + 1}") for i in range(2)]
    replay.raw_agreement(nine)
    return seven, nine, (f, g, u, v)


def all_pairs(tape):
    return set(combinations(sorted(tape.live), 2))


def legal_pairs(tape):
    missing = tape.dd.negate(tape.allowed)
    return {pair for pair in all_pairs(tape) if replay.has_offer(tape.dd, missing, *pair)}


def holder_numbers(incidence, tape):
    number = {frozenset(row): i for i, row in enumerate(tape.roster)}
    return tuple(number[frozenset(row)] for row in incidence.rows)


def renamed_rule(tape, choices, seed):
    random = Random(seed)
    names = sorted({n for row in tape.roster for n in row})
    mapping = dict(zip(names, random.sample(range(1000, 2000), len(names))))
    rows = [tuple(mapping[n] for n in reversed(row)) for row in tape.roster]
    random.shuffle(rows)
    assert reader.offers(rows) == {tuple(sorted(mapping[n] for n in pair)) for pair in choices}


def next_decision(tape, seed):
    index = replay.Incidence(tape.roster)
    holders = holder_numbers(index, tape)
    symmetries = index.automorphisms()
    accepted = reader.offers(tape.roster)
    legal = legal_pairs(tape)
    alternatives = []
    seen = set()
    for hosts, pairs in index.patterns(symmetries):
        chosen = pairs & accepted
        admissible = pairs & legal
        assert not chosen or chosen == pairs
        assert not admissible or admissible == pairs
        seen.update(pairs)
        if not chosen:
            continue
        example = min(pairs)
        verdict = replay.trial_verdict(tape, example)
        assert verdict == [bool(admissible), True, True]
        alternatives.append({"pair": example, "size": len(pairs), "legal": bool(admissible),
                             "maker_rows_zero_based": sorted(tuple(sorted(holders[u] for u in p))
                                                             for p in hosts),
                             "physical_conjunction_K1_K2_K3": verdict})
    assert seen == all_pairs(tape)
    renamed_rule(tape, accepted, seed)
    illegal = accepted - legal
    if not accepted:
        status = "silent"
    elif illegal:
        status = "includes_illegal_offer" if accepted & legal else "all_offers_illegal"
    elif len(alternatives) == 1:
        status = "one_legal_orbit"
    else:
        status = "multiple_legal_orbits"
    continued = min(legal) if legal else None
    if not accepted:
        assert continued is not None and replay.trial_verdict(tape, continued) == [True, True, True]
    return {"status": status, "legal_pairs": len(legal),
            "pairs_accepted": len(accepted), "illegal_pairs_accepted": len(illegal),
            "alternatives": alternatives, "one_legal_pair": continued}


def prefix_name_map(old, new, matching):
    answer = {}
    for source, names in old.pools.items():
        target = tuple(sorted(matching[i] for i in source))
        answer.update(zip(names, new.pools[target], strict=True))
    assert {frozenset(answer[n] for n in row) for row in old.rows} == new.original
    return answer


def consistent_last_writes(physical, prefix_names, f, g, order):
    counts = prefix_names.copy()
    for pos, row_index in enumerate(order):
        row = physical[row_index]
        used = tuple(n for n in row if n in counts)
        if len(used) != 2 or any(counts[n] != 1 for n in used):
            return False
        if pos < 2 and not (set(used) & f and set(used) & g):
            return False
        counts.update(row)
    return True


def check_hidden_orders(seven, final, accepted):
    """Read all compatible marked seven-knot subrecords and last three writes."""
    reference = replay.Incidence(seven.roster)
    numbers = {frozenset(row): i for i, row in enumerate(final.roster)}
    f, g = (row[2:] for row in seven.roster[-2:])
    physical = tuple(frozenset(row) for row in final.roster)
    arrangements = {}
    for later in combinations(range(len(final.roster)), 3):
        earlier = [row for i, row in enumerate(physical) if i not in later]
        counts = Counter(n for row in earlier for n in row)
        if any(v > 2 for v in counts.values()):
            continue
        candidate = replay.Incidence(earlier)
        matcher = nx.isomorphism.GraphMatcher(reference.graph, candidate.graph,
                                             node_match=lambda a, b: a == b,
                                             edge_match=lambda a, b: a == b)
        for matching in matcher.isomorphisms_iter():
            moved = prefix_name_map(reference, candidate, matching)
            first, second = ({moved[n] for n in group} for group in (f, g))
            f_row, g_row = (numbers[frozenset(moved[n] for n in row)] for row in seven.roster[-2:])
            for order in permutations(later):
                if consistent_last_writes(physical, counts, first, second, order):
                    arrangements.setdefault((f_row, g_row, *order), moved)

    assert (5, 6, 7, 8, 9) in arrangements and (5, 6, 8, 7, 9) in arrangements
    for key, moved in sorted(arrangements.items()):
        tape = seven.copy()
        mapping = moved.copy()
        reverse = {v: k for k, v in mapping.items()}
        for write in key[2:]:
            row = physical[write]
            pair = tuple(sorted(reverse[n] for n in row if n in reverse))
            fresh = replay.advance(tape, pair, "compatible order")
            introduced = sorted(row - reverse.keys())
            mapping.update(zip(fresh, introduced, strict=True))
            reverse.update(zip(introduced, fresh, strict=True))
        assert {frozenset(mapping[n] for n in row) for row in tape.roster} == set(physical)
        assert replay.equivalent(tape, final, mapping)
        assert {tuple(sorted(mapping[n] for n in pair)) for pair in reader.offers(tape.roster)} == accepted
    return {"marked_orders_zero_based_F_G_U_V_H": sorted(arrangements),
            "possible_H_rows_zero_based": sorted({key[-1] for key in arrangements}),
            "same_physical_projection_and_decision_at_every_marked_order": True}


def interruptions(seven, nine, pilot):
    inc = replay.Incidence(nine.roster)
    holders = holder_numbers(inc, nine)
    automorphisms = inc.automorphisms()
    offers = legal_pairs(nine)
    prescribed = reader.offers(nine.roster)
    assert prescribed <= offers
    checked = {}
    class_totals = Counter()
    labels_totals = Counter()
    all_seen = set()
    count_legal = 0
    for endpoints, orbit in inc.patterns(automorphisms):
        all_seen.update(orbit)
        partner = min(orbit)
        legal = orbit & offers
        assert not legal or legal == orbit
        allowed_by_rule = orbit & prescribed
        assert not allowed_by_rule or allowed_by_rule == orbit
        if not legal:
            assert replay.trial_verdict(nine, partner) == [False, True, True]
            continue
        count_legal += 1
        if pilot and count_legal > 3 and partner != (35, 41):
            continue
        for equivalent in sorted(orbit):
            mapping = inc.map_pair(partner, equivalent, automorphisms)
            assert {mapping[n] for n in partner} == set(equivalent)
        final = nine.copy()
        h = replay.advance(final, partner, "extra write")
        replay.raw_agreement(final)
        decision = next_decision(final, 23000 + count_legal)
        orders = check_hidden_orders(seven, final, reader.offers(final.roster))
        assert bool(legal)
        status = decision["status"]
        class_totals[status] += 1
        labels_totals[status] += len(orbit)
        checked[partner] = {
            "extra_inputs": partner, "extra_output": h, "class_size": len(orbit),
            "extra_makers_zero_based": sorted(tuple(sorted(holders[u] for u in p)) for p in endpoints),
            "extra_would_be_selected_before_interruption": bool(allowed_by_rule),
            "first_decision": decision, "hidden_orders": orders,
        }
    assert all_seen == all_pairs(nine)
    assert len(nine.live) == 40 and len(offers) == 576 and count_legal == 23
    if not pilot:
        assert class_totals == {"one_legal_orbit": 16, "multiple_legal_orbits": 4, "silent": 3}
        assert labels_totals == {"one_legal_orbit": 379, "multiple_legal_orbits": 141, "silent": 56}
        assert [v["class_size"] for v in checked.values() if v["extra_would_be_selected_before_interruption"]] == [48]
    cross = checked[35, 41]
    assert cross["first_decision"]["status"] == "silent"
    assert cross["hidden_orders"]["possible_H_rows_zero_based"] == [7, 8, 9]
    return {
        "available_pairs_before_interruption": len(all_seen),
        "legal_pairs_before_interruption": len(offers),
        "legal_classes_before_interruption": count_legal,
        "holder_automorphisms_before_interruption": len(automorphisms),
        "pre_interruption_pairs_chosen_by_the_rule": len(prescribed),
        "class_totals": class_totals, "labeled_totals": labels_totals,
        "class_details": list(checked.values()),
    }


def ancestry(rows):
    by_name = {}
    before = []
    for i, row in enumerate(rows):
        parents = {by_name[n] for n in row if n in by_name}
        before.append(parents.union(*(before[j] for j in parents)))
        for n in row:
            by_name.setdefault(n, i)
    return before


def comparison(tape, step, indices=None):
    """Compare two successive births while both fresh sixes are intact."""
    indices = indices or (len(tape.roster) - 2, len(tape.roster) - 1)
    groups = tuple(tape.roster[i][2:] for i in indices)
    if not all(set(group) <= tape.live for group in groups):
        return None
    parents = ancestry(tape.roster)
    if any(not (parents[i] & {5, 6, 7, 8}) for i in indices):
        return None
    missing = tape.dd.negate(tape.allowed)
    checked = [replay.has_offer(tape.dd, missing, a, b) for a, b in product(*groups)]
    assert len(checked) == 36 and len(set(checked)) == 1
    assert replay.trial_verdict(tape, (groups[0][0], groups[1][0])) == [checked[0], True, True]
    return {"writes_since_interruption": step, "maker_rows_zero_based": indices,
            "groups": groups, "cross_offers_of_36": sum(checked),
            "some_group_descends_from_opening_output": bool(set.union(*(parents[i] for i in indices)) & {7, 8}),
            "first_group_can_be_odd_in_a_missing_word": bool(tape.dd.both(missing, tape.dd.parity(groups[0], 1)))}


def later_meeting(tape, refusal, current):
    former = set(refusal["maker_rows_zero_based"])
    names = {n for row in tape.roster[max(former) + 1:] for n in row[:2]}
    parents = ancestry(tape.roster)
    return (all(names & set(group) for group in refusal["groups"]) and
            all(parents[i] & former for i in current["maker_rows_zero_based"]))


def trace(nine, extra, maximum, detached=False):
    tape = nine.copy()
    replay.advance(tape, extra, "extra write for matched trace")
    if detached:
        maker = next(row for row in nine.roster if set(extra) <= set(row[2:]))
        group = set(maker[2:])
        assert group <= nine.live
        assert {pair for pair in legal_pairs(nine) if group.intersection(pair)} == set(combinations(sorted(group), 2))
        assert reader.offers(tape.roster) == reader.offers(nine.roster)
    path = []
    observations = []
    witness = None
    stop = "trace_limit"
    for step in range(1, maximum + 1):
        options = reader.offers(tape.roster)
        if not options:
            stop = "rule_silent"
            break
        missing = tape.dd.negate(tape.allowed)
        illegal = {p for p in options if not replay.has_offer(tape.dd, missing, *p)}
        chosen = min(options)
        if chosen in illegal:
            stop = "chosen_offer_illegal"
            path.append({"pair": chosen, "failed_physical_test": replay.trial_verdict(tape, chosen)})
            break
        output = replay.advance(tape, chosen, "unchanged preference")
        path.append({"pair": chosen, "fresh_group": output, "accepted_at_this_stage": len(options),
                     "illegal_among_accepted": len(illegal), "actual_K1_K2_K3": tape.stages[-1]["K1_K2_K3"]})
        if step < 2:
            continue
        current = [item for j in range(11, len(tape.roster))
                   if (item := comparison(tape, step, (j - 1, j))) is not None]
        for observed in current:
            if not observed["cross_offers_of_36"]:
                continue
            for earlier in observations:
                if (not earlier["cross_offers_of_36"] and earlier["some_group_descends_from_opening_output"]
                        and later_meeting(tape, earlier, observed)):
                    witness = (earlier, observed)
                    stop = "refusal_then_later_meeting_on_this_trace"
                    break
            if witness:
                break
        observations.extend(current)
        if witness:
            break
    replay.raw_agreement(tape)
    return {"extra_inputs": extra, "detached_before_the_extra": detached, "writes_from_unchanged_rule": path,
            "observed_fresh_comparisons": observations, "qualified_refusal_and_meeting": witness, "stop": stop}


def supplied_control(nine, roles):
    f, g, u, _ = roles
    tape = nine.copy()
    extra = (f[2], g[2])
    replay.advance(tape, extra, "third F–G cross")
    assert reader.offers(tape.roster) == set()
    old_left, old_right = (f[3], u[0]), f[4:]
    path = [old_left, old_right]
    first, second = [replay.advance(tape, pair, "supplied write") for pair in path]
    refusal = comparison(tape, 2)
    assert refusal["cross_offers_of_36"] == 0 and refusal["some_group_descends_from_opening_output"]
    assert refusal["first_group_can_be_odd_in_a_missing_word"]
    for pair in replay.plan(tape, first, second, crosses=False):
        replay.advance(tape, pair, "supplied writes for five-birth return")
        path.append(pair)
    meeting = comparison(tape, 7)
    assert meeting["cross_offers_of_36"] == 36 and later_meeting(tape, refusal, meeting)
    replay.raw_agreement(tape)
    return {"extra_inputs": extra, "unchanged_rule_initially_silent": True,
            "supplied_legal_inputs": path, "comparisons": (refusal, meeting),
            "last_roster": tape.roster}


def main(pilot):
    seven, nine, roles = initial()
    result = {"group_names": dict(zip(("F", "G", "U", "V"), roles)),
              "nine_knot_roster": nine.roster, **interruptions(seven, nine, pilot)}
    if not pilot:
        preaccepted = min(reader.offers(nine.roster))
        traces = {"extra_on_separate_part": trace(nine, (21, 22), maximum=15, detached=True),
                  "double_on_the_first_opening_output": trace(nine, roles[2][-2:], maximum=15),
                  "extra_chosen_by_old_rule": trace(nine, preaccepted, maximum=15)}
        witness = traces["extra_on_separate_part"]["qualified_refusal_and_meeting"]
        assert witness
        result["selected_matched_traces"] = traces
        result["supplied_continuation_from_the_silent_third_cross"] = supplied_control(nine, roles)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(main(parser.parse_args().pilot), sort_keys=True, separators=(",", ":")))
