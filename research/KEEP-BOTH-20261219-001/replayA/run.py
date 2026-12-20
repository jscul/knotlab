"""Literal replay of the simultaneous selectors and their matched turnover."""

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from itertools import combinations, product
from math import log2, prod
from pathlib import Path

from literal_parts import (
    PREVIOUS, State, fixed_word, ledger, named_price, project, require, resources,
    seed_check_and_state, split_root, words,
)
from literal import mixed_reference
from replay import read


READER_WORDS = 1729800


def prepare(m):
    state, verified = seed_check_and_state()
    steps = []
    b = require(state, (1, 2), steps, "birth from seed")
    a = tuple(range(3, 9))
    incoming = [require(state, (left, right), steps, "initial cross")
                for left, right in zip(a[:3], b[:3])]
    inputs = []
    for six in incoming[:m]:
        l = require(state, six[:2], steps, "selector L")
        r = require(state, six[2:4], steps, "selector M")
        inputs.append((six, l, r))
    return state, (a[3:], b[3:]), incoming[m:], inputs, {
        "twelve_name_check": verified, "steps": steps, "price": named_price(steps),
    }


def odd_reader(state, issue, stage):
    steps = []
    yes = read(state, issue, steps)
    return {"stage": stage, "issue": issue, "steps": steps, "pays": yes, "price": named_price(steps)}


def reader_groups(trace):
    assert trace["pays"]
    a, b, c, d = [row["issued"] for row in trace["steps"]]
    return [a[1:], b[1:], c, d]


def check_literal_prefix(snapshot, steps):
    literal = State(words.seed(), 9)
    for expected in steps:
        actual = []
        literal.birth(expected["pair"], actual, expected["stage"])
        assert actual == [expected]
    assert {f.root for f in split_root(literal.root)} == {f.root for f in snapshot.factors}
    return {"checked_payments": len(steps), "same_literal_word_factors": True}


def compare_words(state, groups, reference_groups, expected_rows):
    actual, number = project(state, groups)
    bad = []
    for i, group in enumerate(groups):
        holder = state.at(group[0])
        assert holder.names.issuperset(group)
        if any(fixed_word(holder.root, tuple((name, value) for name in group)) for value in (0, 1)):
            bad.append(i)
    def row_word_count(signs):
        values = []
        for group, sign in zip(groups, signs):
            mixed_even, mixed_odd = mixed_reference([group])
            values.append((mixed_even, mixed_odd)[sign])
        return prod(values)
    def show(mask):
        return tuple(mask >> i & 1 for i in range(len(groups)))
    actual_rows = {show(mask) for mask in actual}
    expected_rows = set(expected_rows)
    core_count_by_rows = sum(row_word_count(row) for row in expected_rows)
    core_parities = {sum(row) % 2 for row in actual_rows}
    assert len(core_parities) == 1
    parity = core_parities.pop()
    core_reference = mixed_reference(groups)[parity]
    all_named = set().union(*(set(group) for group in reference_groups))
    assert all_named == state.live()
    assert len(all_named) == sum(map(len, reference_groups))
    total_parity = sum(f.even_odd[1] > 0 for f in state.factors) % 2
    whole_reference = mixed_reference(reference_groups)[total_parity]
    return {
        "groups": groups, "reference_group_sizes": [len(g) for g in reference_groups],
        "rows": sorted(actual_rows), "matches_predicted_rows": actual_rows == expected_rows,
        "nonmixed_group_indices": bad,
        "projected_missing_words": number, "row_formula_missing_words": core_count_by_rows,
        "core_word_reference": core_reference,
        "core_word_deficit_bits": log2(core_reference/number),
        "core_sign_reference": (1 << (len(groups)-1)),
        "core_sign_deficit_bits": log2((1 << (len(groups)-1))/len(actual_rows)),
        "whole_word_reference": whole_reference,
        "whole_word_deficit_bits": log2(whole_reference/state.missing()),
    }


def expected(settings, turned):
    relations = []
    for bit in settings:
        pair = [(0, 1), (1, 0)]
        if bit == "1":
            pair.append((0, 0))
        relations.append(pair)
    for selected in product(*relations):
        signs = tuple(x for row in selected for x in row)
        f = sum(row == (0, 0) for row in selected) % 2
        if not turned:
            yield (*signs, f)
        else:
            children = [((0, 1), (1, 0)) if sign else ((0, 0),) for sign in signs]
            for child_signs in product(*children):
                yield (*[x for pair in child_signs for x in pair], f)


