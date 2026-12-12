"""Exact matched physical census with no sampling or random choices."""

import argparse
import importlib.util
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
PATH = RESEARCH / "DIFFERENCE-AFTER-20261212-001/replay/check.py"
SPEC = importlib.util.spec_from_file_location("matched_physical_replay", PATH)
PHYSICAL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PHYSICAL)
WRITER = PHYSICAL.PHYS.WRITER
RULES = ("uniform_first_name", "uniform_pairs")


def menu(state):
    """Read every named internal pair in both whole projected relations."""
    names = sorted(state.inner_live)
    offered = [set(), set()]
    neighbors = [defaultdict(set), defaultdict(set)]
    for pair in combinations(names, 2):
        a, b = state.offers(pair)
        assert not a or b
        for arm, good in enumerate((a, b)):
            if good:
                x, y = pair
                offered[arm].add(pair)
                neighbors[arm][x].add(y)
                neighbors[arm][y].add(x)
    components = []
    for arm in neighbors:
        assert set(arm) == set(names)
        parts = {tuple(sorted({x} | options)) for x, options in arm.items()}
        assert sum(map(len, parts)) == len(names)
        assert all(arm[x] == set(part) - {x} for part in parts for x in part)
        components.append(sorted(map(len, parts)))
    return offered, neighbors[0], components


def weighted_choices(state):
    offered, partners, components = menu(state)
    choices = []
    for i, j in combinations_with_replacement(range(len(state.rows)), 2):
        options = state.options(i, j)
        legal = options & offered[0]
        if not legal:
            continue
        assert legal == options
        pair = min(legal)
        x, y = pair
        first = (Fraction(1, len(partners[x])) + Fraction(1, len(partners[y]))) / len(partners)
        probabilities = (first, Fraction(1, len(offered[0])))
        choices.append(((i, j), pair, len(legal), probabilities))
    return choices, components[0]


def offered_counts(state, first, second):
    counts = [0, 0]
    for pair in product(first, second):
        assert set(pair) <= state.inner_live
        verdict = state.offers(pair)
        assert not verdict[0] or verdict[1]
        for arm, legal in enumerate(verdict):
            counts[arm] += legal
    return counts


def read_report(state, before_first, before_second, inputs):
    last = len(state.rows) - 1
    if last < 2:
        return None
    earlier, later = state.live(last - 1), state.live(last)
    if len(earlier) != 6 or len(later) != 6:
        return None
    after = offered_counts(state, earlier, later)
    assert all(n in (0, 36) for n in after)
    if after != [0, 36]:
        return None
    assert state.trial((earlier[0], later[0])) == [[False, True, True], [True, True, True]]
    left, right = inputs
    old = offered_counts(before_first, left, right)
    between = offered_counts(before_second, earlier, right)
    assert old[0] in (0, 4) and between[0] in (0, 12)
    kind = "inherited"
    if old[0] == 4:
        kind = "new_split_at_first_birth" if between[0] == 0 else "new_split_at_second_birth"
    return {"births": [last - 1, last], "kind": kind, "input_pairs": inputs,
            "reported_names": [earlier, later], "cross_offers_XY_XX": after,
            "input_cross_offers_before_both_XY_XX": old, "cross_offers_between_births_XY_XX": between}


