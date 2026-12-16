#!/usr/bin/env python3
"""Backward replay of the released-even construction and its actual outputs."""

import argparse
from fractions import Fraction
import json
from math import comb, prod
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import sys


RESEARCH = Path(__file__).resolve().parents[2]


def load(name, file):
    spec = spec_from_file_location(name, RESEARCH / file)
    module = module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


PURE = load("issue_size_pure_menu", "LOST-ORIGINS-20261215-001/replay/check.py")
SOLVE = load("issue_size_affine_basis", "SHARED-RECORDS-20261215-001/replay/check.py")
BACK, AFFINE = PURE.BACK, SOLVE.AFFINE
RELEASE = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))
REPLACE = ((1, 2), (3, 7), (4, 8), (5, 6))
COLLECT = ((13, 19), (14, 20), (15, 21), (16, 22))
OLDER = (31, 37, 43, 49)
SHORTEN = tuple(r + i for r, i in product(OLDER, (2, 3)))
ORDERS = {
    "00": OLDER, "10": (37, 31, 43, 49), "01": (31, 37, 49, 43),
    "11": (37, 31, 49, 43), "exchange_successful_U": (31, 49, 43, 37),
}
TRIAL, SUBSTITUTE = (41, 53), (80, 86)
OFFSET, EXTERIOR = 38, 26


def roster(i):
    return tuple(range(6 * i + 1, 6 * i + 7))


def all_parts(cut):
    return tuple(frozenset(n for i in p for n in cut.groups[i]) for p in cut.parts)


def product_prices(trace):
    return {k: str(prod(Fraction(r[k]) for r in trace))
            for k in ("local_named", "local_origin", "global_named", "global_origin")}


def global_opening():
    history = BACK.History()
    rows = []
    for pair in RELEASE:
        r = BACK.menu_price(history.parts, pair)
        assert Fraction(r["named"])
        rows.append(r)
        history = history.extend(pair)
    assert frozenset(range(39, 45)) in history.parts
    assert not history.query(tuple(range(39, 45)))
    assert sorted(map(len, history.parts)) == [2, 6, 24]
    return history, rows


def step(local, global_cut, pair):
    x, y = (local.addresses[n] for n in pair)
    rate = local.named_rate(pair)
    count = comb(len(local.groups[x]), 2) if x == y else len(local.groups[x]) * len(local.groups[y])
    local_mass = local.population
    global_pair = tuple(n + OFFSET for n in pair)
    world = BACK.menu_price(global_cut.parts, global_pair)
    global_rate = rate * Fraction(local_mass, local_mass + EXTERIOR)
    assert global_rate == Fraction(world["named"])
    assert global_rate * count == Fraction(world["origin"])
    assert bool(rate) == local.offered(pair) == global_cut.query(global_pair)
    parts = all_parts(local)
    assert {frozenset(n + OFFSET for n in p) for p in parts} <= set(global_cut.parts)
    p = dict(pair=pair, global_pair=global_pair, local_named=str(rate), local_origin=str(rate * count),
             global_named=str(global_rate), global_origin=str(global_rate * count),
             origin_slots=count if rate else 0, local_eligible=local_mass, global_eligible=world["eligible"],
             degrees=world["degrees"], local_offers=sum(comb(len(g), 2) for g in parts),
             global_offers=world["total_offers"], parts=[sorted(g) for g in parts],
             issue=local.next_name if rate else None, stopped=world["stopped"])
    if rate:
        return local.spend(pair), global_cut.extend(global_pair), p
    return local, global_cut, p


def follow(local, world, tape):
    trace = []
    for pair in tape:
        local, world, rec = step(local, world, pair)
        trace.append(rec)
        if rec["issue"] is None:
            break
    return local, world, trace


def singles(local, world, names, outsider):
    trace, tape = [], []
    for n in names:
        pair = n, outsider
        local, world, rec = step(local, world, pair)
        trace.append(rec)
        tape.append(pair)
        if rec["issue"] is None:
            break
        outsider = rec["issue"]
    return local, world, trace, tuple(tape)


