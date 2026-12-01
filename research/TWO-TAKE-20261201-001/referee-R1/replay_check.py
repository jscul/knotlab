"""Reconstruct the saved first rounds from target layouts and recorded roles."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
ENGINE = (
    ROOT / "experiments/PARTS-MEET-AGAIN-20261124-001A"
    / "PARTS-MEET-AGAIN-20261124-001A-E001_meet_again"
)
sys.path.insert(0, str(ENGINE))
import pm


def target_laws(layout):
    """Generate each four-law cover in lexicographic order of its choices."""
    block_triples = ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))
    private_offsets = ((1, 1, 1), (2, 1, 1), (1, 2, 2), (2, 2, 2))
    laws = []
    for digit, blocks, offsets in zip(layout.removeprefix("L16-"), block_triples, private_offsets):
        for mask in range(8):
            if mask.bit_count() % 2 == int(digit):
                choices = [(mask >> bit) & 1 for bit in (2, 1, 0)]
                laws.append([3 * block + offset * bit for block, offset, bit in zip(blocks, offsets, choices)])
    return laws


def plan_births(plan, laws):
    role = {tuple(map(int, key.split(":"))): value for key, value in plan["roles"].items()}
    given = {}
    for entry in plan["given"]:
        child, distinction, parent = map(int, entry.split(":"))
        given[child, distinction] = parent
    first = {distinction: knot for (knot, distinction), value in role.items() if value == 1}
    starts = [knot for knot, rnd in enumerate(plan["rounds_of"]) if rnd == 0]
    births = []
    for knot, rnd in enumerate(plan["rounds_of"]):
        if rnd == 0:
            continue
        loose = {d: first[d] for d in laws[knot] if role[knot, d] == 2}
        gifts = {d: given[knot, d] for d in laws[knot] if (knot, d) in given}
        parents = sorted(set(loose.values()) | set(gifts.values()))
        assert len(parents) == len(loose) + len(gifts)
        births.append({
            "round": rnd,
            "target_knot": knot,
            "parents": parents,
            "loose_from": loose,
            "given_from": gifts,
            "rule_takes": [d for d in laws[knot] if role[knot, d] == 3 and d not in gifts],
            "fresh": [d for d in laws[knot] if role[knot, d] == 1],
            "law": laws[knot],
        })
    return starts, births


def independent_roster(starts):
    holdings = {knot: set(law) for knot, law in starts.items()}
    holders = Counter(d for law in holdings.values() for d in law)
    loose = {knot: sorted(d for d in law if holders[d] == 1) for knot, law in holdings.items()}
    members = sorted(knot for knot, distinctions in loose.items() if distinctions)
    met_by = {
        knot: {member for member in members if knot != member and holdings[knot] & holdings[member]}
        for knot in holdings
    }
    pair_witnesses = {}
    for pair in combinations(members, 2):
        witnesses = sorted(knot for knot, met in met_by.items() if set(pair) <= met)
        if witnesses:
            pair_witnesses[pair] = witnesses
    cliques = [
        candidate
        for size in range(3, len(members) + 1)
        for candidate in combinations(members, size)
        if all(pair in pair_witnesses for pair in combinations(candidate, 2))
    ]
    large_groups = [
        candidate for candidate in cliques
        if all(not set(candidate) < set(other) for other in cliques)
        and all(not set(candidate) <= met for met in met_by.values())
    ]
    covered = {pair for group in large_groups for pair in combinations(group, 2)}
    groups = sorted(large_groups) + sorted(pair_witnesses.keys() - covered)
    return holders, loose, met_by, pair_witnesses, groups


def run_round(starts, law, observe):
    state = pm.from_stars(list(starts.values()))
    labels = dict(enumerate(state.labels))
    initial_knots = list(starts)
    choice_modes = []
    choices = []

    def observer(_, birth):
        choice_modes.append({"kind": birth["kind"], "parents": [initial_knots[p] for p in birth["parents"]]})
        return None

    def chooser(key, options):
        choices.append({"key": key, "offered_distinctions": [labels[x] for x in options]})
        return options[0]

    context = {"choice_of": observer, "chooser": chooser} if observe else None
    trace = pm.round_step(state, law, context)
    grown = sorted(sorted(labels.get(d, -1 - d) for d in state.places[knot]) for knot in state.knots())
    return trace, labels, grown, choice_modes, choices


def replay_one(plan, archived):
    laws = target_laws(plan["stage"])
    start_ids, planned = plan_births(plan, laws)
    starts = {knot: laws[knot] for knot in start_ids}
    assert set(birth["round"] for birth in planned) == {1}
    holders, loose, met_by, pair_witnesses, groups = independent_roster(starts)
    assert max(holders.values()) == 2
    owing = Counter(knot for group in groups for knot in group)
    short = [knot for knot in start_ids if owing[knot] > len(loose[knot])]
    assert all(owing[knot] == len(loose[knot]) == 1 for knot in start_ids)
    actual_law = pm.Law(ration=plan["floor"], treatment="SHORT-TAKES", take="MET", choice="OLDEST")
    trace, labels, grown, mode_calls, chooser_calls = run_round(starts, actual_law, observe=True)
    plain_trace, _, plain_grown, _, _ = run_round(starts, actual_law, observe=False)
    assert plain_trace == trace and plain_grown == grown
    assert trace["groups"] == [[start_ids.index(knot) for knot in group] for group in groups]
    assert [start_ids[knot] for knot in trace["short"]] == short
    assert not chooser_calls
    actual = []
    for birth in trace["births"]:
        parents = [start_ids[knot] for knot in birth["parents"]]
        commons = sorted(knot for knot, meets in met_by.items() if set(parents) <= meets)
        assert not commons
        distinctions = sorted(labels[d] for d in birth["loose"])
        assert distinctions == sorted(loose[knot][0] for knot in parents)
        assert birth["kind"] == "join" and not birth["f"] and not birth["given_shared"] and not birth["rule_takes"]
        actual.append({"parents": parents, "loose": distinctions, "common_meeting_knots": commons})
    for birth in planned:
        parents = birth["parents"]
        birth["non_joinable_pairs"] = [pair for pair in combinations(parents, 2) if pair not in pair_witnesses]
        birth["group_in_roster"] = tuple(parents) in groups
        birth["short_givers"] = sorted(set(birth["given_from"].values()) & set(short))

    exact_matches = [
        [i, birth["target_knot"]]
        for i, made in enumerate(actual)
        for birth in planned
        if made["parents"] == birth["parents"] and made["loose"] == sorted(birth["loose_from"])
    ]
    matched_actual = {index for index, _ in exact_matches}
    first_departure_index = next(index for index in range(len(actual)) if index not in matched_actual)
    first = actual[first_departure_index]
    expected_saved = {
        "stage": plan["stage"],
        "start": list(starts.values()),
        "start knots": len(starts),
        "departure": (
            f"round 1: the engine makes a join of plan laws {first['parents']} "
            f"with loose {first['loose']} that the plan lacks"
        ),
        "rounds": [{
            "round": 1, "births": len(actual), "planned": len(planned), "matched": first_departure_index,
            "groups": trace["groups"], "short": trace["short"], "residual_stall": trace["residual_stall"],
        }],
        "grown equals target": grown == sorted(sorted(law) for law in laws),
        "grown": grown,
    }
    assert expected_saved == archived

    gives = Counter(parent for birth in planned for parent in birth["given_from"].values())
    join_counts = Counter(knot for birth in planned for knot in birth["parents"])
    target_supports = {tuple(sorted(law)) for law in laws}
    return {
        "layout": plan["stage"],
        "start_laws_by_target_knot": starts,
        "setting": actual_law.to_dict(),
        "archived_replay_exact": True,
        "actual": {
            "groups": groups,
            "loose_by_member": loose,
            "groups_owed_by_member": owing,
            "joinable_pairs": [[*pair, witnesses] for pair, witnesses in sorted(pair_witnesses.items())],
            "short_members": short,
            "births_by_kind": dict(Counter(birth["kind"] for birth in trace["births"])),
            "births": actual,
            "raw_round_trace_engine_names": trace,
            "engine_distinction_names_to_target_labels": labels,
            "birth_laws_absent_from_target": [birth["loose"] for birth in actual if tuple(birth["loose"]) not in target_supports],
            "first_saved_departure": expected_saved["departure"],
            "births_matched_before_saved_departure": first_departure_index,
            "closed_to_further_births": trace["stopped"],
        },
        "planned": {
            "births": planned,
            "births_by_parent_count": dict(Counter(len(birth["parents"]) for birth in planned)),
            "births_by_given_count": dict(Counter(len(birth["given_from"]) for birth in planned)),
            "loose_distinctions_total": sum(len(b["loose_from"]) for b in planned),
            "given_distinctions_total": sum(gives.values()),
            "gives_per_start_histogram": dict(Counter(gives[knot] for knot in start_ids)),
            "groups_owed_per_start_histogram": dict(Counter(join_counts[knot] for knot in start_ids)),
        },
        "comparison": {
            "matching_parents_and_loose": exact_matches,
            "plan_group_count_in_engine_roster": sum(birth["group_in_roster"] for birth in planned),
            "plan_groups_with_all_pairs_joinable": sum(not birth["non_joinable_pairs"] for birth in planned),
            "same_raw_round_without_callbacks": True,
            "choice_mode_callback_calls_returning_none": mode_calls,
            "selecting_chooser_calls": chooser_calls,
            "number_of_round_one_choice_histories": 1,
        },
    }


def check_deferred_fresh_labels():
    """Find a later birth that the replay parser cannot name through its chooser."""
    start = [[1, 3, 10], [4, 5, 11], [1, 4, 12], [5, 13, 14], [3, 15, 16]]
    state = pm.from_stars(start)
    start_labels = dict(enumerate(state.labels))
    law = pm.Law(ration="FLOOR0", treatment="SHORT-TAKES", take="MET", choice="OLDEST")
    first = pm.round_step(state, law)
    selecting_calls = []

    def chooser(key, options):
        selecting_calls.append(key)
        return options[0]

    second = pm.round_step(state, law, {"chooser": chooser})
    birth = second["births"][0]
    assert second["stopped"] and not second["residual_stall"]
    assert all(key[1] != 0 for key in selecting_calls)
    fresh_then_loose = set(birth["loose"])
    assert fresh_then_loose and not fresh_then_loose & start_labels.keys()
    assert fresh_then_loose <= {d for b in first["births"] for d in b["fresh"]}
    assert not fresh_then_loose & {d for b in second["births"][1:] for d in b["loose"]}

    # The recorded replay names a new distinction only when its later loose
    # receipt passes through the selecting chooser. Its departure message sorts
    # the unresolved labels together, exactly the operation checked here.
    unresolved_labels = [start_labels.get(d) for d in birth["loose"]]
    try:
        sorted(unresolved_labels)
    except TypeError as error:
        sort_error = str(error)
    else:
        raise AssertionError("the recorded departure message should fail on these unresolved labels")

    return {
        "start": start,
        "scope": "A separate two-round control for replay bookkeeping, outside the four saved layouts.",
        "round_one": first,
        "round_two": second,
        "round_two_selecting_calls": selecting_calls,
        "first_round_two_birth_choice_count": 0,
        "first_round_two_birth_fresh_then_loose": sorted(fresh_then_loose),
        "unresolved_labels_at_recorded_departure_message": unresolved_labels,
        "sorting_unresolved_labels_error": sort_error,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=4)
    args = parser.parse_args()
    plans = json.loads((STUDY / "out/targets2.json").read_text())
    whole_short = [
        row for row in plans
        if row["result"] == "sat" and row["mode"] == "whole" and row["law"] == "short"
    ]
    assert len(whole_short) == 4
    replays = []
    for index, plan in enumerate(whole_short[:args.limit]):
        archived = json.loads((STUDY / f"out/replay_whole_{index}.json").read_text())
        replays.append(replay_one(plan, archived))
    print(json.dumps({
        "recorded_engine": str((ENGINE / "pm.py").relative_to(ROOT)),
        "replays": replays,
        "deferred_fresh_labels_control": check_deferred_fresh_labels(),
    }, indent=2))


if __name__ == "__main__":
    main()
