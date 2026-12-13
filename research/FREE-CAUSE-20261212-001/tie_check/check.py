"""Literal current-state symmetry with different matched causal omissions."""

import argparse
import importlib.util
import json
from fractions import Fraction
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("earlier_full_physical_replay", HERE.parent / "replay/check.py")
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)
R = BASE.R
OPENING = ((1, 2), (3, 9), (4, 10), (5, 11), (15, 21), (16, 22))
A, B, C = R.fresh(9), R.fresh(15), R.fresh(21)
A_TAIL, B_TAIL, C_TAIL = A[3:], B[3:], C[2:]
EARLY = R.step("e: release the seed's last pair", (6, B[2]), 45)
TRIPLES = dict(zip(A_TAIL + B_TAIL, B_TAIL + A_TAIL))


def permute_missing(source, target, names):
    assert {names.get(n, n) for n in source.live} == target.live
    old, h = R.missing_diagram(source)
    new, actual = R.missing_diagram(target)
    transfer = {0: 0, 1: 1}
    for node in old.reachable(h):
        name, lo, hi = old.nodes[node]
        lit = new.node(names.get(name, name), 0, 1)
        transfer[node] = new.either(new.both(new.negate(lit), transfer[lo]), new.both(lit, transfer[hi]))
    return transfer[h] == actual


def shared_signature(state, row):
    names = set(row)
    overlaps = [len(names.intersection(other)) for other in state.roster if row != other]
    return sorted(count for count in overlaps if count)


def watched_pair(state, pair):
    trial = BASE.try_pair(state, pair)
    assert trial["status"] in ("written", "refused")
    return trial["whole_K1_K2_K3"]


def check_early(start, paid):
    a, parts_a = BASE.complete_menu(start)
    b, parts_b = BASE.complete_menu(paid)
    assert parts_a == [32] and sorted(parts_b) == [2, 34]
    survivors = paid.live & start.live
    lost = {pair for pair in a - b if set(pair) <= survivors}
    assert lost == {tuple(sorted(p)) for p in product((7, 8), survivors - {7, 8})}
    witness = (7, 24)
    assert watched_pair(start, witness) == [True, True, True]
    assert watched_pair(paid, witness) == [False, True, True]
    assert permute_missing(paid, paid, TRIPLES)
    assert not permute_missing(start, start, TRIPLES)

    row_a, = [r for r in paid.roster if set(A_TAIL) <= set(r)]
    row_b, = [r for r in paid.roster if set(B_TAIL) <= set(r)]
    sig_a, sig_b = shared_signature(paid, row_a), shared_signature(paid, row_b)
    assert sig_a == [1, 1, 1, 2] and sig_b == [1, 1, 1, 1, 1]
    return {"actual_early_row": EARLY.row, "one_lost_pair": witness, "lost_pairs_on_surviving_names": len(lost),
            "whole_relation_fixed_by_triple_swap": True,
            "same_swap_before_e_not_an_automorphism": True,
            "raw_owner_shared_multiplicities_A_B": [sig_a, sig_b]}


def show(state):
    offers, sizes = BASE.complete_menu(state)
    d, h = R.missing_diagram(state)
    return {"part_sizes": sorted(sizes), "available_names": len(state.live), "offered_pairs": len(offers),
            "whole_missing_words": d.count(h, state.live)}


