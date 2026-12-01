"""Check the added conditions on hand-built starts with at most two holders.

Only the recorded growth engine is imported. All controls reconstruct the
distinction roles from the old and new holdings. No study search is called.
Run with --pilot to time one complete choice on the five-knot start.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENGINE = ROOT / "experiments/PARTS-MEET-AGAIN-20261124-001A"
sys.path.insert(0, str(ENGINE / "PARTS-MEET-AGAIN-20261124-001A-E001_meet_again"))
import pm


def four_members():
    # One common knot meets all four members, giving six pairs. The last
    # two members share distinction 0 and each has only one loose distinction.
    return [[1, 10, 11, 12], [2, 13, 14, 15], [3, 0, 16],
            [4, 0, 17], [1, 2, 3, 4]]


def several_short(count):
    # Each of the last count members first belongs to a private group of
    # three. They then form a group together. For each required pair, a
    # separate, nonmember knot meets just that pair. All start arities >= 3.
    members = 3 * count
    places = [[i] for i in range(members)]
    last_group = list(range(2 * count, members))
    groups = [[2 * i, 2 * i + 1, u] for i, u in enumerate(last_group)]
    number = members
    for group in [*groups, last_group]:
        for a, b in combinations(group, 2):
            places[a].extend([number, number + 1])
            places[b].append(number + 2)
            places.append([number, number + 1, number + 2])
            number += 3
    return places


def law(floor, choice="OLDEST"):
    return pm.Law(ration=f"FLOOR{floor}", treatment="SHORT-TAKES", take="MET",
                  choice=choice, knot_law="nae", no_offshoot=False, fillers=False)


def holder_sets(places):
    index = defaultdict(set)
    for u, support in enumerate(places):
        for d in support:
            index[d].add(u)
    return index


def audit_round(before, after, record, floor):
    """Identify an input as loose, given, or a rule take by old ownership."""
    old = holder_sets(before.places)
    current = holder_sets(after.places)
    assert all(len(p) >= 3 and len(set(p)) == len(p) for p in after.places)
    assert all(current[d] == set(hs) for d, hs in enumerate(after.holders))
    assert after.places[:before.n_knots] == before.places
    assert not any(after.barred)
    h = {u: sum(len(old[d]) == 1 for d in support)
         for u, support in enumerate(before.places)}
    loose = {d for d in old if len(old[d]) == 1}
    owes = Counter(u for group in record["groups"] for u in group)
    short = {u for u, count in owes.items() if count > h[u]}
    assert set(record["short"]) == short
    assert not record["cancelled"]
    assert record["round"] == before.round + 1 == after.round
    if record["residual_stall"]:
        assert not record["births"] and record["residual_member"] in short
        for field in ("places", "holders", "barred", "parents", "made", "kind", "span"):
            assert getattr(before, field) == getattr(after, field)
        return []

    given_before = set()
    dealt = Counter()
    events = []
    assert [b["id"] for b in record["births"]] == list(range(before.n_knots, after.n_knots))
    for birth in record["births"]:
        child = birth["id"]
        parents = set(after.parents[child])
        support = set(after.places[child])
        assert parents and parents == set(birth["parents"])
        assert all(before.made[p] == before.round and h[p] > 0 for p in parents)
        receipts = {d: next(iter(old[d])) for d in support & loose}
        gifts, takes = {}, []
        for d in sorted((support & old.keys()) - loose):
            owners = old[d] & parents
            if owners:
                assert len(owners) == 1
                p = next(iter(owners))
                assert p in short and len(parents) >= 2
                assert (p, d) not in given_before
                given_before.add((p, d))
                gifts[d] = p
            else:
                takes.append(d)
        assert Counter([*receipts.values(), *gifts.values()]) == Counter(parents)
        assert set(receipts) == set(birth["loose"])
        assert set(gifts) == set(birth["given_shared"])
        assert takes == birth["rule_takes"]
        assert len(takes) <= 1 and not (len(parents) == 1 and gifts)
        assert support & old.keys() == set(birth["inputs"])
        assert set(birth["shared_at_start"]) == set(gifts) | set(takes)
        # A candidate has an earlier holder meeting every parent and is held by none.
        met = [{q for d in before.places[p] for q in old[d]} - {p} for p in parents]
        common = set.intersection(*met)
        eligible = {d for q in common for d in before.places[q]
                    if len(old[d]) >= 2 and not parents & old[d]}
        assert bool(takes) == bool(eligible) and set(takes) <= eligible
        if len(parents) >= 3:
            assert not common
        fresh = support - old.keys()
        assert fresh == set(birth["fresh"])
        assert len(fresh) == max(3 - len(birth["inputs"]), floor) == birth["f"]
        assert all(current[d] == {child} for d in fresh)
        dealt.update(receipts.keys())
        events.append(dict(knot=child, parents=sorted(parents),
                           loose=[[d, p] for d, p in sorted(receipts.items())],
                           given=[[d, p, len(old[d])] for d, p in sorted(gifts.items())],
                           rule_take=[[d, len(old[d])] for d in takes],
                           fresh=sorted(fresh)))
    assert dealt == Counter(loose)
    return events


def check_selection(state, events, selected, floor):
    """Check the actual first, second and later roles, including missing holders."""
    seen = set(selected)
    last = max(state.made[u] for u in seen)
    visible = {d for u in seen for d in state.places[u]}
    # Absolute holder positions, restricted only after the roles are assigned.
    for d in visible:
        holders = state.holders[d]
        first = holders[0]
        if len(holders) == 1:
            assert first in seen and state.made[first] == last
            continue
        second = holders[1]
        if {first, second} <= seen:
            assert ((state.made[first] == state.made[second] == 0)
                    or state.made[second] == state.made[first] + 1)
        for later in set(holders[2:]) & seen:
            assert state.made[later] > 0
            if second in seen:
                assert state.made[later] > state.made[second]
            elif state.made[first] > 0 and first in seen:
                assert state.made[later] >= state.made[first] + 2
    used = set()
    for k in seen:
        support = state.places[k]
        ranks = {d: min(state.holders[d].index(k) + 1, 3) for d in support}
        if state.made[k] == 0:
            assert max(ranks.values()) <= 2
            continue
        event = events[k]
        gifts = {d: p for d, p, _ in event["given"]}
        received = {d: state.holders[d][0] for d in support if ranks[d] == 2}
        later = {d for d in support if ranks[d] == 3}
        assert gifts.keys() <= later
        takes = later - gifts.keys()
        assert len(takes) <= 1 and takes == {d for d, _ in event["rule_take"]}
        contributions = Counter(p for p in [*gifts.values(), *received.values()] if p in seen)
        assert all(n == 1 for n in contributions.values())
        assert set(contributions) == set(event["parents"]) & seen
        assert len(gifts) + len(received) >= 1
        assert len(received) + len(gifts) > 1 or not gifts
        assert sum(r == 1 for r in ranks.values()) == max(3 - len(later) - len(received), floor)
        for d in takes:
            assert not contributions.keys() & set(state.holders[d])
        for d, p in gifts.items():
            others = contributions.keys() & set(state.holders[d])
            if p not in seen:              # the model's outside-giver flag
                assert not others
                continue
            assert others == {p} and state.made[p] + 1 == state.made[k]
            assert (p, d) not in used
            used.add((p, d))
            # Some loose distinction of the giver went to a birth. In the
            # projected test its second holder may be outside the selection.
            holdings = [state.holders[y] for y in state.places[p]]
            assert any(hs[0] == p and len(hs) > 1
                       and (hs[1] not in seen or state.made[hs[1]] > 0)
                       for hs in holdings)


class UnfixedChoice(Exception):
    pass


def first_round(floor, choices=None, pick_last=False):
    start = pm.from_stars(four_members())
    after = start.copy()
    trace = []
    used = 0

    def choose(key, allowed):
        nonlocal used
        selected = allowed[-1] if pick_last else allowed[0]
        if choices is not None and len(allowed) > 1:
            if used == len(choices):
                raise UnfixedChoice(tuple(allowed))
            selected = choices[used]
            assert selected in allowed
            used += 1
        trace.append([list(key), list(allowed), selected])
        return selected

    record = pm.round_step(after, law(floor), {"chooser": choose})
    assert choices is None or used == len(choices)
    events = audit_round(start, after, record, floor)
    return after, record, events, trace


def enumerate_choices(floor):
    untried = [()]
    counts = Counter()
    for_stall = Counter()
    while untried:
        choices = untried.pop()
        try:
            _, record, events, _ = first_round(floor, choices)
        except UnfixedChoice as exc:
            untried.extend((*choices, d) for d in exc.args[0])
            continue
        if record["residual_stall"]:
            counts["stalled_choice_histories"] += 1
            for_stall[record["residual_member"]] += 1
            continue
        counts["completed_choice_histories"] += 1
        counts["births_checked"] += len(events)
        both = [e for e in events if len(e["given"]) == 2 and len(e["rule_take"]) == 1]
        assert len(both) == 1 and not both[0]["loose"]
        assert len(both[0]["fresh"]) == floor
        d0 = [(e["knot"], p) for e in events for d, p, _ in e["given"] if d == 0]
        assert len({k for k, p in d0}) == len({p for k, p in d0}) == 2
        counts["histories_with_two_givers_and_a_rule_take_at_one_birth"] += 1
        counts["histories_with_two_givers_giving_the_same_distinction_to_separate_births"] += 1
    return dict(counts), dict(for_stall)


def pair_case(floor):
    complete, record, events, complete_trace = first_round(floor)
    assert [b["parents"] for b in events] == [list(pair) for pair in combinations(range(4), 2)]
    by_knot = {e["knot"]: e for e in events}
    selections = 0
    for size in range(1, complete.n_knots + 1):
        for keep in combinations(complete.knots(), size):
            check_selection(complete, by_knot, keep, floor)
            selections += 1
    stalled, failed, _, stalled_trace = first_round(floor, pick_last=True)
    stalled_selections = 0
    for size in range(1, stalled.n_knots + 1):
        for keep in combinations(stalled.knots(), size):
            check_selection(stalled, {}, keep, floor)
            stalled_selections += 1
    repeated = pm.round_step(stalled.copy(), law(floor, "NEWEST"))
    assert failed["residual_stall"] and repeated["residual_stall"]
    # Directly retrying a terminal state with another choice is outside the
    # recorded histories. It explains the completed-round premise on ages.
    retry = pm.round_step(stalled.copy(), law(floor))
    assert retry["births"] and not retry["residual_stall"]
    assert all(stalled.made[p] != retry["round"] - 1 for b in retry["births"] for p in b["parents"])
    counts, stall_counts = enumerate_choices(floor)
    return dict(floor=floor, start=four_members(), groups=record["groups"], short=record["short"],
                choice_histories=counts, stalled_by_member=stall_counts, oldest_events=events,
                oldest_choices=complete_trace, newest_choices_before_stall=stalled_trace,
                nonempty_selections_checked_on_oldest=selections,
                nonempty_selections_checked_on_newest_stall=stalled_selections,
                repeated_newest_stall=repeated["residual_stall"],
                oldest_after_terminal_stall={"round": retry["round"], "births": len(retry["births"]),
                                             "all_parents_made_in_round": 0})


def larger_join(floor, count, choice):
    places = several_short(count)
    state = pm.from_stars(places)
    assert max(map(len, state.holders)) <= 2
    all_events = {}
    rounds = []
    trials = 0
    for step in (1, 2):
        after = state.copy()
        rec = pm.round_step(after, law(floor, choice))
        events = audit_round(state, after, rec, floor)
        assert not rec["residual_stall"]
        if step == 1:
            last = events[-1]
            assert len(last["parents"]) == len(last["given"]) == count
            assert not last["loose"] and not last["rule_take"]
            assert last["parents"] == list(range(2 * count, 3 * count))
        else:
            assert sum(n >= 3 for e in events for d, p, n in e["given"]) == count - 1
        all_events.update((e["knot"], e) for e in events)
        # Whole stage and cuts that hide either parent role, or only givers.
        selections = {frozenset(after.knots())}
        for e in events:
            child = e["knot"]
            parents = set(e["parents"])
            for selected in ({child}, {child} | parents,
                             {child} | (set(state.knots()) - parents),
                             *({child, p} for p in parents)):
                selections.add(frozenset(selected))
        for selected in selections:
            check_selection(after, all_events, selected, floor)
        trials += len(selections)
        rounds.append(dict(groups=rec["groups"], short=rec["short"], events=events))
        state = after
        if rec["stopped"]:
            break
    return dict(floor=floor, choice=choice, size_of_last_group=count, start=places,
                rounds=rounds, selections_checked=trials)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start_time = perf_counter()
    if args.pilot:
        state, _, events, _ = first_round(0)
        by_knot = {e["knot"]: e for e in events}
        for keep in combinations(state.knots(), 4):
            check_selection(state, by_knot, keep, 0)
        print(f"One choice and 330 selections: {perf_counter() - start_time:.5f} seconds")
        return
    result = dict(
        evidence="Hand-built starts, completed rounds and terminal stalls under the recorded growth engine.",
        two_short_parents=[pair_case(floor) for floor in (0, 1)],
        several_short_parents=[larger_join(floor, count, choice) for floor in (0, 1)
                               for count in (3, 4) for choice in ("OLDEST", "NEWEST")],
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