def census(start, limit):
    by_depth = [defaultdict(lambda: {"representatives": 0, "named_histories": 0,
                                     "weights": [Fraction(0), Fraction(0)]}) for _ in range(limit + 1)]
    shapes = [Counter() for _ in range(limit)]
    reports = []

    def visit(state, previous, before_previous, trace, inputs, events, multiplicity, weights):
        depth = len(trace)

        def tally(key):
            record = by_depth[depth][key]
            record["representatives"] += 1
            record["named_histories"] += multiplicity
            for i, weight in enumerate(weights):
                record["weights"][i] += weight

        tally("all_histories")
        report = read_report(state, before_previous, previous, inputs[-2:])
        new = tuple(e for e in events if e["kind"].startswith("new"))
        if report:
            tally("difference_this_birth")
            tally(report["kind"])
            if report["kind"].startswith("new"):
                tally("new_this_birth")
                if not new:
                    tally("first_new_this_birth")
                else:
                    a, b = report["births"]
                    earlier = [set(e["births"]) for e in new]
                    if any({a, b} & pair for pair in earlier):
                        tally("two_new_reports_with_shared_output")
                    disjoint = [pair for pair in earlier if not {a, b} & pair]
                    if disjoint:
                        tally("two_disjoint_new_reports")
                        ancestry = PHYSICAL.lineage(state.rows)
                        if any((ancestry[a] | ancestry[b]) & pair for pair in disjoint):
                            tally("two_disjoint_new_reports_with_descent")
                new = (*new, report)
            if events and set(events[-1]["births"]) & set(report["births"]):
                tally("successive_reports_with_shared_output")
            events = (*events, report)
            reports.append({"owner_trace": trace, "chosen_names": inputs, "named_histories": multiplicity,
                            "weights": weights, **report})
        if events:
            tally("any_difference_by_this_birth")
        if new:
            tally("any_new_by_this_birth")
        if any(e["kind"] == "inherited" for e in events):
            tally("any_inherited_by_this_birth")
        if depth == limit:
            return

        choices, widths = weighted_choices(state)
        assert choices
        shapes[depth][tuple(widths)] += 1
        for i in range(len(RULES)):
            assert sum(count * p[i] for _, _, count, p in choices) == 1
        for owners, pair, count, probabilities in choices:
            child = state.copy()
            child.write(pair, f"census birth {depth + 1}")
            visit(child, state, previous, (*trace, owners), (*inputs, pair), events, multiplicity * count,
                  tuple(weight * count * p for weight, p in zip(weights, probabilities)))

    visit(start, None, None, (), (), (), 1, (Fraction(1), Fraction(1)))
    for row in by_depth:
        assert row["all_histories"]["weights"] == [1, 1]
    if limit >= 3:
        assert "difference_this_birth" not in by_depth[1] and "difference_this_birth" not in by_depth[2]
        assert by_depth[3]["new_this_birth"]["weights"] == [Fraction(16, 455)] * 2
        assert by_depth[3]["new_split_at_second_birth"]["weights"] == [Fraction(16, 455)] * 2
    labels = ("new_split_at_first_birth", "new_split_at_second_birth", "inherited",
              "successive_reports_with_shared_output", "two_new_reports_with_shared_output",
              "two_disjoint_new_reports", "two_disjoint_new_reports_with_descent")
    for row in by_depth:
        for label in labels:
            row.setdefault(label, {"representatives": 0, "named_histories": 0,
                                   "weights": [Fraction(0), Fraction(0)]})
    return {"by_birth": by_depth, "XY_menu_sizes_by_number_of_prior_births": [
        {"+".join(map(str, key)): count for key, count in level.items()} for level in shapes],
            "reporting_prefixes": reports}


def replay(start, choices):
    states = [start]
    inputs = []
    for i, j in choices:
        state = states[-1].copy()
        pair = min(state.options(i, j))
        assert state.offers(pair) == [True, True]
        state.write(pair, f"control birth {len(states)}")
        states.append(state)
        inputs.append(pair)
    return states, inputs


def separator_control(start):
    states, trace = replay(start, ((0, 0), (0, 1), (0, 2), (0, 0)))
    split = states[3]
    offers, partners, components = menu(split)
    legal = len(offers[0])
    pair = trace[-1]
    x, y = pair
    assert components[0] == [2, 16]
    assert partners[x] == {y} and partners[y] == {x}
    first = (Fraction(1, len(partners[x])) + Fraction(1, len(partners[y]))) / len(partners)
    uniform = Fraction(1, legal)
    assert (first, uniform) == (Fraction(1, 9), Fraction(1, 121))
    report = read_report(states[4], states[2], states[3], trace[-2:])
    assert report["kind"] == "new_split_at_first_birth"
    assert report["cross_offers_between_births_XY_XX"][0] == 0
    for tape in states[-1].tapes:
        PHYSICAL.PHYS.raw_agreement(tape)
    return {"trace": trace, "menu_sizes_at_split_XY_XX": components, "eligible_names": len(partners),
            "legal_pairs": legal, "probability_of_last_pair": [first, uniform], "report": report,
            "wrong_test_using_intermediate_cut": "inherited"}, states


def inherited_control(start):
    states, trace = replay(start, ((0, 0), (0, 1), (0, 0), (2, 2), (3, 3)))
    early = read_report(states[3], states[1], states[2], trace[1:3])
    inherited = read_report(states[5], states[3], states[4], trace[3:5])
    assert early["kind"] == "new_split_at_second_birth"
    assert inherited["kind"] == "inherited"
    assert inherited["input_cross_offers_before_both_XY_XX"] == [0, 4]
    return {"chosen_names": trace, "early_new": early, "later_inherited": inherited}


def remote_change(start):
    states, trace = replay(start, ((0, 0), (0, 0), (1, 1), (1, 2), (0, 0)))
    before, between, final = states[-3:]
    assert before.live(0) == between.live(0) and before.live(3) == between.live(3)
    remote = (before.live(0)[0], before.live(3)[0])
    assert before.trial(remote) == [[True, True, True]] * 2
    assert between.trial(remote) == [[False, True, True], [True, True, True]]
    division = read_report(final, before, between, trace[-2:])
    assert division["kind"] == "new_split_at_first_birth"
    return {"chosen_names": trace, "untouched_suppliers": [before.live(0), before.live(3)],
            "pair_that_changes": remote, "birth_hiding_neither_supplier": trace[3],
            "offered_before_after_XY_XX": [before.offers(remote), between.offers(remote)], "report": division}


