"""Check the frozen truth tables, chronological names, and draw receipts."""

import gzip
import json
from fractions import Fraction
from math import comb, prod
from pathlib import Path


DATA = Path(__file__).with_name("results.json.gz")
SETTINGS = ("00", "01", "10", "11")
SEED = frozenset(range(1, 9)), 9


def follow(start, steps, continue_payment=True):
    live, fresh = start
    for step in steps:
        pair, issued = map(frozenset, (step["pair"], step["issued"]))
        assert len(pair) == 2 and pair <= live and step["eligible"] == len(live)
        assert len(step["degrees"]) == 2 and all(0 < d < len(live) for d in step["degrees"])
        if issued:
            assert issued == frozenset(range(fresh, fresh+6))
            assert Fraction(step["price"]) == sum(Fraction(1, d) for d in step["degrees"])/len(live)
            live, fresh = (live-pair)|issued, fresh+6
        else:
            assert not continue_payment and Fraction(step["price"]) == 0
    return live, fresh


def ledger(state, menu):
    parts = [frozenset(x["names"]) for x in menu["parts"]]
    assert frozenset.union(*parts) == state[0]
    assert menu["eligible"] == sum(map(len, parts)) == len(state[0])
    assert menu["offered_pairs"] == sum(comb(len(p), 2) for p in parts)
    assert menu["missing"] == prod(sum(x["even_odd"]) for x in menu["parts"])
    return parts


def trial(state, entry, expected, parts=None):
    assert entry["pays"] == bool(entry["issued"]) == expected
    follow(state, [entry], continue_payment=False)
    if parts is not None:
        left, right = (next(p for p in parts if n in p) for n in entry["pair"])
        assert entry["degrees"] == [len(left)-1, len(right)-1]
        assert entry["pairs"] == sum(comb(len(p), 2) for p in parts)
        assert (left == right) == expected


def read(state, reader, expected):
    assert set(reader["issue"]) <= state[0]
    assert len(reader["steps"]) == 4
    assert all(step["issued"] for step in reader["steps"][:-1])
    assert reader["pays"] == bool(reader["steps"][-1]["issued"]) == expected
    assert Fraction(reader["price"]) == prod(Fraction(s["price"]) for s in reader["steps"])
    return follow(state, reader["steps"], continue_payment=expected)


def check_pair(state, item, enabled):
    parts = ledger(state, item["menu"])
    probes = item["probes"]
    single = len(probes["individual_mark_contacts"]) == 1
    for endpoint in probes["individual_mark_contacts"]:
        read(state, endpoint["odd"], any(enabled) if single else True)
        for targets, allowed in zip(endpoint["with_each_mark"], enabled, strict=True):
            for target in targets:
                trial(state, target, allowed, parts)
    trial(state, probes["between_marks"][0], all(enabled), parts)
    if not single:
        trial(state, probes["products_meet"], True, parts)
        for order in probes["both_odd"]:
            assert order["pays"] == any(enabled)
            a, b = order["readings"]
            read(read(state, a, True), b, any(enabled))
        a, b = map(set, (x["odd"]["issue"] for x in probes["individual_mark_contacts"]))
        for withheld, key in ((a, "V"), (b, "W"), (a|b, "both")):
            assert probes[f"menu_without_{key}"] == sorted(sorted(p-withheld) for p in parts if p-withheld)
    words = item.get("words")
    if isinstance(words, dict):
        assert words["predicted_signs"] and not words["groups_admitting_constants"]
        assert words["missing_words"] == words["expected_missing_words"]


def check_treatment(item):
    enabled = tuple(a == b == "1" for a, b in zip(item["old_choices"], item["keeps"], strict=True))
    baseline = follow(SEED, item["A_cut"]["steps"])
    start = follow(baseline, item["treatment_steps"])
    for treatment, (l, m) in zip((item["treatment_steps"][:2], item["treatment_steps"][2:]),
                                 item["A_cut"]["old_marks"], strict=True):
        assert {n for step in treatment for n in step["pair"]} == set(l[:2]+m[:2])
        assert [s["pair"][0] for s in treatment] == [l[0], m[1]]
    for i, allowed in enumerate(enabled):
        trial(start, item["F_with_X"][i], allowed)
    assert [row["copy"] for row in item["rows"]] == [False, True]
    for row in item["rows"]:
        state = follow(start, row["steps"])
        parts = ledger(state, row["menu"])
        assert row["steps"][-1]["issued"] == row["G"]
        read(state, row["G_odd"], row["copy"] and any(enabled))
        for i, allowed in enumerate(enabled):
            trial(state, row["G_with_X"][i], row["copy"] and allowed, parts)
            trial(state, row["G_with_Y"][i], row["copy"] and allowed, parts)
            trial(state, row["B3_with_X"][i], allowed, parts)


def main():
    with gzip.open(DATA, "rt") as source:
        evidence = json.load(source)
    for bits in SETTINGS:
        enabled = tuple(b == "1" for b in bits)
        item = evidence["pair"][bits]
        start = follow(SEED, item["seed"]["steps"])
        one = follow(start, item["one_round"]["steps"])
        check_pair(one, item["one_round"], enabled)
        for key in ("repeating_both_old_choices", "swapped_product_roles"):
            check_pair(follow(one, item[key]["steps"]), item[key], enabled)
        first, second = item["one_choice_per_round"]
        check_pair(follow(follow(start, first["steps"]), second["steps"]), second, enabled)
        endpoint = item["read_v_before_w"]
        check_pair(follow(start, endpoint["steps"]), endpoint, enabled)

        turn = evidence["turnover"][bits]
        warm = follow(follow(SEED, turn["seed"]["steps"]), turn["initial_return"]["steps"])
        assert len(turn["marked"]) == 172 and warm[0] == set(turn["marked"])
        next_pair = follow(warm, turn["next_pair_return"]["steps"])
        renewed = follow(next_pair, turn["turnover_steps"])
        assert renewed[0].isdisjoint(warm[0]) and not turn["remaining_marked"]
        final = follow(renewed, turn["storage_return_steps"])
        assert len(final[0]) == 1156 and turn["storage_returns"] == 8
        check_pair(final, turn, enabled)
        assert turn["signs_agree"] and not turn["constant_groups"]
        assert turn["words"] == turn["expected_words"]

        treatments = evidence["treatment"][bits]["treatments"]
        assert tuple(x["keeps"] for x in treatments) == SETTINGS
        for treatment in treatments:
            check_treatment(treatment)
    for key in ("one_round", "repeating_both_old_choices", "swapped_product_roles"):
        offers = {b: evidence["pair"][b][key]["probes"]["menu_without_both"] for b in SETTINGS}
        assert offers["00"] == offers["01"] == offers["10"] != offers["11"]
    for i in range(len(SETTINGS)):
        offers = {b: evidence["treatment"][b]["treatments"][i]["menu_without_F"] for b in SETTINGS}
        assert offers["00"] == offers["01"] == offers["10"]
        assert (offers["11"] != offers["00"]) == (SETTINGS[i] == "11")
    assert evidence["commute"]["whole_missing_tables_agree"]
    print("Verified four selector settings, sixteen matched treatments, and both gates.")


if __name__ == "__main__":
    main()