def complete_part(cut, first):
    group = frozenset(roster((first - 1) // 6))
    return dict(names=sorted(group), independent=group in all_parts(cut),
                odd_support=cut.offered(tuple(sorted(group))), alive=group <= cut.addresses.keys())


def releases(cut_before, cut_after):
    previous, current = all_parts(cut_before), all_parts(cut_after)
    return [complete_part(cut_after, min(part)) for part in current if len(part) == 6
            and part not in previous and part <= cut_before.addresses.keys()]


def read_on_copy(local, world, source):
    first = local.next_name
    probe = ((source, source + 1), (source + 2, source + 3),
             (source + 4, first), (source + 5, first + 6))
    _, _, trace = follow(local, world, probe)
    assert len(trace) == 4 and all(q["issue"] is not None for q in trace[:3])
    assert (trace[-1]["issue"] is not None) == complete_part(local, source)["odd_support"]
    return dict(prices=product_prices(trace), trace=trace)


def shape(tape, cut):
    """Compare full projected missing sets after independent parts are known."""
    length = len(tape)
    hidden = ((1 << length) - 1) << (length + 1)
    one = 1 << (2 * length + 1)
    expressions = {}

    def parity(j):
        return (1 << j) ^ AFFINE.xor_many(expressions[n] for n in roster(j) if n in expressions)

    for j in range(length, 0, -1):
        a, b = tape[j - 1]
        free = 1 << (length + j)
        expressions[a] = free
        expressions[b] = free ^ one ^ parity(j)
    original = (1 << (length + 1)) - 1 | (one if length % 2 else 0)
    assert parity(0) == original
    independent = []
    fixed = [original] + [1 << i for i, g in enumerate(cut.groups) if not g]
    for p in cut.parts:
        if len(p) != 1:
            continue
        i, = p
        g = cut.groups[i]
        if len(g) == 2:
            assert cut.named_rate(g)
            # Even parity on the pair would give both 00 and 11 at
            # a common exterior. Its physical two-name part is opposite.
            assert not PURE.admitted(pull_back(cut, tuple(g), True), "mixed_even")
            fixed.append((1 << i) ^ one)
            independent.append((i, 1))
        elif len(g) == 6 and not cut.offered(g):
            fixed.append(1 << i)
            independent.append((i, 0))
    base = SOLVE.bits_last(fixed, one)
    assert base is not None
    conditions = []
    for i, g in enumerate(cut.groups):
        hidden_slots = tuple(expressions[n] for n in roster(i) if n in expressions)
        checks = []
        for bit in (0, 1):
            case = SOLVE.bits_last(base + ((1 << i) ^ (one if len(g) * bit % 2 else 0),), one)
            if case is None:
                checks.append("unavailable")
                continue
            constant = AFFINE.eliminate_hidden(hidden_slots, bit, hidden, one)
            can_be_constant = SOLVE.bits_last(case + constant, one)
            checks.append("always_forbidden" if can_be_constant == case else
                          "never_forbidden" if can_be_constant is None else can_be_constant)
        conditions.append(checks)
    return dict(base=base, constant_tests=conditions, independent=independent, groups=cut.groups)


def pull_back(cut, names, force_even):
    q = ((BACK.mask(names), force_even),)
    for paid, new in reversed(cut.tape):
        q = BACK.pull(q, paid, new)
        if q is None:
            break
    return q


def check_fixed_setting(cut, order):
    # At the choice, the successful pair removes one member of each of
    # two mixed two-name groups. These groups' intact issues determine
    # whether every one of the two old fillings can keep each pair mixed.
    partners = {r: 55 + 6 * i for i, r in enumerate(order)}
    active = (partners[37], partners[49])
    full_parts = all_parts(cut)
    detached_before = {min(g) for g in full_parts if len(g) == 2}
    allowed = not ({41, 53} & detached_before)
    assert bool(cut.named_rate(TRIAL)) == allowed
    return dict(associated_issues=active, detached_before=sorted(detached_before),
                conditions={str(r): r not in detached_before for r in (41, 53)})


def membership(signature, ones):
    groups = signature["groups"]
    weights = tuple(sum(n in ones for n in group) for group in groups)
    constant = 1 << (2 * (len(groups) - 1) + 1)
    value = constant | sum(1 << i for i, w in enumerate(weights) if w % 2)
    if any((row & value).bit_count() % 2 for row in signature["base"]):
        return False
    for group, weight, tests in zip(groups, weights, signature["constant_tests"], strict=True):
        for target, test in enumerate(tests):
            if weight != target * len(group):
                continue
            if test in ("always_forbidden", "unavailable"):
                return False
            if test != "never_forbidden" and all((row & value).bit_count() % 2 == 0 for row in test):
                return False
    return True


def fixed_witness(signature, expected):
    older_trials = ({41, 42}, {53, 54})
    exterior = {42, 54}
    for group in signature["groups"]:
        if set(group) not in older_trials:
            exterior.update(group[:1 if len(group) == 2 else 2])
    equal_fillings = [membership(signature, exterior.union(n for n, bit in zip(TRIAL, b) if bit))
                      for b in ((0, 0), (1, 1))]
    assert equal_fillings == [True, expected]
    # Alter only the spare group to fit odd total on the trial pair.
    assert 10 in exterior and 11 in exterior
    opposite_exterior = exterior - {10}
    opposite_fillings = [membership(signature, opposite_exterior.union({n})) for n in TRIAL]
    assert all(opposite_fillings) == expected
    return dict(equal_old_exterior_ones=sorted(exterior), equal_missing=equal_fillings,
                opposite_old_exterior_ones=sorted(opposite_exterior), opposite_missing=opposite_fillings)


def case(start, world, order):
    doubles = tuple((n, n + 1) for n in order)
    opened, full, prep = follow(start, world, doubles)
    assert len(prep) == 4 and all(r["issue"] for r in prep)
    short, short_world, shortened, short_tape = singles(opened, full, SHORTEN, 9)
    assert len(shortened) == 8 and all(r["issue"] for r in shortened)
    active, ready_world, touches, touch_tape = singles(short, short_world, (55, 67), shortened[-1]["issue"])
    assert len(touches) == 2 and all(r["issue"] for r in touches)
    openings = [complete_part(active, first) for first in (61, 73)]
    assert all(v["alive"] and not v["independent"] for v in openings)
    fixed_setting = check_fixed_setting(active, order)
    finish, finish_world, trial = step(active, ready_world, TRIAL)
    positive = trial["issue"] is not None
    assert positive == (order in (ORDERS["00"], ORDERS["exchange_successful_U"]))
    through_touch = REPLACE + COLLECT + doubles + short_tape + touch_tape
    before_shape = shape(through_touch, active)
    fixed_setting["actual_words"] = fixed_witness(before_shape, positive)
    release = releases(active, finish)
    if positive:
        assert [p["names"][0] for p in release] == [61, 73] and not any(p["odd_support"] for p in release)
        signature = shape(through_touch + (TRIAL,), finish)
        result_issue = complete_part(finish, trial["issue"])
        assert result_issue["odd_support"] and not result_issue["independent"]
    else:
        assert not release and trial["issue"] is None
        signature = result_issue = None
    substituted, subst_world, control = step(active, ready_world, SUBSTITUTE)
    assert control["issue"] is not None and set(TRIAL) <= substituted.addresses.keys()
    control_release = releases(active, substituted)
    assert not control_release
    later, _, test_after_sub = step(substituted, subst_world, TRIAL)
    assert positive == (test_after_sub["issue"] is not None)
    control_issue = complete_part(substituted, control["issue"])
    assert control_issue["odd_support"] and not control_issue["independent"]
    common = prep + shortened + touches
    return dict(order=order, prep=common, conditional_before_trial=product_prices(common),
                fixed_setting=fixed_setting, openings=openings, trial=trial,
                through_trial=product_prices(common + [trial]), new_issue=result_issue,
                new_issue_read=None if not positive else read_on_copy(finish, finish_world, trial["issue"]),
                released_issue_reads={} if not positive else {
                    u: read_on_copy(finish, finish_world, u) for u in (61, 73)},
                released=release, after_trial=[sorted(g) for g in all_parts(finish)],
                control=control, control_released=control_release, control_issue=control_issue,
                control_issue_read=read_on_copy(substituted, subst_world, control["issue"]),
                trial_after_control=test_after_sub, after_control_trial=[sorted(g) for g in all_parts(later)],
                through_control=product_prices(common + [control]),
                through_control_and_trial=product_prices(common + [control, test_after_sub]),
                before_signature=before_shape, successful_signature=signature)


def run(pilot):
    world, released = global_opening()
    pure = PURE.Cut("mixed_even")
    seed, new_world, prep = follow(pure, world, REPLACE)
    assert not set(range(1, 7)).intersection(seed.addresses)
    before, world2, collected = follow(seed, new_world, COLLECT)
    initial = prep + collected
    assert len(initial) == len(REPLACE) + len(COLLECT) and all(r["issue"] for r in initial)
    initial_prices = product_prices(initial)
    assert sorted(map(len, all_parts(before))) == [2, 2, 6, 28]
    initials = [complete_part(seed, 25)]
    assert initials[0]["independent"] and not initials[0]["odd_support"]
    result = {}
    for label, order in (list(ORDERS.items())[:1] if pilot else ORDERS.items()):
        result[label] = case(before, world2, order)
        sub = result[label]
        branches = {
            "through_trial": ("trial",),
            "through_control": ("control",),
            "through_control_and_trial": ("control", "trial_after_control"),
        }
        for field, terminal_fields in branches.items():
            totals = {}
            for k in ("named", "origin"):
                global_key = "global_" + k
                total = (prod(Fraction(r[k]) for r in released)
                         * Fraction(initial_prices[global_key])
                         * Fraction(sub[field][global_key]))
                whole_path = [r[k] for r in released]
                whole_path.extend(r[global_key] for r in initial + sub["prep"])
                whole_path.extend(sub[t][global_key] for t in terminal_fields)
                assert total == prod(map(Fraction, whole_path))
                totals[k] = str(total)
            sub[field + "_from_original_eight"] = totals
    equality = None
    different_before = None
    if not pilot:
        no_swap, swapped = (result[k] for k in ("00", "exchange_successful_U"))
        equality = no_swap["successful_signature"] == swapped["successful_signature"]
        assert equality
        a, b = no_swap["before_signature"], swapped["before_signature"]
        # Make older pair 41,42 constant, keep issue 61 even and issue
        # 73 odd. The rest of the same word protects all other groups.
        base = set(no_swap["fixed_setting"]["actual_words"]["equal_old_exterior_ones"])
        word_a, word_b = base - {42} | {75}, base - {42} | {63}
        assert (membership(a, word_a), membership(b, word_a)) == (True, False)
        assert (membership(a, word_b), membership(b, word_b)) == (False, True)
        different_before = dict(before_exchange_only_ones=sorted(word_a), after_exchange_only_ones=sorted(word_b))
        compare = list(result.values())
        assert all(r["conditional_before_trial"] == compare[0]["conditional_before_trial"] for r in compare)
        assert all(sorted(map(len, r["trial"]["parts"])) == sorted(map(len, compare[0]["trial"]["parts"]))
                   for r in compare)
    return dict(release_prefix=released, release_named=str(prod(Fraction(r["named"]) for r in released)),
                release_origins=str(prod(Fraction(r["origin"]) for r in released)),
                all_original_spent=not set(range(1, 7)).intersection(seed.addresses),
                early_parts=[sorted(p) for p in all_parts(seed)], early_even_issue=initials[0],
                before_orders=initial, initial_prices=initial_prices,
                comparison=result, success_relations_identical=equality,
                success_relations_different_before=different_before)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", action="store_true")
    opts = p.parse_args()
    print(json.dumps(run(opts.pilot), indent=2 if opts.pilot else None))