def route(pre_e, have_e, supplier, slot, c_slot):
    pair = (supplier[slot], C_TAIL[c_slot])
    f = R.step("retained next payment", pair, 51)
    made, receipt = R.write(have_e, f)
    omitted, omitted_receipt = R.write(pre_e, f)
    assert tuple(r for r in made.roster if r != EARLY.row) == omitted.roster
    assert set(EARLY.output).isdisjoint(pair) and set(EARLY.output) <= made.live
    assert set(EARLY.output).isdisjoint(omitted.live)
    assert set(EARLY.pair) <= omitted.live
    for state in (made, omitted):
        BASE.RAW(state)

    a = tuple(x for x in supplier if x != pair[0])
    b = tuple(x for x in C_TAIL if x != pair[1])
    watched = tuple(product(a, b))
    expected_after_omission = supplier == B_TAIL
    observations = []
    for proposal in watched:
        verdicts = [watched_pair(state, proposal) for state in (have_e, made, pre_e, omitted)]
        assert [k[0] for k in verdicts] == [True, False, True, expected_after_omission]
        observations.append({"pair": proposal, "verdicts_before_after_and_omitted_before_after": verdicts})

    lost = []
    for before, after in ((have_e, made), (pre_e, omitted)):
        old, _ = BASE.complete_menu(before)
        new, _ = BASE.complete_menu(after)
        lost.append(sum(set(p) <= after.live for p in old - new))
    assert lost == [60, 0 if expected_after_omission else 56]
    return made, omitted, {"actual_write": receipt, "omitted_history_write": omitted_receipt,
                           "observed_pairs": observations, "lost_pairs_with_e_and_without": lost,
                           "state_after_f": show(made), "state_after_f_when_e_omitted": show(omitted)}


def swap_slots(i, j):
    mapping = {}
    for group, other in ((A_TAIL, i), (B_TAIL, i), (C_TAIL, j)):
        mapping[group[0]] = group[other]
        mapping[group[other]] = group[0]
    return mapping


def run(pilot):
    pre_e, opening_receipts = R.opening(OPENING)
    have_e, early_receipt = R.write(pre_e, EARLY)
    for state in (pre_e, have_e):
        BASE.RAW(state)
    early = check_early(pre_e, have_e)
    results = []
    original = None
    for i, j in ((0, 0),) if pilot else product((0, 1), repeat=2):
        b, b_absent, br = route(pre_e, have_e, B_TAIL, i, j)
        a, a_absent, ar = route(pre_e, have_e, A_TAIL, i, j)
        assert permute_missing(b, a, TRIPLES)
        assert not permute_missing(b_absent, a_absent, TRIPLES)
        assert br["state_after_f"] == ar["state_after_f"]
        assert [br["state_after_f_when_e_omitted"]["offered_pairs"], ar["state_after_f_when_e_omitted"]["offered_pairs"]] == [630, 562]
        assert sorted(shared_signature(b, row) for row in b.roster) != sorted(shared_signature(a, row) for row in a.roster)

        actual = (b, a, b_absent, a_absent)
        if original is None:
            original = actual
        else:
            perm = swap_slots(i, j)
            assert permute_missing(have_e, have_e, perm) and permute_missing(pre_e, pre_e, perm)
            assert all(permute_missing(x, y, perm) for x, y in zip(original, actual))
        results.append({"B_A_tail_slot_zero_based": i, "C_tail_slot_zero_based": j,
                        "whole_actual_relations_swap": True, "omitted_relations_have_different_menu_sizes": True,
                        "same_swap_of_slots_carries_both_routes": True,
                        "raw_endpoints_distinguished_by_their_shared_name_profiles": True,
                        "use_B": br, "use_A": ar})

    offers, _ = BASE.complete_menu(have_e)
    n = len(have_e.live)
    compared_pairs = ((B_TAIL[0], C_TAIL[0]), (A_TAIL[0], C_TAIL[0]))
    assert all(pair in offers for pair in compared_pairs)
    first_name_weights = [
        sum(Fraction(1, sum(name in offer for offer in offers)) for name in pair) / n
        for pair in compared_pairs
    ]
    assert first_name_weights[0] == first_name_weights[1] == Fraction(1, 594)
    weights = first_name_weights[0], Fraction(1, len(offers))
    return {"opening": opening_receipts, "e_write": early_receipt,
            "prior_legal_pairs_before_e": show(pre_e), "prior_legal_pairs_after_e": show(have_e),
            "early_loss_and_raw_profiles": early, "visible_swap": TRIPLES, "variants": results,
            "weight_at_this_cut_for_either_symmetric_pair": list(map(str, weights))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
