"""Seed replays with the source six spent before the four switched answers."""

import argparse
from fractions import Fraction
from itertools import product
import gc
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "physical"))
from orders import Decisions, State, Tape, compare_actual, each, exact_factor, expand_odd_stock, mixed, offers, opening, ordinary
from orders import pair_prepare, parity, record_cut, resolve, run, seed
from prepare import apply, six


def prefix(mask, changed):
    tape, original = opening()
    a = tape.pay("source_A", *original[:2])
    b = tape.pay("source_B", *original[2:4])
    source = tape.pay("source_J", a[0], a[4] if changed else b[0])
    replacements = tuple(tape.pay(f"source_spent_{i + 1}", *source[2 * i:2 * i + 2]) for i in range(3))
    source_watch = (original[4], a[5])
    y = tape.pay("source_redeem", *original[4:])
    halves, _ = expand_odd_stock(tape, y, "expand_Y")
    left, _ = expand_odd_stock(tape, halves[0], "expand_left")
    right, _ = expand_odd_stock(tape, halves[1], "expand_right")
    watches = {"source_J": source_watch}
    waiting, old_work = [], []
    for i, group in enumerate((*left, *right)):
        at = len(tape.rows)
        waiting.append(pair_prepare(tape, group, f"leaf_{i + 1}", i < 2, watches))
        if i < 2:
            old_work.append((tape.rows[at].issue[2], tape.rows[-1].issue[0]))
    transfers = iter(waiting[:2])
    erasures = iter(waiting[2:])
    order = tuple(next(transfers if selected else erasures) for selected in mask)
    readouts = resolve(tape, order, "first")
    return tape, watches, source, replacements, y, order, readouts, tuple(old_work)


def ones(diagram, valid, names):
    word = diagram.witness(valid, names)
    return tuple(n for n, bit in zip(names, word, strict=True) if bit == "1")


def y_sections(diagram, stage, y, replacements, changed):
    exterior = tuple(sorted(set(stage.live).difference(y)))
    kept = tuple(n for group in replacements for n in group)
    assert set(kept) <= set(exterior)
    viable = []
    for bit in (0, 1):
        section = each(diagram, (mixed(diagram, y), parity(diagram, y, bit)))
        bad = diagram.forget(diagram.conjoin(stage.allowed, section), y)
        viable.append(diagram.negate(bad))
    assert tuple(bool(v) for v in viable) == (True, changed)
    same_full_exterior = diagram.conjoin(*viable)
    assert same_full_exterior == 0
    same_c_word = 0
    constraint = 1
    common_ones = None
    if changed:
        outside_c = set(exterior).difference(kept)
        same_c_word = diagram.conjoin(*(diagram.forget(node, outside_c) for node in viable))
        assert same_c_word
        common_ones = ones(diagram, same_c_word, kept)
        for name in kept:
            constraint = diagram.conjoin(constraint, diagram.node(name, 0, 1) if name in common_ones else diagram.node(name, 1, 0))
    else:
        assert exact_factor(diagram, stage, y, ordinary(diagram, (y,), 0)) == 30
    selected = []
    for bit, valid in enumerate(viable):
        if valid:
            selected.append({"Y_parity": bit, "ones_at_fixed_exterior": ones(diagram, diagram.conjoin(valid, constraint), exterior)})
    if changed:
        assert all(set(row["ones_at_fixed_exterior"]).intersection(kept) == set(common_ones) for row in selected)
    return {"Y": y, "C_replacements": replacements, "fixed_exteriors": selected, "exterior_names": exterior,
            "same_complete_exterior_for_both": bool(same_full_exterior), "common_C_replacement_word_ones": common_ones}


def check_j_type(diagram, stage, ready):
    a, b, t = ready
    names = (*a, *b, *t)
    both_odd = diagram.conjoin(parity(diagram, a, 1), parity(diagram, b, 1))
    relation = each(diagram, (mixed(diagram, a), mixed(diagram, b), parity(diagram, names, 0), diagram.negate(both_odd)))
    assert exact_factor(diagram, stage, names, relation) == 5640


