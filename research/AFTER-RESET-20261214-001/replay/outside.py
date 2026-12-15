"""Check the fresh D boundary, outside competitors and named continuations."""

import argparse
from collections import Counter
from dataclasses import replace
from fractions import Fraction
import gc
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "CROSSED-RETURN-20261214-001/physical"))
from check import change_pair, fork, make_rows, menu, run
from compare import status
from onepiece import build_tail, common
from replay import apply, reading, six, truth


MODES = ("actual", "e_double_C", "e_double_U", "X_double_W_descendant")
S, T, H = (six(i)[1:] for i in (111, 117, 123))
W1, W2, W3, X, D = (six(i) for i in (129, 135, 141, 147, 153))
C_PAIR = (97, 98)


def parity(diagram, group, value):
    return truth(diagram, group, range(value, len(group) + 1, 2))


def mixed(diagram, group):
    return truth(diagram, group, range(1, len(group)))


def meet(diagram, conditions):
    result = 1
    for condition in conditions:
        result = diagram.conjoin(result, condition)
    return result


def either(diagram, *conditions):
    return diagram.negate(meet(diagram, [diagram.negate(x) for x in conditions]))


def start():
    specs, _, changes = common()
    rows = make_rows(specs)
    states = {}
    for title in MODES:
        trace, (diagram, stage, _) = run(change_pair(rows, changes[title]), watch={}, needed={})
        assert trace["all_paid"]
        states[title] = (diagram, stage, menu(diagram, stage))
    return specs, changes, states


def exact_factor(diagram, stage, factors, guards, loose=()):
    names = tuple(sorted(set(loose).union(*factors)))
    missing = diagram.negate(stage.allowed)
    outer = diagram.forget(missing, names)
    local = diagram.forget(missing, set(stage.live).difference(names))
    candidate = meet(diagram, [mixed(diagram, g) for g in factors] + list(guards))
    totals = [p for p in (0, 1) if local == meet(diagram, [candidate, parity(diagram, names, p)])]
    assert len(totals) == 1
    assert diagram.conjoin(local, outer) == missing
    return totals[0]


def boundaries(states):
    result = {}
    for label, (d, stage, parts) in states.items():
        w_odd = [parity(d, g, 1) for g in (W1, W2, W3) if set(g) <= set(stage.live)]
        no_all_odd = d.negate(meet(d, w_odd))
        if label == "actual":
            value = exact_factor(d, stage, (S, T, H, W1, W2, W3, X), (no_all_odd,), (91,))
        elif label == "e_double_C":
            assert exact_factor(d, stage, (W1, W2, W3), (no_all_odd,)) == 1
            guard = either(d, parity(d, D, 0), parity(d, (88, 91), 1))
            value = exact_factor(d, stage, (S, T, H, X, D), (guard,), (84, 88, 91))
        elif label == "e_double_U":
            guard = either(d, parity(d, D, 0), parity(d, (*W1, *W2, *W3), 1))
            value = exact_factor(d, stage, (S, T, H, W1, W2, W3, X, D), (no_all_odd, guard), (84,))
        else:
            full_h = (123, *H)
            short_w2 = W2[2:]
            c_gate = either(d, parity(d, C_PAIR, 1), parity(d, (*S, *T, *full_h), 0))
            w_mix = either(d, mixed(d, short_w2), parity(d, X, 0))
            w_gate = either(d, parity(d, W1, 0), parity(d, W3, 0), parity(d, (*short_w2, *X), 1))
            u_gate = either(d, parity(d, D, 0), parity(d, (91, 92), 1))
            value = exact_factor(d, stage, (S, T, full_h, W1, W3, X, D),
                                 (c_gate, w_mix, w_gate, u_gate), (91, 92, *C_PAIR, *short_w2))
        result[label] = {"total": value, "D": reading(d, stage, D),
                         "part_sizes": sorted(map(len, set(parts.values())))}
    return result


def spend(diagram, stage, pair, fresh):
    verdict = status(diagram, stage, pair)
    if verdict != "offered":
        return verdict
    after = apply(diagram, stage, pair, fresh)
    odd = diagram.conjoin(diagram.negate(after.allowed), parity(diagram, D, 1))
    return "odd_preserved" if odd else "even_only"


def competitor_classes(states):
    _, actual, menu_actual = states["actual"]
    parts = set(menu_actual.values())
    groups = []
    for k in actual.knots:
        names = set(k.issued).intersection(actual.live).difference(D)
        for footprint in product((False, True), repeat=3):
            group = sorted(n for n in names if tuple(n in states[label][1].live for label in MODES[1:]) == footprint)
            if group:
                groups.append(group)
    assert sum(map(len, groups)) == len(actual.live) - len(D)
    classes = []
    for g in groups:
        if len(g) > 1:
            assert menu_actual[g[0]] == menu_actual[g[1]]
            classes.append((tuple(g[:2]), comb(len(g), 2), g, g))
    for g, h in combinations(groups, 2):
        if menu_actual[g[0]] == menu_actual[h[0]]:
            classes.append(((g[0], h[0]), len(g) * len(h), g, h))
    assert sum(c for _, c, _, _ in classes) == sum(comb(len(p), 2) for p in parts) - comb(len(D), 2)
    return classes


