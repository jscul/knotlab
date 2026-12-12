"""Compare the fast untouched-group detector to literal physical projections."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json

from job import cases
from losses import RESEARCH, UntouchedHistory, menus


SOURCE = RESEARCH / "CHOOSING-PARTNERS-20261212-001" / "replay" / "check.py"
spec = spec_from_file_location("literal_physical_replay", SOURCE)
literal = module_from_spec(spec)
spec.loader.exec_module(literal)
archive = literal.WRITER

PREFIX = ((39, 40), (41, 42), (45, 46))
CONTROL = (*PREFIX, (43, 47))
B, D = tuple(range(51, 57)), tuple(range(57, 63))
REPEATED = (*CONTROL, (51, 52), (53, 54), (69, 70), (55, 71))
MANY_AT_ONCE = ((39, 40), (41, 42), (43, 44), (45, 46), (47, 48), (57, 58), (59, 60), (49, 51))


def literal_menus(fast, arms):
    offers = []
    tested = 0
    for tape, parts in zip(arms, fast.full_parts, strict=True):
        missing = tape.dd.negate(tape.allowed)
        pairs = set(combinations(sorted(tape.live), 2))
        found = {pair for pair in pairs if literal.has_offer(tape.dd, missing, *pair)}
        assert set().union(*map(set, parts)) == tape.live
        assert found == {pair for part in parts for pair in combinations(part, 2)}
        offers.append(found)
        tested += len(pairs)
    return offers, tested


def crossing(offers, first, second):
    pairs = {tuple(sorted(pair)) for pair in product(first, second)}
    return tuple(len(pairs & arm) for arm in offers)


def probe(offers, arms, first, second):
    representative = (first[0], second[0])
    counts = crossing(offers, first, second)
    verdicts = [literal.trial_verdict(arm, representative) for arm in arms]
    assert verdicts == [[bool(count), True, True] for count in counts]
    return {"across_group_offers": counts, "representative_trial_K1_K2_K3": verdicts}


def replay(inputs, measured_birth, first, second):
    fast = UntouchedHistory()
    arms = archive.initial()
    _, q, _ = archive.first_round(arms)
    assert q == menus.Q and tuple(tuple(t.roster) for t in arms) == menus.base_rows()
    offers, total_tests = literal_menus(fast.tape, arms)
    written = {}
    phases = []
    comparison = {"tested_birth": measured_birth, "groups_or_names": [first, second]}

    for birth, pair in enumerate(inputs, 1):
        assert all(tuple(sorted(pair)) in arm for arm in offers)
        if birth == measured_birth:
            comparison["before"] = probe(offers, arms, first, second)
        old_live = set.intersection(*(arm.live for arm in arms))
        fresh = fast.birth(pair)
        assert all(literal.advance(arm, pair, "untouched control") == fresh for arm in arms)
        post, tested = literal_menus(fast.tape, arms)
        total_tests += tested
        if birth == measured_birth:
            comparison["after"] = probe(post, arms, first, second)

        # Scan every old group pair independently, using only the literal
        # live-name lists and the two all-pair offer sets on either side.
        new_live = set.intersection(*(arm.live for arm in arms))
        intact = mature_groups(written, old_live & new_live)
        expected = []
        for left, right in combinations(intact, 2):
            a, b = written[left], written[right]
            if crossing(offers, a, b) == (36, 36) and crossing(post, a, b) == (0, 36):
                expected.append((left, right))
        found = [pair for loss in fast.losses if loss["birth"] == birth for pair in loss["group_pairs"]]
        assert found == expected
        written[birth] = fresh
        assert list(fast.intact) == mature_groups(written, new_live)
        phases.append({"birth": birth, "physical_legal_pairs": [len(arm) for arm in post],
                       "wholly_available_old_groups": intact, "lost_group_pairs": expected})
        offers = post
    return {"literal_physical_pair_tests": total_tests, "phases": phases,
            "measured_comparison": comparison, **fast.result()}


def mature_groups(written, live):
    return [birth for birth, group in written.items() if set(group) <= live]


def counts(comparison):
    observed = comparison["measured_comparison"]
    return tuple(observed[side]["across_group_offers"] for side in ("before", "after"))


def check(pilot):
    planned = list(cases())
    assert [case_id for case_id, _ in planned] == [
        f"{weighting}:{seed}"
        for weighting, start in (("uniform_names", 4320000), ("uniform_pairs", 4321000))
        for seed in range(start, start + 64)
    ]
    directed = replay(CONTROL, 4, B, D)
    assert counts(directed) == ((36, 36), (0, 36))
    assert [event["birth"] for event in directed["losses"]] == [4]
    assert directed["losses"][0]["group_pairs"] == [(2, 3)]
    result = {"directed": directed}
    if pilot:
        return result

    alternate = replay((*PREFIX, (43, 44)), 4, B, D)
    assert counts(alternate) == ((36, 36), (36, 36)) and not alternate["losses"]
    partial = replay((*PREFIX, (47, 51)), 4, (43,), (57,))
    assert counts(partial) == ((1, 1), (0, 1)) and not partial["losses"]
    inherited = replay((*CONTROL, (63, 64)), 5, B, D)
    assert counts(inherited) == ((0, 36), (0, 36))
    assert [event["birth"] for event in inherited["losses"]] == [4]
    repeated = replay(REPEATED, 8, tuple(range(75, 81)), tuple(range(81, 87)))
    assert counts(repeated) == ((36, 36), (0, 36))
    assert [(e["birth"], e["group_pairs"]) for e in repeated["losses"]] == [(4, [(2, 3)]), (8, [(6, 7)])]
    assert repeated["disjoint_repeat"] == [{"birth": 4, "group_pair": (2, 3)},
                                          {"birth": 8, "group_pair": (6, 7)}]
    simultaneous = replay(MANY_AT_ONCE, 8, tuple(range(63, 69)), tuple(range(75, 81)))
    assert counts(simultaneous) == ((36, 36), (0, 36))
    assert [e["birth"] for e in simultaneous["losses"]] == [8]
    assert simultaneous["losses"][0]["group_pairs"] == list(product((4, 5), (6, 7)))
    assert not simultaneous["has_second_loss"] and simultaneous["disjoint_repeat"] is None
    return {**result, "alternate_last_pair": alternate, "only_a_named_pair": partial,
            "already_separated": inherited, "repeated_on_B": repeated,
            "four_losses_one_birth": simultaneous}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(check(parser.parse_args().pilot), indent=2))