def prepare_late(tape, readouts, old_work, source_replacements):
    start = len(tape.rows)
    tape.pay("source_replacement_work", *source_replacements[0][:2])
    for i, pair in enumerate(old_work, 1):
        tape.pay(f"old_sixteen_work_{i}", *pair)
    ready = []
    for i, group in enumerate(readouts, 1):
        a = tape.pay(f"prepare_{i}_A", *group[:2])
        b = tape.pay(f"prepare_{i}_B", *group[2:4])
        ready.append((a, b, group[4:]))
    return tape.rows[start:], ready


def check_target(diagram, stage, native, tape, ready, i, changed, expected, watches, checked):
    a, b, t = ready
    cross = f"question_{i}_cross"
    work = f"question_{i}_sixteen_work"
    watch = t[0], a[1]
    assert not set(watch).intersection((a[0], b[0]))
    if not changed:
        check_j_type(diagram, stage, ready)
    fresh = tape.pay(cross, a[0], b[0])
    assert offers(diagram, stage, watch)
    following, birth = run(diagram, stage, native, tape.rows[-1:], {cross: watch}, checked)
    assert birth["watches"][cross]["before_after"] == (True, changed and expected)
    sixteen = (*a[1:], *b[1:], *fresh)
    if not changed:
        assert native.part_of(fresh[0]).names == frozenset(sixteen)
        assert exact_factor(diagram, following, sixteen, ordinary(diagram, (a[1:], b[1:], fresh), 0)) == 27900
        assert exact_factor(diagram, following, t, ordinary(diagram, (t,), 1)) == 2
    watches.append(watch)
    tape.pay(work, a[2], fresh[0])
    final, worked = run(diagram, following, native, tape.rows[-1:], {work: watch}, checked)
    assert worked["watches"][work]["before_after"] == (changed and expected,) * 2
    return final, {"cross": birth, "inside_the_sixteen": worked}


def arm(mask, changed, equality, checked):
    tape, watch, source, replacements, y, order, readouts, old_work = prefix(mask, changed)
    d, native = Decisions(), State.seed()
    ready_rank = next(i + 1 for i, row in enumerate(tape.rows) if row.tag == "source_redeem")
    origin, source_log = run(d, seed(d), native, tape.rows[:ready_rank - 1], {"source_J": watch["source_J"]}, checked)
    source_watch = watch["source_J"]
    assert source_log["watches"]["source_J"]["before_after"] == (True, changed)
    assert set(source).isdisjoint(origin.live)
    after_spending = offers(d, origin, source_watch)
    assert after_spending == changed
    y_stage, redemption = run(d, origin, native, tape.rows[ready_rank - 1:ready_rank], {}, checked)
    sections = y_sections(d, y_stage, y, replacements, changed)
    stage, paid = run(d, y_stage, native, tape.rows[ready_rank:], watch, checked)
    for i in (1, 2):
        assert paid["watches"][f"leaf_{i}_preserve_cross"]["before_after"] == (True, changed)
    cut_rank = len(tape.rows)
    cut = record_cut(d, stage, native, readouts, mask, changed)
    if not changed:
        compare_actual(equality, "readout", d, stage)
    prepared_rows, j_ready = prepare_late(tape, readouts, old_work, replacements)
    before_j, work = run(d, stage, native, prepared_rows, {}, checked)
    if not changed:
        compare_actual(equality, "prepared_for_cross", d, before_j)
        assert sum(len(p) == 14 for p in native.parts) == 4
        for entry in j_ready:
            check_j_type(d, before_j, entry)
    next_n = len(before_j.live)
    prices_before_j = []
    masks_found = []
    for a, b, t in j_ready:
        # A spare original of T and a fresh survivor preserve an old watch at a
        # matched J on a fresh temporary copy of the present.
        assert offers(d, before_j, (a[0], b[0]))
        probe = apply(d, before_j, (a[0], b[0]), six(1201))
        assert offers(d, before_j, (t[0], a[1]))
        possible = offers(d, probe, (t[0], a[1]))
        prices_before_j.append(str(Fraction(72, next_n * 13)) if possible else "0")
        masks_found.append(possible)
    assert tuple(masks_found) == tuple(changed and yes for yes in mask)
    tests, watched = [], []
    current = before_j
    for i, entry in enumerate(j_ready, 1):
        current, log = check_target(d, current, native, tape, entry, i, changed, mask[i - 1], watched, checked)
        tests.append(log)
    still_offered = tuple(offers(d, current, pair) for pair in watched)
    assert still_offered == tuple(changed and bit for bit in mask)
    if changed:
        left, right = [pair for pair, bit in zip(watched, mask, strict=True) if bit]
        assert all(not offers(d, apply(d, current, first, six(1201)), second) for first, second in ((left, right), (right, left)))
    else:
        compare_actual(equality, "end", d, current)
    conditional = Fraction(work["price"])
    for log in tests:
        conditional *= Fraction(log["cross"]["price"]) * Fraction(log["inside_the_sixteen"]["price"])
    return {"changed": changed, "source": source_log, "earlier_watch_after_C_spent": after_spending,
            "source_redemption": redemption, "Y_sections": sections, "preparation_after_Y": paid,
            "cut_rank": cut_rank, "older_pair_order": order, "readout": cut, "residue_work_and_doubles": work,
            "next_four_cross_masses_under_actual_weighting": prices_before_j,
            "total_next_four_cross_mass_under_actual_weighting": str(sum(map(Fraction, prices_before_j))),
            "fresh_J_tests_and_residue_work": tests, "end_rank": len(tape.rows), "final_watches_offered": still_offered,
            "prefix_price_from_seed": str(Fraction(source_log["price"]) * Fraction(redemption["price"]) * Fraction(paid["price"])),
            "named_continuation_price_from_cut": str(conditional)}