def trial(state, pair, stage):
    cut, steps = state.copy(), []
    issue = cut.birth(pair, steps, stage)
    return {"pays": bool(issue), **steps[0]}


def menu_without(state, issue):
    excluded = set(issue)
    return sorted(roster for factor in state.factors if (roster := sorted(factor.names - excluded)))


def probes(state, f, selectors, regular=True):
    result = {"F_with_each_selector": [
        [trial(state, (f[0], group[0]), "direct F reading") for group in unit]
        for unit in selectors
    ]}
    result["between_selectors"] = [
        {"selectors": (i, j), **trial(state, (selectors[i][0][0], selectors[j][0][0]), "joint selector reading")}
        for i, j in combinations(range(len(selectors)), 2)
    ]
    result["F_reader"] = odd_reader(state.copy(), f, "F odd")
    result["menu_without_F"] = menu_without(state, f)
    projected, companion_words = project(state, [g for unit in selectors for g in unit])
    result["projecting_out_F"] = {"sign_rows": len(projected), "core_words": companion_words}
    if regular:
        result["sequential"] = []
        for order in (tuple(range(len(selectors))), tuple(reversed(range(len(selectors))))):
            cut, steps = state.copy(), []
            for slot, index in enumerate(order):
                if not cut.birth((f[slot], selectors[index][0][0]), steps, "successive selectors"):
                    break
            result["sequential"].append({"order": order, "steps": steps, "price": named_price(steps)})
    return result


def choose(start, settings, inputs, unused, raw, reverse, first_steps, audit):
    state = start.copy()
    steps = []
    roles, remainders = [], []
    for (original, l, r), bit in zip(inputs, settings):
        pairs = ((l[0], r[0]), (r[1], l[1])) if bit == "0" else ((l[0], l[1]), (r[1], r[0]))
        x, y = [require(state, pair, steps, role) for role, pair in zip(("selector X", "selector Y"), pairs)]
        roles.append((original, x, y))
        remainders.append((l[2:], r[2:]))
    after_match = state.live()
    result = {"matchings": steps.copy(), "match_cut": ledger(state), "marked_names": sorted(after_match)}
    if audit:
        result["audit"] = check_literal_prefix(state, first_steps+steps)
    d_issues = []
    for original, x, y in roles:
        d_issues.append((require(state, original[4:], steps, "selector D"), x, y))
    traces = []
    for i, triple in enumerate(d_issues):
        choose_order = tuple(reversed(triple)) if reverse else triple
        for issue in choose_order:
            traces.append(odd_reader(state, issue, f"selector {i+1}"))
    for issue in unused:
        traces.append(odd_reader(state, issue, "unused crossing issue"))
    assert all(t["pays"] for t in traces)
    steps.extend(r for t in traces for r in t["steps"])
    result["readers"] = traces
    result["selector_issues_D_X_Y"] = d_issues
    held = [g for t in traces for g in reader_groups(t)]
    result["pre_F_menu"] = ledger(state)
    result["pre_F_rivals"] = {
        side: [trial(state, (raw[i][slot], groups[0][0]), "pre-F companion")
               for groups in remainders]
        for side, i, slot in (("A4", 0, 0), ("B4", 1, 0), ("A5", 0, 1), ("B5", 1, 1))
    }
    f = require(state, (raw[0][0], raw[1][0]), steps, "fourth cross F")
    opposed = (raw[0][1:], raw[1][1:])
    flat = [g for side in remainders for g in side]
    core = [*flat, f]
    result["F"] = f
    result["through_F"] = {"steps": steps, "price": named_price(steps)}
    result["after_F"] = ledger(state)
    result["words"] = compare_words(state, core, [*core, *held, *opposed], expected(settings, False))
    result["probes"] = probes(state, f, remainders)
    outside = 4 * READER_WORDS**len(traces)
    result["spectator_product_matches"] = state.missing() == result["words"]["projected_missing_words"]*outside
    return state, result, f, remainders, held, opposed, after_match