def hidden_contexts(states, compare):
    root = states[0]
    outside = root.tapes[0].live - set(root.Q)
    even = {n: int(n in {14, 20, 26, 32, 37, 38}) for n in sorted(outside)}
    odd = {n: int(n in {20, 25, 26, 31, 32, 37, 38}) for n in sorted(outside)}
    words = tuple(product((0, 1), repeat=6))
    counts = []
    knots = []
    # Independent SAT on every original six-letter word under each full exterior.
    for pins, absent_counts in ((even, [30, 30]), (odd, [0, 32])):
        seen, slices = [], []
        for tape in root.tapes:
            cnf = [[-n if b else n for n, b in zip(row, word)]
                   for row in tape.roster for word in WRITER.FORBIDDEN]
            with WRITER.Solver(name="cadical153", bootstrap_with=cnf) as solver:
                exterior = [n if b else -n for n, b in pins.items()]
                missing = [w for w in words if not solver.solve(assumptions=exterior + [
                    n if b else -n for n, b in zip(root.Q, w)])]
            n = len(missing)
            assert not missing or all(0 < sum(w) < 6 and sum(w) % 2 == int(pins == odd) for w in missing)
            slices.append(WRITER.canonical_slice(frozenset(missing)) if missing else [False, True, True])
            seen.append(n)
        assert seen == absent_counts
        counts.append(seen)
        knots.append(slices)
    for state in states:
        d = PHYSICAL.PHYS.Diagram()
        a, b = [WRITER.fixed(d, tape.dd.copy_to(tape.allowed, d), even) for tape in state.tapes]
        assert a == b

    conditioned = []
    final = states[-1]
    pair = tuple(row[0] for row in compare)
    for pins in (even, odd):
        offers = []
        for tape in final.tapes:
            d = PHYSICAL.PHYS.Diagram()
            conditioned_missing = d.negate(WRITER.fixed(d, tape.dd.copy_to(tape.allowed, d), pins))
            count = sum(PHYSICAL.PHYS.has_offer(d, conditioned_missing, *p) for p in product(*compare))
            literal, outcome, _ = tape.projection(pair, pins)
            assert outcome != 0 and bool(outcome != 1) == bool(count)
            offers.append(count)
        conditioned.append(offers)
    assert conditioned == [[0, 0], [0, 36]]
    return {"outside_names": sorted(outside), "one_names_even": [n for n, b in even.items() if b],
            "one_names_odd": [n for n, b in odd.items() if b], "Q_missing_word_counts_even_odd": counts,
            "total_SAT_calls_at_original_Q": 256, "Q_slice_K1_K2_K3_even_odd": knots,
            "same_relation_at_common_even_for_prefix_lengths": list(range(len(states))),
            "reported_cross_counts_at_even_odd": conditioned}


def four_inputs_control(start):
    states, _ = replay(start, ((0, 0),))
    root = states[-1]
    q, u = root.live(0), root.live(1)
    early_names = (*q[:3], u[0])
    assert all(root.offers(pair) == [True, True] for pair in combinations(early_names, 2))
    results = []
    for i in range(1, len(early_names)):
        pairs = ((early_names[0], early_names[i]), tuple(early_names[j] for j in range(1, len(early_names)) if j != i))
        for order in permutations(pairs):
            between = root.copy()
            between.write(order[0], "first of four named inputs")
            assert between.offers(order[1]) == [True, True]
            after = between.copy()
            after.write(order[1], "second of four named inputs")
            division = read_report(after, root, between, order)
            assert division["kind"] == "new_split_at_second_birth"
            results.append(division)

    states, trace = replay(start, ((0, 0), (0, 1), (1, 2), (1, 2)))
    root = states[-1]
    q, u = root.live(0), root.live(1)
    assert len(q) == len(u) == 3
    names = (*q[:2], *u[:2])
    assert all(root.offers(pair) == [True, True] for pair in combinations(names, 2))
    next_trials = []
    for i in range(1, len(names)):
        pairs = ((names[0], names[i]), tuple(names[j] for j in range(1, len(names)) if j != i))
        for order in permutations(pairs):
            between = root.copy()
            between.write(order[0], "first of four named inputs in later control")
            trial = between.trial(order[1])
            assert trial == [[i == 1, True, True]] * 2
            assert [v[0] for v in trial] == between.offers(order[1])
            next_trials.append({"pairs_in_order": order, "second_write_K1_K2_K3_XY_XX": trial})
    return {"early_four_names": early_names, "early_same_menu_all_six_orders": results, "later_prefix": trace,
            "later_four_names_all_offered_at_first_cut": names, "later_sequential_offers": next_trials}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time the full exact through-three census only")
    args = parser.parse_args()
    start = PHYSICAL.Matched.start()
    data = {"weight_order": RULES, "original_Q": start.Q, "original_physical_rosters_XY_XX": [
        tape.roster for tape in start.tapes], "census": census(start, 3 if args.pilot else 4)}
    if not args.pilot:
        separated, states = separator_control(start)
        data |= {"specified_split": separated, "inherited": inherited_control(start), "remote_change": remote_change(start),
                 "pinned_exterior": hidden_contexts(states, separated["report"]["reported_names"]),
                 "all_pairings": four_inputs_control(start)}
    print(json.dumps(data, default=str, indent=2))


if __name__ == "__main__":
    main()