def omission():
    tape, _, source, *_ = prefix((True, False, True, False), False)
    index = next(i for i, row in enumerate(tape.rows) if row.tag == "source_J")
    diagram, native = Decisions(), State.seed()
    stage, _ = run(diagram, seed(diagram), native, tape.rows[:index], {}, True)
    following = tape.rows[index + 1]
    absent = tuple(n for n in following.pair if n not in stage.live)
    assert absent == source[:2]
    return {"omitted": tape.rows[index].pair, "next_named_payment": following.pair, "missing_inputs": absent}


def j_pair_roles():
    tape, old = opening()
    a = tape.pay("A", *old[:2])
    b = tape.pay("B", *old[2:4])
    t = old[4:]
    diagram, native = Decisions(), State.seed()
    stage, _ = run(diagram, seed(diagram), native, tape.rows, {}, True)
    check_j_type(diagram, stage, (a, b, t))
    cases = []
    trials = (("AA", a[:2], 15), ("BB", b[:2], 15), ("TT", t, 1), ("AB", (a[0], b[0]), 36),
              ("AT", (a[0], t[0]), 12), ("BT", (b[0], t[0]), 12))
    for label, pair, count in trials:
        assert offers(diagram, stage, pair)
        following = native.copy().step(*pair, six(1201))
        old_names = following.old.names.difference(pair)
        remains = [p.names & old_names for p in following.parts]
        lost = comb(len(old_names), 2) - sum(comb(len(group), 2) for group in remains)
        cases.append({"role": label, "multiplicity": count, "post_sizes": sorted(map(len, following.parts)), "old_losses": lost})
    assert sum(row["multiplicity"] for row in cases) == 91
    assert [row["role"] for row in cases if row["post_sizes"] == [2, 16]] == ["AB"]
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--types-only", action="store_true")
    args = parser.parse_args()
    if args.types_only:
        print(json.dumps({"J_type_pair_roles": j_pair_roles()}, separators=(",", ":")))
        return
    masks = [(a, not a, b, not b) for a, b in product((True, False), repeat=2)]
    catalog = {}
    fixed_price = None
    for mask in masks[:1] if args.pilot else masks:
        actual = arm(mask, False, catalog, args.pilot)
        gc.collect()
        rival = arm(mask, True, catalog, args.pilot)
        gc.collect()
        price = (actual["prefix_price_from_seed"], actual["named_continuation_price_from_cut"])
        if fixed_price is None:
            fixed_price = price
        assert price == fixed_price
        print(json.dumps({"mask": tuple(map(int, mask)), "actual": actual, "rival": rival}, separators=(",", ":")), flush=True)
    print(json.dumps({"literal_omission": omission()}, separators=(",", ":")), flush=True)
    print(json.dumps({"J_type_pair_roles": j_pair_roles()}, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