def competitors(states, pilot):
    _, actual, menu_actual = states["actual"]
    classes = competitor_classes(states)
    result = {}
    for title in MODES[1:]:
        d, stage, _ = states[title]
        counts, rates, samples, can_pay = Counter(), Counter(), {}, set()
        for pair, count, a_group, b_group in classes[:pilot] if pilot else classes:
            fresh = fork(d)
            outcome = spend(fresh, stage, pair, six(159))
            counts[outcome] += count
            rates[outcome] += Fraction(2 * count, len(menu_actual[pair[0]]) - 1)
            samples.setdefault(outcome, pair)
            if outcome == "odd_preserved":
                can_pay.update(a_group)
                can_pay.update(b_group)
            del fresh
        if not pilot:
            assert sum(counts.values()) == 1451
        result[title] = {"roles_checked": min(pilot, len(classes)) if pilot else len(classes),
                         "counts": counts, "aux_rates": rates, "example": samples,
                         "names_without_preserving_payment": sorted(set(actual.live).difference(D).difference(can_pay))}
        gc.collect()
    return result


def filter_odd(birth, stem, group):
    a, b, c, last = (stem + suffix for suffix in ("a", "b", "c", "last"))
    birth(a, group, 1, group, 2)
    birth(b, group, 3, group, 4)
    birth(c, a, 1, b, 1)
    birth(last, group, 5, a, 2)


def divide_with_optional_retirement(specs, retire):
    steps, _, pair, birth, doubles, switch = build_tail(specs)
    if retire:
        doubles("spendX", "X")
    for group, i in (("A", 1), ("B", 3), ("L", 5)):
        birth(group, "D", i, "D", i + 1)
    filter_odd(birth, "filterL_", "L")
    split_end = len(steps)
    watch = {}
    watch["A_cross"], rem = switch("A_", "A", retire=retire)
    watch["B_cross"], _ = switch("B_", "B", retire=False)
    if retire:
        watch["next_cross"], _ = switch("next_", rem, retire=False)
    return make_rows(steps), split_end, watch


def daughters(specs, changes, retire):
    rows, cut, watch = divide_with_optional_retirement(specs, retire)
    needed = {k: (k,) for k in watch}
    output = {}
    for title in (*MODES, "younger_rival"):
        change = changes[title] if title != "younger_rival" else (
            "A_cross", next(row.output[:2] for row in rows if row.tag == "A_a"))
        modified = change_pair(rows, change)
        start_trace, (diagram, stage, _) = run(modified[:cut], watch={}, needed={})
        assert start_trace["all_paid"]
        active = [next(r.output for r in rows if r.tag == label) for label in ("A", "B")]
        parities = {}
        for name, child in zip(("A", "B"), active):
            parities[name] = reading(diagram, stage, child)
        trace, end = run(modified[cut:], watch=watch, needed=needed, prefix=(diagram, stage, None))
        output[title] = {"A_B_after_division": parities, "all_paid": trace["all_paid"],
                         "watches": trace["watched"], "last_paid_check": trace["steps"][-1]["tag"]}
        del diagram, end
        gc.collect()
    return output


def restrict_part(diagram, stage, keep):
    missing = diagram.forget(diagram.negate(stage.allowed), set(stage.live).difference(keep))
    return replace(stage, allowed=diagram.negate(missing), live=tuple(n for n in stage.live if n in keep))


def protected_w(specs, states, pilot):
    steps, issues, _, birth, _, _ = build_tail(specs)
    for g in ("S",) if pilot else ("S", "T", "H"):
        a = g + "_low"
        birth(a, g, 2, g, 3)
        birth(g + "_high", g, 4, g, 5)
        filter_odd(birth, g + "_filter_", a)
    if not pilot:
        filter_odd(birth, "X_filter_", "X")
        birth("two_loose", "S", 6, "T", 6)
        filter_odd(birth, "loose_filter_", "two_loose")
    rows = make_rows(steps)[len(specs):]
    w = (*W1, *W2, *W3)
    result = {}
    for label in ("actual", "e_double_U"):
        original, stage, parts = states[label]
        diagram = fork(original)
        stage = restrict_part(diagram, stage, parts[129])
        trace, (diagram, terminal, _) = run(rows, watch={}, needed={}, prefix=(diagram, stage, None))
        assert trace["all_paid"]
        active = menu(diagram, terminal)[129]
        missing = diagram.negate(terminal.allowed)
        parity_support = [p for p in (0, 1) if diagram.conjoin(missing, parity(diagram, w, p))]
        odd_d = label == "e_double_U" and bool(diagram.conjoin(missing, parity(diagram, D, 1)))
        result[label] = {"outside_payments": len(rows), "active_W_part_size": len(active),
                         "other_names_in_part": sorted(active.difference(w)), "W_replacement_parities": parity_support,
                         "odd_D": odd_d, "independent_even_high": reading(diagram, terminal, issues["S_high"])}
        if not pilot and label == "actual":
            assert active.difference(w) == {91, 128} and len(active) == 20
            assert parity_support == [0, 1]
        if not pilot and label == "e_double_U":
            assert odd_d
            cross = (128, 129)
            assert spend(diagram, terminal, cross, six(rows[-1].output[-1] + 1)) == "even_only"
            result[label]["first_cross_removes_odd_D"] = cross
        del diagram, terminal
        gc.collect()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--protected-w", action="store_true")
    args = parser.parse_args()
    specs, changes, states = start()
    if args.protected_w:
        print(json.dumps(protected_w(specs, states, args.pilot), default=str, separators=(",", ":")))
        return
    print(json.dumps({"exact_boundaries": boundaries(states), "competitors": competitors(states, args.pilot)},
                     default=str, separators=(",", ":")), flush=True)
    if not args.pilot:
        for retire in (False, True):
            print(json.dumps({"retire_X_and_A_cross": retire, "daughters": daughters(specs, changes, retire)},
                             default=str, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