def turnover(state, settings, f, remainders, held, opposed, marked):
    state = state.copy()
    steps = []
    new_groups, new_selectors = [], []
    for unit in remainders:
        children = []
        for group in unit:
            children.extend(require(state, pair, steps, "double remaining four")
                            for pair in (group[:2], group[2:]))
        new_groups.extend(children)
        new_selectors.append(children)
    spectators = [require(state, pair, steps, "turn over an opposed pair") for pair in opposed]
    core = [*new_groups, f]
    word_check = compare_words(state, core, [*core, *held, *spectators], expected(settings, True))
    before_factors = READER_WORDS**(len(held)//4)*30**2
    survivors = sorted(state.live() & marked)
    main_words = word_check["projected_missing_words"]
    return state, {
        "steps": steps, "price": named_price(steps), "original_F": f,
        "children": new_selectors, "remaining_marked": survivors, "after": ledger(state),
        "words": word_check, "probes": probes(state, f, new_selectors),
        "spectator_product_matches": state.missing() == main_words*before_factors,
    }


def companion_two_steps(left, right, f, groups):
    """Compare positive named lists of at most two payments without F."""
    main = {n for group in groups for n in group}.union(f)
    assert all(factor.names <= main or factor.names.isdisjoint(main)
               for branch in (left, right) for factor in branch.factors)
    before_equal = menu_without(left, f) == menu_without(right, f)
    outside_left = {factor.root for factor in left.factors if not (factor.names & main)}
    outside_right = {factor.root for factor in right.factors if not (factor.names & main)}
    assert outside_left == outside_right
    for group in groups:
        for state in (left, right):
            factor = state.at(group[0])
            assert factor.names.issuperset(group)
            assert all(words.swap(factor.root, group[0], n) for n in group[1:])
    different = []
    direct = 0
    for i, g in enumerate(groups):
        relevant = [g[:2], *((g[0], h[0]) for h in groups[i+1:])]
        for pair in relevant:
            states = (left.copy(), right.copy())
            steps = []
            issued = [branch.birth(pair, steps, "companion-only first payment") for branch in states]
            if any(issued):
                direct += 1
                same = all(issued) and menu_without(states[0], f) == menu_without(states[1], f)
                if not same:
                    different.append({"first": pair, "steps": steps})
    return {"same_first_menu": before_equal, "outside_factors_unchanged": True,
            "legal_core_representatives": direct, "differing_second_menus": different}


def run(m, chosen, reverse, audit, short_companions):
    start, raw, unused, inputs, preparation = prepare(m)
    rows = {}
    comparison_cuts = {}
    settings = [chosen] if chosen is not None else ["".join(s) for s in product("01", repeat=m)]
    for bits in settings:
        print(f"m={m} run {bits} reverse={reverse}", file=sys.stderr, flush=True)
        state, row, f, remainders, held, opposed, marked = choose(
            start, bits, inputs, unused, raw, reverse, preparation["steps"], audit
        )
        turned, row["turnover"] = turnover(state, bits, f, remainders, held, opposed, marked)
        if short_companions:
            comparison_cuts[bits] = ((state, remainders), (turned, row["turnover"]["children"]), f)
        phases = [preparation, row["through_F"], row["turnover"]]
        prefix = prod(Fraction(phase["price"]) for phase in phases[:2])
        row["from_seed_through_F"] = str(prefix)
        row["from_seed_through_turnover"] = str(prefix*Fraction(phases[2]["price"]))
        rows[bits] = row
    result = {"m": m, "reverse_readers": reverse, "preparation": preparation, "rows": rows}
    if short_companions:
        base = comparison_cuts["0"*m]
        reports = {}
        for indices in range(m):
            bits = "0"*indices + "1" + "0"*(m-indices-1)
            other = comparison_cuts[bits]
            assert base[-1] == other[-1]
            cuts = []
            for (cut, groups), (rival, other_groups) in zip(base[:2], other[:2]):
                assert groups == other_groups
                cuts.append(companion_two_steps(cut, rival, base[-1], [g for unit in groups for g in unit]))
            reports[bits] = cuts
        result["two_step_companion_control"] = reports
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("m", type=int, choices=(2, 3))
    parser.add_argument("--case")
    parser.add_argument("--reverse-readers", action="store_true")
    parser.add_argument("--audit-prefix", action="store_true")
    parser.add_argument("--two-step-companions", action="store_true")
    args = parser.parse_args()
    if args.case is not None and (len(args.case) != args.m or set(args.case) - {"0", "1"}):
        parser.error("--case must list one within=1 bit per selector")
    if args.two_step_companions and args.case is not None:
        parser.error("the companion control requires alternate histories")
    began = time.monotonic()
    result = run(args.m, args.case, args.reverse_readers, args.audit_prefix, args.two_step_companions)
    result["resources"] = resources(began)
    result["resources"]["projection_source_sha256"] = hashlib.sha256(
        (PREVIOUS / "separate_checks/literal.py").read_bytes()
    ).hexdigest()
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
